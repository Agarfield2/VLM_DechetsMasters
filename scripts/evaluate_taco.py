#!/usr/bin/env python3
"""Evaluate GroundingDINO boxes against TACO COCO annotations at a chosen IoU."""
from __future__ import annotations

import argparse
import json
import mimetypes
import math
import random
import sys
import time
import urllib.error
import urllib.request
import uuid
from collections import defaultdict
from pathlib import Path
from statistics import mean, median
from typing import Callable

from PIL import Image

Box = dict[str, float]
Prediction = dict
Predictor = Callable[[Path], Prediction]
IMAGE_SUFFIXES = {".jpg", ".jpeg", ".png", ".webp"}


def iou(first: Box, second: Box) -> float:
    xmin = max(first["xmin"], second["xmin"])
    ymin = max(first["ymin"], second["ymin"])
    xmax = min(first["xmax"], second["xmax"])
    ymax = min(first["ymax"], second["ymax"])
    intersection = max(0.0, xmax - xmin) * max(0.0, ymax - ymin)
    first_area = max(0.0, first["xmax"] - first["xmin"]) * max(0.0, first["ymax"] - first["ymin"])
    second_area = max(0.0, second["xmax"] - second["xmin"]) * max(0.0, second["ymax"] - second["ymin"])
    union = first_area + second_area - intersection
    return intersection / union if union else 0.0


def match_boxes(predictions: list[dict], ground_truth: list[Box], threshold: float) -> tuple[int, int, int]:
    matched: set[int] = set()
    true_positives = false_positives = 0
    for prediction in sorted(predictions, key=lambda item: float(item.get("confidence", 0.0)), reverse=True):
        box = prediction.get("box", {})
        candidates = [
            (iou(box, target), index)
            for index, target in enumerate(ground_truth)
            if index not in matched
        ]
        best_iou, best_index = max(candidates, default=(0.0, -1))
        if best_iou >= threshold:
            true_positives += 1
            matched.add(best_index)
        else:
            false_positives += 1
    return true_positives, false_positives, len(ground_truth) - true_positives


def load_dataset(
    root: Path,
    limit: int | None = None,
    seed: int = 42,
) -> tuple[list[tuple[Path, list[Box]]], int]:
    annotation_file = root / "annotations.json"
    if not annotation_file.is_file():
        raise FileNotFoundError(f"Annotations not found: {annotation_file}")
    data = json.loads(annotation_file.read_text(encoding="utf-8"))
    by_image: dict[int, list[list[float]]] = defaultdict(list)
    for annotation in data.get("annotations", []):
        bbox = annotation.get("bbox")
        if isinstance(bbox, list) and len(bbox) == 4 and bbox[2] > 0 and bbox[3] > 0:
            by_image[int(annotation["image_id"])].append(bbox)

    images = data.get("images", [])
    if limit is not None and limit < len(images):
        images = random.Random(seed).sample(images, limit)
        images.sort(key=lambda image: int(image["id"]))
    samples: list[tuple[Path, list[Box]]] = []
    missing = 0
    for image in images:
        path = root / image["file_name"]
        if path.suffix.lower() not in IMAGE_SUFFIXES or not path.is_file():
            missing += 1
            continue
        with Image.open(path) as opened:
            scale_x = opened.width / image["width"]
            scale_y = opened.height / image["height"]
        boxes = [
            {
                "xmin": bbox[0] * scale_x,
                "ymin": bbox[1] * scale_y,
                "xmax": (bbox[0] + bbox[2]) * scale_x,
                "ymax": (bbox[1] + bbox[3]) * scale_y,
            }
            for bbox in by_image.get(int(image["id"]), [])
        ]
        samples.append((path, boxes))
    return samples, missing


def predict_over_http(url: str, categories: str, timeout: float = 120.0) -> Predictor:
    def predict(path: Path) -> Prediction:
        boundary = uuid.uuid4().hex
        content_type = mimetypes.guess_type(path.name)[0] or "application/octet-stream"
        body = (
            f"--{boundary}\r\nContent-Disposition: form-data; name=\"file\"; filename=\"{path.name}\"\r\n"
            f"Content-Type: {content_type}\r\n\r\n"
        ).encode() + path.read_bytes()
        body += (
            f"\r\n--{boundary}\r\nContent-Disposition: form-data; name=\"categories\"\r\n\r\n"
            f"{categories}\r\n--{boundary}--\r\n"
        ).encode()
        request = urllib.request.Request(
            url.rstrip("/") + "/detect",
            data=body,
            headers={"Content-Type": f"multipart/form-data; boundary={boundary}"},
        )
        try:
            with urllib.request.urlopen(request, timeout=timeout) as response:
                result = json.loads(response.read())
        except urllib.error.HTTPError as error:
            detail = error.read().decode("utf-8", errors="replace")
            raise ValueError(f"HTTP {error.code}: {detail[:160]}") from error
        if not isinstance(result.get("detections"), list):
            raise ValueError("AI response has no detections list")
        return result

    return predict


def evaluate(
    samples: list[tuple[Path, list[Box]]],
    predict: Predictor,
    threshold: float = 0.5,
) -> dict:
    tp = fp = fn = errors = total_detections = total_ground_truth = 0
    latencies: list[float] = []
    error_messages: list[str] = []
    for path, ground_truth in samples:
        started = time.perf_counter()
        try:
            result = predict(path)
            detections = result["detections"]
            matched = match_boxes(detections, ground_truth, threshold)
            tp += matched[0]
            fp += matched[1]
            fn += matched[2]
            total_detections += len(detections)
            total_ground_truth += len(ground_truth)
        except (urllib.error.URLError, OSError, ValueError, KeyError) as error:
            errors += 1
            fn += len(ground_truth)
            total_ground_truth += len(ground_truth)
            if len(error_messages) < 10:
                error_messages.append(f"{path.name}: {error}")
        latencies.append(time.perf_counter() - started)

    precision = tp / (tp + fp) if tp + fp else 0.0
    recall = tp / (tp + fn) if tp + fn else 0.0
    ordered = sorted(latencies)
    p95 = ordered[max(0, math.ceil(0.95 * len(ordered)) - 1)] if ordered else None
    elapsed = sum(latencies)
    return {
        "images": len(samples),
        "errors": errors,
        "iou_threshold": threshold,
        "matching": "class-agnostic, greedy by confidence",
        "ground_truth_boxes": total_ground_truth,
        "detections": total_detections,
        "true_positives": tp,
        "false_positives": fp,
        "false_negatives": fn,
        "precision": precision,
        "recall": recall,
        "f1": 2 * precision * recall / (precision + recall) if precision + recall else 0.0,
        "mean_latency_seconds": mean(latencies) if latencies else None,
        "median_latency_seconds": median(latencies) if latencies else None,
        "p95_latency_seconds": p95,
        "images_per_second": len(samples) / elapsed if elapsed else 0.0,
        "error_details": error_messages,
    }


def format_report(report: dict) -> str:
    lines = [
        f"Images: {report['images']} (API errors: {report['errors']})",
        f"Ground-truth boxes: {report['ground_truth_boxes']}; detections: {report['detections']}",
        f"Greedy class-agnostic IoU >= {report['iou_threshold']:.2f}: "
        f"TP={report['true_positives']} FP={report['false_positives']} FN={report['false_negatives']}",
        f"Precision={report['precision']:.3f} Recall={report['recall']:.3f} F1={report['f1']:.3f}",
    ]
    if report["mean_latency_seconds"] is not None:
        lines.append(
            "Latency (end-to-end): "
            f"mean={report['mean_latency_seconds']:.3f}s "
            f"median={report['median_latency_seconds']:.3f}s "
            f"p95={report['p95_latency_seconds']:.3f}s "
            f"throughput={report['images_per_second']:.2f} images/s"
        )
    if report["error_details"]:
        lines.append("Sample errors: " + " | ".join(report["error_details"]))
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dataset", type=Path, help="TACO directory containing annotations.json and image files")
    parser.add_argument("--url", default="http://127.0.0.1:8000", help="AI service base URL")
    parser.add_argument("--categories", default="trash, litter, waste", help="comma-separated open-vocabulary prompt")
    parser.add_argument("--iou", type=float, default=0.5, help="IoU threshold (default: 0.5)")
    parser.add_argument("--limit", type=int, help="evaluate N randomly selected images (use --seed to reproduce)")
    parser.add_argument("--seed", type=int, default=42, help="sample seed (default: %(default)s)")
    parser.add_argument("--json", action="store_true", help="print the complete JSON report")
    args = parser.parse_args(argv)
    if not 0 < args.iou <= 1:
        parser.error("--iou must be greater than 0 and at most 1")
    if args.limit is not None and args.limit < 1:
        parser.error("--limit must be positive")
    try:
        samples, missing = load_dataset(args.dataset, args.limit, args.seed)
    except (OSError, ValueError, KeyError, json.JSONDecodeError) as error:
        print(str(error), file=sys.stderr)
        return 2
    if not samples:
        print(f"No local TACO images found (missing: {missing}).", file=sys.stderr)
        return 2
    report = evaluate(samples, predict_over_http(args.url, args.categories), args.iou)
    report["missing_images"] = missing
    report["categories"] = args.categories
    print(json.dumps(report, ensure_ascii=False, indent=2) if args.json else format_report(report))
    return 1 if report["errors"] == report["images"] else 0


if __name__ == "__main__":
    sys.exit(main())
