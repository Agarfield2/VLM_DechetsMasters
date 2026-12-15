"""ModelClassifier : charge le vrai modele depuis ai-service/model/ (voir README_MODELE.md).

Formats pris en charge : ONNX (.onnx), Keras (.keras, .h5), PyTorch TorchScript (.pt, .pth, .ts),
et GroundingDINO (detection a vocabulaire ouvert, sans fichier local, code de l'equipe).
Les bibliotheques lourdes ne sont importees qu'au moment du chargement du format concerne.
"""
import json
import os
from pathlib import Path

from PIL import Image

import labels

from .base import Classifier, ModelUnavailableError, Prediction, NO_PREDICTION
from .preprocess import to_array, to_probabilities

MODEL_DIR = Path(os.getenv("AI_MODEL_DIR", Path(__file__).resolve().parent.parent / "model"))

EXTENSIONS = {
    ".onnx": "onnx",
    ".keras": "keras",
    ".h5": "keras",
    ".pt": "torch",
    ".pth": "torch",
    ".ts": "torch",
}

DEFAULT_CONFIG = {
    "input_size": [224, 224],        # (hauteur, largeur)
    "normalization": "zero_one",     # zero_one | minus_one_one | imagenet | none
    "channels_first": False,         # True pour la plupart des modeles PyTorch / ONNX exportes de PyTorch
    "output": "auto",                # auto | softmax | probabilities
    "labels": None,                  # liste de classes, ou labels.txt (une classe par ligne) dans model/
    "allow_pickle": False,           # PyTorch : autoriser torch.load d'un modele complet (code arbitraire !)
}


def find_model_file(model_dir: Path = MODEL_DIR) -> Path | None:
    if not model_dir.is_dir():
        return None
    for path in sorted(model_dir.iterdir()):
        if path.suffix.lower() in EXTENSIONS:
            return path
    return None


def read_config(model_dir: Path = MODEL_DIR) -> dict:
    config = dict(DEFAULT_CONFIG)
    config_path = model_dir / "model_config.json"
    if config_path.is_file():
        config.update(json.loads(config_path.read_text(encoding="utf-8")))
    if not config["labels"]:
        labels_path = model_dir / "labels.txt"
        if labels_path.is_file():
            config["labels"] = [line.strip() for line in labels_path.read_text(encoding="utf-8").splitlines() if line.strip()]
    return config


class ModelClassifier(Classifier):
    name = "model"

    def __init__(self, model_dir: Path = MODEL_DIR) -> None:
        self.model_dir = model_dir
        self.config = read_config(model_dir)
        self.format: str | None = None
        self.model_file: Path | None = None
        self._run = None
        self.error: str | None = None

    @property
    def ready(self) -> bool:
        return self._run is not None

    def describe(self) -> dict:
        info = {"backend": self.name, "ready": self.ready, "format": self.format}
        if self.model_file:
            info["file"] = self.model_file.name
        if self.error:
            info["error"] = self.error
        return info

    # ----- chargement -----
    def load(self) -> None:
        if self._run is not None:
            return
        self.model_file = find_model_file(self.model_dir)
        if self.model_file is None:
            raise ModelUnavailableError(
                f"Aucun modele (.onnx, .keras, .h5, .pt, .pth, .ts) dans {self.model_dir}. Voir README_MODELE.md."
            )
        self.format = self.config.get("format") or EXTENSIONS[self.model_file.suffix.lower()]
        class_names = self.config["labels"]
        if not class_names:
            raise ModelUnavailableError("Liste des classes absente : ajouter labels.txt ou \"labels\" dans model_config.json.")

        loader = {"onnx": self._load_onnx, "keras": self._load_keras, "torch": self._load_torch}.get(self.format)
        if loader is None:
            raise ModelUnavailableError(f"Format de modele non pris en charge : {self.format}")
        try:
            raw_predict = loader(self.model_file)
        except ImportError as error:
            self.error = f"Dependance manquante pour le format {self.format} : {error.name}"
            raise ModelUnavailableError(self.error) from error
        except ModelUnavailableError as error:
            self.error = str(error)
            raise
        except Exception as error:  # fichier corrompu, mauvaise version...
            self.error = f"Chargement impossible ({type(error).__name__})"
            raise ModelUnavailableError(self.error) from error
        self._run = raw_predict

    def _load_onnx(self, path: Path):
        import onnxruntime as ort

        session = ort.InferenceSession(str(path), providers=["CPUExecutionProvider"])
        input_name = session.get_inputs()[0].name

        def run(batch):
            return session.run(None, {input_name: batch})[0]

        return run

    def _load_keras(self, path: Path):
        try:
            import keras  # Keras 3
            model = keras.saving.load_model(str(path))
        except ImportError:
            import tensorflow as tf  # Keras integre a TensorFlow
            model = tf.keras.models.load_model(str(path))

        def run(batch):
            return model.predict(batch, verbose=0)

        return run

    def _load_torch(self, path: Path):
        import torch

        try:
            model = torch.jit.load(str(path), map_location="cpu")
        except Exception:
            if not self.config["allow_pickle"]:
                raise ModelUnavailableError(
                    "Fichier PyTorch non TorchScript. Exporter avec torch.jit.trace / torch.jit.script, "
                    "ou mettre \"allow_pickle\": true dans model_config.json si le fichier est de confiance."
                )
            model = torch.load(str(path), map_location="cpu", weights_only=False)
        model.eval()

        def run(batch):
            with torch.no_grad():
                return model(torch.from_numpy(batch)).cpu().numpy()

        return run

    # ----- inference -----
    def predict(self, image: Image.Image, *, hint: str | None = None) -> Prediction:
        self.load()
        batch = to_array(
            image,
            tuple(self.config["input_size"]),
            self.config["normalization"],
            bool(self.config["channels_first"]),
        )
        probabilities = to_probabilities(self._run(batch), self.config["output"])
        class_names = self.config["labels"]
        if len(probabilities) != len(class_names):
            raise ModelUnavailableError(
                f"Le modele produit {len(probabilities)} scores mais {len(class_names)} classes sont declarees."
            )
        index = int(probabilities.argmax())
        return Prediction(label=str(class_names[index]), confidence=round(float(probabilities[index]), 4))


class GroundingDinoClassifier(Classifier):
    """Detecteur a vocabulaire ouvert de l'equipe (models/waste_model.py), adapte au contrat Classifier."""

    name = "grounding-dino"

    def __init__(self, detector) -> None:
        self.detector = detector

    @property
    def ready(self) -> bool:
        return self.detector.ready

    def describe(self) -> dict:
        return {"backend": self.name, "ready": self.ready, "model": self.detector.model_id}

    def predict(self, image: Image.Image, *, hint: str | None = None) -> Prediction:
        from config import get_waste_categories
        from services.image_recognition import filter_detections

        env_categories = os.getenv("WASTE_CATEGORIES")
        categories = get_waste_categories() if env_categories else labels.known_labels()
        try:
            raw = self.detector.detect(image, categories)
        except ImportError as error:
            raise ModelUnavailableError(f"Dependance manquante : {error.name} (voir requirements-model.txt)") from error
        detections = filter_detections(raw, image.width, image.height)
        if not detections:
            return NO_PREDICTION
        top = detections[0]
        return Prediction(label=top["label"], confidence=top["confidence"])
