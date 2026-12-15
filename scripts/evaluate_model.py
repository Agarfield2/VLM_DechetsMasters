#!/usr/bin/env python3
"""Mesure la qualite du modele branche sur un dossier de photos etiquetees (bibliotheque standard uniquement).

Organisation attendue : un sous-dossier par carte attendue, nomme comme le slug de la carte.

    photos/
      megot/            img1.jpg  img2.jpg
      bouteille-plastique/  a.png
      inconnu/          b.jpg        <- dechets qui ne doivent correspondre a aucune carte

Usage :
    python scripts/evaluate_model.py photos/ [--url http://127.0.0.1:8000] [--target-precision 0.9] [--json]

Sorties : precision globale, precision et couverture selon le seuil de confiance, seuil recommande,
precision par carte et principales confusions. Sert a regler AI_CONFIDENCE_THRESHOLD avec de vraies photos
(action C5 de la retrospective du Sprint 3).
"""
from __future__ import annotations

import argparse
import json
import mimetypes
import sys
import urllib.error
import urllib.request
import uuid
from collections import Counter, defaultdict
from pathlib import Path
from typing import Callable

IMAGE_SUFFIXES = {".jpg", ".jpeg", ".png", ".webp"}
UNKNOWN_FOLDERS = {"inconnu", "unknown", "autre", "none"}
THRESHOLDS = [round(t * 0.1, 1) for t in range(3, 10)]  # 0.3 a 0.9

Sample = tuple[Path, str | None]          # (fichier, slug attendu ou None)
Prediction = dict                          # reponse de /predict : label, confidence, slug


def collect_samples(root: Path) -> list[Sample]:
    samples: list[Sample] = []
    for folder in sorted(p for p in root.iterdir() if p.is_dir()):
        expected = None if folder.name.lower() in UNKNOWN_FOLDERS else folder.name
        for image in sorted(folder.iterdir()):
            if image.suffix.lower() in IMAGE_SUFFIXES:
                samples.append((image, expected))
    return samples


def predict_over_http(url: str, timeout: float = 60.0) -> Callable[[Path], Prediction]:
    def predict(path: Path) -> Prediction:
        boundary = uuid.uuid4().hex
        content_type = mimetypes.guess_type(path.name)[0] or "application/octet-stream"
        body = (
            f"--{boundary}\r\nContent-Disposition: form-data; name=\"file\"; filename=\"{path.name}\"\r\n"
            f"Content-Type: {content_type}\r\n\r\n"
        ).encode() + path.read_bytes() + f"\r\n--{boundary}--\r\n".encode()
        request = urllib.request.Request(
            url.rstrip("/") + "/predict", data=body,
            headers={"Content-Type": f"multipart/form-data; boundary={boundary}"},
        )
        with urllib.request.urlopen(request, timeout=timeout) as response:
            return json.loads(response.read())

    return predict


def evaluate(samples: list[Sample], predict: Callable[[Path], Prediction], target_precision: float = 0.9) -> dict:
    rows = []
    for path, expected in samples:
        try:
            result = predict(path)
            error = None
        except (urllib.error.URLError, OSError, ValueError) as exc:
            result, error = {"label": "", "confidence": 0.0, "slug": None}, str(exc)
        slug = result.get("slug")
        rows.append({
            "file": str(path), "expected": expected, "label": result.get("label"), "slug": slug,
            "confidence": float(result.get("confidence", 0.0)), "correct": slug == expected, "error": error,
        })

    n = len(rows)
    by_threshold = []
    for t in THRESHOLDS:
        accepted = [r for r in rows if r["slug"] is not None and r["confidence"] >= t]
        right = sum(r["correct"] for r in accepted)
        by_threshold.append({
            "threshold": t,
            "accepted": len(accepted),
            "coverage": len(accepted) / n if n else 0.0,
            "precision": right / len(accepted) if accepted else None,
        })

    recommended = next(
        (x["threshold"] for x in by_threshold if x["precision"] is not None and x["precision"] >= target_precision),
        None,
    )

    per_card: dict[str, list[bool]] = defaultdict(list)
    confusions: Counter = Counter()
    for r in rows:
        per_card[r["expected"] or "(inconnu)"].append(r["correct"])
        if not r["correct"]:
            confusions[(r["expected"] or "(inconnu)", r["slug"] or "(aucune carte)")] += 1

    right_conf = [r["confidence"] for r in rows if r["correct"]]
    wrong_conf = [r["confidence"] for r in rows if not r["correct"]]
    mean = lambda xs: sum(xs) / len(xs) if xs else None  # noqa: E731
    return {
        "images": n,
        "errors": sum(1 for r in rows if r["error"]),
        "accuracy": sum(r["correct"] for r in rows) / n if n else 0.0,
        "mean_confidence_correct": mean(right_conf),
        "mean_confidence_wrong": mean(wrong_conf),
        "by_threshold": by_threshold,
        "target_precision": target_precision,
        "recommended_threshold": recommended,
        "per_card": {k: {"images": len(v), "accuracy": sum(v) / len(v)} for k, v in sorted(per_card.items())},
        "confusions": [{"expected": e, "predicted": p, "count": c} for (e, p), c in confusions.most_common(10)],
        "rows": rows,
    }


def pct(value: float | None) -> str:
    return "  -  " if value is None else f"{100 * value:4.0f} %"


def format_report(report: dict) -> str:
    lines = [
        f"Images evaluees : {report['images']} (erreurs d'appel : {report['errors']})",
        f"Precision globale (carte attendue trouvee) : {pct(report['accuracy'])}",
        "Confiance moyenne : bonnes reponses "
        + ("n/a" if report["mean_confidence_correct"] is None else f"{report['mean_confidence_correct']:.2f}")
        + ", mauvaises reponses "
        + ("n/a" if report["mean_confidence_wrong"] is None else f"{report['mean_confidence_wrong']:.2f}"),
        "",
        "Seuil  | images acceptees automatiquement | couverture | precision des acceptees",
        "-------+----------------------------------+------------+------------------------",
    ]
    for x in report["by_threshold"]:
        lines.append(f" {x['threshold']:.1f}   | {x['accepted']:>32} | {pct(x['coverage'])}    | {pct(x['precision'])}")
    target = report["target_precision"]
    rec = report["recommended_threshold"]
    lines += ["", f"Seuil recommande (precision >= {100 * target:.0f} %) : "
              + (f"{rec}  ->  AI_CONFIDENCE_THRESHOLD={rec}" if rec is not None else "aucun : le modele n'atteint jamais cette precision")]
    lines += ["", "Par carte attendue :"]
    lines += [f"  {slug:<26} {v['images']:>3} images  {pct(v['accuracy'])}" for slug, v in report["per_card"].items()]
    if report["confusions"]:
        lines += ["", "Principales confusions (attendu -> propose) :"]
        lines += [f"  {c['expected']} -> {c['predicted']} : {c['count']}" for c in report["confusions"]]
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("folder", type=Path, help="dossier avec un sous-dossier par slug de carte")
    parser.add_argument("--url", default="http://127.0.0.1:8000", help="service IA (defaut : %(default)s)")
    parser.add_argument("--target-precision", type=float, default=0.9)
    parser.add_argument("--json", action="store_true", help="sortie JSON complete")
    args = parser.parse_args(argv)

    if not args.folder.is_dir():
        print(f"Dossier introuvable : {args.folder}", file=sys.stderr)
        return 2
    samples = collect_samples(args.folder)
    if not samples:
        print("Aucune image trouvee (attendu : dossier/<slug>/*.jpg|png|webp).", file=sys.stderr)
        return 2

    report = evaluate(samples, predict_over_http(args.url), args.target_precision)
    print(json.dumps(report, ensure_ascii=False, indent=2) if args.json else format_report(report))
    return 1 if report["errors"] == report["images"] else 0


if __name__ == "__main__":
    sys.exit(main())
