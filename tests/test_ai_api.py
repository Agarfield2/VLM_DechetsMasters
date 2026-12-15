import io
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

from fastapi.testclient import TestClient
from PIL import Image


ROOT = Path(__file__).resolve().parents[1]
AI_SERVICE = ROOT / "ai-service"
sys.path.insert(0, str(AI_SERVICE))

import main as ai_api


def image_bytes(image_format: str = "PNG") -> bytes:
    buffer = io.BytesIO()
    Image.new("RGB", (64, 64), color=(30, 120, 220)).save(buffer, format=image_format)
    return buffer.getvalue()


class AiApiTests(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(ai_api.app)
        self.detector_patch = patch.object(
            ai_api.detector,
            "detect",
            return_value=[
                {
                    "label": "plastic bottle",
                    "confidence": 0.91,
                    "box": {"xmin": 5.0, "ymin": 5.0, "xmax": 50.0, "ymax": 55.0},
                }
            ],
        )
        self.mock_detect = self.detector_patch.start()
        self.addCleanup(self.detector_patch.stop)

    def test_health_reports_model_not_loaded_without_loading_it(self):
        response = self.client.get("/health")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["status"], "ok")
        self.assertIn("model_loaded", response.json())
        self.assertFalse(response.json()["model_loaded"])
        self.mock_detect.assert_not_called()

    def test_detection_returns_canonical_result_and_needs_confirmation(self):
        response = self.client.post(
            "/detect",
            files={"file": ("waste.png", image_bytes(), "image/png")},
            data={"categories": "plastic bottle,glass bottle"},
        )
        self.assertEqual(response.status_code, 200)
        payload = response.json()
        self.assertEqual(payload["status"], "confirmation_required")
        self.assertTrue(payload["needs_confirmation"])
        self.assertEqual(payload["top_detection"]["label"], "plastic bottle")
        self.assertEqual(payload["categories"], ["plastic bottle", "glass bottle"])
        self.mock_detect.assert_called_once()
        self.assertEqual(
            self.mock_detect.call_args.args[1],
            ["plastic bottle", "glass bottle"],
        )

    def test_detection_uses_configured_categories_when_omitted(self):
        response = self.client.post(
            "/detect",
            files={"file": ("waste.png", image_bytes(), "image/png")},
        )
        self.assertEqual(response.status_code, 200)
        self.assertIn("plastic bottle", response.json()["categories"])

    def test_detection_rejects_missing_file(self):
        response = self.client.post("/detect")
        self.assertEqual(response.status_code, 422)
        self.mock_detect.assert_not_called()

    def test_detection_rejects_unsupported_content_type(self):
        response = self.client.post(
            "/detect",
            files={"file": ("document.txt", b"not an image", "text/plain")},
        )
        self.assertEqual(response.status_code, 400)
        self.assertIn("JPEG, PNG and WebP", response.json()["detail"])
        self.mock_detect.assert_not_called()

    def test_detection_rejects_invalid_image_bytes(self):
        response = self.client.post(
            "/detect",
            files={"file": ("broken.png", b"not a PNG", "image/png")},
        )
        self.assertEqual(response.status_code, 400)
        self.assertIn("valid image", response.json()["detail"])
        self.mock_detect.assert_not_called()

    def test_detection_rejects_empty_category_list_as_client_error(self):
        response = self.client.post(
            "/detect",
            files={"file": ("waste.png", image_bytes(), "image/png")},
            data={"categories": " , , "},
        )
        self.assertEqual(response.status_code, 400)
        self.assertIn("category", response.json()["detail"])
        self.mock_detect.assert_not_called()

    def test_detection_rejects_too_many_categories(self):
        response = self.client.post(
            "/detect",
            files={"file": ("waste.png", image_bytes(), "image/png")},
            data={"categories": ",".join("waste" for _ in range(21))},
        )
        self.assertEqual(response.status_code, 400)
        self.mock_detect.assert_not_called()

    def test_detection_rejects_oversized_upload(self):
        from config import MAX_UPLOAD_SIZE

        response = self.client.post(
            "/detect",
            files={
                "file": (
                    "oversized.png",
                    b"x" * (MAX_UPLOAD_SIZE + 1),
                    "image/png",
                )
            },
        )
        self.assertEqual(response.status_code, 413)
        self.assertIn("upload size", response.json()["detail"])
        self.mock_detect.assert_not_called()

    def test_inference_failure_returns_sanitized_server_error(self):
        self.mock_detect.side_effect = RuntimeError("private internal details")
        response = self.client.post(
            "/detect",
            files={"file": ("waste.png", image_bytes(), "image/png")},
        )
        self.assertEqual(response.status_code, 500)
        self.assertEqual(
            response.json()["detail"],
            "GroundingDINO inference failed: RuntimeError",
        )
        self.assertNotIn("private internal details", response.text)


if __name__ == "__main__":
    unittest.main()
