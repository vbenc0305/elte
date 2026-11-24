"""Map-style EMOTIC dataset (works as a torch `Dataset` without importing torch).

Each item is a dict of numpy arrays - the *target person* (box + crop), the *scene*
(full image), the labels (26-way multi-hot + VAD) and the boxes of the other annotated
persons in the same image. Detectors, encoders and transforms plug in downstream.
"""

from __future__ import annotations

from collections import defaultdict
from pathlib import Path
from typing import Any, Callable

import numpy as np
import pandas as pd
from PIL import Image

from ctxemo.data.annotations import read_annotations
from ctxemo.data.categories import NUM_CATEGORIES, encode_categories
from ctxemo.data.crops import clip_bbox, crop_with_padding, expand_bbox


class ImageResolver:
    """Find an image file from (folder, filename) without assuming the exact folder layout.

    Tries `root/folder/filename`, then `root/<folder-without-leading-parts>/filename`
    variants, and finally falls back to a one-off index of every image below `root`
    keyed by file name (only used if the direct candidates fail).
    """

    _EXTS = {".jpg", ".jpeg", ".png", ".bmp"}

    def __init__(self, root: str | Path):
        self.root = Path(root)
        self._basename_index: dict[str, Path] | None = None

    def _index(self) -> dict[str, Path]:
        if self._basename_index is None:
            self._basename_index = {
                p.name: p for p in self.root.rglob("*") if p.suffix.lower() in self._EXTS
            }
        return self._basename_index

    def resolve(self, folder: str, filename: str) -> Path:
        folder = folder.replace("\\", "/").strip("/")
        candidates = [self.root / folder / filename, self.root / filename]
        parts = folder.split("/")
        candidates += [self.root.joinpath(*parts[i:], filename) for i in range(1, len(parts))]
        for c in candidates:
            if c.is_file():
                return c
        found = self._index().get(filename)
        if found is None:
            raise FileNotFoundError(f"EMOTIC image not found: folder={folder!r} filename={filename!r} under {self.root}")
        return found


def load_image_rgb(path: str | Path) -> np.ndarray:
    """Load any image as HxWx3 uint8 RGB (EMOTIC contains grayscale/palette images)."""
    with Image.open(path) as im:
        return np.asarray(im.convert("RGB"))


class EmoticDataset:
    def __init__(
        self,
        annotations: pd.DataFrame | str | Path,
        images_root: str | Path,
        split: str | None = None,
        load_images: bool = True,
        crop_margin: float = 0.0,
        transform: Callable[[dict], dict] | None = None,
    ):
        df = read_annotations(annotations) if isinstance(annotations, (str, Path)) else annotations
        self._all = df
        if split is not None:
            df = df[df["split"] == split]
            if df.empty:
                raise ValueError(f"No rows for split {split!r}")
        self.rows = df.reset_index(drop=True)
        self.split = split
        self.load_images = load_images
        self.crop_margin = crop_margin
        self.transform = transform
        self.resolver = ImageResolver(images_root)
        self._by_image: dict[str, list[int]] = defaultdict(list)
        for i, image_id in enumerate(self._all["image_id"].to_numpy()):
            self._by_image[image_id].append(i)
        self._all_boxes = self._all[["x1", "y1", "x2", "y2"]].to_numpy(dtype=np.float32)
        self._all_sample_ids = self._all["sample_id"].to_numpy()
        self._cache: tuple[str, np.ndarray] | None = None  # last decoded image

    def __len__(self) -> int:
        return len(self.rows)

    # -- images -----------------------------------------------------------------
    def image_path(self, i: int) -> Path:
        row = self.rows.iloc[i]
        return self.resolver.resolve(row["folder"], row["filename"])

    def load_image(self, i: int) -> np.ndarray:
        """Decoded image for row i; consecutive rows of the same image reuse one decode."""
        image_id = self.rows.at[i, "image_id"]
        if self._cache is not None and self._cache[0] == image_id:
            return self._cache[1]
        image = load_image_rgb(self.image_path(i))
        self._cache = (image_id, image)
        return image

    def image_groups(self) -> dict[str, list[int]]:
        """image_id -> row indices (of this dataset's split) - iterate this to decode each image once."""
        groups: dict[str, list[int]] = defaultdict(list)
        for i, image_id in enumerate(self.rows["image_id"].to_numpy()):
            groups[image_id].append(i)
        return dict(groups)

    # -- labels -----------------------------------------------------------------
    def labels(self, i: int) -> np.ndarray:
        return encode_categories(self.rows.at[i, "categories"])

    def vad(self, i: int) -> np.ndarray:
        r = self.rows.iloc[i]
        return np.array([r["valence"], r["arousal"], r["dominance"]], dtype=np.float32)

    def other_boxes(self, i: int) -> np.ndarray:
        """Boxes of the other annotated persons in the same image, shape (M, 4)."""
        row = self.rows.iloc[i]
        sid = row["sample_id"]
        idx = [j for j in self._by_image[row["image_id"]] if self._all_sample_ids[j] != sid]
        return self._all_boxes[idx].reshape(-1, 4)

    def label_matrix(self) -> np.ndarray:
        """(N, 26) multi-hot matrix of all rows - handy for statistics and class weights."""
        return np.stack([encode_categories(c) for c in self.rows["categories"]]) if len(self) else np.zeros((0, NUM_CATEGORIES), np.float32)

    # -- items ------------------------------------------------------------------
    def __getitem__(self, i: int) -> dict[str, Any]:
        row = self.rows.iloc[i]
        item: dict[str, Any] = {
            "index": i,
            "sample_id": row["sample_id"],
            "image_id": row["image_id"],
            "split": row["split"],
            "labels": self.labels(i),
            "vad": self.vad(i),
            "n_annotators": int(row["n_annotators"]),
            "other_boxes": self.other_boxes(i),
        }
        box = (row["x1"], row["y1"], row["x2"], row["y2"])
        if self.load_images:
            image = self.load_image(i)
            h, w = image.shape[:2]
            item["bbox"] = np.array(clip_bbox(box, h, w), dtype=np.float32)
            crop, _ = crop_with_padding(image, expand_bbox(item["bbox"], self.crop_margin))
            item["image"] = image
            item["target_crop"] = crop
        else:
            item["bbox"] = np.array(box, dtype=np.float32)
        return self.transform(item) if self.transform else item
