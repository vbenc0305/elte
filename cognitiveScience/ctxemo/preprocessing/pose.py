"""Body pose for the target person.

Output convention: an array (K, 3) of (x, y, visibility) in IMAGE pixel coordinates;
rows without a detection are all zeros. `normalize_keypoints` converts to target-box
relative coordinates for the keypoint encoder.

The MediaPipe backend uses the legacy `mediapipe.solutions.pose` API and could NOT be
tested in this environment (no mediapipe wheel for the local Python). Treat it as a
starting point and validate it on a handful of images before use.
"""

from __future__ import annotations

from typing import Protocol

import numpy as np
import pandas as pd

from ctxemo.data.crops import clip_bbox, crop_with_padding, expand_bbox

MEDIAPIPE_NUM_KEYPOINTS = 33


class PoseEstimator(Protocol):
    name: str
    num_keypoints: int

    def estimate(self, image_rgb: np.ndarray, bbox) -> np.ndarray:
        """(K, 3) array of x, y, visibility in image coordinates (zeros if no person found)."""


class NullPoseEstimator:
    name = "null"

    def __init__(self, num_keypoints: int = MEDIAPIPE_NUM_KEYPOINTS):
        self.num_keypoints = num_keypoints

    def estimate(self, image_rgb: np.ndarray, bbox) -> np.ndarray:
        return np.zeros((self.num_keypoints, 3), dtype=np.float32)


class MediaPipePoseEstimator:
    name = "mediapipe-pose"
    num_keypoints = MEDIAPIPE_NUM_KEYPOINTS

    def __init__(self, margin: float = 0.15, model_complexity: int = 1, min_detection_confidence: float = 0.3):
        try:
            import mediapipe as mp
        except ImportError as exc:  # pragma: no cover - depends on environment
            raise ImportError("mediapipe is not installed (pip install mediapipe, Python 3.10-3.12 recommended)") from exc
        if not hasattr(mp, "solutions"):  # pragma: no cover
            raise RuntimeError("This mediapipe version has no legacy `solutions` API; pin an older mediapipe or adapt this class.")
        self.margin = margin
        self._pose = mp.solutions.pose.Pose(
            static_image_mode=True, model_complexity=model_complexity, min_detection_confidence=min_detection_confidence
        )

    def estimate(self, image_rgb: np.ndarray, bbox) -> np.ndarray:  # pragma: no cover - needs mediapipe
        h, w = image_rgb.shape[:2]
        box = expand_bbox(clip_bbox(bbox, h, w), self.margin)
        crop, (ox, oy) = crop_with_padding(image_rgb, box)
        result = self._pose.process(np.ascontiguousarray(crop))
        out = np.zeros((self.num_keypoints, 3), dtype=np.float32)
        if result.pose_landmarks is None:
            return out
        ch, cw = crop.shape[:2]
        for k, lm in enumerate(result.pose_landmarks.landmark):
            out[k] = (lm.x * cw + ox, lm.y * ch + oy, lm.visibility)
        return out


def normalize_keypoints(keypoints: np.ndarray, bbox, visibility_threshold: float = 0.3) -> np.ndarray:
    """Express (x, y) relative to the target box ([0,1] inside the box); keypoints below the
    visibility threshold (or missing) are zeroed. Returns (K, 3) float32."""
    x1, y1, x2, y2 = (float(v) for v in bbox)
    w, h = max(x2 - x1, 1e-6), max(y2 - y1, 1e-6)
    kp = np.asarray(keypoints, dtype=np.float32).copy()
    kp[:, 0] = (kp[:, 0] - x1) / w
    kp[:, 1] = (kp[:, 1] - y1) / h
    kp[kp[:, 2] < visibility_threshold] = 0.0
    return kp


def run_pose(dataset, estimator: PoseEstimator, limit: int | None = None, log_every: int = 500) -> tuple[pd.Index, np.ndarray]:
    """Estimate pose for every row; returns (sample_ids, array (N, K, 3))."""
    ids: list[str] = []
    arrays: list[np.ndarray] = []
    done = 0
    for _, idxs in dataset.image_groups().items():
        image = dataset.load_image(idxs[0])
        for i in idxs:
            r = dataset.rows.iloc[i]
            arrays.append(estimator.estimate(image, (r["x1"], r["y1"], r["x2"], r["y2"])))
            ids.append(r["sample_id"])
            done += 1
            if log_every and done % log_every == 0:
                print(f"[pose] {done}/{len(dataset)}", flush=True)
        if limit is not None and done >= limit:
            break
    stacked = np.stack(arrays) if arrays else np.zeros((0, estimator.num_keypoints, 3), np.float32)
    return pd.Index(ids), stacked
