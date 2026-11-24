"""Synthetic EMOTIC-like data used by the tests (no real dataset needed)."""

from __future__ import annotations

from types import SimpleNamespace as NS

import numpy as np
import pytest
from PIL import Image


def _person(bbox, cats, vad, **extra):
    base = dict(
        body_bbox=np.array(bbox, dtype=float),
        gender="male",
        age="adult",
        annotations_categories=NS(categories=np.array(cats, dtype=object)),
        annotations_continuous=NS(valence=vad[0], arousal=vad[1], dominance=vad[2]),
    )
    base.update(extra)
    return NS(**base)


def make_images():
    """Three images in three splits exercising the different annotation layouts."""
    train_img = NS(
        filename="t1.png",
        folder="mscoco/images",
        image_size=NS(n_row=120, n_col=160),
        original_database=NS(name="mscoco"),
        # a single person is a bare struct (as after scipy squeeze_me), categories incl. spelling variant
        person=_person([10, 10, 90, 110], ["Happiness", "Doubt_Confusion"], (7, 5, 6)),
    )
    val_img = NS(
        filename="v1.png",
        folder="ade20k/images",
        image_size=NS(n_row=100, n_col=100),
        original_database="ade20k",
        person=[
            NS(
                body_bbox=np.array([5, 5, 60, 95], dtype=float),
                gender="female",
                age="adult",
                annotations_categories=np.array(
                    [NS(categories=np.array(["Sadness", "Suffering"], dtype=object)), NS(categories="Sadness"), NS(categories=np.array(["Pain", "Sadness"], dtype=object))],
                    dtype=object,
                ),
                annotations_continuous=np.array(
                    [NS(valence=2, arousal=6, dominance=3), NS(valence=3, arousal=5, dominance=3), NS(valence=2, arousal=7, dominance=2)],
                    dtype=object,
                ),
                combined_categories=np.array(["Sadness", "Suffering"], dtype=object),
                combined_continuous=NS(valence=2.3, arousal=6.0, dominance=2.7),
            ),
            _person([60, 10, 99, 90], ["Peace"], (6, 3, 5)),
        ],
    )
    test_img = NS(
        filename="x1.png",
        folder="mscoco/images",
        image_size=NS(n_row=90, n_col=140),
        original_database=NS(name="mscoco"),
        person=NS(  # two annotators, no combined labels -> derived union / mean
            body_bbox=np.array([20, 5, 120, 85], dtype=float),
            gender="male",
            age="kid",
            annotations_categories=np.array([NS(categories="Fear"), NS(categories=np.array(["Fear", "Surprise"], dtype=object))], dtype=object),
            annotations_continuous=np.array([NS(valence=3, arousal=8, dominance=2), NS(valence=5, arousal=8, dominance=4)], dtype=object),
        ),
    )
    return {"train": [train_img], "val": [val_img], "test": [test_img]}


def write_pngs(root, images):
    rng = np.random.default_rng(0)
    for imgs in images.values():
        for img in imgs:
            h, w = img.image_size.n_row, img.image_size.n_col
            arr = rng.integers(0, 255, size=(h, w, 3), dtype=np.uint8)
            path = root / img.folder / img.filename
            path.parent.mkdir(parents=True, exist_ok=True)
            Image.fromarray(arr).save(path)


@pytest.fixture()
def synthetic(tmp_path):
    from ctxemo.data.annotations import SCHEMA_COLUMNS, images_to_rows
    import pandas as pd

    images = make_images()
    root = tmp_path / "emotic"
    write_pngs(root, images)
    rows = [r for split, imgs in images.items() for r in images_to_rows(split, imgs)]
    df = pd.DataFrame(rows, columns=SCHEMA_COLUMNS)
    return df, root
