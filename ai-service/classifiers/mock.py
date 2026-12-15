import hashlib

from PIL import Image

import labels

from .base import Classifier, Prediction


class MockClassifier(Classifier):
    """Classifieur de demonstration, deterministe : meme image, meme resultat.

    Il sert aux tests et a la demo quand aucun modele n'est present. Pour pouvoir
    demontrer tous les parcours sans vraie photo, le NOM DU FICHIER pilote le resultat :
      - contient le nom d'une classe ou d'un slug (ex. "megot.jpg", "plastic-bottle.png") : cette classe, confiance 0,93 ;
      - contient "flou", "blur" ou "low" : une classe choisie par hachage, confiance 0,41 (sous le seuil) ;
      - contient "inconnu" ou "unknown" : classe hors mapping, confiance 0,88 ;
      - sinon : classe et confiance (0,70 a 0,98) derivees du contenu de l'image.
    """

    name = "mock"

    def predict(self, image: Image.Image, *, hint: str | None = None) -> Prediction:
        classes = labels.known_labels()
        text = labels.normalize(hint.rsplit(".", 1)[0]) if hint else ""

        if any(word in text for word in ("inconnu", "unknown")):
            return Prediction("unrecognized object", 0.88)

        digest = hashlib.sha256(image.resize((16, 16)).tobytes()).digest()
        hashed_label = classes[int.from_bytes(digest[:4], "big") % len(classes)]

        if any(word in text.split() for word in ("flou", "blur", "low")):
            return Prediction(hashed_label, 0.41)

        padded = f" {text} "  # comparaison par mots entiers : "tire" ne doit pas matcher "entire"
        for label in classes:
            slug = (labels.slug_for(label) or "").replace("-", " ")
            if f" {label} " in padded or (slug and f" {slug} " in padded):
                return Prediction(label, 0.93)

        return Prediction(hashed_label, round(0.70 + (digest[4] % 29) / 100, 2))
