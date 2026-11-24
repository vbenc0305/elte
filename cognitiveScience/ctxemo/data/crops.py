"""Bounding-box and crop utilities (pure numpy, boxes are x1, y1, x2, y2 in pixels)."""

from __future__ import annotations

import numpy as np

Box = tuple[float, float, float, float]


def clip_bbox(box, height: int, width: int) -> Box:
    x1, y1, x2, y2 = (float(v) for v in box)
    x1 = min(max(x1, 0.0), float(width))
    x2 = min(max(x2, 0.0), float(width))
    y1 = min(max(y1, 0.0), float(height))
    y2 = min(max(y2, 0.0), float(height))
    return (x1, y1, x2, y2)


def expand_bbox(box, frac: float) -> Box:
    """Grow a box by `frac` of its width/height on every side (no clipping)."""
    x1, y1, x2, y2 = (float(v) for v in box)
    dx, dy = frac * (x2 - x1), frac * (y2 - y1)
    return (x1 - dx, y1 - dy, x2 + dx, y2 + dy)


def box_area(box) -> float:
    x1, y1, x2, y2 = box
    return max(0.0, float(x2) - float(x1)) * max(0.0, float(y2) - float(y1))


def box_center(box) -> tuple[float, float]:
    x1, y1, x2, y2 = box
    return ((float(x1) + float(x2)) / 2.0, (float(y1) + float(y2)) / 2.0)


def point_in_box(point, box) -> bool:
    px, py = point
    x1, y1, x2, y2 = box
    return bool(x1 <= px <= x2 and y1 <= py <= y2)


def crop_with_padding(image: np.ndarray, box) -> tuple[np.ndarray, tuple[int, int]]:
    """Crop `box` from an HxW(xC) image; regions outside the image are zero-padded.

    Returns (crop, (origin_x, origin_y)) so detections in crop coordinates can be
    mapped back to image coordinates by adding the origin.
    """
    x1, y1, x2, y2 = (int(round(float(v))) for v in box)
    x2 = max(x2, x1 + 1)
    y2 = max(y2, y1 + 1)
    h, w = image.shape[:2]
    out = np.zeros((y2 - y1, x2 - x1) + image.shape[2:], dtype=image.dtype)
    sx1, sy1 = max(x1, 0), max(y1, 0)
    sx2, sy2 = min(x2, w), min(y2, h)
    if sx2 > sx1 and sy2 > sy1:
        out[sy1 - y1 : sy2 - y1, sx1 - x1 : sx2 - x1] = image[sy1:sy2, sx1:sx2]
    return out, (x1, y1)


def target_mask(height: int, width: int, box) -> np.ndarray:
    """uint8 mask (H, W) with 1 inside the target-person box - tells the model whom a label refers to."""
    mask = np.zeros((height, width), dtype=np.uint8)
    x1, y1, x2, y2 = clip_bbox(box, height, width)
    mask[int(round(y1)) : int(round(y2)), int(round(x1)) : int(round(x2))] = 1
    return mask
