import os
from pathlib import Path


DEFAULT_WASTE_CATEGORIES = [
    "plastic bottle",
    "glass bottle",
    "aluminum can",
    "metal",
    "paper",
    "cardboard",
    "food waste",
    "battery",
]

MODEL_ID = os.getenv("GROUNDING_DINO_MODEL_ID", "IDEA-Research/grounding-dino-tiny")
BOX_THRESHOLD = float(os.getenv("GROUNDING_DINO_BOX_THRESHOLD", "0.35"))
TEXT_THRESHOLD = float(os.getenv("GROUNDING_DINO_TEXT_THRESHOLD", "0.25"))
MAX_UPLOAD_SIZE = int(os.getenv("AI_MAX_UPLOAD_SIZE", str(10 * 1024 * 1024)))
MAX_IMAGE_PIXELS = int(os.getenv("AI_MAX_IMAGE_PIXELS", "12000000"))
ALLOWED_IMAGE_TYPES = {
    "image/jpeg",
    "image/png",
    "image/webp",
}


def get_waste_categories() -> list[str]:
    raw_categories = os.getenv("WASTE_CATEGORIES")
    if not raw_categories:
        return DEFAULT_WASTE_CATEGORIES.copy()
    return [category.strip() for category in raw_categories.split(",") if category.strip()]