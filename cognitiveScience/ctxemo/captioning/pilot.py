"""Pilot sample, caption-file reading, leakage-rate report and manual-audit sheet (protocol section 6)."""

from __future__ import annotations

import json
import re
from pathlib import Path

import numpy as np
import pandas as pd

from ctxemo.captioning.lexicon import EmotionLexicon

SAMPLE_COLUMNS = ["sample_id", "image_id", "folder", "filename", "img_h", "img_w", "x1", "y1", "x2", "y2"]

# Phrases that show the VLM described the marking instead of the scene.
ARTEFACT_PATTERN = re.compile(r"\b(red (?:rectangle|box|square|frame|outline)|grey (?:rectangle|box|square)|"
                              r"gray (?:rectangle|box|square)|covered|blocked out|obscured)\b", re.IGNORECASE)
# Hedging words: a rough proxy for guessing / hallucination, to be read next to the manual audit.
SPECULATION_PATTERN = re.compile(r"\b(appears?|appearing|seems?|seemingly|possibly|perhaps|probably|likely|might|"
                                 r"may be|maybe|looks like|could be)\b", re.IGNORECASE)




def select_pilot_sample(annotations: pd.DataFrame, split: str = "val", n: int = 100, seed: int = 0) -> pd.DataFrame:
    """`n` random persons of `split`, at most one per image, reproducible from `seed`."""
    rows = annotations[annotations["split"] == split]
    one_per_image = rows.sample(frac=1.0, random_state=seed).drop_duplicates("image_id")
    if len(one_per_image) < n:
        raise ValueError(f"only {len(one_per_image)} images in split {split!r}, need {n}")
    pick = one_per_image.iloc[:n]
    return pick[SAMPLE_COLUMNS].sort_values("sample_id").reset_index(drop=True)


def read_captions(path: str | Path) -> pd.DataFrame:
    """Caption JSONL (one record per sample and variant) as a DataFrame."""
    with open(path, encoding="utf-8") as f:
        recs = [json.loads(line) for line in f if line.strip()]
    return pd.DataFrame(recs)


def leakage_report(captions: pd.DataFrame, core: EmotionLexicon, strict: EmotionLexicon | None = None) -> pd.DataFrame:
    """Per variant: n, share of captions with a lexicon hit before / after masking, artefact and length stats.

    `core` is the built-in lexicon; `strict` (optional) adds NRC EmoLex. "after" is the hit rate left once
    `core` has masked its own hits, so for `core` it is 0 by construction; for `strict` it is the share that
    `core` masking still leaves flagged by the stricter list.
    """
    rows = []
    for variant, g in captions.groupby("variant"):
        text = g["caption"].fillna("").astype(str)
        row = {
            "variant": variant,
            "n": len(g),
            "empty_share": float((text.str.strip() == "").mean()),
            "core_hit_before": float(text.map(core.has_hit).mean()),
            "core_hit_after": float(text.map(lambda t: core.has_hit(core.mask(t))).mean()),
            "artefact_share": float(text.map(lambda t: bool(ARTEFACT_PATTERN.search(t))).mean()),
            "speculation_share": float(text.map(lambda t: bool(SPECULATION_PATTERN.search(t))).mean()),
            "truncated_share": float(g["truncated"].fillna(False).astype(bool).mean()) if "truncated" in g else float("nan"),
            "mean_words": float(text.str.split().str.len().mean()),
        }
        if strict is not None:
            row["strict_hit_before"] = float(text.map(strict.has_hit).mean())
            row["strict_hit_after"] = float(text.map(lambda t: strict.has_hit(core.mask(t))).mean())
        rows.append(row)
    return pd.DataFrame(rows)


def audit_sheet(captions: pd.DataFrame, n: int = 100, seed: int = 0, variant: str = "target") -> pd.DataFrame:
    """Sheet for the authors' manual rating: emotion/expression mentioned (y/n), hallucination (y/n), usefulness (1-3)."""
    g = captions[captions["variant"] == variant]
    g = g.sample(n=min(n, len(g)), random_state=seed).sort_values("sample_id")
    out = g[["sample_id", "variant", "caption"]].copy()
    out["mentions_emotion_or_expression"] = ""
    out["hallucination"] = ""
    out["usefulness_1to3"] = ""
    out["rater"] = ""
    return out.reset_index(drop=True)


def audit_rates(sheet: pd.DataFrame) -> dict[str, float]:
    """Rates from a filled-in sheet (y/n columns, usefulness 1-3). Unrated rows are ignored."""
    done = sheet[sheet["mentions_emotion_or_expression"].astype(str).str.strip() != ""]

    def yes(col: str) -> float:
        return float((done[col].astype(str).str.strip().str.lower().str[:1] == "y").mean())

    return {
        "n_rated": len(done),
        "mentions_emotion_or_expression": yes("mentions_emotion_or_expression"),
        "hallucination": yes("hallucination"),
        "mean_usefulness": float(pd.to_numeric(done["usefulness_1to3"], errors="coerce").mean()),
    }
