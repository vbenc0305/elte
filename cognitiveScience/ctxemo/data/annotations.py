"""EMOTIC annotations -> one normalised table (one row per annotated person).

The raw EMOTIC release ships its annotations as a MATLAB file (`Annotations.mat`) and,
in some distributions, as CSVs. The exact field layout was NOT verified against the
downloaded PAMI release when this module was written, so parsing is deliberately
defensive and `inspect_mat` can print the real structure:

    python -m ctxemo inspect-mat --mat path/to/Annotations.mat

Everything downstream (dataset, preprocessing, audit) only depends on the
normalised table defined by `SCHEMA_COLUMNS`, so a format surprise only requires
changing this one module.

Assumed .mat layout (based on the public EMOTIC tooling; verify with inspect-mat):
    <split> -> array of image structs with fields
        filename, folder, image_size{n_row, n_col}, original_database,
        person -> array of structs with fields
            body_bbox [x1 y1 x2 y2], gender, age,
            annotations_categories (struct/array of structs, field `categories`),
            annotations_continuous (struct: valence, arousal, dominance),
            combined_categories / combined_continuous (val/test: consolidated labels)
"""

from __future__ import annotations

import ast
import json
from itertools import zip_longest
from pathlib import Path
from typing import Any, Iterable

import numpy as np
import pandas as pd

from ctxemo.data.categories import normalize_category
from ctxemo.io_table import read_table, write_table

SCHEMA_COLUMNS = [
    "sample_id",     # "<split>/<image_id>#<person_idx>"
    "split",         # train / val / test
    "image_id",      # "<folder>/<filename>" - the cluster unit for bootstrap and splits
    "folder",
    "filename",
    "person_idx",    # index of the person within the image
    "img_h",
    "img_w",
    "x1", "y1", "x2", "y2",  # target-person box
    "categories",    # list[str] consolidated category labels (canonical names)
    "valence", "arousal", "dominance",  # consolidated continuous labels (NaN if missing)
    "n_annotators",  # number of annotators found (0 = unknown)
    "label_source",  # combined / single / derived_union_mean / csv / missing
    "annotators",    # list[dict] per-annotator labels (may be empty)
    "gender",
    "age",
    "source_db",
]

SPLITS = ("train", "val", "test")


# --------------------------------------------------------------------------- helpers
def _get(obj: Any, *names: str, default: Any = None) -> Any:
    """Read a field from a scipy mat_struct, dict, or simple namespace."""
    for name in names:
        if isinstance(obj, dict):
            if name in obj:
                return obj[name]
        elif hasattr(obj, name):
            return getattr(obj, name)
    return default


def _as_list(x: Any) -> list:
    """Normalise MATLAB-ish containers (squeezed scalars, object arrays, cells) to a list."""
    if x is None:
        return []
    if isinstance(x, np.ndarray):
        if x.ndim == 0:
            return [x.item()]
        return list(x.ravel())
    if isinstance(x, (list, tuple)):
        return list(x)
    return [x]


def _scalar(x: Any) -> float:
    if x is None:
        return float("nan")
    arr = np.asarray(x, dtype=float).ravel()
    return float(arr[0]) if arr.size else float("nan")


def _text(x: Any) -> str:
    if x is None:
        return ""
    if isinstance(x, np.ndarray):
        items = _as_list(x)
        return str(items[0]) if items else ""
    return str(x)


def _category_names(x: Any) -> list[str]:
    """Collect category names from a str / cell / struct(.categories) / array of those."""
    names: list[str] = []
    for item in _as_list(x):
        if isinstance(item, str):
            item = item.strip()
            if item:
                names.append(item)
        elif _get(item, "categories") is not None:
            names.extend(_category_names(_get(item, "categories")))
    return names


def _vad(x: Any) -> tuple[float, float, float]:
    return (
        _scalar(_get(x, "valence")),
        _scalar(_get(x, "arousal")),
        _scalar(_get(x, "dominance")),
    )


def _canonical(names: Iterable[str]) -> list[str]:
    seen: list[str] = []
    for name in names:
        canon = normalize_category(name)
        if canon not in seen:
            seen.append(canon)
    return seen


def _annotators(person: Any) -> list[dict]:
    cats = _get(person, "annotations_categories")
    cons = _get(person, "annotations_continuous")
    cat_items = _as_list(cats)
    # a plain cell array of strings = ONE annotator's categories
    if cat_items and all(isinstance(c, str) for c in cat_items):
        cat_items = [cat_items]
    out = []
    for cat_item, con_item in zip_longest(cat_items, _as_list(cons)):
        v, a, d = _vad(con_item) if con_item is not None else (float("nan"),) * 3
        out.append(
            {
                "categories": _canonical(_category_names(cat_item)) if cat_item is not None else [],
                "valence": v,
                "arousal": a,
                "dominance": d,
            }
        )
    return out


def _consolidate(person: Any, annotators: list[dict]) -> tuple[list[str], tuple[float, float, float], str]:
    comb_cat = _get(person, "combined_categories")
    comb_con = _get(person, "combined_continuous")
    if comb_cat is not None or comb_con is not None:
        cats = _canonical(_category_names(comb_cat)) if comb_cat is not None else []
        vad = _vad(comb_con) if comb_con is not None else (float("nan"),) * 3
        return cats, vad, "combined"
    if len(annotators) == 1:
        a = annotators[0]
        return list(a["categories"]), (a["valence"], a["arousal"], a["dominance"]), "single"
    if len(annotators) > 1:
        cats = _canonical(c for a in annotators for c in a["categories"])
        vad = tuple(float(np.nanmean([a[k] for a in annotators])) for k in ("valence", "arousal", "dominance"))
        return cats, vad, "derived_union_mean"  # type: ignore[return-value]
    return [], (float("nan"),) * 3, "missing"


def _source_db(x: Any) -> str:
    if isinstance(x, str):
        return x
    name = _get(x, "name")
    return _text(name) if name is not None else _text(x)


def _image_size(img: Any) -> tuple[int, int]:
    size = _get(img, "image_size")
    if size is None:
        return 0, 0
    n_row, n_col = _get(size, "n_row"), _get(size, "n_col")
    if n_row is not None and n_col is not None:
        return int(_scalar(n_row)), int(_scalar(n_col))
    arr = np.asarray(size, dtype=float).ravel()
    return (int(arr[0]), int(arr[1])) if arr.size >= 2 else (0, 0)


# ------------------------------------------------------------------------ .mat parsing
def images_to_rows(split: str, images: Iterable[Any]) -> list[dict]:
    """Convert a sequence of EMOTIC image structs into normalised rows."""
    rows: list[dict] = []
    for img in images:
        folder, filename = _text(_get(img, "folder")), _text(_get(img, "filename"))
        image_id = f"{folder}/{filename}"
        img_h, img_w = _image_size(img)
        source_db = _source_db(_get(img, "original_database"))
        for person_idx, person in enumerate(_as_list(_get(img, "person"))):
            bbox = np.asarray(_get(person, "body_bbox", "bbox"), dtype=float).ravel()
            if bbox.size < 4:
                raise ValueError(f"{image_id}#{person_idx}: body_bbox has {bbox.size} values")
            annotators = _annotators(person)
            cats, (v, a, d), source = _consolidate(person, annotators)
            rows.append(
                {
                    "sample_id": f"{split}/{image_id}#{person_idx}",
                    "split": split,
                    "image_id": image_id,
                    "folder": folder,
                    "filename": filename,
                    "person_idx": person_idx,
                    "img_h": img_h,
                    "img_w": img_w,
                    "x1": float(bbox[0]), "y1": float(bbox[1]), "x2": float(bbox[2]), "y2": float(bbox[3]),
                    "categories": cats,
                    "valence": v, "arousal": a, "dominance": d,
                    "n_annotators": len(annotators),
                    "label_source": source,
                    "annotators": annotators,
                    "gender": _text(_get(person, "gender")),
                    "age": _text(_get(person, "age")),
                    "source_db": source_db,
                }
            )
    return rows


def _load_mat(path: str | Path) -> dict:
    from scipy.io import loadmat

    return loadmat(str(path), struct_as_record=False, squeeze_me=True)


def load_mat_annotations(mat_path: str | Path) -> pd.DataFrame:
    """Parse Annotations.mat into the normalised table (all splits found in the file)."""
    mat = _load_mat(mat_path)
    frames = []
    for key, value in mat.items():
        if key.startswith("__"):
            continue
        split = next((s for s in SPLITS if s in key.lower()), None)
        if split is None:
            continue
        frames.append(pd.DataFrame(images_to_rows(split, _as_list(value)), columns=SCHEMA_COLUMNS))
    if not frames:
        raise ValueError(
            f"No train/val/test arrays found in {mat_path}. "
            "Run `python -m ctxemo inspect-mat --mat ...` and adapt ctxemo/data/annotations.py."
        )
    df = pd.concat(frames, ignore_index=True)
    df["_order"] = df["split"].map({s: i for i, s in enumerate(SPLITS)})
    df = df.sort_values(["_order", "image_id", "person_idx"]).drop(columns="_order")
    return df.reset_index(drop=True)


def inspect_mat(mat_path: str | Path, max_depth: int = 4, max_items: int = 3) -> str:
    """Return an indented description of the .mat structure (field names, types, shapes, examples)."""
    mat = _load_mat(mat_path)
    lines: list[str] = []

    def describe(name: str, obj: Any, depth: int) -> None:
        pad = "  " * depth
        if isinstance(obj, np.ndarray):
            lines.append(f"{pad}{name}: ndarray shape={obj.shape} dtype={obj.dtype}")
            if obj.dtype == object and obj.size and depth < max_depth:
                for i, item in enumerate(obj.ravel()[:max_items]):
                    describe(f"[{i}]", item, depth + 1)
            elif obj.size and obj.size <= 6 and obj.dtype != object:
                lines.append(f"{pad}  value={obj.tolist()}")
            return
        fields = getattr(obj, "_fieldnames", None)
        if fields:
            lines.append(f"{pad}{name}: struct fields={list(fields)}")
            if depth < max_depth:
                for f in fields:
                    describe(f, getattr(obj, f), depth + 1)
            return
        lines.append(f"{pad}{name}: {type(obj).__name__} = {str(obj)[:80]!r}")

    for key, value in mat.items():
        if not key.startswith("__"):
            describe(key, value, 0)
    return "\n".join(lines)


# ------------------------------------------------------------------------- CSV parsing
def _literal(value: Any) -> Any:
    if isinstance(value, str):
        text = value.strip()
        if not text:
            return None
        try:
            return ast.literal_eval(text)
        except (ValueError, SyntaxError):
            return text
    return value


def load_csv_annotations(csv_path: str | Path, split: str) -> pd.DataFrame:
    """Parse an EMOTIC-style CSV (columns: Folder, Filename, Image Size, BBox,
    Categorical_Labels, Continuous_Labels, Gender, Age). Image size order is assumed
    (n_row, n_col) and is cross-checked against the real image files by the audit."""
    raw = pd.read_csv(csv_path)
    rows = []
    for _, r in raw.iterrows():
        folder, filename = str(r["Folder"]), str(r["Filename"])
        bbox = [float(v) for v in _literal(r["BBox"])]
        size = _literal(r.get("Image Size"))
        img_h, img_w = (int(size[0]), int(size[1])) if size else (0, 0)
        cats = _canonical(_literal(r["Categorical_Labels"]) or [])
        vad = _literal(r["Continuous_Labels"]) or [float("nan")] * 3
        rows.append(
            {
                "sample_id": "",
                "split": split,
                "image_id": f"{folder}/{filename}",
                "folder": folder,
                "filename": filename,
                "person_idx": 0,
                "img_h": img_h,
                "img_w": img_w,
                "x1": bbox[0], "y1": bbox[1], "x2": bbox[2], "y2": bbox[3],
                "categories": cats,
                "valence": float(vad[0]), "arousal": float(vad[1]), "dominance": float(vad[2]),
                "n_annotators": 0,
                "label_source": "csv",
                "annotators": [],
                "gender": str(r.get("Gender", "")),
                "age": str(r.get("Age", "")),
                "source_db": "",
            }
        )
    df = pd.DataFrame(rows, columns=SCHEMA_COLUMNS)
    df["person_idx"] = df.groupby("image_id").cumcount()
    df["sample_id"] = split + "/" + df["image_id"] + "#" + df["person_idx"].astype(str)
    return df


# ------------------------------------------------------------------- persistence + QA
_JSON_COLUMNS = ("categories", "annotators")


def write_annotations(df: pd.DataFrame, path: str | Path) -> Path:
    out = df.copy()
    for col in _JSON_COLUMNS:
        out[col] = out[col].map(lambda v: json.dumps(v, ensure_ascii=False))
    return write_table(out, path)


def read_annotations(path: str | Path) -> pd.DataFrame:
    df = read_table(path)
    for col in _JSON_COLUMNS:
        df[col] = df[col].map(lambda v: json.loads(v) if isinstance(v, str) else v)
    return df


def validate_annotations(df: pd.DataFrame, vad_range: tuple[float, float] = (1.0, 10.0)) -> list[str]:
    """Return a list of human-readable problems (empty list = table looks sane)."""
    issues: list[str] = []
    missing = [c for c in SCHEMA_COLUMNS if c not in df.columns]
    if missing:
        return [f"missing columns: {missing}"]
    if df["sample_id"].duplicated().any():
        issues.append(f"{int(df['sample_id'].duplicated().sum())} duplicated sample_id values")
    bad_box = df[(df["x2"] <= df["x1"]) | (df["y2"] <= df["y1"])]
    if len(bad_box):
        issues.append(f"{len(bad_box)} degenerate boxes (x2<=x1 or y2<=y1)")
    known = df[(df["img_h"] > 0) & (df["img_w"] > 0)]
    outside = known[(known["x1"] < -1) | (known["y1"] < -1) | (known["x2"] > known["img_w"] + 1) | (known["y2"] > known["img_h"] + 1)]
    if len(outside):
        issues.append(f"{len(outside)} boxes extend outside the recorded image size")
    for col in ("valence", "arousal", "dominance"):
        vals = df[col].dropna()
        if len(vals) and (vals.min() < vad_range[0] or vals.max() > vad_range[1]):
            issues.append(f"{col} outside {vad_range}: min={vals.min():.2f} max={vals.max():.2f}")
        n_nan = int(df[col].isna().sum())
        if n_nan:
            issues.append(f"{n_nan} rows without {col}")
    n_empty = int((df["categories"].map(len) == 0).sum())
    if n_empty:
        issues.append(f"{n_empty} rows without any category")
    return issues
