"""Data audit: facts about the downloaded data that the evaluation protocol depends on.

Produces a markdown report (`data_audit.md`) covering split sizes, annotator counts,
label ranges, category frequencies, box statistics, split overlap and a spot-check of
image files. Run it as soon as the annotations table exists:

    python -m ctxemo audit --annotations cache/emotic_annotations.parquet \
        --images-root <path to emotic images> --out data_audit.md
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from ctxemo.data.annotations import SPLITS, validate_annotations
from ctxemo.data.categories import EMOTIC_CATEGORIES
from ctxemo.data.dataset import ImageResolver


def md_table(df: pd.DataFrame, index: bool = True) -> str:
    frame = df.reset_index() if index else df
    cols = [str(c) for c in frame.columns]
    lines = ["| " + " | ".join(cols) + " |", "|" + "|".join("---" for _ in cols) + "|"]
    for _, row in frame.iterrows():
        cells = [f"{v:.3f}" if isinstance(v, (float, np.floating)) else str(v) for v in row]
        lines.append("| " + " | ".join(cells) + " |")
    return "\n".join(lines)


def _split_order(df: pd.DataFrame) -> list[str]:
    return [s for s in SPLITS if s in set(df["split"])]


def check_image_files(df: pd.DataFrame, images_root, n: int = 300, seed: int = 0) -> dict:
    """Spot-check that image files exist and match the recorded image size."""
    from PIL import Image

    images = df.drop_duplicates("image_id")
    sample = images.sample(min(n, len(images)), random_state=seed)
    resolver = ImageResolver(images_root)
    missing, size_mismatch, checked = [], [], 0
    for _, r in sample.iterrows():
        try:
            path = resolver.resolve(r["folder"], r["filename"])
        except FileNotFoundError:
            missing.append(r["image_id"])
            continue
        checked += 1
        if r["img_h"] > 0 and r["img_w"] > 0:
            with Image.open(path) as im:
                w, h = im.size
            if (h, w) != (int(r["img_h"]), int(r["img_w"])):
                size_mismatch.append((r["image_id"], (int(r["img_h"]), int(r["img_w"])), (h, w)))
    return {"sampled": len(sample), "found": checked, "missing": missing, "size_mismatch": size_mismatch}


def build_audit(df: pd.DataFrame, images_root=None, sample_images: int = 300) -> str:
    out: list[str] = ["# Data audit - EMOTIC", ""]
    splits = _split_order(df)

    # sizes
    size = pd.DataFrame(
        {
            "images": [df[df.split == s]["image_id"].nunique() for s in splits],
            "persons": [int((df.split == s).sum()) for s in splits],
        },
        index=splits,
    )
    size["persons/image"] = size["persons"] / size["images"]
    out += ["## Split sizes", md_table(size), ""]

    # overlap
    ids = {s: set(df[df.split == s]["image_id"]) for s in splits}
    overlap = {f"{a}&{b}": len(ids[a] & ids[b]) for i, a in enumerate(splits) for b in splits[i + 1 :]}
    out += ["## Image overlap between splits (must be 0)", ", ".join(f"{k}: {v}" for k, v in overlap.items()) or "n/a", ""]

    # annotators / label source
    ann = df.groupby(["split", "n_annotators"]).size().unstack(fill_value=0).reindex(splits)
    src = df.groupby(["split", "label_source"]).size().unstack(fill_value=0).reindex(splits)
    out += [
        "## Annotators per person (0 = unknown)",
        md_table(ann),
        "",
        "## Label source",
        md_table(src),
        "",
        "> Protocol check: multi-annotator ambiguity strata (B-ann) need val/test persons with >= 2 annotators.",
        "",
    ]

    # VAD
    vad_rows = []
    for s in splits:
        for col in ("valence", "arousal", "dominance"):
            v = df[df.split == s][col].dropna()
            vad_rows.append({"split": s, "dim": col, "n": len(v), "min": v.min(), "max": v.max(), "mean": v.mean(), "std": v.std()})
    out += ["## Continuous labels (VAD)", md_table(pd.DataFrame(vad_rows), index=False), ""]

    # categories
    counts = pd.DataFrame(
        {s: [int(sum(c in cats for cats in df[df.split == s]["categories"])) for c in EMOTIC_CATEGORIES] for s in splits},
        index=list(EMOTIC_CATEGORIES),
    )
    out += ["## Category frequency (persons with the category)", md_table(counts), ""]
    if "test" in counts:
        rare = counts.index[counts["test"] < 50].tolist()
        out += [f"Categories with < 50 test positives (excluded from calibration averages, protocol N_min): {rare or 'none'}", ""]

    # boxes
    w, h = df["x2"] - df["x1"], df["y2"] - df["y1"]
    known = df["img_h"] > 0
    frac = (w * h)[known] / (df["img_h"] * df["img_w"])[known]
    box = pd.DataFrame(
        {
            "short side px (median)": [float(np.median(np.minimum(w, h)))],
            "short side < 32px": [float((np.minimum(w, h) < 32).mean())],
            "area fraction (median)": [float(frac.median()) if len(frac) else float("nan")],
        }
    )
    out += ["## Target boxes", md_table(box, index=False), ""]

    # attributes
    for col in ("gender", "age", "source_db"):
        vc = df[col].value_counts().head(12)
        out += [f"## {col}", md_table(vc.rename("n").to_frame()), ""]

    # validation
    issues = validate_annotations(df)
    out += ["## Table validation", *(f"- {i}" for i in issues), ""] if issues else ["## Table validation", "No issues found.", ""]

    # files
    if images_root is not None:
        res = check_image_files(df, images_root, sample_images)
        out += [
            "## Image files (spot check)",
            f"- sampled {res['sampled']} images, found {res['found']}, missing {len(res['missing'])}",
            f"- image size mismatches (recorded vs real, (h, w)): {len(res['size_mismatch'])}",
        ]
        out += [f"  - {m}" for m in res["missing"][:10]]
        out += [f"  - {m}" for m in res["size_mismatch"][:10]]
        out += [""]

    out += [
        "## Still to verify manually",
        "- Which EMOTIC version this is (PAMI expected) and its licence / access terms.",
        "- Exact annotation file and its field layout (`python -m ctxemo inspect-mat`).",
        "- Whether VAD scale is 1-10 and whether val/test persons really have several annotators.",
    ]
    return "\n".join(out)
