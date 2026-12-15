"""Correspondance classes du modele vers slugs de cartes (labels_mapping.json)."""
import json
import os
from functools import lru_cache
from pathlib import Path

MAPPING_PATH = Path(os.getenv("LABELS_MAPPING_PATH", Path(__file__).with_name("labels_mapping.json")))


def normalize(label: str) -> str:
    return " ".join(label.lower().replace("-", " ").replace("_", " ").split())


@lru_cache(maxsize=1)
def _load() -> tuple[dict[str, str], frozenset[str]]:
    data = json.loads(MAPPING_PATH.read_text(encoding="utf-8"))
    mapping = {normalize(k): v for k, v in data.get("mapping", {}).items()}
    ignored = frozenset(normalize(x) for x in data.get("ignore", []))
    return mapping, ignored


def reload() -> None:
    _load.cache_clear()


def known_labels() -> list[str]:
    """Classes connues du mapping, dans l'ordre du fichier."""
    return list(_load()[0].keys())


def slug_for(label: str | None) -> str | None:
    """Slug de la carte pour une classe du modele, ou None si la classe est inconnue ou ignoree."""
    if not label:
        return None
    mapping, ignored = _load()
    key = normalize(label)
    if key in ignored:
        return None
    return mapping.get(key)
