import os
import re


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

CATEGORY_SYNONYMS = {
    "plastic bottle": [
        "plastic bottle",
        "PET bottle",
        "plastic drinks bottle",
        "plastic container",
    ],
    "glass bottle": [
        "glass bottle",
        "glass jar",
        "glass drinks bottle",
    ],
    "aluminum can": [
        "aluminum can",
        "tin can",
        "metal drinks can",
        "soda can",
    ],
    "metal": [
        "metal waste",
        "metal can",
        "metal object",
        "metal packaging",
    ],
    "paper": [
        "paper waste",
        "piece of paper",
        "newspaper",
        "paper packaging",
    ],
    "cardboard": [
        "cardboard",
        "cardboard box",
        "cardboard packaging",
        "corrugated cardboard",
    ],
    "food waste": [
        "food waste",
        "organic waste",
        "food scraps",
        "fruit peel",
    ],
    "battery": [
        "battery",
        "used battery",
        "household battery",
    ],
    "cigarette butt": [
        "cigarette butt",
        "cigarette filter",
        "cigarette end",
        "cigarette stub",
        "cigarette",
    ],
}

MODEL_ID = os.getenv("GROUNDING_DINO_MODEL_ID", "IDEA-Research/grounding-dino-tiny")
BOX_THRESHOLD = float(os.getenv("GROUNDING_DINO_BOX_THRESHOLD", "0.35"))
TEXT_THRESHOLD = float(os.getenv("GROUNDING_DINO_TEXT_THRESHOLD", "0.25"))
CONFIRMATION_THRESHOLD = float(os.getenv("GROUNDING_DINO_CONFIRMATION_THRESHOLD", "0.55"))
MIN_BOX_AREA_RATIO = float(os.getenv("GROUNDING_DINO_MIN_BOX_AREA_RATIO", "0.002"))
NMS_IOU_THRESHOLD = float(os.getenv("GROUNDING_DINO_NMS_IOU_THRESHOLD", "0.5"))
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


def get_category_prompt(categories: list[str]) -> str:
    phrases: list[str] = []
    for category in categories:
        phrases.extend(CATEGORY_SYNONYMS.get(category, [category]))
    return " . ".join(dict.fromkeys(phrases)) + " ."


def canonicalize_label(label: str) -> str:
    normalized = " ".join(label.lower().replace("-", " ").replace("_", " ").split())
    for category, synonyms in CATEGORY_SYNONYMS.items():
        for synonym in synonyms:
            synonym_normalized = " ".join(synonym.lower().replace("-", " ").split())
            if normalized == synonym_normalized:
                return category
    phrase = f" {re.sub(r'[^a-z0-9]+', ' ', normalized).strip()} "
    matched_categories = {
        category
        for category, synonyms in CATEGORY_SYNONYMS.items()
        if any(
            f" {re.sub(r'[^a-z0-9]+', ' ', synonym.lower()).strip()} " in phrase
            for synonym in synonyms
        )
    }
    if len(matched_categories) == 1:
        return next(iter(matched_categories))
    return label