"""Annotator-count-matched labels and annotator-disagreement scores (evaluation protocol 1.2, 2.2).

EMOTIC val/test "combined" categories are the union over annotators, so their prevalence depends on how
many annotators a person has (val mostly 5, test mostly 3). For every val/test person with >= k annotators
we draw a fixed random subset of k annotators (seeded per person, so it does not depend on row order) and
store the union of their categories plus two disagreement scores computed on the same subset:

    d_cat  mean pairwise Jaccard distance between the k category sets
    d_vad  mean over (valence, arousal, dominance) of the std of the k values (population std)
"""

from __future__ import annotations

import json
import zlib
from itertools import combinations

import numpy as np
import pandas as pd

VAD = ("valence", "arousal", "dominance")


def jaccard_distance(a: set, b: set) -> float:
    union = a | b
    return 0.0 if not union else 1.0 - len(a & b) / len(union)


def _person_rng(sample_id: str, seed: int) -> np.random.Generator:
    return np.random.default_rng([seed, zlib.crc32(sample_id.encode("utf-8"))])


def build_matched(df: pd.DataFrame, k: int = 3, seed: int = 0) -> pd.DataFrame:
    """One row per val/test person with >= k annotators."""
    rows = []
    for r in df[df["split"].isin(["val", "test"])].itertuples(index=False):
        annotators = r.annotators
        n = len(annotators)
        if n < k:
            continue
        idx = sorted(_person_rng(r.sample_id, seed).choice(n, size=k, replace=False).tolist())
        picked = [annotators[i] for i in idx]
        sets = [set(a["categories"]) for a in picked]
        d_cat = float(np.mean([jaccard_distance(x, y) for x, y in combinations(sets, 2)]))
        d_vad = float(np.mean([np.std([a[d] for a in picked]) for d in VAD]))
        rows.append(
            {
                "sample_id": r.sample_id,
                "split": r.split,
                "image_id": r.image_id,
                "n_annotators": n,
                "subset_idx": json.dumps(idx),
                "matched_categories": json.dumps(sorted(set().union(*sets))),
                "d_cat": d_cat,
                "d_vad": d_vad,
            }
        )
    return pd.DataFrame(rows)


def shared_images(df: pd.DataFrame, a: str = "train", b: str = "val") -> list[str]:
    return sorted(set(df.loc[df["split"] == a, "image_id"]) & set(df.loc[df["split"] == b, "image_id"]))
