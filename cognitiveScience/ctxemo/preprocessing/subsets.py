"""Evaluation subsets from the evaluation protocol (section 2.1, partition A).

F1 face-clear     : face score >= tau_hi AND shorter side >= s_clear px
F2 face-degraded  : face score >= tau_lo but not F1
F3 no usable face : everything else (no detection >= tau_lo inside the target box)

The thresholds are defaults from the protocol draft; they must be finalised on the
VALIDATION split (and a manual audit) before the protocol freeze. Because detection
scores are stored, re-assigning subsets with new thresholds is instant.
"""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from pathlib import Path

import numpy as np
import pandas as pd

FACE_SUBSETS = ("F1", "F2", "F3")


@dataclass(frozen=True)
class FaceSubsetParams:
    tau_hi: float = 0.88  # chosen on the val audit, evaluation_protocol.md section 9
    tau_lo: float = 0.5
    s_clear: float = 32.0
    margin: float = 0.10  # box margin used when running the detector (kept here for the record)

    def to_json(self, path: str | Path) -> None:
        Path(path).write_text(json.dumps(asdict(self), indent=2), encoding="utf-8")


def assign_face_subset(face_score, face_short_side, params: FaceSubsetParams | None = None) -> np.ndarray:
    """Vectorised F1/F2/F3 assignment. NaN score or side (no face found) -> F3."""
    params = params or FaceSubsetParams()
    score = np.asarray(face_score, dtype=float)
    side = np.asarray(face_short_side, dtype=float)
    found = ~np.isnan(score)
    with np.errstate(invalid="ignore"):
        f1 = found & (score >= params.tau_hi) & (side >= params.s_clear)
        f2 = found & (score >= params.tau_lo) & ~f1
    return np.where(f1, "F1", np.where(f2, "F2", "F3"))


def add_face_subsets(faces: pd.DataFrame, params: FaceSubsetParams | None = None) -> pd.DataFrame:
    out = faces.copy()
    out["face_subset"] = assign_face_subset(out["face_score"], out["face_short_side"], params)
    return out


def subset_proportions(df: pd.DataFrame, column: str = "face_subset") -> pd.DataFrame:
    counts = df[column].value_counts().reindex(FACE_SUBSETS, fill_value=0)
    return pd.DataFrame({"n": counts, "fraction": counts / max(len(df), 1)})
