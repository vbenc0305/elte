from __future__ import annotations

import json
from pathlib import Path

import pandas as pd
import pytest

from ctxemo.captioning.lexicon import EmotionLexicon
from ctxemo.probes.build import (
    build_items,
    in_pool,
    lint_pairs,
    read_pairs,
    second_writer_sheet,
    select_targets,
    write_items,
    writer_agreement,
)

PROBES = Path(__file__).resolve().parents[1] / "probes"


def test_written_pairs_pass_the_lint():
    lx = EmotionLexicon()
    main, ctrl = read_pairs(PROBES / "pairs_main.tsv"), read_pairs(PROBES / "pairs_control.tsv")
    assert lint_pairs(main, lx) == [] and lint_pairs(ctrl, lx, controls=True) == []
    assert len(main) == 100 and len(ctrl) == 50


def test_lint_catches_emotion_words_bad_expectation_and_duplicates():
    bad = pd.DataFrame({"pair_id": ["X1", "X1"], "caption_A": ["is happy", "walks"], "caption_B": ["walks", "walks"],
                        "expected": ["A<B", "maybe"]})
    problems = " | ".join(lint_pairs(bad, EmotionLexicon()))
    assert "duplicate pair_id" in problems and "'happy'" in problems
    assert "both captions identical" in problems and "'maybe'" in problems


def _val(n_images=400):
    rows = []
    for i in range(n_images):
        rows.append({"sample_id": f"val/{i}.jpg#0", "split": "val", "image_id": f"{i}.jpg",
                     "d_cat": 0.9 if i % 2 == 0 else 0.5, "face_subset": ["F1", "F2", "F3"][i % 3]})
    df = pd.DataFrame(rows)
    return df.drop(columns="face_subset"), df[["sample_id", "face_subset"]]


def test_select_targets_pool_ambiguity_and_quotas():
    matched, subsets = _val()
    main_t, ctrl_t = select_targets(matched, subsets, n_main=12, n_control=4, pool_pct=100, seed=0)
    assert len(main_t) == 12 and len(ctrl_t) == 4
    assert (main_t["d_cat"] >= 0.833).all() and (ctrl_t["d_cat"] >= 0.833).all()
    assert main_t["image_id"].is_unique and not set(main_t["image_id"]) & set(ctrl_t["image_id"])
    assert main_t["face_subset"].value_counts().to_dict() == {"F2": 5, "F1": 4, "F3": 3}  # F3 = n_main // 4, rest split F1 / F2
    small, _ = select_targets(matched, subsets, n_main=12, n_control=4, pool_pct=40, seed=0)
    assert all(in_pool(i, 40) for i in small["image_id"])
    with pytest.raises(ValueError):
        select_targets(matched, subsets, n_main=400, n_control=4, pool_pct=100)


def test_build_items_assigns_two_targets_per_pair_and_flips_expectations(tmp_path):
    matched, subsets = _val()
    pairs = pd.DataFrame({"pair_id": [f"M{i}" for i in range(6)], "caption_A": [f"walks {i}" for i in range(6)],
                          "caption_B": [f"runs {i}" for i in range(6)], "expected": ["A<B"] * 4 + ["none"] * 2})
    ctrl = pd.DataFrame({"pair_id": ["C0", "C1"], "caption_A": ["a b", "c d"], "caption_B": ["a  b", "c e"], "expected": ["same"] * 2})
    main_t, ctrl_t = select_targets(matched, subsets, 12, 2, pool_pct=100)
    items = build_items(pairs, ctrl, main_t, ctrl_t, seed=3)
    assert len(items) == 14 and [i["item_id"] for i in items][:2] == ["P001", "P002"]
    assert len({i["sample_id"] for i in items}) == 14
    for it in items:
        orig = pairs.set_index("pair_id").loc[it["pair_id"]] if it["kind"] == "main" else ctrl.set_index("pair_id").loc[it["pair_id"]]
        if it["caption_A"] == orig.caption_A:
            assert it["expected"] == orig.expected
        else:
            assert it["caption_A"] == orig.caption_B and it["expected"] == {"A<B": "A>B", "none": "none", "same": "same"}[orig.expected]
    assert {i["expected"] for i in items if i["kind"] == "main" and i["pair_id"] in ("M0", "M1", "M2", "M3")} == {"A<B", "A>B"}
    again = build_items(pairs, ctrl, main_t, ctrl_t, seed=3)
    assert write_items(items, tmp_path / "a.jsonl") == write_items(again, tmp_path / "b.jsonl")
    assert json.loads((tmp_path / "a.jsonl").read_text(encoding="utf-8").splitlines()[0])["item_id"] == "P001"


def test_second_writer_sheet_and_agreement():
    pairs = read_pairs(PROBES / "pairs_main.tsv")
    sheet = second_writer_sheet(pairs)
    assert len(sheet) == 20 and (sheet["second_writer"] == "").all()
    # a perfect second writer: judge by the written expectation, expressed in the sheet's caption order
    exp = pairs.set_index("pair_id")["expected"]

    def judge(r):
        e = exp[r.pair_id]
        if e == "none":
            return "none"
        first_lower = (e == "A<B") != bool(r.swapped)
        return "1<2" if first_lower else "1>2"

    sheet["second_writer"] = [judge(r) for r in sheet.itertuples()]
    assert writer_agreement(sheet, pairs)["agreement"] == 1.0
    sheet.loc[sheet.index[0], "second_writer"] = "none" if sheet.loc[sheet.index[0], "second_writer"] != "none" else "1<2"
    assert writer_agreement(sheet, pairs)["mislabel_rate"] == pytest.approx(1 / 20)
