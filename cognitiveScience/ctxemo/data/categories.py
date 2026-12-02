"""EMOTIC's 26 discrete emotion categories and helpers to encode them."""

from __future__ import annotations

import re
from typing import Iterable

import numpy as np

EMOTIC_CATEGORIES: tuple[str, ...] = (
    "Affection",
    "Anger",
    "Annoyance",
    "Anticipation",
    "Aversion",
    "Confidence",
    "Disapproval",
    "Disconnection",
    "Disquietment",
    "Doubt/Confusion",
    "Embarrassment",
    "Engagement",
    "Esteem",
    "Excitement",
    "Fatigue",
    "Fear",
    "Happiness",
    "Pain",
    "Peace",
    "Pleasure",
    "Sadness",
    "Sensitivity",
    "Suffering",
    "Surprise",
    "Sympathy",
    "Yearning",
)
NUM_CATEGORIES = len(EMOTIC_CATEGORIES)
CATEGORY_TO_INDEX = {name: i for i, name in enumerate(EMOTIC_CATEGORIES)}
CATEGORIES = EMOTIC_CATEGORIES
CATEGORY_TO_ID = CATEGORY_TO_INDEX


def _key(name: str) -> str:
    return re.sub(r"[^a-z]", "", name.lower())


_NORMALISED = {_key(name): name for name in EMOTIC_CATEGORIES}


def normalize_category(name: str) -> str:
    """Map spelling variants ('doubt_confusion', 'Doubt Confusion', ...) to the canonical name.

    Raises ValueError for names that are not one of the 26 categories.
    """
    canonical = _NORMALISED.get(_key(str(name)))
    if canonical is None:
        raise ValueError(f"Unknown EMOTIC category: {name!r}")
    return canonical


def encode_categories(names: Iterable[str]) -> np.ndarray:
    """Multi-hot float32 vector of length 26 (names must be canonical or normalisable)."""
    vec = np.zeros(NUM_CATEGORIES, dtype=np.float32)
    for name in names:
        vec[CATEGORY_TO_INDEX[normalize_category(name)]] = 1.0
    return vec


multi_hot_encode = encode_categories


def decode_categories(vec: np.ndarray, threshold: float = 0.5) -> list[str]:
    return [EMOTIC_CATEGORIES[i] for i in np.flatnonzero(np.asarray(vec) >= threshold)]
