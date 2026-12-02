from __future__ import annotations

import numpy as np
import pandas as pd
import pytest
from scipy.io import savemat

from ctxemo.data.annotations import (
    SCHEMA_COLUMNS,
    inspect_mat,
    load_csv_annotations,
    load_mat_annotations,
    read_annotations,
    validate_annotations,
    write_annotations,
)
from ctxemo.data.categories import CATEGORIES, EMOTIC_CATEGORIES, decode_categories, encode_categories, normalize_category
from ctxemo.data.crops import clip_bbox, crop_with_padding, expand_bbox, target_mask
from ctxemo.data.dataset import EmoticDataset, ImageResolver
from ctxemo.data.subset_split import sample_representative_subset


# ------------------------------------------------------------------ categories
def test_there_are_26_unique_categories():
    assert len(EMOTIC_CATEGORIES) == 26 == len(set(EMOTIC_CATEGORIES))


def test_category_normalisation_and_encoding():
    assert normalize_category("doubt_confusion") == "Doubt/Confusion"
    assert normalize_category(" Doubt Confusion ") == "Doubt/Confusion"
    with pytest.raises(ValueError):
        normalize_category("Hunger")
    vec = encode_categories(["Peace", "doubt/confusion"])
    assert vec.sum() == 2 and vec.dtype == np.float32
    assert decode_categories(vec) == ["Doubt/Confusion", "Peace"]


# ------------------------------------------------------------------ annotations
def test_rows_cover_all_layouts(synthetic):
    df, _ = synthetic
    assert list(df.columns) == SCHEMA_COLUMNS
    assert len(df) == 4 and df["sample_id"].is_unique

    train = df[df.split == "train"].iloc[0]
    assert train["categories"] == ["Happiness", "Doubt/Confusion"]
    assert (train["valence"], train["arousal"], train["dominance"]) == (7, 5, 6)
    assert train["label_source"] == "single" and train["n_annotators"] == 1
    assert (train["img_h"], train["img_w"]) == (120, 160) and train["source_db"] == "mscoco"

    val = df[df.split == "val"].sort_values("person_idx")
    first = val.iloc[0]
    assert first["label_source"] == "combined" and first["n_annotators"] == 3
    assert first["categories"] == ["Sadness", "Suffering"]
    assert first["valence"] == pytest.approx(2.3)
    assert [a["categories"] for a in first["annotators"]][1] == ["Sadness"]
    assert val.iloc[1]["categories"] == ["Peace"] and val.iloc[1]["person_idx"] == 1

    test = df[df.split == "test"].iloc[0]
    assert test["label_source"] == "derived_union_mean" and test["n_annotators"] == 2
    assert set(test["categories"]) == {"Fear", "Surprise"}
    assert test["valence"] == pytest.approx(4.0)


def test_unknown_category_fails_loudly():
    from types import SimpleNamespace as NS

    from ctxemo.data.annotations import images_to_rows

    img = NS(
        filename="a.png", folder="f", image_size=NS(n_row=10, n_col=10), original_database="x",
        person=NS(body_bbox=[0, 0, 5, 5], annotations_categories=NS(categories="Hunger"),
                  annotations_continuous=NS(valence=1, arousal=1, dominance=1)),
    )
    with pytest.raises(ValueError, match="Hunger"):
        images_to_rows("train", [img])


@pytest.mark.parametrize("suffix", [".parquet", ".csv"])
def test_write_read_roundtrip(synthetic, tmp_path, suffix):
    df, _ = synthetic
    path = write_annotations(df, tmp_path / f"ann{suffix}")
    back = read_annotations(path)
    assert back["categories"].tolist() == df["categories"].tolist()
    assert [[a["categories"] for a in anns] for anns in back["annotators"]] == [[a["categories"] for a in anns] for anns in df["annotators"]]
    assert back["sample_id"].tolist() == df["sample_id"].tolist()


def test_validate_flags_problems(synthetic):
    df, _ = synthetic
    assert validate_annotations(df) == []
    bad = df.copy()
    bad.loc[0, "x2"] = bad.loc[0, "x1"]
    bad.loc[1, "valence"] = 12.0
    bad.loc[2, "arousal"] = np.nan
    msgs = " | ".join(validate_annotations(bad))
    assert "degenerate" in msgs and "valence outside" in msgs and "without arousal" in msgs


def test_real_mat_roundtrip(tmp_path):
    """Write an actual .mat file and parse it with scipy (checks the loadmat code path)."""
    person = {
        "body_bbox": np.array([10.0, 20.0, 60.0, 90.0]),
        "gender": "male",
        "age": "adult",
        "annotations_categories": {"categories": np.array(["Happiness", "Peace"], dtype=object)},
        "annotations_continuous": {"valence": 7, "arousal": 4, "dominance": 6},
    }
    image = {
        "filename": "a.jpg",
        "folder": "mscoco/images",
        "image_size": {"n_row": 100, "n_col": 120},
        "original_database": {"name": "mscoco"},
        "person": person,
    }
    path = tmp_path / "Annotations.mat"
    savemat(path, {"train": image})
    df = load_mat_annotations(path)
    assert len(df) == 1
    row = df.iloc[0]
    assert row["split"] == "train" and row["image_id"] == "mscoco/images/a.jpg"
    assert row["categories"] == ["Happiness", "Peace"] and row["valence"] == 7
    assert (row["x1"], row["y2"]) == (10.0, 90.0) and (row["img_h"], row["img_w"]) == (100, 120)
    text = inspect_mat(path)
    assert "train: struct" in text and "body_bbox" in text


def test_csv_loader(tmp_path):
    csv = tmp_path / "train.csv"
    pd.DataFrame(
        {
            "Folder": ["mscoco/images", "mscoco/images"],
            "Filename": ["a.jpg", "a.jpg"],
            "Image Size": ["[100, 120]", "[100, 120]"],
            "BBox": ["[1, 2, 50, 60]", "[5, 5, 90, 95]"],
            "Categorical_Labels": ["['Peace', 'Doubt/Confusion']", "['Fear']"],
            "Continuous_Labels": ["[6, 3, 5]", "[2, 8, 3]"],
            "Gender": ["male", "female"],
            "Age": ["adult", "kid"],
        }
    ).to_csv(csv, index=False)
    df = load_csv_annotations(csv, "train")
    assert df["sample_id"].tolist() == ["train/mscoco/images/a.jpg#0", "train/mscoco/images/a.jpg#1"]
    assert df.iloc[0]["categories"] == ["Peace", "Doubt/Confusion"] and df.iloc[1]["dominance"] == 3
    assert validate_annotations(df) == []


# ------------------------------------------------------------------------ crops
def test_crop_utils():
    img = np.arange(10 * 20 * 3, dtype=np.uint8).reshape(10, 20, 3)
    crop, origin = crop_with_padding(img, (-2, -3, 4, 5))
    assert crop.shape == (8, 6, 3) and origin == (-2, -3)
    assert (crop[:3] == 0).all() and (crop[:, :2] == 0).all()
    assert np.array_equal(crop[3:, 2:], img[0:5, 0:4])
    assert expand_bbox((10, 10, 20, 30), 0.1) == (9.0, 8.0, 21.0, 32.0)
    assert clip_bbox((-5, -5, 50, 50), 10, 20) == (0.0, 0.0, 20.0, 10.0)
    mask = target_mask(10, 20, (2, 3, 6, 8))
    assert mask.sum() == 4 * 5 and mask[3, 2] == 1 and mask[2, 2] == 0


# ---------------------------------------------------------------------- dataset
def test_dataset_items(synthetic):
    df, root = synthetic
    ds = EmoticDataset(df, root, split="val", crop_margin=0.1)
    assert len(ds) == 2
    item = ds[0]
    assert item["image"].shape == (100, 100, 3) and item["image"].dtype == np.uint8
    assert item["labels"].shape == (26,) and item["labels"].sum() == 2
    assert item["vad"].shape == (3,) and item["n_annotators"] == 3
    assert item["bbox"].tolist() == [5, 5, 60, 95]
    assert item["target_crop"].shape[:2] == (108, 66)  # box (5,5,60,95) grown by 10% -> (0,-4,66,104), zero-padded
    assert item["other_boxes"].shape == (1, 4) and item["other_boxes"][0].tolist() == [60, 10, 99, 90]
    assert ds[1]["other_boxes"][0].tolist() == [5, 5, 60, 95]
    assert ds.label_matrix().shape == (2, 26)
    groups = ds.image_groups()
    assert list(groups.values()) == [[0, 1]]
    assert ds.load_image(0) is ds.load_image(1)  # one decode per image


def test_dataset_without_images_and_single_person(synthetic):
    df, root = synthetic
    ds = EmoticDataset(df, root, split="train", load_images=False)
    item = ds[0]
    assert "image" not in item and item["other_boxes"].shape == (0, 4)
    with pytest.raises(ValueError):
        EmoticDataset(df, root, split="nope")


def test_resolver_finds_images_in_other_layouts(tmp_path):
    from PIL import Image

    (tmp_path / "somewhere" / "deep").mkdir(parents=True)
    Image.new("RGB", (4, 4)).save(tmp_path / "somewhere" / "deep" / "z.jpg")
    r = ImageResolver(tmp_path)
    assert r.resolve("mscoco/images", "z.jpg").name == "z.jpg"
    with pytest.raises(FileNotFoundError):
        r.resolve("mscoco/images", "missing.jpg")


def test_sample_representative_subset(synthetic):
    df, _ = synthetic
    # Expand df to 20 samples across multiple images
    rows = []
    for i in range(20):
        row = df.iloc[i % len(df)].copy()
        row["sample_id"] = f"split_{i}/img_{i//2}.jpg#{i%2}"
        row["image_id"] = f"folder/img_{i//2}.jpg"
        row["filename"] = f"img_{i//2}.jpg"
        row["categories"] = [CATEGORIES[i % len(CATEGORIES)]]
        rows.append(row)
    full_df = pd.DataFrame(rows)

    subset = sample_representative_subset(full_df, target_samples=10, ratios=(0.7, 0.15, 0.15), seed=0)
    assert len(subset) >= 10
    assert set(subset["split"].unique()).issubset({"train", "val", "test"})

    # Check image disjointness: no image in multiple splits
    train_imgs = set(subset[subset["split"] == "train"]["image_id"])
    val_imgs = set(subset[subset["split"] == "val"]["image_id"])
    test_imgs = set(subset[subset["split"] == "test"]["image_id"])
    assert len(train_imgs.intersection(val_imgs)) == 0
    assert len(train_imgs.intersection(test_imgs)) == 0
    assert len(val_imgs.intersection(test_imgs)) == 0
