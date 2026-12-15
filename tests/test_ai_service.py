import io
import sys
import unittest
from pathlib import Path

from PIL import Image


ROOT = Path(__file__).resolve().parents[1]
AI_SERVICE = ROOT / "ai-service"
sys.path.insert(0, str(AI_SERVICE))

from models.waste_model import WasteDetector
from services.image_recognition import InvalidImageError, recognize_waste, validate_and_load_image


def image_bytes(image_format: str = "PNG") -> bytes:
    buffer = io.BytesIO()
    Image.new("RGB", (32, 32), color=(30, 120, 220)).save(buffer, format=image_format)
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


class ImageRecognitionTests(unittest.TestCase):
    def test_validate_png_image(self):
        image = validate_and_load_image(image_bytes("PNG"), "image/png")
        self.assertEqual(image.mode, "RGB")
        self.assertEqual(image.size, (32, 32))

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


if __name__ == "__main__":
    unittest.main()
