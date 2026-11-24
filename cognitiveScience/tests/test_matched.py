import json
import pandas as pd
from ctxemo.data.matched import build_matched, jaccard_distance, shared_images


def _row(sid, split, image, annots):
    return {"sample_id": sid, "split": split, "image_id": image, "annotators": annots}


def _a(cats, v=5, a=5, d=5):
    return {"categories": cats, "valence": v, "arousal": a, "dominance": d}


def test_jaccard():
    assert jaccard_distance(set(), set()) == 0.0
    assert jaccard_distance({"a"}, {"b"}) == 1.0
    assert jaccard_distance({"a", "b"}, {"b", "c"}) == 1 - 1 / 3


def test_build_matched_subset_union_and_scores():
    five = [_a(["x"], v=1), _a(["y"], v=3), _a(["z"], v=5), _a(["x", "w"], v=7), _a(["y"], v=9)]
    df = pd.DataFrame(
        [
            _row("val/1", "val", "i1", five),
            _row("test/2", "test", "i2", five[:2]),   # only 2 annotators -> skipped
            _row("train/3", "train", "i3", five[:1]),  # train -> skipped
            _row("test/4", "test", "i4", five[:3]),   # exactly 3 -> all used
        ]
    )
    out = build_matched(df, k=3, seed=0).set_index("sample_id")
    assert set(out.index) == {"val/1", "test/4"}
    assert len(json.loads(out.loc["val/1", "subset_idx"])) == 3
    assert json.loads(out.loc["test/4", "matched_categories"]) == ["x", "y", "z"]
    assert out.loc["test/4", "d_cat"] == 1.0           # three disjoint singleton sets
    assert abs(out.loc["test/4", "d_vad"] - (1.6329931618554521 / 3)) < 1e-9  # std of 1,3,5 on valence only


def test_build_matched_deterministic_and_order_independent():
    five = [_a([c]) for c in "abcde"]
    df = pd.DataFrame([_row(f"val/{i}", "val", f"i{i}", five) for i in range(20)])
    a = build_matched(df, k=3, seed=0)
    b = build_matched(df.iloc[::-1], k=3, seed=0).sort_values("sample_id").reset_index(drop=True)
    pd.testing.assert_frame_equal(a.sort_values("sample_id").reset_index(drop=True), b)
    assert not a.equals(build_matched(df, k=3, seed=1))


def test_shared_images():
    df = pd.DataFrame({"split": ["train", "train", "val", "val", "test"], "image_id": ["a", "b", "b", "c", "a"]})
    assert shared_images(df) == ["b"]
