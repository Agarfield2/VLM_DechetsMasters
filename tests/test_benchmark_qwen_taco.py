"""Tests for the Qwen/TACO comparison benchmark helpers."""
import importlib.util
import json
import sys
import tempfile
import unittest
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location(
    "benchmark_qwen_taco",
    ROOT / "scripts" / "benchmark_qwen_taco.py",
)
benchmark = importlib.util.module_from_spec(spec)
sys.modules["benchmark_qwen_taco"] = benchmark
spec.loader.exec_module(benchmark)


class CigaretteDatasetTests(unittest.TestCase):
    def test_selects_balanced_positive_and_negative_samples_and_scales_boxes(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            images = []
            annotations = []
            for image_id in range(1, 5):
                relative = f"batch_1/{image_id}.jpg"
                path = root / relative
                path.parent.mkdir(exist_ok=True)
                Image.new("RGB", (50, 25)).save(path)
                images.append(
                    {"id": image_id, "width": 100, "height": 100, "file_name": relative}
                )
                if image_id <= 2:
                    annotations.append(
                        {
                            "image_id": image_id,
                            "category_id": 59,
                            "bbox": [10, 20, 30, 40],
                        }
                    )
                else:
                    annotations.append(
                        {
                            "image_id": image_id,
                            "category_id": 1,
                            "bbox": [10, 20, 30, 40],
                        }
                    )
            (root / "annotations.json").write_text(
                json.dumps(
                    {
                        "categories": [
                            {"id": 59, "name": "Cigarette"},
                            {"id": 1, "name": "Plastic bottle"},
                        ],
                        "images": images,
                        "annotations": annotations,
                    }
                ),
                encoding="utf-8",
            )

            samples, missing = benchmark.load_cigarette_dataset(root, limit_per_class=1, seed=7)

        self.assertEqual(missing, 0)
        self.assertEqual(len(samples), 2)
        self.assertEqual(sum(bool(boxes) for _, boxes in samples), 1)
        positive = next(boxes for _, boxes in samples if boxes)
        self.assertEqual(
            positive,
            [{"xmin": 5.0, "ymin": 5.0, "xmax": 20.0, "ymax": 15.0}],
        )

    def test_rejects_missing_cigarette_category(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root / "annotations.json").write_text(
                json.dumps({"categories": [], "images": [], "annotations": []}),
                encoding="utf-8",
            )
            with self.assertRaisesRegex(ValueError, "no Cigarette category"):
                benchmark.load_cigarette_dataset(root)


class QwenPredictionTests(unittest.TestCase):
    def test_parses_json_wrapped_in_a_markdown_fence(self):
        payload = benchmark.parse_qwen_response(
            '```json\n{"detections":[{"box":[100,200,500,800]}]}\n```'
        )
        self.assertEqual(payload, {"detections": [{"box": [100, 200, 500, 800]}]})

    def test_rejects_responses_without_a_detections_array(self):
        with self.assertRaisesRegex(ValueError, "detections array"):
            benchmark.parse_qwen_response('{"objects":[]}')

    def test_scales_normalized_coordinates_to_image_pixels(self):
        detections = benchmark.normalize_qwen_detections(
            {"detections": [{"box": [100, 200, 500, 800]}]},
            width=200,
            height=100,
        )
        self.assertEqual(
            detections[0]["box"],
            {"xmin": 20.0, "ymin": 20.0, "xmax": 100.0, "ymax": 80.0},
        )

    def test_rejects_boxes_outside_image_bounds(self):
        with self.assertRaisesRegex(ValueError, "normalized image bounds"):
            benchmark.normalize_qwen_detections(
                {"detections": [{"box": [-1, 200, 500, 800]}]},
                width=200,
                height=100,
            )


if __name__ == "__main__":
    unittest.main()
