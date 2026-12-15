from abc import ABC, abstractmethod
from dataclasses import dataclass

from PIL import Image


@dataclass(frozen=True)
class Prediction:
    """Resultat brut d'un classifieur : classe du modele et score entre 0 et 1."""

    label: str
    confidence: float


NO_PREDICTION = Prediction(label="unrecognized object", confidence=0.0)


class ModelUnavailableError(RuntimeError):
    """Le modele ne peut pas etre charge (fichier absent, dependance manquante, format inconnu)."""


class Classifier(ABC):
    """Contrat commun : une image RGB en entree, une Prediction en sortie."""

    name: str = "classifier"

    @abstractmethod
    def predict(self, image: Image.Image, *, hint: str | None = None) -> Prediction:
        """`hint` (nom de fichier) n'est utilise que par le MockClassifier."""

    @property
    def ready(self) -> bool:
        return True

    def describe(self) -> dict:
        return {"backend": self.name, "ready": self.ready}
