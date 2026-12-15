from io import BytesIO
from typing import BinaryIO

from PIL import Image, ImageOps

from config import (
    ALLOWED_IMAGE_TYPES,
    MAX_IMAGE_PIXELS,
    MAX_UPLOAD_SIZE,
)
from models.waste_model import WasteDetector


class InvalidImageError(ValueError):
    pass


def validate_and_load_image(
    content: bytes,
    content_type: str | None,
) -> Image.Image:
    if not content:
        raise InvalidImageError("The image is empty")
    if len(content) > MAX_UPLOAD_SIZE:
        raise InvalidImageError("The image exceeds the configured upload size")
    if content_type not in ALLOWED_IMAGE_TYPES:
        raise InvalidImageError("Only JPEG, PNG and WebP images are supported")

    try:
        with Image.open(BytesIO(content)) as image:
            if getattr(image, "n_frames", 1) != 1:
                raise InvalidImageError("Animated images are not supported")
            image.verify()
    except InvalidImageError:
        raise
    except Exception as error:
        raise InvalidImageError("The uploaded file is not a valid image") from error

    try:
        image = Image.open(BytesIO(content))
        image = ImageOps.exif_transpose(image)
        image.load()
        if image.width * image.height > MAX_IMAGE_PIXELS:
            raise InvalidImageError("The image resolution exceeds the configured limit")
        return image.convert("RGB")
    except InvalidImageError:
        raise
    except Exception as error:
        raise InvalidImageError("The uploaded file could not be decoded") from error


def recognize_waste(
    detector: WasteDetector,
    content: bytes,
    content_type: str | None,
    categories: list[str],
) -> dict:
    image = validate_and_load_image(content, content_type)
    detections = detector.detect(image, categories)
    top_detection = detections[0] if detections else None
    return {
        "detected": bool(detections),
        "categories": categories,
        "top_detection": top_detection,
        "detections": detections,
    }