from __future__ import annotations

import json

import numpy as np
import pandas as pd
import pytest

from ctxemo.captioning.images import draw_target_box, mask_target
from ctxemo.captioning.lexicon import EmotionLexicon, load_nrc_emolex
from ctxemo.captioning.pilot import audit_rates, audit_sheet, leakage_report, select_pilot_sample
from ctxemo.captioning.prompt import PROMPTS, prompt_hash
from ctxemo.captioning.run import clean_caption, run_captioning


def test_lexicon_finds_category_general_and_expression_words():
    lx = EmotionLexicon()
    text = "A smiling man looks happy and a bit worried; the crowd feels excited."
    labels = {h.text.lower(): h.kind for h in lx.find(text)}
    assert labels == {"smiling": "expression", "happy": "category", "worried": "category",
                      "feels": "general", "excited": "category"}


def test_lexicon_leaves_situation_words_alone():
    lx = EmotionLexicon()
    for text in ("A man is painting a fence next to a garage.", "Two people wait at a bus stop in the rain.",
                 "A woman carries a box up the stairs."):
        assert not lx.has_hit(text), text


def test_mask_replaces_hits_and_is_idempotent():
    lx = EmotionLexicon()
    masked = lx.mask("The boy is sad and crying near the door.")
    assert masked == "The boy is [MASK] and [MASK] near the door."
    assert not lx.has_hit(lx.mask("scared, angry, and tired"))


def test_nrc_loader_and_strict_layer(tmp_path):
    f = tmp_path / "nrc.txt"
    f.write_text("abandon\tfear\t1\nabandon\tjoy\t0\nbaby\tjoy\t1\nbaby\tpositive\t1\nhouse\tpositive\t1\n", encoding="utf-8")
    words = load_nrc_emolex(f)
    assert words == ["abandon", "baby"]
    strict = EmotionLexicon(extra_words=words)
    assert strict.has_hit("a baby on a sofa") and not EmotionLexicon().has_hit("a baby on a sofa")


def test_prompt_hash_changes_with_model_and_prompt():
    h = prompt_hash("m1")
    assert h == prompt_hash("m1") and len(h) == 12
    assert h != prompt_hash("m2")
    assert h != prompt_hash("m1", prompts={**PROMPTS, "target": PROMPTS["target"] + " "})


def test_draw_and_mask_target_only_touch_the_box_region():
    img = np.zeros((20, 30, 3), np.uint8)
    boxed = draw_target_box(img, (5, 5, 15, 15), width=2)
    assert (boxed[5, 5:15] == (255, 0, 0)).all() and (boxed[10, 10] == 0).all()  # outline, hollow inside
    assert boxed.sum() > 0 and img.sum() == 0  # input untouched
    masked = mask_target(img, (5, 5, 15, 15), value=127)
    assert (masked[5:15, 5:15] == 127).all() and masked[0, 0].sum() == 0
    assert mask_target(img, (-10, -10, 100, 100)).min() == 127  # clipped to the image


class FakeCaptioner:
    def __init__(self):
        self.calls = []

    def caption(self, image_rgb, prompt):
        self.calls.append((image_rgb.copy(), prompt))
        return "A man stands in a street."


def _sample(n=3):
    return pd.DataFrame({
        "sample_id": [f"val/a/{i}.jpg#0" for i in range(n)], "image_id": [f"a/{i}.jpg" for i in range(n)],
        "folder": ["a"] * n, "filename": [f"{i}.jpg" for i in range(n)], "img_h": [20] * n, "img_w": [30] * n,
        "x1": [5.0] * n, "y1": [5.0] * n, "x2": [15.0] * n, "y2": [15.0] * n,
    })


def test_run_captioning_writes_both_variants_and_resumes(tmp_path):
    out = tmp_path / "c.jsonl"
    cap = FakeCaptioner()
    load = lambda folder, name: np.zeros((20, 30, 3), np.uint8)
    assert run_captioning(_sample(), load, cap, out, "fake", "h", log_every=0) == 6
    assert [p for _, p in cap.calls[:2]] == [PROMPTS["target"], PROMPTS["person_blind"]]
    assert (cap.calls[0][0][5, 5] == (255, 0, 0)).all() and (cap.calls[1][0][10, 10] == 127).all()
    # a restart (e.g. after a Colab disconnect) with one more image only does the missing work
    assert run_captioning(_sample(4), load, cap, out, "fake", "h", log_every=0) == 2
    recs = [json.loads(line) for line in out.read_text(encoding="utf-8").splitlines()]
    assert len(recs) == 8 and {r["variant"] for r in recs} == {"target", "person_blind"}


def test_select_pilot_sample_is_reproducible_one_per_image():
    ann = pd.DataFrame({
        "sample_id": [f"val/{i // 2}.jpg#{i % 2}" for i in range(40)], "split": ["val"] * 40,
        "image_id": [f"{i // 2}.jpg" for i in range(40)], "folder": ["f"] * 40, "filename": [f"{i // 2}.jpg" for i in range(40)],
        "img_h": 10, "img_w": 10, "x1": 0.0, "y1": 0.0, "x2": 5.0, "y2": 5.0,
    })
    a, b = select_pilot_sample(ann, n=10, seed=1), select_pilot_sample(ann, n=10, seed=1)
    assert a.equals(b) and a["image_id"].is_unique and len(a) == 10
    assert not a.equals(select_pilot_sample(ann, n=10, seed=2))
    with pytest.raises(ValueError):
        select_pilot_sample(ann, n=30)


def test_clean_caption_cuts_unfinished_sentences():
    assert clean_caption("Two men play violins.") == ("Two men play violins.", False)
    assert clean_caption("A man stands. They are both standing in a hallway with a door, possibly a") == ("A man stands.", True)
    assert clean_caption("no sentence end here") == ("no sentence end here", True)
    assert clean_caption("  ") == ("", False)


def test_lexicon_and_report_on_the_first_smoke_test_captions():
    """Real v1 output (Qwen2-VL-2B): mood words and the marking must be caught, plain scene text must not."""
    lx = EmotionLexicon()
    assert lx.has_hit("they appear to be engaged in a playful or intimate moment")
    assert lx.has_hit("creating a warm, intimate atmosphere")
    assert not lx.has_hit("two men playing musical instruments in a hallway with a door in the background")
    caps = pd.DataFrame({"sample_id": ["a", "b"], "variant": ["target", "target"], "truncated": [True, False],
                         "caption": ["The person in the red rectangle is standing in front of an aquarium.",
                                     "A man seems to stand near a door."]})
    rep = leakage_report(caps, lx).iloc[0]
    assert rep["artefact_share"] == 0.5 and rep["speculation_share"] == 0.5 and rep["truncated_share"] == 0.5



def test_leakage_report_and_audit_sheet():
    caps = pd.DataFrame({
        "sample_id": ["s1", "s2", "s3", "s4"], "variant": ["target", "target", "person_blind", "person_blind"],
        "caption": ["A sad man sits.", "A man sits near a red rectangle.", "A street at night.", ""],
    })
    rep = leakage_report(caps, EmotionLexicon()).set_index("variant")
    assert rep.loc["target", "core_hit_before"] == 0.5 and rep.loc["target", "core_hit_after"] == 0.0
    assert rep.loc["target", "artefact_share"] == 0.5
    assert rep.loc["person_blind", "empty_share"] == 0.5
    sheet = audit_sheet(caps, n=10)
    assert list(sheet["sample_id"]) == ["s1", "s2"]  # target variant only
    sheet["mentions_emotion_or_expression"] = ["yes", "no"]
    sheet["hallucination"] = ["no", "no"]
    sheet["usefulness_1to3"] = ["2", "3"]
    assert audit_rates(sheet) == {"n_rated": 2, "mentions_emotion_or_expression": 0.5, "hallucination": 0.0,
                                  "mean_usefulness": 2.5}
