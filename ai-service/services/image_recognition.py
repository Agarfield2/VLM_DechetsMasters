from io import BytesIO
from PIL import Image, ImageOps

from config import (
    ALLOWED_IMAGE_TYPES,
    CONFIRMATION_THRESHOLD,
    MAX_IMAGE_PIXELS,
    MAX_UPLOAD_SIZE,
    MIN_BOX_AREA_RATIO,
    NMS_IOU_THRESHOLD,
)
from models.waste_model import WasteDetector


class InvalidImageError(ValueError):
    pass


def box_area(box: dict) -> float:
    return max(0.0, box["xmax"] - box["xmin"]) * max(0.0, box["ymax"] - box["ymin"])


def intersection_over_union(first: dict, second: dict) -> float:
    xmin = max(first["xmin"], second["xmin"])
    ymin = max(first["ymin"], second["ymin"])
    xmax = min(first["xmax"], second["xmax"])
    ymax = min(first["ymax"], second["ymax"])

    intersection = max(0.0, xmax - xmin) * max(0.0, ymax - ymin)
    union = box_area(first) + box_area(second) - intersection
    return intersection / union if union > 0 else 0.0


def apply_nms(detections: list[dict], iou_threshold: float = NMS_IOU_THRESHOLD) -> list[dict]:
    retained: list[dict] = []
    for detection in sorted(detections, key=lambda item: item["confidence"], reverse=True):
        if any(
            intersection_over_union(detection["box"], existing["box"]) > iou_threshold
            for existing in retained
        ):
            continue
        retained.append(detection)
    return retained


def filter_detections(
    detections: list[dict],
    image_width: int,
    image_height: int,
) -> list[dict]:
    image_area = image_width * image_height
    filtered = [
        detection
        for detection in detections
        if box_area(detection["box"]) / image_area >= MIN_BOX_AREA_RATIO
    ]
    return apply_nms(filtered)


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
    raw_detections = detector.detect(image, categories)
    detections = filter_detections(raw_detections, image.width, image.height)
    top_detection = detections[0] if detections else None
    needs_confirmation = bool(
        top_detection
        and top_detection["confidence"] >= CONFIRMATION_THRESHOLD
    )
    if top_detection and not needs_confirmation:
        status = "low_confidence"
    elif top_detection:
        status = "confirmation_required"
    else:
        status = "no_detection"

    return {
        "detected": bool(detections),
        "status": status,
        "needs_confirmation": needs_confirmation,
        "confirmation_threshold": CONFIRMATION_THRESHOLD,
        "categories": categories,
        "top_detection": top_detection,
        "detections": detections,
    }