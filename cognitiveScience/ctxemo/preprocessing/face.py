"""Face detection restricted to the target person's box.

Protocol (evaluation_protocol.md, 2.1): one frozen detector is run on the target
person's bounding box (+ a small margin) at original image resolution; among the
detections whose centre lies inside the target box, the highest-confidence one is
kept. The detector runs with a LOW score threshold so the subset thresholds
(tau_hi / tau_lo / s_clear) can be tuned later on validation data without
re-running detection - raw scores are stored.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Protocol

import numpy as np
import pandas as pd

from ctxemo.data.crops import box_center, clip_bbox, crop_with_padding, expand_bbox, point_in_box

MIN_CROP_SIDE = 8  # crops smaller than this (px) are not passed to the detector


@dataclass(frozen=True)
class FaceDetection:
    x1: float
    y1: float
    x2: float
    y2: float
    score: float

    @property
    def box(self) -> tuple[float, float, float, float]:
        return (self.x1, self.y1, self.x2, self.y2)

    @property
    def short_side(self) -> float:
        return float(min(self.x2 - self.x1, self.y2 - self.y1))

    @property
    def center(self) -> tuple[float, float]:
        return box_center(self.box)

    def shifted(self, dx: float, dy: float) -> "FaceDetection":
        return FaceDetection(self.x1 + dx, self.y1 + dy, self.x2 + dx, self.y2 + dy, self.score)


class FaceDetector(Protocol):
    name: str

    def detect(self, image_rgb: np.ndarray) -> list[FaceDetection]:
        """Detect faces in an HxWx3 uint8 RGB image; boxes in that image's pixel coordinates."""


class NullFaceDetector:
    """Detects nothing - placeholder / test double."""

    name = "null"

    def detect(self, image_rgb: np.ndarray) -> list[FaceDetection]:
        return []


def parse_yunet_output(faces: np.ndarray | None) -> list[FaceDetection]:
    """YuNet rows: x, y, w, h, 5 x (landmark x, y), score  (15 values)."""
    if faces is None or len(faces) == 0:
        return []
    return [
        FaceDetection(float(r[0]), float(r[1]), float(r[0] + r[2]), float(r[1] + r[3]), float(r[14]))
        for r in np.asarray(faces)
    ]


class YuNetFaceDetector:
    """OpenCV YuNet (lightweight, CPU-friendly). Needs the ONNX model file, e.g.
    `face_detection_yunet_2023mar.onnx` from the OpenCV model zoo (opencv/opencv_zoo)."""

    def __init__(self, model_path: str | Path, score_threshold: float = 0.3, nms_threshold: float = 0.3, top_k: int = 50):
        import cv2

        if not Path(model_path).is_file():
            raise FileNotFoundError(f"YuNet model not found: {model_path}")
        self.name = f"yunet(th={score_threshold})"
        self._cv2 = cv2
        self._det = cv2.FaceDetectorYN.create(str(model_path), "", (320, 320), score_threshold, nms_threshold, top_k)

    def detect(self, image_rgb: np.ndarray) -> list[FaceDetection]:
        h, w = image_rgb.shape[:2]
        bgr = np.ascontiguousarray(image_rgb[..., ::-1])
        self._det.setInputSize((w, h))
        _, faces = self._det.detect(bgr)
        return parse_yunet_output(faces)


def detect_faces_in_target(
    detector: FaceDetector,
    image_rgb: np.ndarray,
    bbox,
    margin: float = 0.10,
) -> tuple[list[FaceDetection], int]:
    """Run the detector on the target box (+margin). Returns (kept detections sorted by
    descending score then size, number of raw detections before the 'centre inside target box' filter)."""
    h, w = image_rgb.shape[:2]
    target = clip_bbox(bbox, h, w)
    crop, (ox, oy) = crop_with_padding(image_rgb, expand_bbox(target, margin))
    if min(crop.shape[:2]) < MIN_CROP_SIDE:
        return [], 0
    mapped = [f.shifted(ox, oy) for f in detector.detect(crop)]
    inside = [f for f in mapped if point_in_box(f.center, target)]
    inside.sort(key=lambda f: (-f.score, -f.short_side))
    return inside, len(mapped)


FACE_COLUMNS = [
    "sample_id", "n_raw_faces", "n_faces_in_box", "face_found",
    "face_score", "face_x1", "face_y1", "face_x2", "face_y2", "face_short_side",
]


def face_row(sample_id: str, faces: list[FaceDetection], n_raw: int) -> dict:
    best = faces[0] if faces else None
    return {
        "sample_id": sample_id,
        "n_raw_faces": n_raw,
        "n_faces_in_box": len(faces),
        "face_found": best is not None,
        "face_score": best.score if best else np.nan,
        "face_x1": best.x1 if best else np.nan,
        "face_y1": best.y1 if best else np.nan,
        "face_x2": best.x2 if best else np.nan,
        "face_y2": best.y2 if best else np.nan,
        "face_short_side": best.short_side if best else np.nan,
    }


def run_face_detection(dataset, detector: FaceDetector, margin: float = 0.10, limit: int | None = None, log_every: int = 500) -> pd.DataFrame:
    """Detect the target's face for every row of an `EmoticDataset` (each image decoded once)."""
    rows: list[dict] = []
    done = 0
    for _, idxs in dataset.image_groups().items():
        image = dataset.load_image(idxs[0])
        for i in idxs:
            r = dataset.rows.iloc[i]
            faces, n_raw = detect_faces_in_target(detector, image, (r["x1"], r["y1"], r["x2"], r["y2"]), margin)
            rows.append(face_row(r["sample_id"], faces, n_raw))
            done += 1
            if log_every and done % log_every == 0:
                print(f"[faces] {done}/{len(dataset)}", flush=True)
        if limit is not None and done >= limit:
            break
    return pd.DataFrame(rows, columns=FACE_COLUMNS)
