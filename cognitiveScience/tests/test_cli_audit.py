from __future__ import annotations

from pathlib import Path

import numpy as np
import pytest

from ctxemo.audit import build_audit, check_image_files
from ctxemo.cli import main
from ctxemo.data.annotations import read_annotations, write_annotations


def test_audit_report(synthetic):
    df, root = synthetic
    text = build_audit(df, root, sample_images=10)
    for heading in ("## Split sizes", "## Annotators per person", "## Category frequency", "## Target boxes", "## Image files (spot check)"):
        assert heading in text
    assert "missing 0" in text and "image size mismatches (recorded vs real, (h, w)): 0" in text
    assert "train&val: 0, train&test: 0, val&test: 0" in text


def test_audit_detects_missing_and_wrong_size(synthetic):
    df, root = synthetic
    bad = df.copy()
    bad.loc[bad.split == "train", "img_h"] = 999
    (root / "ade20k" / "images" / "v1.png").unlink()
    res = check_image_files(bad, root, n=10)
    assert len(res["missing"]) == 1 and len(res["size_mismatch"]) == 1


def test_cli_end_to_end(synthetic, tmp_path, capsys):
    df, root = synthetic
    ann = tmp_path / "ann.parquet"
    write_annotations(df, ann)

    main(["audit", "--annotations", str(ann), "--images-root", str(root), "--out", str(tmp_path / "audit.md")])
    assert (tmp_path / "audit.md").read_text(encoding="utf-8").startswith("# Data audit")

    faces = tmp_path / "faces.parquet"
    # fabricate a faces table and assign subsets through the CLI
    import pandas as pd

    from ctxemo.io_table import write_table

    write_table(pd.DataFrame({"sample_id": ["a", "b", "c"], "face_score": [0.95, 0.6, np.nan], "face_short_side": [50.0, 20.0, np.nan]}), faces)
    main(["assign-subsets", "--faces", str(faces), "--out", str(tmp_path / "subsets.parquet")])
    assert "F1" in capsys.readouterr().out
    from ctxemo.io_table import read_table

    assert read_table(tmp_path / "subsets.parquet")["face_subset"].tolist() == ["F1", "F2", "F3"]

    main(["detect-pose", "--annotations", str(ann), "--images-root", str(root), "--split", "val", "--backend", "null", "--out", str(tmp_path / "pose.npz")])
    z = np.load(tmp_path / "pose.npz", allow_pickle=True)
    assert z["keypoints"].shape == (2, 33, 3)


def test_missing_yunet_model_is_reported(tmp_path):
    from ctxemo.preprocessing.face import YuNetFaceDetector

    with pytest.raises(FileNotFoundError):
        YuNetFaceDetector(tmp_path / "nope.onnx")
