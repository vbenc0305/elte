"""Build the author-written counterfactual probe set (protocol section 4.4).

Inputs : `probes/pairs_main.tsv` and `probes/pairs_control.tsv` (the written caption pairs and the expected
         valence ordering, fixed before any model is run), val-matched labels (`d_cat`, B-ann disagreement) and
         the val face subsets.
Output : `probe_set.jsonl` (one item = one target person + two situation captions), the list of val images that
         form the held-out probe pool, and a blind sheet for the second writer.

Each caption pair is assigned to two different targets (different face subsets where possible); every control pair
(same implied appraisal) to one target. Which caption is called A or B is randomised per item and the expected
ordering is flipped with it, so position carries no information.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd

from ctxemo.captioning.lexicon import EmotionLexicon

EXPECTED_MAIN = {"A<B", "A>B", "none"}
DCAT_HIGH = 0.833  # upper tertile boundary of B-ann on val (evaluation_protocol.md, section 9)


def read_pairs(path: str | Path) -> pd.DataFrame:
    return pd.read_csv(path, sep="\t", dtype=str, keep_default_na=False)


def lint_pairs(pairs: pd.DataFrame, lexicon: EmotionLexicon, controls: bool = False) -> list[str]:
    """Problems that must be fixed before the set can be frozen (empty list = clean)."""
    problems: list[str] = []
    allowed = {"same"} if controls else EXPECTED_MAIN
    if pairs["pair_id"].duplicated().any():
        problems.append("duplicate pair_id")
    for r in pairs.itertuples(index=False):
        for col in ("caption_A", "caption_B"):
            text = getattr(r, col)
            if not text.strip():
                problems.append(f"{r.pair_id}: empty {col}")
            for h in lexicon.find(text):
                problems.append(f"{r.pair_id}: emotion/expression word {h.text!r} in {col} (captions describe the situation, never the emotion)")
        if r.caption_A.strip().lower() == r.caption_B.strip().lower():
            problems.append(f"{r.pair_id}: both captions identical")
        if r.expected not in allowed:
            problems.append(f"{r.pair_id}: expected {r.expected!r} not in {sorted(allowed)}")
    return problems


def in_pool(image_id: str, pool_pct: int) -> bool:
    """Deterministic held-out probe pool: `pool_pct` % of val images, chosen by a hash of the image id."""
    return int(hashlib.sha256(image_id.encode("utf-8")).hexdigest(), 16) % 100 < pool_pct


def pool_images(val_matched: pd.DataFrame, pool_pct: int) -> list[str]:
    v = val_matched[val_matched["split"] == "val"]
    return sorted(i for i in v["image_id"].unique() if in_pool(i, pool_pct))


def select_targets(
    val_matched: pd.DataFrame,
    subsets_val: pd.DataFrame,
    n_main: int,
    n_control: int,
    pool_pct: int = 30,
    d_cat_min: float = DCAT_HIGH,
    seed: int = 0,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Targets for the main and control items: ambiguous (d_cat >= d_cat_min), inside the held-out pool, one per image.

    Main targets: F3 as many as exist up to n_main/4, the rest split evenly over F1 and F2.
    """
    m = val_matched[val_matched["split"] == "val"].merge(subsets_val[["sample_id", "face_subset"]], on="sample_id")
    m = m[m["image_id"].map(lambda i: in_pool(i, pool_pct)) & (m["d_cat"] >= d_cat_min)]
    m = m.sample(frac=1.0, random_state=seed).drop_duplicates("image_id")
    by = {k: g for k, g in m.groupby("face_subset")}
    f3 = min(len(by.get("F3", [])), n_main // 4)
    f1 = (n_main - f3) // 2
    f2 = n_main - f3 - f1
    need = {"F1": f1, "F2": f2, "F3": f3}
    for k, n in need.items():
        if len(by.get(k, [])) < n:
            raise ValueError(f"pool has {len(by.get(k, []))} {k} targets, need {n}; raise pool_pct or lower n_main")
    main = pd.concat([by[k].iloc[:n] for k, n in need.items()])  # order F1, F2, F3
    rest = m[~m["sample_id"].isin(main["sample_id"])]
    if len(rest) < n_control:
        raise ValueError(f"only {len(rest)} targets left for controls, need {n_control}")
    return main.reset_index(drop=True), rest.iloc[:n_control].reset_index(drop=True)


def _flip(expected: str) -> str:
    return {"A<B": "A>B", "A>B": "A<B"}.get(expected, expected)


def build_items(main_pairs: pd.DataFrame, control_pairs: pd.DataFrame, main_t: pd.DataFrame, control_t: pd.DataFrame,
                seed: int = 0) -> list[dict]:
    n_pairs, n_main = len(main_pairs), len(main_t)
    if n_main != 2 * n_pairs:
        raise ValueError(f"need exactly 2 targets per main pair ({2 * n_pairs}), got {n_main}")
    if len(control_t) != len(control_pairs):
        raise ValueError("need exactly 1 target per control pair")
    rng = np.random.default_rng(seed)
    items: list[dict] = []

    def add(kind: str, pair, target) -> None:
        a, b, exp = pair.caption_A, pair.caption_B, pair.expected
        if rng.random() < 0.5:
            a, b, exp = b, a, _flip(exp)
        items.append({
            "item_id": f"P{len(items) + 1:03d}", "kind": kind, "pair_id": pair.pair_id,
            "sample_id": target.sample_id, "image_id": target.image_id, "face_subset": target.face_subset,
            "d_cat": round(float(target.d_cat), 4), "caption_A": a, "caption_B": b, "expected": exp,
        })

    pairs = list(main_pairs.itertuples(index=False))
    targets = list(main_t.itertuples(index=False))
    for i, p in enumerate(pairs):  # target i and target i + n_pairs: different subsets whenever the quotas allow
        add("main", p, targets[i])
        add("main", p, targets[i + n_pairs])
    for p, t in zip(control_pairs.itertuples(index=False), control_t.itertuples(index=False)):
        add("control", p, t)
    return items


def write_items(items: list[dict], path: str | Path) -> str:
    """Write the JSONL (sorted keys, LF) and return its SHA-256."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    data = "".join(json.dumps(r, ensure_ascii=False, sort_keys=True) + "\n" for r in items).encode("utf-8")
    path.write_bytes(data)
    return hashlib.sha256(data).hexdigest()


def second_writer_sheet(main_pairs: pd.DataFrame, frac: float = 0.2, seed: int = 0) -> pd.DataFrame:
    """Blind sheet: 20 % of the main pairs in random order, expectation hidden; the second writer fills `second_writer`
    with "1<2" (caption 2 has the higher valence), "1>2" or "none"."""
    rng = np.random.default_rng(seed)
    pick = main_pairs.sample(n=max(1, round(frac * len(main_pairs))), random_state=seed).sort_values("pair_id")
    rows = []
    for r in pick.itertuples(index=False):
        swapped = int(rng.random() < 0.5)
        c1, c2 = (r.caption_B, r.caption_A) if swapped else (r.caption_A, r.caption_B)
        rows.append({"pair_id": r.pair_id, "swapped": swapped, "caption_1": c1, "caption_2": c2, "second_writer": ""})
    return pd.DataFrame(rows)


def writer_agreement(sheet: pd.DataFrame, main_pairs: pd.DataFrame) -> dict[str, float]:
    """Agreement between the first writer's expectation and the second writer's blind judgement (filled rows only)."""
    exp = main_pairs.set_index("pair_id")["expected"]
    done = sheet[sheet["second_writer"].astype(str).str.strip() != ""]
    agree = 0
    for r in done.itertuples(index=False):
        judged = str(r.second_writer).strip()
        if judged != "none":  # translate "1<2" into A/B terms
            low_first = judged == "1<2"
            a_lower = low_first != bool(r.swapped)  # caption 1 is A unless swapped
            judged = "A<B" if a_lower else "A>B"
        agree += judged == exp[r.pair_id]
    n = len(done)
    return {"n_rated": n, "agreement": agree / n if n else float("nan"), "mislabel_rate": 1 - agree / n if n else float("nan")}
