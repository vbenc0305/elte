# Probe set – writing protocol and status (evaluation protocol section 4.4)

**Status: DRAFT. Not frozen, not hashed for the freeze.** The caption pairs were drafted by an AI assistant
(2026-11-18), not by the authors. Protocol 4.4 asks for author-written pairs, so the draft only counts once an author
has read every pair, edited or removed what they disagree with, and owns the expectations. The second-writer check
(below) has not been done.

## Files

| File | Content |
|------|---------|
| `pairs_main.tsv` | 100 caption pairs `(caption_A, caption_B)` with the expected valence ordering written *before any model run*: 85 × `A<B` (A has the lower valence), 15 × `none` (no ordering expected; neutral everyday situations) |
| `pairs_control.tsv` | 50 negative-control pairs: paraphrases with the *same* implied appraisal (expected `same`, expect small sensitivity `SS`) |
| `probe_set.jsonl` | built items (`python -m ctxemo probe-build`): 200 main items (each main pair on 2 different val targets) + 50 control items. Which caption is called A or B is randomised per item and the expectation is flipped with it |
| `probe_images_val.txt` | the val images of the held-out probe pool (617 images, 30 % of val by image-id hash); **no val-based fitting (θ_k, recalibration, tertiles, thresholds) may use these images**, otherwise the probe targets are not held out |
| `second_writer_sheet.csv` | blind sheet for the second writer: 20 of the 100 main pairs, caption order randomised, expectation hidden |

## Rules the pairs follow

1. Captions describe the **situation**, never the emotion or expression. `python -m ctxemo probe-build` refuses to build
   if any caption contains a word of the emotion lexicon (`ctxemo/captioning/lexicon.py`), the same lexicon that filters
   the VLM captions. (The deck's own example "a surprising story" would fail it, which is why the written pairs use
   other wording.)
2. Each caption is a verb phrase that fits any person ("has just …", "is …"), so it can be attached to any target.
3. A and B differ in the appraisal-relevant facts (goal congruence, outcome, safety, social evaluation), not in the person.
4. The expectation is the **valence ordering only**. Category groups (protocol: "optionally") are not written yet; add
   them to `pairs_main.tsv` before the freeze if the AUC-of-group-score metric is wanted.
5. Controls change wording only, not the situation.

## Target selection (`ctxemo/probes/build.py`)

- Pool: 30 % of val images, chosen by SHA-256 of the image id (deterministic).
- Ambiguous targets: `d_cat ≥ 0.833` (upper tertile of B-ann on val, protocol section 9), one person per image.
- Main targets: F3 as many as the pool offers up to a quarter of the items (37 of 200), the rest split evenly over
  F1 and F2 (81 / 82). The A-subsets are therefore **not** balanced: the pool has too few ambiguous F3 targets.
- Control targets: further ambiguous pool targets, any subset.
- The subset labels come from `cache/subsets_val.parquet` at `τ_hi = 0.88`; the freeze must rebuild the set if the
  thresholds ever change.

## To do before the freeze

- [ ] An author reads, edits and signs off all 150 pairs (adds/removes allowed, then rebuild).
- [ ] Second writer fills `second_writer_sheet.csv` blind; run `python -m ctxemo probe-agreement --sheet <file>`; report
      the agreement and the mislabel rate; resolve disagreements by editing the pair or dropping it.
- [ ] Decide whether to write category groups (rule 4).
- [ ] Rebuild, hash (`sha256` printed by `probe-build`), write the hash into `protocol_params.yaml`, then freeze.
