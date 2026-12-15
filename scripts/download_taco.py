#!/usr/bin/env python3
"""Download TACO annotations and resized image previews for local evaluation."""
from __future__ import annotations

import argparse
import concurrent.futures
import json
import random
import sys
import time
import urllib.error
import urllib.request
from io import BytesIO
from pathlib import Path

from PIL import Image

ANNOTATIONS_URL = "https://raw.githubusercontent.com/pedropro/TACO/master/data/annotations.json"


def select_images(images: list[dict], limit: int | None, seed: int) -> list[dict]:
    if limit is None or limit >= len(images):
        return images
    selected = random.Random(seed).sample(images, limit)
    return sorted(selected, key=lambda image: int(image["id"]))


def download_image(root: Path, image: dict) -> str:
    path = root / image["file_name"]
    if path.is_file() and path.stat().st_size:
        try:
            save_preview(path, path.read_bytes())
            return "existing"
        except (OSError, ValueError):
            pass
    urls = list(dict.fromkeys(filter(None, [image.get("flickr_640_url"), image.get("flickr_url")])))
    if not urls:
        return f"failed: no image URL for {image['file_name']}"
    path.parent.mkdir(parents=True, exist_ok=True)
    last_error: Exception | None = None
    for url in urls:
        request = urllib.request.Request(url, headers={"User-Agent": "DechetsMasters TACO evaluation"})
        for attempt in range(3):
            try:
                with urllib.request.urlopen(request, timeout=30) as response:
                    content = response.read()
                if not content:
                    raise OSError("empty response")
                save_preview(path, content)
                return "downloaded"
            except (urllib.error.URLError, TimeoutError, OSError, ValueError) as error:
                last_error = error
                if attempt < 2:
                    time.sleep(attempt + 1)
    return f"failed: {path.name}: {last_error}"


def save_preview(path: Path, content: bytes) -> None:
    with Image.open(BytesIO(content)) as image:
        image.load()
        image.thumbnail((640, 640))
        preview = BytesIO()
        image.convert("RGB").save(preview, format="JPEG", quality=90)
    temporary = path.with_suffix(path.suffix + ".part")
    temporary.write_bytes(preview.getvalue())
    temporary.replace(path)
    return f"failed: {path.name}"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", nargs="?", type=Path, default=Path(".local") / "taco")
    parser.add_argument("--limit", type=int, help="download a random subset only")
    parser.add_argument("--seed", type=int, default=42, help="subset seed (default: %(default)s)")
    parser.add_argument("--workers", type=int, default=6, help="parallel downloads (default: %(default)s)")
    args = parser.parse_args(argv)
    if args.limit is not None and args.limit < 1:
        parser.error("--limit must be positive")
    if args.workers < 1:
        parser.error("--workers must be positive")
    args.output.mkdir(parents=True, exist_ok=True)
    annotations = args.output / "annotations.json"
    if not annotations.is_file():
        request = urllib.request.Request(ANNOTATIONS_URL, headers={"User-Agent": "DechetsMasters TACO evaluation"})
        try:
            with urllib.request.urlopen(request, timeout=30) as response:
                annotations.write_bytes(response.read())
        except (urllib.error.URLError, TimeoutError, OSError) as error:
            print(f"Could not download TACO annotations: {error}", file=sys.stderr)
            return 1
    try:
        images = json.loads(annotations.read_text(encoding="utf-8"))["images"]
        selected = select_images(images, args.limit, args.seed)
    except (OSError, ValueError, KeyError) as error:
        print(f"Invalid TACO annotations: {error}", file=sys.stderr)
        return 2

    failures: list[str] = []
    counts = {"downloaded": 0, "existing": 0}
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as pool:
        for index, result in enumerate(pool.map(lambda item: download_image(args.output, item), selected), 1):
            if result.startswith("failed:"):
                failures.append(result)
            else:
                counts[result] += 1
            if index % 100 == 0 or index == len(selected):
                print(f"Images: {index}/{len(selected)}; downloaded={counts['downloaded']}; failed={len(failures)}")
    if failures:
        print("\n".join(failures[:10]), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
