"""Qwen2.5-VL classifier backed by a local OpenAI-compatible API."""
import base64
import io
import json
import os
import urllib.error
import urllib.request

from PIL import Image

import labels
from config import canonicalize_label

from .base import Classifier, ModelUnavailableError, Prediction


class QwenVisionClassifier(Classifier):
    name = "qwen2.5-vl"

    def __init__(
        self,
        api_url: str | None = None,
        model: str | None = None,
        timeout: float | None = None,
    ) -> None:
        self.api_url = (api_url or os.getenv("QWEN_API_URL", "http://127.0.0.1:11434/v1")).rstrip("/")
        self.model = model or os.getenv("QWEN_MODEL", "qwen2.5-vl-7b")
        self.timeout = timeout if timeout is not None else float(os.getenv("QWEN_TIMEOUT", "180"))
        if self.timeout <= 0:
            raise ValueError("QWEN_TIMEOUT must be greater than zero")

    @property
    def ready(self) -> bool:
        request = urllib.request.Request(self.api_url + "/models")
        try:
            with urllib.request.urlopen(request, timeout=2) as response:
                return 200 <= response.status < 300
        except (OSError, urllib.error.URLError, TimeoutError):
            return False

    def describe(self) -> dict:
        return {"backend": self.name, "ready": self.ready, "model": self.model}

    def predict(self, image: Image.Image, *, hint: str | None = None) -> Prediction:
        resized = image.convert("RGB")
        resized.thumbnail((1024, 1024), Image.Resampling.LANCZOS)
        encoded = io.BytesIO()
        resized.save(encoded, format="JPEG", quality=85)
        image_data = base64.b64encode(encoded.getvalue()).decode("ascii")
        allowed_labels = labels.known_labels()
        prompt = (
            "Classe le déchet principal visible sur l'image. Choisis exactement une étiquette "
            f"dans cette liste : {json.dumps(allowed_labels, ensure_ascii=False)}. "
            'Si aucun déchet identifiable n’est visible, choisis "unrecognized object" '
            "et confidence 0. Réponds uniquement en JSON avec les clés label et confidence, "
            'par exemple {"label":"plastic bottle","confidence":0.82}. '
            "confidence doit être un nombre entre 0 et 1."
        )
        body = json.dumps(
            {
                "model": self.model,
                "messages": [
                    {
                        "role": "user",
                        "content": [
                            {"type": "text", "text": prompt},
                            {
                                "type": "image_url",
                                "image_url": {"url": f"data:image/jpeg;base64,{image_data}"},
                            },
                        ],
                    }
                ],
                "temperature": 0,
                "max_tokens": 160,
            }
        ).encode("utf-8")
        request = urllib.request.Request(
            self.api_url + "/chat/completions",
            data=body,
            headers={"Content-Type": "application/json"},
        )
        try:
            with urllib.request.urlopen(request, timeout=self.timeout) as response:
                result = json.loads(response.read())
        except urllib.error.HTTPError as error:
            detail = error.read().decode("utf-8", errors="replace")
            raise ModelUnavailableError(
                f"Qwen API returned HTTP {error.code}: {detail[:160]}"
            ) from error
        except (urllib.error.URLError, OSError, TimeoutError) as error:
            raise ModelUnavailableError("Qwen API is unavailable") from error

        try:
            content = result["choices"][0]["message"]["content"]
        except (KeyError, IndexError, TypeError) as error:
            raise ValueError("Qwen API response is missing message content") from error
        if not isinstance(content, str):
            raise ValueError("Qwen API message content must be text")

        prediction = self._parse_prediction(content, allowed_labels)
        return prediction

    @staticmethod
    def _parse_prediction(content: str, allowed_labels: list[str]) -> Prediction:
        text = content.strip()
        if text.startswith("```"):
            newline = text.find("\n")
            if newline < 0:
                raise ValueError("Qwen returned an incomplete fenced JSON response")
            text = text[newline + 1 :].strip()
            if text.endswith("```"):
                text = text[:-3].strip()

        payload = json.loads(text)
        if not isinstance(payload, dict):
            raise ValueError("Qwen response must be a JSON object")
        label = payload.get("label")
        confidence = payload.get("confidence")
        if not isinstance(label, str):
            raise ValueError("Qwen response must contain a text label")
        if isinstance(confidence, bool) or not isinstance(confidence, (int, float)):
            raise ValueError("Qwen response must contain a numeric confidence")

        label = canonicalize_label(label.strip())
        if label != "unrecognized object" and label not in allowed_labels:
            raise ValueError("Qwen response contains an unsupported waste label")
        if not 0 <= confidence <= 1:
            raise ValueError("Qwen confidence must be between 0 and 1")
        return Prediction(label=label, confidence=float(confidence))
