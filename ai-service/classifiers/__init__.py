import os
from pathlib import Path

from .base import Classifier, ModelUnavailableError, NO_PREDICTION, Prediction
from .mock import MockClassifier
from .model import MODEL_DIR, GroundingDinoClassifier, ModelClassifier, find_model_file
from .qwen import QwenVisionClassifier

__all__ = [
    "Classifier", "ModelUnavailableError", "NO_PREDICTION", "Prediction",
    "MockClassifier", "ModelClassifier", "GroundingDinoClassifier", "QwenVisionClassifier", "build_classifier",
]


def build_classifier(detector, model_dir: Path = MODEL_DIR, backend: str | None = None) -> Classifier:
    """Choisit l'implementation selon AI_BACKEND.

    - "mock"  : MockClassifier ;
    - "qwen"  : QwenVisionClassifier utilisant un serveur Qwen local compatible OpenAI ;
    - "model" : ModelClassifier si un fichier de modele est dans model/, sinon le detecteur
                GroundingDINO de l'equipe ;
    - absent  : "model" si un fichier de modele est present, sinon "mock" (la demo marche sans modele).
    Aucune bibliotheque lourde n'est importee ici : le chargement se fait a la premiere prediction.
    """
    backend = (backend or os.getenv("AI_BACKEND") or "").strip().lower()
    has_file = find_model_file(model_dir) is not None
    if backend == "":
        backend = "model" if has_file else "mock"
    if backend == "mock":
        return MockClassifier()
    if backend == "qwen":
        return QwenVisionClassifier()
    if backend == "model":
        return ModelClassifier(model_dir) if has_file else GroundingDinoClassifier(detector)
    raise ValueError(f"AI_BACKEND inconnu : {backend!r} (attendu : mock, model ou qwen)")
