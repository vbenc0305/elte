"""Resumable captioning loop. The captioner is any object with `caption(image_rgb, prompt) -> str`."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Callable, Protocol

import numpy as np
import pandas as pd

from ctxemo.captioning.images import draw_target_box, mask_target
from ctxemo.captioning.prompt import GENERATION, PROMPTS, TARGET_MARK


class Captioner(Protocol):
    def caption(self, image_rgb: np.ndarray, prompt: str) -> str: ...


def clean_caption(raw: str) -> tuple[str, bool]:
    """Strip the text and cut a sentence that was cut off by the token limit.

    Returns (caption, truncated). If the text does not end in . ! or ?, everything after the last sentence end is
    dropped; if there is no sentence end at all, the text is kept as it is (and flagged truncated).
    """
    text = raw.strip()
    if not text or text[-1] in ".!?":
        return text, False
    cut = max(text.rfind("."), text.rfind("!"), text.rfind("?"))
    return (text[: cut + 1] if cut >= 0 else text), True


def prepare_image(image: np.ndarray, box, variant: str) -> np.ndarray:
    """The image the VLM sees: red box around the target ("target") or target hidden ("person_blind")."""
    if variant == "target":
        return draw_target_box(image, box, color=tuple(TARGET_MARK["box_color_rgb"]))
    if variant == "person_blind":
        return mask_target(image, box, value=TARGET_MARK["blind_fill"])
    raise ValueError(f"unknown variant {variant!r}")


def run_captioning(
    sample: pd.DataFrame,
    load_image: Callable[[str, str], np.ndarray],
    captioner: Captioner,
    out_path: str | Path,
    model_id: str,
    setup_hash: str,
    variants: tuple[str, ...] = ("target", "person_blind"),
    log_every: int = 10,
) -> int:
    """Append one JSON line per (sample, variant) to `out_path`; pairs already in the file are skipped.

    Returns the number of captions written in this call. Safe to restart after a Colab disconnect.
    """
    out_path = Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    done: set[tuple[str, str]] = set()
    if out_path.exists():
        with open(out_path, encoding="utf-8") as f:
            for line in f:
                if line.strip():
                    r = json.loads(line)
                    done.add((r["sample_id"], r["variant"]))
    written = 0
    with open(out_path, "a", encoding="utf-8") as f:
        for i, row in enumerate(sample.itertuples(index=False)):
            todo = [v for v in variants if (row.sample_id, v) not in done]
            if not todo:
                continue
            image = load_image(row.folder, row.filename)
            for v in todo:
                raw = captioner.caption(prepare_image(image, (row.x1, row.y1, row.x2, row.y2), v), PROMPTS[v])
                text, truncated = clean_caption(raw)
                rec = {"sample_id": row.sample_id, "variant": v, "caption": text, "caption_raw": raw.strip(),
                       "truncated": truncated, "model_id": model_id, "setup_hash": setup_hash,
                       "max_new_tokens": GENERATION["max_new_tokens"]}
                f.write(json.dumps(rec, ensure_ascii=False) + "\n")
                f.flush()
                written += 1
            if log_every and (i + 1) % log_every == 0:
                print(f"{i + 1}/{len(sample)} images captioned", flush=True)
    return written
