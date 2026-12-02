"""Feature dataset and loader for precomputed embeddings."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import numpy as np
import torch
from torch.utils.data import Dataset


class FeatureDataset(Dataset):
    """PyTorch Dataset wrapping precomputed multimodal feature arrays.

    Expects either a path to an .npz file or a dict of numpy arrays with keys:
    - 'face_emb': (N, 768)
    - 'text_emb': (N, 768)
    - 'scene_emb': (N, 512)
    - 'categories': (N, 26) binary multi-hot
    - 'vad': (N, 3) continuous VAD
    - 'split': (N,) string array ('train', 'val', 'test')
    - 'sample_id': (N,) string array
    - 'has_face': optional (N,) bool/int
    - 'has_text': optional (N,) bool/int
    - 'has_scene': optional (N,) bool/int
    """

    def __init__(
        self,
        data_source: str | Path | dict[str, np.ndarray],
        split: str | None = None,
    ) -> None:
        if isinstance(data_source, (str, Path)):
            raw = np.load(data_source, allow_pickle=True)
            self.data = {k: raw[k] for k in raw.files}
        else:
            self.data = data_source

        # Filter by split if requested
        if split is not None and "split" in self.data:
            mask = np.asarray(self.data["split"]) == split
            self.data = {k: v[mask] if isinstance(v, np.ndarray) and len(v) == len(mask) else v for k, v in self.data.items()}

        self.length = len(self.data["categories"]) if "categories" in self.data else len(self.data["face_emb"])

    def __len__(self) -> int:
        return self.length

    def __getitem__(self, idx: int) -> dict[str, Any]:
        item: dict[str, Any] = {}

        for key in ["face_emb", "text_emb", "scene_emb", "categories", "vad"]:
            if key in self.data:
                item[key] = torch.tensor(self.data[key][idx], dtype=torch.float32)

        for mask_key in ["has_face", "has_text", "has_scene"]:
            if mask_key in self.data:
                item[mask_key] = torch.tensor(self.data[mask_key][idx], dtype=torch.bool)
            else:
                item[mask_key] = torch.tensor(True, dtype=torch.bool)

        if "sample_id" in self.data:
            item["sample_id"] = str(self.data["sample_id"][idx])

        return item
