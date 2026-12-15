"""Tests for deterministic TACO subset selection."""
import importlib.util
import sys
import tempfile
import unittest
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("download_taco", ROOT / "scripts" / "download_taco.py")
download_taco = importlib.util.module_from_spec(spec)
sys.modules["download_taco"] = download_taco
spec.loader.exec_module(download_taco)


class SelectImagesTests(unittest.TestCase):
    def test_subset_is_repeatable_and_sorted_by_image_id(self):
        images = [{"id": image_id} for image_id in range(20)]
        first = download_taco.select_images(images, 5, 42)
        second = download_taco.select_images(images, 5, 42)
        self.assertEqual(first, second)
        self.assertEqual([image["id"] for image in first], sorted(image["id"] for image in first))

    def test_limit_larger_than_dataset_keeps_all_images(self):
        images = [{"id": image_id} for image_id in range(3)]
        self.assertEqual(download_taco.select_images(images, 10, 42), images)

    def test_saved_preview_is_valid_jpeg_with_max_dimension_640(self):
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary) / "preview.jpg"
            source = Path(temporary) / "source.png"
            Image.new("RGB", (1280, 720), color="white").save(source)
            download_taco.save_preview(path, source.read_bytes())
            with Image.open(path) as preview:
                self.assertEqual(preview.format, "JPEG")
                self.assertEqual(preview.size, (640, 360))


if __name__ == "__main__":
    unittest.main()
