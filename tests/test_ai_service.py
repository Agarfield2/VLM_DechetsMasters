import io
import sys
import unittest
from pathlib import Path

from PIL import Image


ROOT = Path(__file__).resolve().parents[1]
AI_SERVICE = ROOT / "ai-service"
sys.path.insert(0, str(AI_SERVICE))

from models.waste_model import WasteDetector
from services.image_recognition import (
    InvalidImageError,
    apply_nms,
    filter_detections,
    recognize_waste,
    validate_and_load_image,
)


def image_bytes(image_format: str = "PNG", size: tuple[int, int] = (32, 32)) -> bytes:
    buffer = io.BytesIO()
    Image.new("RGB", size, color=(30, 120, 220)).save(buffer, format=image_format)
    return buffer.getvalue()


class MockDetector:
    def detect(self, image, categories):
        return [
            {
                "label": "plastic bottle",
                "confidence": 0.91,
                "box": {"xmin": 1.0, "ymin": 2.0, "xmax": 20.0, "ymax": 25.0},
            }
        ]


class LowConfidenceDetector:
    def detect(self, image, categories):
        return [
            {
                "label": "plastic bottle",
                "confidence": 0.41,
                "box": {"xmin": 4.0, "ymin": 4.0, "xmax": 28.0, "ymax": 28.0},
            }
        ]


class ImageRecognitionTests(unittest.TestCase):
    def test_validate_png_image(self):
        image = validate_and_load_image(image_bytes("PNG"), "image/png")
        self.assertEqual(image.mode, "RGB")
        self.assertEqual(image.size, (32, 32))

    def test_validate_typical_high_resolution_phone_photo(self):
        image = validate_and_load_image(
            image_bytes("JPEG", (4032, 3024)),
            "image/jpeg",
        )
        self.assertEqual(image.size, (4032, 3024))

    def test_reject_empty_image(self):
        with self.assertRaises(InvalidImageError):
            validate_and_load_image(b"", "image/png")

    def test_reject_wrong_content_type(self):
        with self.assertRaises(InvalidImageError):
            validate_and_load_image(image_bytes("PNG"), "text/plain")

    def test_recognize_waste_returns_top_detection(self):
        result = recognize_waste(
            MockDetector(),
            image_bytes("PNG"),
            "image/png",
            ["plastic bottle", "glass bottle"],
        )
        self.assertTrue(result["detected"])
        self.assertEqual(result["top_detection"]["label"], "plastic bottle")
        self.assertTrue(result["needs_confirmation"])

    def test_low_confidence_never_becomes_confirmed(self):
        result = recognize_waste(
            LowConfidenceDetector(),
            image_bytes("PNG"),
            "image/png",
            ["plastic bottle"],
        )
        self.assertEqual(result["status"], "low_confidence")
        self.assertFalse(result["needs_confirmation"])

    def test_nms_removes_duplicate_boxes(self):
        detections = [
            {
                "label": "plastic bottle",
                "confidence": 0.9,
                "box": {"xmin": 0.0, "ymin": 0.0, "xmax": 20.0, "ymax": 20.0},
            },
            {
                "label": "plastic bottle",
                "confidence": 0.8,
                "box": {"xmin": 1.0, "ymin": 1.0, "xmax": 21.0, "ymax": 21.0},
            },
        ]
        self.assertEqual(len(apply_nms(detections)), 1)

    def test_tiny_detection_is_filtered(self):
        detections = [
            {
                "label": "battery",
                "confidence": 0.9,
                "box": {"xmin": 1.0, "ymin": 1.0, "xmax": 2.0, "ymax": 2.0},
            }
        ]
        self.assertEqual(filter_detections(detections, 1000, 1000), [])


if __name__ == "__main__":
    unittest.main()
