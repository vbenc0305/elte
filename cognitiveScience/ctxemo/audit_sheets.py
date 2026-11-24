"""Contact sheets for the manual audit of the F1/F2/F3 face subsets (evaluation protocol 2.1).

For one split (use val) and one threshold setting, draw ``n`` random persons per subset as tiles:
the target person's box (+margin) with the selected face box in red, and a header with the tile
number, face score and face short side. Alongside, a CSV with a blank ``correct`` column is written
for the reviewer.
"""

from __future__ import annotations

from pathlib import Path

import cv2
import numpy as np
import pandas as pd

from ctxemo.data.crops import crop_with_padding, expand_bbox
from ctxemo.preprocessing.subsets import FaceSubsetParams, add_face_subsets

TILE = 280
HEADER = 22
COLS, ROWS = 5, 4


def _tile(image_bgr: np.ndarray, row: pd.Series, label: str, margin: float) -> np.ndarray:
    box = (row["x1"], row["y1"], row["x2"], row["y2"])
    rgb = cv2.cvtColor(image_bgr, cv2.COLOR_BGR2RGB)
    crop, (ox, oy) = crop_with_padding(rgb, expand_bbox(box, margin))
    crop = cv2.cvtColor(np.ascontiguousarray(crop), cv2.COLOR_RGB2BGR)
    if not np.isnan(row["face_x1"]):
        p1 = (int(row["face_x1"] - ox), int(row["face_y1"] - oy))
        p2 = (int(row["face_x2"] - ox), int(row["face_y2"] - oy))
        cv2.rectangle(crop, p1, p2, (0, 0, 255), max(1, round(max(crop.shape[:2]) / 250)))
    h, w = crop.shape[:2]
    scale = TILE / max(h, w)
    crop = cv2.resize(crop, (max(1, round(w * scale)), max(1, round(h * scale))), interpolation=cv2.INTER_AREA)
    canvas = np.full((TILE + HEADER, TILE, 3), 255, np.uint8)
    canvas[HEADER : HEADER + crop.shape[0], : crop.shape[1]] = crop
    score = "-" if np.isnan(row["face_score"]) else f"{row['face_score']:.2f}"
    side = "-" if np.isnan(row["face_short_side"]) else f"{row['face_short_side']:.0f}px"
    cv2.putText(canvas, f"{label}  s={score}  w={side}", (4, 16), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 0), 1, cv2.LINE_AA)
    cv2.rectangle(canvas, (0, 0), (TILE - 1, TILE + HEADER - 1), (160, 160, 160), 1)
    return canvas


def build_sheets(
    annotations: pd.DataFrame,
    faces: pd.DataFrame,
    images_root: str | Path,
    out_dir: str | Path,
    params: FaceSubsetParams,
    split: str = "val",
    n_per_subset: int = 100,
    seed: int = 0,
    margin: float = 0.10,
) -> pd.DataFrame:
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    df = annotations[annotations["split"] == split].merge(add_face_subsets(faces, params), on="sample_id")
    rng = np.random.default_rng(seed)
    records = []
    for subset in ("F1", "F2", "F3"):
        part = df[df["face_subset"] == subset]
        pick = part.iloc[np.sort(rng.choice(len(part), size=min(n_per_subset, len(part)), replace=False))]
        tiles = []
        for k, (_, row) in enumerate(pick.iterrows(), start=1):
            label = f"{subset}-{k:03d}"
            image = cv2.imread(str(Path(images_root) / row["folder"] / row["filename"]))
            if image is None:
                raise FileNotFoundError(row["filename"])
            tiles.append(_tile(image, row, label, margin))
            records.append(
                {
                    "tile": label,
                    "sample_id": row["sample_id"],
                    "assigned": subset,
                    "face_score": row["face_score"],
                    "face_short_side": row["face_short_side"],
                    "correct": "",
                    "note": "",
                }
            )
        per_sheet = COLS * ROWS
        for s in range(0, len(tiles), per_sheet):
            chunk = tiles[s : s + per_sheet]
            blank = np.full_like(tiles[0], 255)
            chunk = chunk + [blank] * (per_sheet - len(chunk))
            sheet = np.vstack([np.hstack(chunk[r * COLS : (r + 1) * COLS]) for r in range(ROWS)])
            cv2.imwrite(str(out_dir / f"{split}_{subset}_{s // per_sheet + 1}.jpg"), sheet, [cv2.IMWRITE_JPEG_QUALITY, 88])
    table = pd.DataFrame(records)
    table.to_csv(out_dir / f"audit_{split}.csv", index=False)
    return table
