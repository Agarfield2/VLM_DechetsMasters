"""Tests for the TACO box-evaluation helper."""
import importlib.util
import json
import sys
import tempfile
import unittest
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("evaluate_taco", ROOT / "scripts" / "evaluate_taco.py")
evaluate_taco = importlib.util.module_from_spec(spec)
sys.modules["evaluate_taco"] = evaluate_taco
spec.loader.exec_module(evaluate_taco)


class BoxMatchingTests(unittest.TestCase):
    def test_iou_of_identical_boxes_is_one_and_disjoint_boxes_zero(self):
        box = {"xmin": 0.0, "ymin": 0.0, "xmax": 10.0, "ymax": 10.0}
        disjoint = {"xmin": 20.0, "ymin": 20.0, "xmax": 30.0, "ymax": 30.0}
        self.assertEqual(evaluate_taco.iou(box, box), 1.0)
        self.assertEqual(evaluate_taco.iou(box, disjoint), 0.0)

    def test_each_ground_truth_box_matches_only_one_detection(self):
        truth = [{"xmin": 0.0, "ymin": 0.0, "xmax": 10.0, "ymax": 10.0}]
        predictions = [
            {"confidence": 0.9, "box": truth[0]},
            {"confidence": 0.8, "box": truth[0]},
        ]
        self.assertEqual(evaluate_taco.match_boxes(predictions, truth, 0.5), (1, 1, 0))

    def test_iou_threshold_is_inclusive(self):
        truth = [{"xmin": 0.0, "ymin": 0.0, "xmax": 10.0, "ymax": 10.0}]
        half_overlap = {"xmin": 0.0, "ymin": 0.0, "xmax": 10.0, "ymax": 5.0}
        prediction = [{"confidence": 0.5, "box": half_overlap}]
        self.assertEqual(evaluate_taco.match_boxes(prediction, truth, 0.5), (1, 0, 0))


class DatasetTests(unittest.TestCase):
    def test_scales_ground_truth_boxes_to_local_image_dimensions(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            image_path = root / "batch_1" / "sample.jpg"
            image_path.parent.mkdir()
            Image.new("RGB", (50, 25)).save(image_path)
            data = {
                "images": [{"id": 1, "width": 100, "height": 100, "file_name": "batch_1/sample.jpg"}],
                "annotations": [{"image_id": 1, "bbox": [10, 20, 30, 40]}],
            }
            (root / "annotations.json").write_text(json.dumps(data), encoding="utf-8")
            samples, missing = evaluate_taco.load_dataset(root)
        self.assertEqual(missing, 0)
        self.assertEqual(samples[0][1], [{"xmin": 5.0, "ymin": 5.0, "xmax": 20.0, "ymax": 15.0}])


if __name__ == "__main__":
    unittest.main()
