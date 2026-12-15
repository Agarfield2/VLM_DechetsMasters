from typing import Any

from config import canonicalize_label, get_category_prompt


class WasteDetector:
    """Lazy loader for Grounding DINO inference."""

    def __init__(
        self,
        model_id: str,
        box_threshold: float = 0.35,
        text_threshold: float = 0.25,
    ) -> None:
        self.model_id = model_id
        self.box_threshold = box_threshold
        self.text_threshold = text_threshold
        self._processor: Any = None
        self._model: Any = None
        self._device: str = "cpu"

    def load(self) -> None:
        if self._model is not None:
            return

        import torch
        from transformers import AutoModelForZeroShotObjectDetection, AutoProcessor

        self._device = "cuda" if torch.cuda.is_available() else "cpu"
        self._processor = AutoProcessor.from_pretrained(self.model_id)
        self._model = AutoModelForZeroShotObjectDetection.from_pretrained(self.model_id)
        self._model.to(self._device)
        self._model.eval()

    @property
    def ready(self) -> bool:
        return self._model is not None

    @property
    def device(self) -> str:
        return self._device

    def detect(self, image: Any, categories: list[str]) -> list[dict[str, Any]]:
        if not categories:
            raise ValueError("At least one waste category is required")

        self.load()

        import torch

        text_labels = [get_category_prompt(categories)]
        inputs = self._processor(
            images=image,
            text=text_labels,
            return_tensors="pt",
        ).to(self._device)

        with torch.no_grad():
            outputs = self._model(**inputs)

        results = self._processor.post_process_grounded_object_detection(
            outputs,
            inputs.input_ids,
            threshold=self.box_threshold,
            text_threshold=self.text_threshold,
            target_sizes=[(image.height, image.width)],
        )

        detections: list[dict[str, Any]] = []
        text_labels = results[0]["text_labels"] if "text_labels" in results[0] else results[0]["labels"]
        for box, score, label in zip(
            results[0]["boxes"],
            results[0]["scores"],
            text_labels,
        ):
            box_values = [float(value) for value in box.detach().cpu().tolist()]
            detections.append(
                {
                    "label": canonicalize_label(str(label)),
                    "confidence": round(float(score.detach().cpu().item()), 4),
                    "box": {
                        "xmin": round(box_values[0], 2),
                        "ymin": round(box_values[1], 2),
                        "xmax": round(box_values[2], 2),
                        "ymax": round(box_values[3], 2),
                    },
                }
            )

        detections.sort(key=lambda detection: detection["confidence"], reverse=True)
        return detections