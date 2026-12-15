"""Pretraitement d'image configurable (taille, normalisation) pour les modeles de classification."""
from PIL import Image

IMAGENET_MEAN = (0.485, 0.456, 0.406)
IMAGENET_STD = (0.229, 0.224, 0.225)


def to_array(image: Image.Image, size: tuple[int, int], normalization: str, channels_first: bool):
    """Renvoie un tableau float32 de forme (1, H, W, 3) ou (1, 3, H, W).

    normalization : "zero_one" (pixels / 255), "minus_one_one" (pixels / 127.5 - 1),
    "imagenet" (zero_one puis moyenne / ecart-type ImageNet) ou "none" (valeurs 0 a 255).
    size = (hauteur, largeur).
    """
    import numpy as np

    height, width = size
    resized = image.convert("RGB").resize((width, height), Image.BILINEAR)
    array = np.asarray(resized, dtype=np.float32)

    if normalization == "zero_one":
        array = array / 255.0
    elif normalization == "minus_one_one":
        array = array / 127.5 - 1.0
    elif normalization == "imagenet":
        array = (array / 255.0 - np.array(IMAGENET_MEAN, dtype=np.float32)) / np.array(IMAGENET_STD, dtype=np.float32)
    elif normalization != "none":
        raise ValueError(f"Normalisation inconnue : {normalization}")

    if channels_first:
        array = np.transpose(array, (2, 0, 1))
    return np.expand_dims(array, 0).astype(np.float32)


def to_probabilities(scores, mode: str):
    """Convertit la sortie du modele en probabilites. mode : "softmax" | "probabilities" | "auto"."""
    import numpy as np

    vector = np.asarray(scores, dtype=np.float64).reshape(-1)
    if mode == "probabilities":
        return vector
    if mode == "auto" and np.all(vector >= 0) and abs(float(vector.sum()) - 1.0) < 1e-3:
        return vector
    shifted = vector - vector.max()
    exp = np.exp(shifted)
    return exp / exp.sum()
