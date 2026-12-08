# Session handoff — status as of 2026-12-08 (evening)

Project: **context-aware multimodal emotion recognition on EMOTIC (images only)**, a cognitive-science class project (not a research proof).
Question: does adding context (scene + a caption of the target person's situation) give better emotion detection than the person crop alone?
Tone: professional, honest, no overstated claims. Ground truth = EMOTIC human labels (26 categories + VAD).

## Status: pipeline runs end to end, question answered "yes, in this setup"

- Captioning: all 4,000 captions done on Colab (T4, ~3 s/caption, ~3.3 h). Colab GPU quota is now exhausted; **no further GPU work is needed** (feature extraction runs on the Mac CPU in ~5 min).
- Features: `features_4k.npz` (27 MB, git-ignored). `face_emb` 768, `text_emb` 768, `scene_emb` 512, `categories` 26, `vad` 3, plus `split`, `sample_id`, `has_face`. Splits 2,802 / 602 / 596. No NaN/Inf. 1 row has no label.
- Models trained: M1 face-only, M3 late fusion, M4 cross-attention, M5 gated (`artifacts/*.pt`, git-ignored).
- 5-seed results (`python scripts/run_seeds.py --features features_4k.npz --seeds 5`; test split scored once per run at best-val-mAP epoch), mean ± std:

| Model | Val mAP | Test mAP | Val CCC | Test CCC |
|---|---|---|---|---|
| M1 face-only | 0.246±0.004 | 0.251±0.006 | 0.347±0.018 | 0.331±0.022 |
| M3 late fusion | 0.296±0.004 | 0.331±0.018 | 0.397±0.014 | 0.413±0.015 |
| M4 cross-attention | 0.282±0.004 | 0.322±0.010 | 0.382±0.011 | 0.401±0.018 |
| M5 gated fusion | 0.286±0.004 | 0.341±0.009 | 0.375±0.019 | 0.403±0.010 |

  - Every context model beat M1 on every seed (15/15 on both metrics). M3/M4/M5 are **not distinguishable** from each other.
  - Chance mAP ≈ 0.12 (val) / 0.13 (test).
  - Gain concentrates on negative emotions (single seed, test AP, M1 → M3): Suffering 0.34→0.73, Anger 0.28→0.62, Sadness 0.20→0.53, Annoyance 0.36→0.57, Disapproval 0.27→0.54. Engagement gets slightly worse (0.725→0.675).
  - Top-1 is a true label: M1 60.0%, M3 61.5% (always answering "Engagement": 57.3%). Precision@0.5 about equal (59.6% vs 59.8%); recall@0.5 26.9% vs 33.8%.

## Main caveat (state it in the presentation)

Those emotions are exactly the ones whose words appear in the **raw** captions (~9% of captions contain a clear emotion word, ~28% any lexicon word, ~58% use speculation words, 46% truncated at 80 tokens, 90% start with "In the image,"). Real context and caption leakage cannot be separated yet. Other limits: "face" features are whole-body-box crops fed to a frozen face-expression ViT; few positives for rare classes (~14–30 per split); single 4k subset.

## Done this session

- Code: CUDA guard in `ctxemo/captioning/vlm.py`; four bug fixes in `scripts/run_colab_extraction.py` (`clip_bbox(box, h, w)`, `crop_with_padding` returns `(crop, origin)`, `categories` is a numpy array, transformers 5 `get_image_features` → use `vision_model(...).pooler_output` + `visual_projection`); new `scripts/run_seeds.py`. (vlm.py, pack_pilot.py, run_colab_extraction.py and `captions_4k.jsonl` are already in commit 812cfe3.)
- `README.md`: new section 1.1 (results, finding, caveats), updated layout/workflow. **Uncommitted.**
- `presentation/presentation.tex`: 10-slide Beamer deck (title, question, data, method, result charts, per-class gains, caption caveat, lessons, next steps, ending). **Uncommitted, never compiled** (no LaTeX on this Mac: pdflatex/xelatex/latexmk/tectonic all missing). Slide 4 may be dense. Author line is a placeholder. The "original EMOTIC baseline ≈ 27 mAP" figure was removed; verify before citing it anywhere.
- Moved the 1.4 GB `hf_models_slim.tar` and `extract.log` out of the repo into `~/data/`.

## Next steps (suggested order; none requested yet)

1. Compile and check the presentation (install MacTeX/tectonic, or paste into Overleaf). Fill in the author line. Constraint: ≤10 slides, title + ending slide, few sentences, mostly words and graphs.
2. Commit: `README.md`, `scripts/run_seeds.py`, `presentation/`, `NEXT_SESSION.md` (run `git status` first; nothing large should be listed).
3. Optional, only if wanted:
   - **Caption sanitising** (on hold, user said "not yet"): delete emotion words, keep expression words / atmosphere / enjoy*; store `text_emb_raw` beside a sanitised `text_emb`; re-embed text only (CPU), re-run seeds. This is the direct test of the leakage caveat.
   - Fix the lexicon bug in `ctxemo/captioning/lexicon.py`: Fatigue pattern `weari\w*` matches "wearing" (315 of the first 490 captions). Use `weari(?:ness|some|ly)` and add a regression test in `tests/test_captioning.py`.
   - Scene-only control; real face crops for M1 (`ctxemo/preprocessing/face.py`, set `has_face`).
   - Add precision/recall/top-1 over 5 seeds to `run_seeds.py`.
   - F1/F2/F3 subsets, calibration, selective prediction, counterfactual swaps with `probes/probe_set.jsonl` (still an unreviewed DRAFT).
   - Clean leftover MELD/Track B text in `evaluation_protocol.md` and `project_architecture_plan.md`.
   - Data warnings still unhandled: 230 boxes outside the image, 2 rows without VAD, 1 row without a category.

## Decisions already made (do not re-open without reason)

- MELD / video dropped; images and EMOTIC only. One target-situation caption per person (`person_blind` unused).
- Models: M1, M3, M4, M5 only.
- Data: 4,000-person stratified subset, image-disjoint 70/15/15 (the `split` column of `emotic_subset_4k.parquet` / the features file). The `train/val/test` prefix in `sample_id` is the *original* EMOTIC split, not this one.
- Frozen encoders: face `trpakov/vit-face-expression`, text `SamLowe/roberta-base-go_emotions`, scene `openai/clip-vit-base-patch32`; captions `Qwen/Qwen2-VL-2B-Instruct`.
- Not a research-grade setup: only the cheap multi-seed check was added.

## Where things are

- Repo: `cognitiveScience/` (this directory). Venv: `source .venv/bin/activate`. Tests: `./.venv/bin/python -m pytest tests -v` (55 passed, re-run at the end of this session).
- Outside the repo: `~/data/emotic/`, `~/data/ctxemo_cache/{emotic_subset_4k.parquet, captions/manifest_4k.csv}`, `~/.cache/huggingface/hub/` (3 models unpacked; use `HF_HUB_OFFLINE=1`), `~/data/colab_bundle.zip`, `~/data/hf_models_slim.tar`, `~/data/extract.log`.
- Env vars (add to `~/.zshrc`, not yet added): `CTXEMO_EMOTIC_ROOT=~/data/emotic`, `CTXEMO_CACHE_ROOT=~/data/ctxemo_cache`.
- `cache/captions/manifest_4k.csv` is sorted by new split (test, train, val), then database and filename, so it is not random. Only matters if captioning is stopped early.
- `torch` is only in the optional `[ml]` extra (local venv has torch 2.15 and transformers 5.27 installed manually).

## Ground rules for the assistant

- Don't write code beyond what's asked; keep changes minimal. Professional tone; no overstated claims.
- Keep datasets, the zip bundle and model files out of OneDrive and git (`emotic/`, `cache/`, `artifacts/`, `*.npz`, `.venv/` are ignored; `hf_models_slim.tar` is not, so keep it outside the repo).
