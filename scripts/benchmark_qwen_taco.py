#!/usr/bin/env python3
"""Compare cigarette localization in GroundingDINO and local Qwen2.5-VL on TACO."""
from __future__ import annotations

import argparse
import base64
import importlib.util
import json
import mimetypes
import random
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

from PIL import Image


def load_evaluate_taco():
    module = sys.modules.get("evaluate_taco")
    if module is not None:
        return module
    path = Path(__file__).with_name("evaluate_taco.py")
    spec = importlib.util.spec_from_file_location("evaluate_taco", path)
    if spec is None or spec.loader is None:
        raise ImportError(f"Could not load benchmark helpers from {path}")
    module = importlib.util.module_from_spec(spec)
    sys.modules["evaluate_taco"] = module
    spec.loader.exec_module(module)
    return module


evaluate_taco = load_evaluate_taco()


def load_cigarette_dataset(
    root: Path,
    limit_per_class: int | None = 20,
    seed: int = 42,
) -> tuple[list[tuple[Path, list[dict[str, float]]]], int]:
    annotation_file = root / "annotations.json"
    if not annotation_file.is_file():
        raise FileNotFoundError(f"Annotations not found: {annotation_file}")
    data = json.loads(annotation_file.read_text(encoding="utf-8"))
    cigarette_ids = {
        int(category["id"])
        for category in data.get("categories", [])
        if str(category.get("name", "")).strip().lower() == "cigarette"
    }
    if not cigarette_ids:
        raise ValueError("TACO annotations contain no Cigarette category")

    by_image: dict[int, list[list[float]]] = {}
    for annotation in data.get("annotations", []):
        bbox = annotation.get("bbox")
        if (
            int(annotation.get("category_id", -1)) in cigarette_ids
            and isinstance(bbox, list)
            and len(bbox) == 4
            and bbox[2] > 0
            and bbox[3] > 0
        ):
            by_image.setdefault(int(annotation["image_id"]), []).append(bbox)

    present: list[tuple[dict, Path]] = []
    missing = 0
    for image in data.get("images", []):
        path = root / image["file_name"]
        if path.suffix.lower() not in evaluate_taco.IMAGE_SUFFIXES:
            continue
        if not path.is_file():
            missing += 1
            continue
        present.append((image, path))

    positives = [(image, path) for image, path in present if by_image.get(int(image["id"]))]
    negatives = [(image, path) for image, path in present if not by_image.get(int(image["id"]))]
    rng = random.Random(seed)
    if limit_per_class is not None:
        positives = rng.sample(positives, min(limit_per_class, len(positives)))
        negatives = rng.sample(negatives, min(limit_per_class, len(negatives)))

    selected = sorted(positives + negatives, key=lambda item: int(item[0]["id"]))
    samples: list[tuple[Path, list[dict[str, float]]]] = []
    for image, path in selected:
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


def qwen_predictor(url: str, model: str, timeout: float = 300.0):
    def predict(path: Path) -> dict:
        with Image.open(path) as image:
            width, height = image.size
        content_type = mimetypes.guess_type(path.name)[0] or "image/jpeg"
        prompt = (
            "Find every visible discarded cigarette or cigarette butt. "
            "Return one tight bounding box per item. Coordinates must be normalized "
            "to integers from 0 to 1000, in [xmin, ymin, xmax, ymax] order, relative "
            "to the full image. Do not include other litter. If none are visible, "
            'return {"detections": []}. Reply with only JSON shaped as '
            '{"detections":[{"box":[xmin,ymin,xmax,ymax]}]}.'
        )
        image_data = base64.b64encode(path.read_bytes()).decode("ascii")
        body = json.dumps(
            {
                "model": model,
                "messages": [
                    {
                        "role": "user",
                        "content": [
                            {"type": "text", "text": prompt},
                            {
                                "type": "image_url",
                                "image_url": {"url": f"data:{content_type};base64,{image_data}"},
                            },
                        ],
                    }
                ],
                "temperature": 0,
                "max_tokens": 192,
            }
        ).encode("utf-8")
        request = urllib.request.Request(
            url.rstrip("/") + "/chat/completions",
            data=body,
            headers={"Content-Type": "application/json"},
        )
        try:
            with urllib.request.urlopen(request, timeout=timeout) as response:
                result = json.loads(response.read())
        except urllib.error.HTTPError as error:
            detail = error.read().decode("utf-8", errors="replace")
            raise ValueError(f"Qwen API HTTP {error.code}: {detail[:160]}") from error

        payload = parse_qwen_response(result["choices"][0]["message"]["content"])
        return {"detections": normalize_qwen_detections(payload, width, height)}

    return predict


def normalize_qwen_detections(payload: dict, width: int, height: int) -> list[dict]:
    detections = []
    for item in payload["detections"]:
        coordinates = item["box"]
        if len(coordinates) != 4:
            raise ValueError("Qwen returned a box that does not contain four coordinates")
        xmin, ymin, xmax, ymax = (float(value) for value in coordinates)
        if not (0 <= xmin < xmax <= 1000 and 0 <= ymin < ymax <= 1000):
            raise ValueError("Qwen returned coordinates outside the normalized image bounds")
        detections.append(
            {
                "confidence": 1.0,
                "box": {
                    "xmin": xmin * width / 1000,
                    "ymin": ymin * height / 1000,
                    "xmax": xmax * width / 1000,
                    "ymax": ymax * height / 1000,
                },
            }
        )
    return detections


def parse_qwen_response(content: str) -> dict:
    text = content.strip()
    if text.startswith("```"):
        newline = text.find("\n")
        if newline < 0:
            raise ValueError("Qwen returned an incomplete fenced JSON response")
        text = text[newline + 1 :].strip()
        if text.endswith("```"):
            text = text[:-3].strip()

    payload = json.loads(text)
    if not isinstance(payload, dict) or not isinstance(payload.get("detections"), list):
        raise ValueError("Qwen response must contain a detections array")
    return payload


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dataset", type=Path, help="TACO directory containing annotations.json and images")
    parser.add_argument("--url", default="http://127.0.0.1:8000", help="GroundingDINO API base URL")
    parser.add_argument(
        "--qwen-url",
        default="http://127.0.0.1:11434/v1",
        help="llama.cpp-compatible OpenAI API base URL",
    )
    parser.add_argument("--qwen-model", default="qwen2.5-vl-7b", help="Qwen model alias")
    parser.add_argument("--limit-per-class", type=int, default=20, help="positive and negative images to sample")
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--iou", type=float, default=0.5)
    args = parser.parse_args(argv)
    if args.limit_per_class < 1:
        parser.error("--limit-per-class must be positive")
    if not 0 < args.iou <= 1:
        parser.error("--iou must be greater than 0 and at most 1")
    try:
        samples, missing = load_cigarette_dataset(args.dataset, args.limit_per_class, args.seed)
    except (OSError, ValueError, KeyError, json.JSONDecodeError) as error:
        print(str(error), file=sys.stderr)
        return 2
    if not samples or not any(boxes for _, boxes in samples):
        print("No local TACO cigarette images found.", file=sys.stderr)
        return 2

    grounding_dino = evaluate_taco.predict_over_http(args.url, "cigarette")
    qwen = qwen_predictor(args.qwen_url, args.qwen_model)
    try:
        grounding_dino(samples[0][0])
        qwen_warmup_started = time.perf_counter()
        qwen(samples[0][0])
        qwen_warmup_seconds = time.perf_counter() - qwen_warmup_started
    except (urllib.error.URLError, OSError, ValueError, KeyError) as error:
        print(f"Model warm-up failed: {error}", file=sys.stderr)
        return 1

    results = {
        "grounding_dino": evaluate_taco.evaluate(samples, grounding_dino, args.iou),
        "qwen2_5_vl": evaluate_taco.evaluate(samples, qwen, args.iou),
    }
    report = {
        "dataset": "TACO cigarette category",
        "images": len(samples),
        "positive_images": sum(bool(boxes) for _, boxes in samples),
        "negative_images": sum(not boxes for _, boxes in samples),
        "ground_truth_boxes": sum(len(boxes) for _, boxes in samples),
        "missing_images": missing,
        "seed": args.seed,
        "iou_threshold": args.iou,
        "matching": "cigarette-only prompt and ground truth; class-agnostic IoU matching, greedy by confidence",
        "qwen_model": args.qwen_model,
        "qwen_warmup_seconds_including_first_image": qwen_warmup_seconds,
        "results": results,
    }
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
