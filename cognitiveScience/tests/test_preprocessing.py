from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from ctxemo.data.dataset import EmoticDataset
from ctxemo.preprocessing.face import (
    FaceDetection,
    NullFaceDetector,
    detect_faces_in_target,
    parse_yunet_output,
    run_face_detection,
)
from ctxemo.preprocessing.pose import NullPoseEstimator, normalize_keypoints, run_pose
from ctxemo.preprocessing.subsets import FaceSubsetParams, add_face_subsets, assign_face_subset, subset_proportions


class FakeDetector:
    """Returns the given faces in *crop* coordinates, whatever the input."""

    name = "fake"

    def __init__(self, faces):
        self.faces = faces
        self.seen_shapes = []

    def detect(self, image_rgb):
        self.seen_shapes.append(image_rgb.shape)
        return list(self.faces)


def test_yunet_parsing():
    row = np.zeros(15, dtype=np.float32)
    row[:4] = (10, 20, 30, 40)
    row[14] = 0.8
    faces = parse_yunet_output(np.stack([row]))
    assert faces[0].box == (10, 20, 40, 60) and faces[0].score == pytest.approx(0.8)
    assert parse_yunet_output(None) == []


def test_faces_are_mapped_back_and_filtered_by_target_box():
    image = np.zeros((200, 300, 3), dtype=np.uint8)
    bbox = (100, 50, 200, 190)  # target person
    margin = 0.1  # crop origin = (90, 36)
    det = FakeDetector(
        [
            FaceDetection(20, 10, 60, 50, 0.95),    # centre (40,30)+origin = (130,66)  -> inside
            FaceDetection(0, 0, 8, 8, 0.99),        # centre (4,4)+origin  = (94,40)   -> left of box (x<100) -> filtered
            FaceDetection(30, 12, 70, 52, 0.60),    # inside, lower score
        ]
    )
    faces, n_raw = detect_faces_in_target(det, image, bbox, margin)
    assert n_raw == 3 and len(faces) == 2
    assert faces[0].box == (110, 46, 150, 86) and faces[0].score == 0.95
    assert faces[1].score == 0.60
    assert det.seen_shapes[0][:2] == (168, 120)  # (140 + 2*14) x (100 + 2*10)


def test_tiny_target_is_skipped_and_null_detector_finds_nothing():
    image = np.zeros((50, 50, 3), dtype=np.uint8)
    det = FakeDetector([FaceDetection(0, 0, 3, 3, 0.9)])
    assert detect_faces_in_target(det, image, (10, 10, 12, 12), 0.0) == ([], 0)
    assert det.seen_shapes == []
    assert detect_faces_in_target(NullFaceDetector(), image, (0, 0, 40, 40)) == ([], 0)


def test_subset_assignment_thresholds():
    p = FaceSubsetParams(tau_hi=0.9, tau_lo=0.5, s_clear=32)
    score = [0.95, 0.95, 0.7, 0.4, np.nan, 0.9, 0.5]
    side = [40, 20, 80, 90, np.nan, 32, 10]
    assert assign_face_subset(score, side, p).tolist() == ["F1", "F2", "F2", "F3", "F3", "F1", "F2"]
    table = add_face_subsets(pd.DataFrame({"face_score": score, "face_short_side": side}), p)
    props = subset_proportions(table)
    assert props["n"].tolist() == [2, 3, 2]


def test_run_face_detection_on_dataset(synthetic):
    df, root = synthetic
    ds = EmoticDataset(df, root, split="val")
    # same crop-coordinate face for both persons; crop origins: person 0 -> (0, -4), person 1 -> (56, 2)
    det = FakeDetector([FaceDetection(15, 10, 45, 40, 0.97)])
    out = run_face_detection(ds, det, margin=0.1, log_every=0)
    assert out["sample_id"].tolist() == ds.rows["sample_id"].tolist()
    p0, p1 = out.iloc[0], out.iloc[1]
    assert p0["face_found"] and p0["face_score"] == pytest.approx(0.97)
    assert (p0["face_x1"], p0["face_y1"], p0["face_short_side"]) == (15, 6, 30)
    assert (p1["face_x1"], p1["face_y1"]) == (71, 12)
    assert set(out.columns) >= {"face_short_side", "n_raw_faces", "n_faces_in_box"}
    none = run_face_detection(ds, NullFaceDetector(), log_every=0)
    assert not none["face_found"].any() and none["face_score"].isna().all()
    assert add_face_subsets(none)["face_subset"].eq("F3").all()


def test_pose_helpers(synthetic):
    kp = np.array([[50.0, 60.0, 0.9], [200.0, 10.0, 0.1], [0.0, 0.0, 1.0]], dtype=np.float32)
    norm = normalize_keypoints(kp, (0, 0, 100, 200))
    assert norm[0].tolist() == pytest.approx([0.5, 0.3, 0.9])
    assert norm[1].tolist() == [0.0, 0.0, 0.0]  # invisible -> zeroed
    df, root = synthetic
    ds = EmoticDataset(df, root, split="val")
    ids, arr = run_pose(ds, NullPoseEstimator(), log_every=0)
    assert arr.shape == (2, 33, 3) and list(ids) == ds.rows["sample_id"].tolist()
