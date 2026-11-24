"""Mark or hide the target person in an image (numpy only)."""

from __future__ import annotations

import numpy as np


def _clip_box(box, h: int, w: int) -> tuple[int, int, int, int]:
    x1, y1, x2, y2 = (float(v) for v in box)
    x1, x2 = sorted((min(max(x1, 0), w), min(max(x2, 0), w)))
    y1, y2 = sorted((min(max(y1, 0), h), min(max(y2, 0), h)))
    return int(round(x1)), int(round(y1)), int(round(x2)), int(round(y2))


def draw_target_box(image: np.ndarray, box, color=(255, 0, 0), width: int | None = None) -> np.ndarray:
    """Copy of `image` (HxWx3 uint8) with a rectangle outline around `box` (x1, y1, x2, y2)."""
    out = image.copy()
    h, w = out.shape[:2]
    x1, y1, x2, y2 = _clip_box(box, h, w)
    t = width if width is not None else max(3, round(0.004 * max(h, w)))
    out[y1:min(y1 + t, y2), x1:x2] = color
    out[max(y2 - t, y1):y2, x1:x2] = color
    out[y1:y2, x1:min(x1 + t, x2)] = color
    out[y1:y2, max(x2 - t, x1):x2] = color
    return out


def mask_target(image: np.ndarray, box, value: int = 127) -> np.ndarray:
    """Copy of `image` with the target's box filled with a flat grey."""
    out = image.copy()
    x1, y1, x2, y2 = _clip_box(box, *out.shape[:2])
    out[y1:y2, x1:x2] = value
    return out
