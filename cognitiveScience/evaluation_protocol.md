# Evaluation Protocol – Contextual Emotion Recognition

> Companion to [`project_architecture_plan.md`](project_architecture_plan.md) (section 11, step 2).
> Status: **v0.5 – audit-informed draft, not frozen.** Written before any model experiment. The data audit of EMOTIC and MELD is done (section 1.1, [`data_audit.md`](data_audit.md), [`dataset_register.md`](dataset_register.md)). Values marked `⟨TBD-val⟩` are fixed from **train/val data only** (section 9) once the face detector and reference models exist, then the protocol is frozen (section 10).
> Rule: the **test sets are touched once per final model**, after the freeze. No threshold, subset boundary, temperature or hyperparameter may be chosen on test data.

---

## 0. Purpose and scope

This protocol defines, ahead of time:
1. which data splits are used for what,
2. the **evaluation subsets** (face-detectable, ambiguity, conflict, misleading-context),
3. the **metrics** (task, calibration, selective prediction),
4. the **context-swap probes** (counterfactual evaluation),
5. robustness and caption-leakage checks,
6. the statistics, the primary comparisons and decision rules,
7. reporting and sanity tests.

It maps to the research questions and hypotheses (RQ1–RQ5, H1–H4) in the plan. Model variants (M0–M7, Ref) are those in plan section 5.1.

Notation: a sample `x = (t, c)` is a **target person** `t` (face crop, body crop, pose) plus **context** `c` (scene, other people, caption, and for Track B transcript/audio/previous turns). Model outputs for Track A: category scores `p(x) ∈ [0,1]^26` and `v(x) ∈ R^3` (valence, arousal, dominance). For Track B: class probabilities over 7 emotions.

---

## 1. Data, splits and roles

| Item | Rule |
|------|------|
| Splits | Use the **official train/val/test splits** of EMOTIC and MELD. No re-splitting for headline numbers. |
| Train | Fit encoders' heads, fusion, bottleneck. |
| Val | Model selection, early stopping, **all threshold / boundary / temperature fitting**, subset-boundary definition (section 2), donor-distance thresholds (section 4). |
| Test | Final reporting only. One evaluation per final model configuration. |
| Unit of independence | **Image** (EMOTIC) and **dialogue** (MELD). Several targets share one image / dialogue, so all resampling is clustered at that level. |
| Labels used | EMOTIC (PAMI release, `Annotations.mat`): train = the single annotator's labels; val/test = the dataset's **combined** labels (categories: union over annotators; VAD: average over annotators, stored as integers). MELD: the official `Emotion` column of `{train,dev,test}_sent_emo.csv`. State the file versions in the report. |
| Annotator information | Val/test targets have several annotators, train has exactly one (confirmed, section 1.1). Annotator-level labels are used only for ambiguity strata (section 2.2) and for the val-matched labels (section 1.2), never as training signal for test-time subset definitions. |

Everything depending on the data format (label ranges, annotator counts, category names, file layout) is recorded in `data_audit.md` before the freeze.

### 1.1 Facts established by the data audit

**EMOTIC** (34,320 people, 23,171 annotated images; files and licence in `dataset_register.md`):

| Split | People | Images | Annotators / person | Categories / person (mean) |
|-------|-------:|-------:|---------------------|---------------------------:|
| train | 23,706 | 17,077 | 1 | 1.96 |
| val | 3,334 | 2,088 | 4–16 (mostly 5) | 6.16 |
| test | 7,280 | 4,389 | 2–5 (mostly 3) | 4.42 |

- VAD is on an integer **1–10** scale in all splits. 359 train people have no VAD (excluded from VAD loss only). All val/test people have VAD.
- All 26 categories have ≥ 137 test positives (smallest: Embarrassment), so `N_min = 50` excludes nothing.
- Target boxes are large (median short side 169 px, 0.2 % under 32 px). 230 boxes extend beyond the recorded image size.
- 1 test person has no category label.

**MELD**: official splits train 9,989 / dev 1,109 / test 2,610 utterances in 1,038 / 114 / 280 dialogues; `neutral` is 47 % of train. In test, `fear` has 50 and `disgust` 68 utterances. Video archives contain extra clips (dev +3, test +137) and macOS `._*` files that are not in the CSVs.

### 1.2 Decisions that follow from the audit

| # | Issue found | Decision |
|---|-------------|----------|
| D1 | **383 images appear in both train and val** (the splits are by person). Train/test and val/test do not overlap. | Keep the official splits for headline numbers. Because scene/context features of those images are seen in training, report **val results with and without** the 383 shared images, and take model selection ties on the "without" version. Test is unaffected. |
| D2 | **The label definition depends on the number of annotators** (combined categories = union). Mean labels per person: train 1.96, test 4.42, val 6.16. Prevalences differ strongly (e.g. Engagement: 55 % train, 94 % val, 77 % test). mAP, thresholds and calibration therefore are **not comparable across splits**. | (a) Headline test metrics use the **official combined test labels** (comparable with the literature). (b) Everything *fitted* on val (per-category thresholds `θ_k`, temperature / recalibration, tertile and conflict boundaries, SESOI noise estimates) uses **val-matched labels**: for each val person, the union of categories over a fixed random subset of **3 annotators** (seed 0, stored in `val_matched.parquet`, generated by `python -m ctxemo build-val-matched`), matching the modal annotator count of test. This brings val to 4.75 categories per person (test: 4.42 official, 4.53 for 3-annotator persons). A residual prevalence gap remains (e.g. Engagement 88 % val-matched vs 77 % test), so val and test differ in more than annotator count; the oracle recalibration diagnostic in 3.3 measures what is left. Official val labels are still reported, labelled as such. (c) A robustness table repeats the test headline on persons with **exactly 3 annotators** (6,362). (d) The training/evaluation label mismatch (1 annotator vs. union) is stated in the report as a known source of under-confidence. |
| D3 | 359 train people without VAD; 1 test person without category. | Train: skip in VAD loss, keep for categories. Test: exclude that person from category metrics and calibration, keep for VAD (1 of 7,280, no effect on conclusions). |
| D4 | Boxes outside the image. | Clip all target boxes to the image bounds before cropping and before face detection. |
| D5 | MELD clips that do not match a CSV row; `._*` files. | CSV rows define the sample set. A clip is matched by `dia<Dialogue_ID>_utt<Utterance_ID>`. Ignore unmatched clips and `._*` files. |
| D6 | MELD `fear` (50) and `disgust` (68) test utterances are few. | Per-class results for these two are reported with the "low n" flag and bootstrap CIs; no significance claims on them. Macro-F1 is reported with and without them besides with and without `neutral`. |

---

## 2. Evaluation subsets

Every test sample receives **one label in each partition below** (A: face, B: ambiguity, C: conflict, D: context-misleading). Subset membership is computed once, stored in a versioned `subsets.parquet`, and reused by all models. All subset definitions use only the fixed detector/model named here, not the model under evaluation.

### 2.1 Partition A – face detectability (primary partition)

F1/F2/F3 are **detectability tiers**: they state how usable the target's face is for the one fixed face detector below (and therefore for face-based models), not whether the face is "really" frontal, clear or occluded in a semantic sense. Pose, occlusion and blur matter only through their effect on the detector's score and box size. A semantic reading is not used because its assignment errors (profile faces, hands over the face, looking down, blur) are driven by pose and occlusion, not by score or size, so no threshold on these two quantities can bring that error below the 10 % audit limit below (first audit, section 9).

**Detector**: **OpenCV YuNet** (`face_detection_yunet_2023mar.onnx`, already implemented in `ctxemo.preprocessing.face`); the weights hash is recorded. If the manual audit below fails (> 10 % error in any subset) and thresholds cannot fix it, a second detector (or a change of the face-selection rule) may be substituted before the freeze, never after. **Decision (author, 2026-11-18): YuNet and the face-selection rule stay as they are; no second detector and no further testing before the freeze.** The F2 failure is handled by the amendment in the table below and section 9. It is run on the **target person's bounding box** (clipped to the image, D4, with a small margin `m = ⟨TBD-val⟩`, default 10 %) at original image resolution. The margin only widens the crop the detector sees; the selection below uses the un-margined target box.

Face selection: among detections whose **center lies inside the target box**, take the highest-confidence one; ties → larger one.

| Subset | Definition (provisional values, finalised on val) |
|--------|---------------------------------------------------|
| **F1 – clearly detectable** | a detected face with confidence ≥ `τ_hi` (provisional 0.8, candidate 0.88, see section 9) **and** shorter side ≥ `s_clear` px (32) |
| **F2 – degraded but detectable** (amended: *detector fired, possibly not a face*) | a detection with confidence ≥ `τ_lo` (0.5) that does not meet F1 (small, blurry, partly occluded, extreme pose, lower confidence). It is **not** claimed to be a face of the target: part of F2 are boxes on the back or side of the head, ear, neck, torso, objects or other persons. The measured F2 error is reported next to every F2 result |
| **F3 – not detectable** | no detection with confidence ≥ `τ_lo` inside the target box (back view, tiny, fully occluded or hidden, blurred beyond use) |

Thresholds `τ_hi, τ_lo, s_clear, m` are chosen on **val** so that F1/F2/F3 are each well populated and the audit error below is ≤ 10 % in F1 and F3. **The 10 % limit is kept as the acceptable assignment error for F1 and F3. It is not met by F2 (best case 16 %, range 16–25 %), and F2 is instead reported as "detector fired, possibly not a face" with its measured error (amendment, 2026-11-18, before the freeze, no test data seen).** F3 is at 11 % [95 % interval 5–17 %], which includes 10 %, and is accepted as borderline. Rules:
- **Audit**: inspect ≥ 100 random val samples per subset (not test) on contact sheets with the selected face box drawn in, and report the observed assignment error rate per subset and weighted by subset size. The marking is done by an author; a first pass by an AI assistant may be reported but is labelled as such and does not replace it. Revise thresholds (or the detector, see above) if the error is > 10 % in F1 or F3 (F2: see the amendment above).
- **What counts as an assignment error** (the question is whether the assignment is sensible for a detector, not whether the face is semantically clear):
  - **F1 or F2**: the selected box is **not on a face of the target** (back or side of the head without a face, ear, neck, torso, an object, or another person). Profile or three-quarter views, looking down, a hand or object partly over the face, blur and small size are **not** errors as long as the box is on the face; they determine the tier through score and size.
  - **F3**: a face of the target is **clearly detectable** (near-frontal or profile, at most lightly occluded, at least about 32 px) but was missed or scored below `τ_lo`. Tiny faces (below about 20 px), pixelated, heavily shadowed or hidden faces, and back views are **not** errors in F3.
  - Faces whose score lies just below `τ_lo` or `τ_hi` are counted by these rules, not excused because they are at a threshold.
- **Minimum size**: if a test subset has < 300 targets, it is reported with a flag "low n", and no significance claims are made on it.
- Report the **size and proportion** of F1/F2/F3 for each split.
- **Face-only model (M1)** is defined only on F1 ∪ F2. On F3, the target-only fallback **M1\*** (body crop, same architecture/budget) is used. Headline tables always say which of the two is meant.

Optional secondary strata (only if the audit shows enough data): head-pose bins (frontal / profile / back), person-box size bins, single-person vs. crowd (number of other persons ≤ 1 vs ≥ 5). Box-size bins are **tertiles of the box-area fraction of the image** (val boundaries), because absolute size is nearly constant (only 0.2 % of boxes are under 32 px, so a small/large split by pixels would be empty). Images have 1.48 annotated persons on average (median 1), so the crowd stratum counts annotated persons only and is exploratory.

### 2.2 Partition B – intrinsic ambiguity

Two independent definitions, never mixed:

1. **Annotator disagreement (B-ann)** – every val/test person has ≥ 2 annotators (audit), but the count differs by split (val mostly 5, test mostly 3), and Jaccard distances depend on it. To keep boundaries transferable, `d_cat` is computed on the **same seeded 3-annotator subset** per person (the one used for val-matched labels, section 1.2) and only for persons with **≥ 3 annotators** (val: all 3,334; test: 6,423 of 7,280). Per target: mean pairwise Jaccard distance of the 3 annotators' category sets, `d_cat`; and the mean per-dimension standard deviation of their VAD, `d_vad`. Strata: low / medium / high = tertiles of `d_cat` computed **on val**; boundaries reused on test. The 857 test persons with 2 annotators are left out of B-ann (listed as "B-ann n/a").
2. **Model-based face ambiguity (B-face)** – predictive entropy of the frozen face-only reference model M1 (after temperature scaling) → tertiles from val. This is used for H1 because it matches the "ambiguous face" idea of the deck. Because it depends on M1, M1 is trained first and **frozen** as the reference; M1's own results on B-face are therefore reported only with the note that stratification is partly circular.

### 2.3 Partition C – face–context conflict

Reference models: **M1** (face-only) and **M2-ctx** (context-only: scene + other persons + caption, no target person), both frozen.

`conflict(x) = mean_k | p_face,k(x) − p_ctx,k(x) |` over the 26 categories (Track A); for Track B, `conflict(x) = JS divergence` between the two 7-class distributions.

- **High-conflict** = top 20 % of `conflict` on val (threshold reused on test); **low-conflict** = bottom 50 %.
- Used for H4 and for abstention analysis.

### 2.4 Partition D – context-misleading subset

Using M2-ctx, with valence centered at the train mean `v̄`:
`misleading(x) = 1` if `sign(V_gt − v̄) ≠ sign(V̂_ctx − v̄)` **and** `|V̂_ctx − v̄| ≥ δ_v` (`δ_v = ⟨TBD-val⟩`, default 1.0 on the dataset's VAD scale).
Meaning: context alone confidently points to the *wrong* valence side. Performance of M4–M7 on this subset measures resistance to shortcuts (RQ5). Also report the complementary *context-consistent* subset.

---

## 3. Metrics

### 3.1 Track A – EMOTIC

| Metric | Definition | Role |
|--------|------------|------|
| **mAP (primary)** | Average precision per category (sklearn `average_precision_score` equivalent) over the test set; macro-mean over the 26 categories. Reported overall and per subset (A, B, C, D). | Main task metric |
| Per-category AP | The 26 values | Diagnose where context helps |
| **VAD MAE** | Mean absolute error per dimension (V, A, D) | Continuous labels |
| **VAD CCC** | Concordance correlation coefficient per dimension | Continuous labels |
| **Macro-F1 / sample-F1** | Per-category thresholds `θ_k` fit on **val-matched labels** (D2) to maximise F1; applied unchanged to test. Also report the same with a fixed `θ = 0.5` as a prevalence-independent check | Needed for risk definition below |
| Coverage of subsets | n and proportion of each subset | Transparency |

Categories with < `N_min` test positives (`N_min = 50`) are listed but excluded from calibration averages (3.3) because their estimates are unstable. The audit shows that no category is below `N_min` (smallest: 137), so none is excluded; the rule stays for sub-population analyses (e.g. a single subset), where it can bite.

### 3.2 Track B – MELD

- **Weighted F1** (official primary), macro-F1, accuracy, per-class P/R/F1.
- Report with and without the `neutral` class in macro averages (neutral dominates).
- Official test split only; no use of test dialogues for any selection.

### 3.3 Calibration (both tracks)

- **ECE**: 15 **equal-mass** bins (robust for rare positives). Track A: computed **per category**, then macro-averaged over categories with ≥ `N_min` positives (also report the unweighted mean over all 26 for completeness). Track B: classwise ECE (one-vs-rest) averaged, plus top-label ECE.
- **Brier score** (per category, averaged) and **NLL**.
- **Reliability diagrams**: for pooled categories and for the 5 most frequent categories.
- **Recalibration**: (i) global temperature, (ii) per-category temperature, (iii) per-category affine (Platt: `a_k·logit + b_k`), selected on **val-matched NLL** (D2) and fitted on val only; applied once to test. Calibration is always reported **before and after** recalibration. Because train labels come from one annotator and test labels are unions, the bias term of (iii) is expected to matter more than temperature alone; all three are reported. A **diagnostic-only** "oracle" recalibration fitted on test labels is reported separately to quantify the val→test shift. It is never used for selection or claims.
- For VAD (continuous): optional calibration via the coverage of ±1σ intervals from the uncertainty head.

### 3.4 Selective prediction (abstention)

Uncertainty score `u(x)`:
- Track A: mean binary entropy over the 26 category probabilities (for ensembles: the entropy of the mean prediction). For VAD: ensemble/MC variance.
- Track B: predictive entropy.

Per-sample risk `r(x)`:
- Track A categories: `1 − sample-F1` using thresholds `θ_k` from val.
- Track A VAD: mean absolute error across V/A/D.
- Track B: 0/1 error.

Report: **risk–coverage curve**, **AURC**, **risk at 80 % and 50 % coverage**, and the **random-abstention baseline** (curve under random ordering) so that gains are not attributed to simply dropping samples.
Abstention policy for the full model (M7) fixed on val: abstain if `u(x) > τ_u` or `conflict(x)` above its val threshold; `τ_u` set to the value giving 80 % coverage on val.

### 3.5 Context-use diagnostics

- **Channel contribution**: gate weights (M5+) and *leave-one-channel-out ΔmAP* (inference with that channel replaced by the "missing" token). Both are reported; if they disagree, the gate weights are flagged as unreliable explanations.
- **Context-reliance index (CRI)**: defined in 4.3.

---

## 4. Context-swap probes (counterfactual evaluation)

Goal: measure **how** predictions change when the context changes while the person stays the same, and whether the change is sensible (RQ5, H3, H4).

### 4.1 Swap operations

All swaps are performed at the **channel level** (the encoders are separate), so the target person's face/body/pose embeddings are untouched. No pixel compositing in the core protocol.

| ID | Operation | Applied to |
|----|-----------|------------|
| **S-scene** | Replace scene (full-frame context) embedding by the donor's | Track A |
| **S-social** | Replace the other-persons/social embedding by the donor's | Track A |
| **S-cap** | Replace the situation caption by the donor's caption | Track A |
| **S-all** | S-scene + S-social + S-cap together | Track A |
| **S-dlg** | Replace the previous K dialogue turns (and optionally scene) by a donor dialogue's | Track B |
| **S-tgt** (control) | Replace the **target** channels (face/body/pose) by the donor's, keep the sample's own context | Track A, B |
| **A-null** | Replace context by the "missing" token | all |
| **P-author** | Author-written counterfactual pairs (4.4) | probe set |

### 4.2 Donor selection

For each test sample `x` (target label `y_x`, valence `V_x`), choose donors `d` from the **same split** with these constraints:
- different image / dialogue and different source video/scene;
- **matched** on face-availability subset (A), and on person-count bucket (1, 2–4, ≥5), to avoid trivially different inputs;
- two donor types, defined by distance between label profiles `D(x,d) = 1 − cos(ȳ_x, ȳ_d)` on the multi-hot/soft category vectors **plus** `|V_x − V_d|`:
  - **discordant donor**: `D` in the top quartile and `|V_x − V_d| ≥ δ_V` (`⟨TBD-val⟩`, default 2.0);
  - **concordant donor**: `D` in the bottom quartile and `|V_x − V_d| < 1.0`.
- 5 random donors of each type per sample, fixed seed; results averaged over donors.
- Quartile boundaries computed on val; donor sampling on test uses those boundaries.

Caveat stated up front: the donor's *label* belongs to the donor person, so it is only a **proxy** for the emotion the donor *context* suggests. This is why author-written pairs (4.4) provide the clean ground truth and the swap metrics are interpreted jointly.

### 4.3 Swap metrics

Let `x'` be `x` with a swap applied; `Δp = p(x') − p(x)`, `Δv = v(x') − v(x)`.

1. **Swap sensitivity** `SS = mean_x [ (1/26) Σ_k |Δp_k| ]` and `SS_vad = mean_x ‖Δv‖₁/3`. Reported for each operation and donor type: `SS_far` (discordant) and `SS_near` (concordant).
2. **Selectivity** `Sel = SS_far / (SS_near + ε)` (ε = 1e-6). Interpretation: a context-using model should react more to a *meaningfully different* context than to a similar one. Reported with bootstrap CI; `Sel > 1` desired.
3. **Directional consistency (valence)** `DC_V` = fraction of discordant swaps where `sign(Δv_V) = sign(V_d − V_x)`, computed on pairs with `|V_d − V_x| ≥ δ_V`; **chance = 0.5**. Also the Spearman correlation between `Δv_V` and `V_d − V_x`.
4. **Directional consistency (categories)** `DC_cat = mean_x cos(Δp, ȳ_d − ȳ_x)`; chance ≈ 0.
5. **Context-reliance index** `CRI = SS_far(S-all) / (SS_far(S-all) + SS_far(S-tgt))`, ∈ [0, 1]. `CRI → 0`: context ignored (face-only-like); `CRI → 1`: person ignored (shortcut risk). By construction `CRI(M1) = 0`; the context-only model M2-ctx has `CRI = 1`. Interpretation is **relative to the reference models and across variants**, not an absolute target.
6. **Null-context shift** `Δ_null`: change in mAP when context is replaced by A-null (how much performance depends on context).
7. **Accuracy under discordant swap**: mAP after S-all with discordant donors, **w.r.t. the original labels**. A model that keeps its original answers because the *person* clearly shows the emotion should lose little; a drop indicates over-reliance on context (interpreted jointly with `DC_V`).

Track B uses the same definitions with 7-class distributions: `SS = ½‖p'−p‖₁` and `DC` based on valence of class prototypes (positive: joy; negative: anger, disgust, fear, sadness; neutral/surprise excluded from sign tests).

### 4.4 Author-written probe set (clean counterfactuals)

- **Size**: ~200–300 items, each = (target person from EMOTIC val/test-like image, **two** captions `c_A`, `c_B`), written so that `c_A` and `c_B` describe the **situation** (never the emotion) and imply different appraisals. Example from the deck: A = "has just received unexpected bad news", B = "is listening to a surprising story".
- **A-priori expectations** are written down **before running any model**: for each item, the expected valence ordering (`V_A < V_B` or reverse, or "no ordering expected"), and optionally the expected category groups (e.g. {sadness, suffering, concern} vs {surprise, anticipation, engagement}).
- Items are drawn from **ambiguous** targets (high B-ann disagreement or high M1 entropy on val; for test-time probe use items from the held-out portion of the val set, so no test image is consumed) and balanced across A-subsets.
- **Metrics**: pair-level valence ordering accuracy (fraction matching expectation; chance 0.5); category-group agreement (AUC of group score difference); sensitivity `SS` between `c_A` and `c_B`; and, as **negative controls**, ~50 pairs of paraphrased captions with *the same* implied appraisal (expect small `SS`).
- The writing protocol (who writes, rules, inter-writer check on a 20 % subset by a second writer, mislabel rate) is documented in `probe_set.md`; the set is **hashed and frozen before** the first model evaluation on it.
- **Draft status (2026-11-18)**: `probes/` holds an AI-drafted bank of 100 main pairs (85 with an expected valence ordering, 15 "none") and 50 control pairs, built into 200 main + 50 control items (`probes/probe_set.jsonl`; targets: ambiguous val persons with `d_cat ≥ 0.833` from a held-out pool of 30 % of val images, F1/F2/F3 = 81/82/37, since the pool has too few ambiguous F3 targets for an equal split). The pool images (`probes/probe_images_val.txt`) must be excluded from every val-based fit. An author must review the pairs and a second writer must do the blind check on 20 % before the set is hashed; see `probes/probe_set.md`.

---

## 5. Robustness protocol

Corruptions are applied **at test time only** with fixed seeds and parameters; models are never trained on the *same* corruptions' test realisations.

| Test | Levels |
|------|--------|
| Face blur (Gaussian) | σ ∈ {2, 4, 8} px |
| Face occlusion | mask lower half; mask eye region; random rectangle covering 30 % / 50 % of the face box |
| Target-crop downscale | factor ½, ¼ then upsample |
| Missing channel | each of {face, body/pose, scene, social, caption, (B: audio, text)} → "missing" token |
| Missing-all-but-face / missing-face-only | the two extreme conditions |
| Caption noise | caption replaced by a generic uninformative caption ("a person is standing in a place") |

Report **relative performance** `metric_corrupted / metric_clean` for mAP (A) and weighted F1 (B), plus calibration (ECE) under corruption. The key claim tested: modality dropout + context reduces degradation compared with M1/M1\* and M4.

---

## 6. Caption leakage and VLM validity checks

Captions are produced by a VLM from the image (see plan 4.3). They must describe the *situation*, not the person's *emotion*.

1. **Lexical filter**: remove/mask any token in an emotion lexicon (the 26 EMOTIC category names and their inflections, plus a standard emotion lexicon such as NRC EmoLex's emotion words). Report the **fraction of captions** that contained a hit **before** filtering, and the fraction after.
2. **Person-blind captions**: generate a second caption set from images with the **target person's box masked**. Report both sets; train/evaluate with each.
3. **Caption-only baseline**: M2-cap (caption only). Decision rule: if `mAP(M2-cap) > mAP(scene + other persons, no caption)` by more than the bootstrap CI, treat the caption channel as *potentially leaking* and report all caption-based gains **together with the person-blind version**.
4. **Manual audit**: 100 random val captions rated by the authors on (a) mentions of emotion/expression (yes/no), (b) hallucination (yes/no), (c) usefulness (1–3). Report rates.
5. **Prompt freeze**: the exact prompt and VLM version are hashed and frozen before captioning the test split.

---

## 7. Statistics, primary comparisons and decision rules

### 7.1 General rules
- **Seeds**: ≥ 5 training seeds for headline models (M1, M1\*, M4, M5, M6, M7), ≥ 3 for ablations. Report mean ± sd over seeds.
- **Confidence intervals**: **cluster bootstrap** over images/dialogues, ≥ 2000 replicates; in each replicate resample images once, compute the metric for each seed, average over seeds. 95 % percentile CI.
- **Paired comparisons**: differences between two variants use the **same** bootstrap replicates (paired bootstrap).
- **Multiplicity**: the primary family P1–P5 below uses **Holm–Bonferroni** correction at α = 0.05. All other analyses are labelled *exploratory* and reported without significance claims or with uncorrected CIs explicitly marked.
- **Smallest effect of interest (SESOI)**: Δ mAP ≥ 0.5 points (A) / Δ weighted-F1 ≥ 0.5 points (B) – to be revisited on val using seed noise before the freeze. A difference significant but below SESOI is called "negligible".
- **Negative results** are reported as such.

### 7.2 Primary comparisons

| ID | Comparison | Metric / subset | Supports |
|----|-----------|-----------------|----------|
| P1 | M5 vs **M1** | mAP on **F1** (clearly detectable) | H1 / RQ1 |
| P2 | M5 vs **M1\*** (target-only) | mAP on **F2 ∪ F3** | H1 / RQ1 |
| P3 | M6 vs M5 | mAP on all test | RQ3 |
| P4 | M7 vs M6 | AURC (and ECE) on all test | H3 / RQ4 |
| P5 | M6 vs M4 | `DC_V` under S-all discordant swap | H3 / RQ5 |

### 7.3 Decision rules (a priori)

| Hypothesis | Supported if | Refuted/weak if |
|------------|--------------|-----------------|
| H1 (context helps, most for ambiguous) | P1 or P2 significant (Holm) with Δ ≥ SESOI **and** gain on high-ambiguity tertile (B-face) larger than on low tertile, with the gain difference's bootstrap CI excluding 0 | Δ < SESOI or CI includes 0 on both P1 and P2 |
| H2 (channel-dependent) | leave-one-out / add-one ΔmAP differ across channels with non-overlapping CIs and per-subset patterns as predicted (posture on F2∪F3, caption/scene on ambiguous, negative/surprise categories) | all channels give similar ΔmAP |
| H3 (structured model better calibrated and context-sensitive) | P4 significant **and** ECE(M7) < ECE(M5) with CI excluding 0 **and** P5 significant | otherwise |
| H4 (conflict ↔ lower confidence) | Spearman(`conflict`, `u`) > 0 with CI excluding 0 on test **and** risk higher on high-conflict than on low-conflict | correlation ≈ 0 |
| RQ3 (bottleneck value) | P3 positive ≥ SESOI **or** (P3 ≈ 0 but `DC_V`/ECE/robustness improved) – both outcomes are informative; also compare with a VAD-only bottleneck | – |
| RQ5 (shortcuts) | reported, not a pass/fail: CRI, `Sel`, performance on partition D, M2-ctx performance | – |

If a pre-registered comparison cannot be run (e.g. subset too small), it is reported as "not evaluable" with the reason.

---

## 8. Reporting, reproducibility and sanity tests

### 8.1 Reporting template (every results table)
Columns: model | seeds | overall | F1 | F2 | F3 | B-low/med/high | high-conflict | misleading-ctx | ECE (pre / post scaling) | AURC. Each cell: mean ± sd and 95 % CI. A fixed table generator is used so formats don't drift.

### 8.2 Stored artefacts
- Per-sample predictions (scores, VAD, uncertainty, gate weights) per model/seed in `predictions/<model>/<seed>.parquet`, with sample IDs → metrics are **recomputable without GPU**.
- `subsets.parquet`, `donors.parquet` (donor IDs and seeds), `probe_set.jsonl`, `captions_v<hash>.jsonl`, `protocol_version.txt`.
- All of these have content hashes recorded in the report.

### 8.3 Sanity tests for the evaluation code (before any real results)
1. **Perfect predictor** (scores = labels) → mAP = 1, CCC = 1, ECE ≈ 0.
2. **Constant/prior predictor** (M0, train prevalence) → mAP ≈ category prevalence **of the evaluated split**; ECE is small after recalibration *on the split used for fitting* and is expected to be **larger on test** (prevalence shift, D2). Use this predictor to check that the reported val→test shift is the one the audit predicts.
3. **Label-shuffle control** (train on shuffled labels) → mAP ≈ prevalence level.
4. **Cross-check** the mAP/F1/ECE implementations against a reference library (`scikit-learn`, `torchmetrics`) on random data.
5. **Swap-metric unit tests** on a synthetic model that (a) ignores context (`SS = 0`, `CRI = 0`), (b) ignores the person (`CRI = 1`), (c) has a hand-coded context→valence rule (`DC_V = 1`).
6. **Subset determinism**: re-running subset assignment with the same weights gives identical IDs.
7. **No-leakage test**: no person ID in val/test appears in train; **no image appears in both train and test, or val and test** (0 / 0 in the audit); the known 383 train∩val images are listed in `train_val_shared_images.txt` and asserted equal to that set; donors never come from the sample's own image.

---

## 9. Parameters to fix during the data audit (from train/val only)

| Parameter | Initial value | Fixed by | Status |
|-----------|---------------|----------|--------|
| Face detector (name, version) | YuNet 2023mar | Pilot on ~200 val images | Chosen; downloaded to `C:\data\models\face_detection_yunet_2023mar.onnx` (232,589 bytes, SHA-256 `8F2383E4DD3CFBB4553EA8718107FC0423210DC964F9F4280604804ED2552FA4`, source opencv_zoo) |
| `τ_hi`, `τ_lo`, `s_clear`, margin `m` | 0.9, 0.5, 32 px, 10 % | Val subset sizes and manual audit | Detector run on all splits (`cache/faces_{train,val,test}.parquet`, raw scores, detector threshold 0.3). With the **untuned defaults** F1 / F2 / F3 = 31 / 55 / 14 % on val (train 31 / 55 / 15 %, test 32 / 55 / 13 %). Thresholds were open at that point: YuNet scores peak near 0.96 and the val median is 0.89, so `τ_hi = 0.9` is too strict (F1 would be 31 %). **First-pass manual audit** of 300 val tiles (100 per subset, `cache/audit/audit_val.csv`, drawn at `τ_hi = 0.8, τ_lo = 0.5, s_clear = 32`; F1 / F2 / F3 = 46 / 40 / 14 % of val) marked by the AI assistant, then **verified by the author (2026-11-18)** after a second AI spot-check. That spot-check of the 30 arguable verdicts and about 25 others, under the detectability definition of 2.1, flipped 13 verdicts (first-pass file kept as `audit_val_first_pass.csv`). Errors per 100 tiles after the spot-check: F1 16, F2 20, F3 11 (weighted 16.9 %; the first pass gave 11 % definite to 21 % strict). `scripts/compare_tau_hi.py` (`τ_lo = 0.5, s_clear = 32`; F1 error with 95 % bootstrap interval; F2 given as a range from "moved tiles all correct" to "all still errors"): `τ_hi = 0.80`: F1/F2/F3 = 46.2/39.5/14.3 % of val, F1 error 16.0 % [9–23]; `0.85`: 42.8/42.9/14.3 %, F1 13.5 % [7–20], F2 19–23 %; `0.88`: 37.6/48.1/14.3 %, F1 7.7 % [2–14], F2 16–25 %. F3 error is 11 % [5–17] at all three. **Choice (author, 2026-11-18): `τ_hi = 0.88, τ_lo = 0.5, s_clear = 32, m = 10 %`**, with no landmark-based validity check (`m` cannot be tested by the audit: it only widens the detector crop). **Resolved (author, 2026-11-18): the 10 % limit is kept as the acceptable error and nothing is tested further.** (i) F2 fails the 10 % rule under every `τ_hi` (best case 16 %); its errors are boxes that are not on a face (back or side of the head, ear, neck, torso, objects, background persons) and no threshold removes them. A landmark-based validity check was tried on the audited tiles (`scripts/check_face_validity_gui.py`) and rejected: only the eye-distance check separates (F2 error 20 → 13.4 %, still above 10 %, while 9 of 80 real F2 faces and 7 of 84 real F1 faces are lost; the other four checks fail on nothing because YuNet gives back-of-head boxes a face-like landmark layout), and 4 of the 20 F2 errors are real faces of other persons, which is a selection-rule problem. A selection-rule change would fix only those 4, not the 16 non-face boxes, and a second detector would need its own check for the same back-of-head errors; **neither is pursued. 2.1 is amended instead**: F2 is reported as "detector fired, possibly not a face" with its measured error, and the 10 % rule applies to F1 and F3 only; (ii) F3 is at 11 % [5–17 %], borderline rather than clearly failing, and is accepted as it is (4 of its 11 errors score 0.45–0.5, but lowering `τ_lo` trades against F2 false detections: 6 of 11 audited F2 tiles scoring 0.5–0.6 are errors, so `τ_lo = 0.5` stays); (iii, optional, not required) the sample was drawn at `τ_hi = 0.8`; the F1 estimate at 0.88 reuses its 78 retained tiles (interval 2–14 %), so a fresh sample at the final thresholds is optional but would tighten it |
| Annotator counts per split; availability of B-ann | train 1; val 4–16; test 2–5 | Data audit | **Done** (1.1); B-ann uses ≥ 3 annotators |
| Val-matched labels | 3 annotators, seed 0 | Section 1.2 | **Done**: `cache/val_matched.parquet` (3,334 val + 6,423 test persons; test rows are there for B-ann only, their `matched_categories` are never used for fitting) |
| Tertile boundaries (B-ann, B-face) | – | Val | B-ann **computed on val**: `d_cat` cut points 0.672 and 0.833. `d_cat` is discrete, so the groups are only roughly equal; check group sizes before the freeze. B-face open (needs M1) |
| Conflict threshold (top 20 %) | 20 % | Val | Open (needs M1, M2-ctx) |
| `δ_v` (misleading), `δ_V` (discordant swap) | 1.0, 2.0 | Val VAD distribution | **Checked**: scale 1–10 (integers). 33 % of val persons are ≥ 1 from the train valence mean (6.02); 27 % of random val pairs have `|ΔV| ≥ 2`, so both thresholds give populated subsets. Keep. |
| Donor quartile boundaries | – | Val | Open |
| Per-category thresholds `θ_k`, recalibration | – | Val-matched labels | Open (needs model) |
| `N_min` (min positives for calibration) | 50 | Val/test counts | **Done**: no category excluded (min test 137) |
| SESOI | 0.5 points | Seed noise on val | Open |
| Caption lexicon and VLM prompt | – | Pilot on ~100 images, then frozen | **Prepared, pilot not yet run.** Draft prompts (`target`: red box around the person; `person_blind`: box greyed out), the built-in emotion/expression lexicon (26 category names with inflections, common emotion words, facial-expression words; NRC EmoLex optional via `--nrc`), the setup hash (`prompt_hash`: prompts + model id + generation settings), the pilot sample (`cache/captions/pilot_val_100.csv`, 100 val persons, one per image, seed 0), the resumable runner and the report/audit-sheet tools are in `ctxemo/captioning/`. The VLM needs a GPU, so the pilot (`python -m ctxemo caption-run`, then `caption-report`) runs on Colab; the VLM wrapper is untested until then. Open: run the pilot (candidate VLMs), read the 100 captions, fill the audit sheet (emotion mention, hallucination, usefulness), revise the prompt if needed, then freeze prompt + VLM version + lexicon |

Outputs of this step: `data_audit.md` (label formats, counts, ranges) and `protocol_params.yaml`.

---

## 10. Freeze checklist

Before the first test-set evaluation of any model:

- [ ] `data_audit.md` complete (**done**); official splits verified (**done**); license/terms recorded (academic use only noted in `dataset_register.md`; request/grant dates and the licence wording are still to be added).
- [ ] All parameters in section 9 fixed and written to `protocol_params.yaml`.
- [ ] `subsets.parquet`, `donors.parquet` generated from val-fixed rules, hashed.
- [ ] Probe set written, expectations recorded, double-checked by a second person, hashed.
- [ ] VLM prompt, version and caption files frozen; leakage checks (section 6) done on val.
- [ ] Evaluation code passes all sanity tests (section 8.3) in CI.
- [ ] Primary comparisons P1–P5 and decision rules (section 7) unchanged since this draft, or amendments listed with date and reason.
- [ ] Reference models M1, M1\*, M2-ctx trained, frozen, and their hashes recorded (they define partitions B-face, C and D).

Amendments after the freeze are allowed only if documented in a changelog at the end of this file with date, reason, and whether any test data had been seen.

---

## Changelog
- *v0.1 (draft)* – initial protocol written before data access completed.
- *v0.2 (draft, 2026-11-18)* – incorporated the data audit (no model run; the audit did look at label statistics of the test split, see the disclosure at the end of this entry): section 1.1/1.2 added (annotator counts, shared train/val images, union-label prevalence shift, val-matched labels, handling of missing values, boxes and MELD clips); YuNet fixed as face detector; B-ann restricted to ≥ 3 annotators on a 3-annotator subset; recalibration extended with per-category affine; sanity tests 2 and 7 revised; section 9 updated with the audit results. Disclosure: the audit looked at **label statistics of the test split** (counts, annotator numbers, category prevalence) to find the issues in D2, and the choice of 3 annotators follows from the test annotator count. No test predictions or model results were seen, and no threshold was tuned on test.
- *v0.3 (draft, 2026-11-18)* – Section 2.1 rewritten: F1/F2/F3 are detectability tiers with an explicit definition of assignment error (F1/F2: box not on a face; F3: clearly detectable face missed), per-subset 10 % limit, author marking required, and detector or selection-rule substitution allowed before the freeze. Section 9 updated with a second AI spot-check of the face-subset audit (13 verdicts flipped), the `τ_hi` comparison (`scripts/compare_tau_hi.py`) and the choice `τ_hi = 0.88` (author-verified audit; a landmark validity check was tested and rejected); F2 still fails the 10 % rule (open). Section 7.2 tier name aligned. No test data or model results were used.
- *v0.4 (draft, 2026-11-18)* – Amendment before the freeze: the 10 % assignment-error limit is kept for F1 and F3; F3 (11 %, interval 5–17 %) is accepted as borderline; F2 (16–25 %) is reported as "detector fired, possibly not a face" with its measured error; YuNet and the selection rule are unchanged and no second detector is tested. Sections 2.1 and 9 updated. No test data or model results were used.
- *v0.5 (draft, 2026-11-18)* – Preparation of the caption pilot and the probe set, no protocol rule changed: section 4.4 records the draft status and target selection of the probe set (AI-drafted pairs, held-out pool of 30 % of val images that val-based fits must exclude, F3 under-represented); section 9 records the prepared caption tooling (pilot not yet run). Both items stay open in the freeze checklist. No test data or model results were used.
