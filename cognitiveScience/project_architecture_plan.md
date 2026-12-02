# Contextual Emotion Recognition – Project & Architecture Plan

> Semester project · **Machine learning informed by cognitive science** · follows up on [`contextual_theory_of_mind_intro.pptx`](contextual_theory_of_mind_intro.pptx)
> Status: **Data layer, metrics suite, and captioning pipeline complete; model architectures ready for training.**
> Version 3 – Scope streamlined for a professional portfolio deliverable: **Track A (EMOTIC – Face + Multimodal Situation Text + Scene)** is the complete deliverable. Video track (MELD) is removed to prioritize depth, thorough calibration, and counterfactual probe evaluation within compute budgets.

---

## 1. Background and goal

The intro deck argues that a face is only part of the story: the same facial cue can mean different things depending on the situation, and expressions are *cues to interpret*, not direct access to someone's inner state. The deck framed this as a human study and listed an AI model as a possible extension.

**This project makes the AI model the main focus.** Cognitive science is used as a *source of design principles and evaluation ideas* for the model, not as a topic of empirical human research:

| Cognitive-science idea | How it becomes an ML design element |
|------------------------|-------------------------------------|
| Context modulates the interpretation of an expression (deck slide 2) | Face-queried cross-attention over context tokens; counterfactual context-swap evaluation |
| Theory of Mind: reasoning about what someone feels *and why* (deck slide 3) | Appraisal / mental-state reasoning layer between features and emotion output |
| Appraisal theory (goal congruence, expectedness, agency, controllability) | Structured latent bottleneck + auxiliary targets (valence/arousal/dominance, VLM-derived pseudo-appraisals) |
| Emotion judgements are uncertain and subjective | Multi-label / distributional outputs, calibrated confidence, abstention |
| Humans combine face, body, scene, language, and social cues | Multi-channel encoders with missing-channel robustness |

### Goal
Build and evaluate a multimodal model that outputs a **hypothesis about a person's affective state** from facial expression **plus** context (scene, social interaction, language/situation description, body posture), and rigorously measure what each piece of context contributes compared with a face-only model.

### Research questions
| ID | Question |
|----|----------|
| RQ1 | Does adding context improve emotion recognition over a face-only model, especially on *ambiguous* faces (and when the face is small, occluded or missing)? |
| RQ2 | Which context channels contribute most (scene, body, social, text/situation caption)? Do the contributions differ for image data vs. dialogue video data? |
| RQ3 | Does a **cognitively structured** model (appraisal/ToM-inspired bottleneck) beat or complement an unstructured fusion model in accuracy, robustness to context swaps, and interpretability? |
| RQ4 | Is the model well calibrated – does it express more uncertainty when face and context disagree or when evidence is weak? |
| RQ5 | Does the model rely on **real evidence** or on **shortcuts** (e.g. "party scene → happy" regardless of the person)? |

### Hypotheses
- **H1** – Face + context > face-only in mAP/F1, with the largest gain on ambiguous or low-quality faces.
- **H2** – Gains are channel-dependent: scene/situation text help most on ambiguous negative/surprise categories, posture helps when the face is occluded or small.
- **H3** – An appraisal-structured model with uncertainty modelling is better calibrated (lower ECE) and more context-sensitive in plausible directions than plain fusion.
- **H4** – Face-only and context-only predictions *disagree* on a measurable subset, and the model's confidence is lower there.

### Non-goals
- No empirical study with human participants in the core plan (optional pilot only – see section 4.3).
- Not a system for diagnosing, monitoring, or scoring real people's emotions.
- Not a claim that inner emotional states can be read from observable signals.
- No deployment, no real-time product, no individual-level profiling.

---

## 2. Context channels

| # | Channel | What it captures | Example signal / feature | Priority |
|---|---------|------------------|--------------------------|----------|
| 1 | **Face** (baseline) | Facial expression | Face crop embedding (ViT Face Expression, 768-dim) | Core |
| 2 | **Situation description** | Explicit cause and situation of the emotion | VLM-generated situation caption (RoBERTa GoEmotions, 768-dim) | Core |
| 3 | **Scene / environment** | Place, background activity, and surrounding visual context | Scene embedding (CLIP ViT-B/32, 512-dim) | Core |
| 4 | **Body posture & gesture** | Upper/full-body posture, slumped/upright | Body-crop embedding / fallback when face is occluded | Core |
| 5 | **Counterfactual Probes** | Controlled situation modulation (*"won an award"* vs *"lost a job"*) | Author-written probe caption pairs for diagnostic evaluation | Core |

---

## 3. System architecture

### 3.1 High-level view

```mermaid
flowchart LR
    IN[Image or video clip<br/>+ transcript / audio if available] --> PRE[Preprocessing: person detection,<br/>target-person selection, crops]
    PRE --> CAP[VLM captioner: situation description]

    PRE --> F[Face encoder]
    PRE --> B[Body / posture encoder]
    PRE --> S[Scene encoder]
    PRE --> SO[Social-interaction encoder]
    PRE --> A[Audio encoder - Track B]
    PRE --> T[Text encoder<br/>transcript - Track B]
    CAP --> T2[Text encoder<br/>situation caption]

    F --> FUS
    B --> FUS
    S --> FUS
    SO --> FUS
    A --> FUS
    T --> FUS
    T2 --> FUS

    FUS[Context-aware fusion<br/>face-queried cross-attention + gating<br/>+ temporal module for video] --> RSN[Appraisal / ToM reasoning bottleneck]
    RSN --> HEADS[Heads: 26 EMOTIC categories, VAD,<br/>7 MELD emotions]
    HEADS --> UNC[Uncertainty, calibration, abstention]
    UNC --> OUT[Output: distribution, VAD, confidence,<br/>abstain flag, channel contributions]
```

### 3.2 Layers

**A. Input & preprocessing**
- Track A: one image + bounding box of the **target person** (EMOTIC provides it). Track B: a short clip for one utterance, with the speaking person as target.
- Person detection / tracking for all other people in the frame (social channel).
- Crops: face crop (when a face is detectable), upper/full-body crop, full frame (scene), and a *target-person mask* so the model knows whom the label refers to.
- Text: transcript + N preceding dialogue turns (Track B); VLM caption (both tracks).
- **Missing channels are first-class**: many EMOTIC people have no usable face (small, occluded, back view). Missing inputs are replaced by a learned "missing" token, with modality dropout in training. Face presence is stored as a flag so that results can be sliced by it.

**B. Modality encoders** (pretrained backbones, frozen at first, partially fine-tuned later, e.g. with LoRA)

| Encoder | Candidate models/tools | Output |
|---------|------------------------|--------|
| Face | ViT Face Expression (`trpakov/vit-face-expression`, AffectNet-pretrained) | 768-dim embedding |
| Text / Situation | RoBERTa GoEmotions (`SamLowe/roberta-base-go_emotions`) | 768-dim embedding |
| Scene Context | CLIP Image Encoder (`openai/clip-vit-base-patch32`) | 512-dim embedding |
| Body Fallback | Body-crop embedding (used when face is in F3 tier) | Embedding |
| VLM Captioner | Qwen2-VL (`Qwen/Qwen2-VL-2B-Instruct`) with red target box prompting | Single situation description |

All encoders project into a shared dimension `d` (e.g. 256–512) with a modality-type embedding.

**C. Context-aware fusion** (compared in experiments, cheapest → richest)
1. **Concatenation** (early fusion) – naive baseline.
2. **Late fusion** – per-modality classifiers averaged/stacked.
3. **Face-queried cross-attention** – the face (or, if absent, body) embedding is the query; context tokens are keys/values. This implements "expression as cue, context as interpretive frame".
4. **Gated multimodal fusion** – learned per-sample channel weights, used for interpretability (which channel mattered).
5. (Track B) A **temporal transformer / GRU** over per-turn fused representations for dialogue context.

**D. Appraisal / ToM-inspired reasoning bottleneck**
Instead of mapping features directly to labels, route them through a small, interpretable intermediate layer:
- **Dimensions**: valence, arousal, dominance (supervised directly by EMOTIC VAD), plus appraisal-style dimensions – goal congruence, expectedness, agency (self / other / circumstance), controllability, certainty.
- **Supervision reality check**: no dataset in scope has human appraisal labels. VAD is real supervision; the other dimensions are **weak targets** from VLM-generated pseudo-labels, or left as unsupervised latent units regularised for disentanglement. Their usefulness is tested by ablation, not assumed.
- The emotion heads read from this bottleneck (optionally plus a residual path).
- The VLM caption doubles as a **rationale** for qualitative analysis; it is not the predictor.
- **Key ablation (RQ3)**: bottleneck vs. no bottleneck vs. VAD-only bottleneck.

**E. Uncertainty & calibration**
- Multi-label sigmoid outputs (EMOTIC) and softmax (MELD), reported as distributions/top-k.
- Uncertainty via deep ensembles / MC-dropout, or an evidential head; temperature scaling.
- **Abstention** when predictive entropy is high or face-only and context-only predictions strongly conflict.
- A **conflict score** between the face-only branch and the context-only branch (the "same face, different context" case from the deck).

**F. Output**
```json
{
  "emotion_scores": {"sadness": 0.62, "suffering": 0.41, "anxiety": 0.33, "...": 0.0},
  "valence": 3.1, "arousal": 5.8, "dominance": 4.0,
  "confidence": 0.46,
  "abstain": false,
  "channel_contributions": {"face": 0.28, "text": 0.32, "scene": 0.12, "posture": 0.18, "social": 0.10},
  "rationale": "Optional VLM-generated situation description"
}
```
Outputs are always worded as *hypotheses*, in line with the deck.

### 3.3 Training recipe (proposed)
- **Losses**: multi-label BCE or asymmetric loss (EMOTIC 26 categories); CCC / smooth-L1 for VAD; weighted cross-entropy (MELD, class-imbalanced); auxiliary losses for appraisal targets; optional consistency loss between face-only and full-model predictions.
- **Stages**: (1) per-channel encoders and single-channel baselines; (2) frozen encoders + train fusion + bottleneck; (3) partial fine-tuning (LoRA / last blocks); (4) post-hoc calibration.
- **Regularisation against shortcuts**: modality dropout, context-swap augmentation (swap scene/caption between samples with a consistency-aware loss), and class-balanced sampling.
- **Multi-track training**: shared fusion/bottleneck, track-specific heads and a coarse-taxonomy mapping (section 4.2).

### 3.4 Repository layout

Implemented so far (see [`README.md`](README.md)); items marked *(future)* are not written yet. The code is a Python package `ctxemo`:

```
cognitiveScience/
├── project_architecture_plan.md      # this file
├── evaluation_protocol.md
├── README.md, pyproject.toml, requirements.txt, .gitignore
├── contextual_theory_of_mind_intro.pptx
├── ctxemo/
│   ├── data/                         # categories, annotations table, crops, EmoticDataset
│   ├── preprocessing/                # face detection, F1/F2/F3 subsets, pose
│   ├── audit.py, cli.py, paths.py, io_table.py
│   ├── encoders/                     # (future) face, body, scene, social, text, audio, video
│   ├── fusion/                       # (future) concat, late, cross-attention, gated, temporal
│   ├── heads/                        # (future) appraisal bottleneck, emotion/VAD heads, uncertainty
│   ├── captioning/                   # (future) VLM captions and pseudo-appraisal generation
│   └── evaluation/                   # (future) metrics, calibration, swap probes, bias audit
├── tests/                            # synthetic-data unit tests
├── experiments/                      # (future) configs for baselines and ablations
└── reports/                          # (future)
```

---

## 4. Data plan

### 4.1 Primary and secondary datasets (decision: EMOTIC primary)

| Role | Dataset | Content | Why |
|------|---------|---------|-----|
| **Primary (Track A, images)** | **EMOTIC** | ~23k in-the-wild images, ~34k annotated people; each person with a bounding box, **26 emotion categories (multi-label)** and **valence/arousal/dominance** (continuous, roughly 1–10 scale); includes scene and body context. Val/test people have multiple annotators in the original release, which gives a measure of label ambiguity | Built for context-based emotion recognition; the target person is localised; multi-label + VAD fits the appraisal bottleneck; published baselines allow sanity checks (reported mAP is in the high-20s to low-30s %, so the task is hard and honest gains are meaningful) |
| **Secondary (Track B, video)** | **MELD** | ~13k utterances, ~1.4k multi-party dialogues from *Friends*; video + audio + transcript; 7 emotion classes (+ sentiment) | Gives real text, speech prosody, dialogue/temporal and multi-person social context, which EMOTIC lacks; widely used with published baselines |
| Optional | CAER / CAER-S | TV-show clips/frames, 7 emotions, context-aware by design | Similar spirit to EMOTIC; access terms to be checked, not required |
| Encoder pretraining | AffectNet / RAF-DB / FER2013 | Face-only emotion images | Face encoder, and face-only baseline reference |
| Encoder pretraining | GoEmotions, DailyDialog | Text-emotion corpora | Text encoder fine-tuning |
| Encoder pretraining | BoLD | Body-movement emotion annotations | Posture channel (optional) |
| Extension | IEMOCAP | Dyadic acted sessions (audio/video/text) | Prosody extension, out-of-domain test |

**Why not MELD as the primary?** Its 7-class single-label task and heavy class imbalance (neutral dominates), acted TV-show domain, and small number of distinct speakers make it a good secondary benchmark but a weaker base for studying *visual* context. **Why not CAER as the primary?** Access and licensing are less clear, and EMOTIC offers richer labels (26 categories, VAD) and a stronger published baseline ecosystem.
Note: all dataset facts above are from memory; verify sizes, splits and licences when building the data register (section 11).

### 4.2 Label space (decision: EMOTIC 26 + VAD, plus a coarse mapping)
- **Primary label space**: EMOTIC's 26 discrete categories (multi-label) + VAD continuous.
- **Track B** uses MELD's 7 classes; they are mapped many-to-one to / from a **coarse taxonomy** (e.g. joy, sadness, anger, fear, surprise, disgust, neutral) that also covers the matching EMOTIC categories. VAD acts as a shared continuous space (for MELD, via category-to-VAD prototypes, treated as weak targets).
- Cross-track results are always reported **per dataset in native label space**, and additionally on the coarse taxonomy.

### 4.3 Situation descriptions and counterfactual probe sets (decision: both caption sources)
- **VLM-generated captions** for all EMOTIC images (target-person-aware prompt, cached). Captions must not leak the label: prompt for the *situation*, not the *emotion*, and filter emotion words; measure leakage by comparing a caption-only model with a lexicon-based check.
- **Author-written captions** for a small controlled **probe set** (a few hundred items), e.g. an ambiguous face paired with Context A *"just received unexpected bad news"* vs. Context B *"listening to a surprising story"* – the deck's example, now used to probe **the model**, not human participants.
- **Automatic swap probes**: same target person, scene/caption replaced from another image with a different emotion profile.
- **Human reference without a participant study**: use EMOTIC's multi-annotator disagreement as the measure of intrinsic ambiguity. An optional, *non-core* small pilot (a few annotators rating the probe set) can be added later only if time allows.

### 4.4 Data issues to plan for
- **Label noise and subjectivity**: keep multi-annotator information and soft labels where available.
- **Class imbalance**: some EMOTIC categories (e.g. engagement, anticipation) are very frequent and others rare; use macro-averaged metrics and balanced sampling. MELD is dominated by neutral.
- **No usable face**: EMOTIC includes many targets with tiny, occluded or absent faces. Define the evaluation subsets explicitly: *face-detectable*, *face-small/occluded*, *no face*. The face-only baseline is evaluated on the first subset and falls back to the body crop elsewhere.
- **Acted vs. in-the-wild** domain gap: report per dataset, never merge silently.
- **Splits**: use the official splits; for any custom split, split by image/scene/dialogue and speaker, never by frame or person within the same image/dialogue.
- **Caption leakage**: see 4.3.
- **Privacy & licensing**: use datasets only under their licences (EMOTIC/MELD are research datasets with access terms); no scraping of personal images; no redistribution.

---

## 5. Experimental design

### 5.1 Baselines and model variants
| ID | Model | Purpose |
|----|-------|---------|
| M0 | Majority class / priors | Sanity floor |
| M1 | **Face-only** (with body-crop fallback reported separately) | Main baseline: "looking at a face alone" |
| M2 | Body-crop only; Scene-only; Text/caption-only (context-only variants) | How much each signal carries alone; shortcut detection |
| M3 | Face + each single channel | Per-channel contribution |
| M4 | Face + all channels, concatenation | Naive multimodal baseline |
| M5 | Face + all channels, cross-attention + gating | Proposed fusion |
| M6 | M5 + appraisal bottleneck | Cognitively structured model (RQ3) |
| M7 | M6 + uncertainty/abstention | Full model (RQ4) |
| Ref | Published EMOTIC baseline (body + scene two-stream) and MELD baselines | Sanity reference, re-implemented or quoted |

### 5.2 Key experiments
1. **Channel ablation** – add one channel at a time / remove one at a time; report ΔmAP / ΔF1 (RQ2).
2. **Ambiguity stratification** – split by face ambiguity (face-only entropy, annotator disagreement, face presence/size) and report gains per stratum (H1).
3. **Counterfactual context swap** – same target, swapped scene/caption (automatic swaps + author-written probe set). Measure *direction* (do predictions move toward plausible categories/VAD?), *magnitude*, and *selectivity* (does swapping irrelevant context leave predictions stable?) (RQ5).
4. **Conflict and abstention** – cases where face-only and context-only predictions disagree; check confidence drops and risk–coverage improves (H3, H4).
5. **Bottleneck study** – M5 vs. M6 vs. VAD-only bottleneck; also inspect whether bottleneck units correlate with VAD and VLM appraisal tags (RQ3).
6. **Robustness** – blurred/occluded face, missing transcript/audio/caption, resolution drops, using modality dropout at test time.
7. **Cross-dataset generalisation** – coarse-taxonomy transfer EMOTIC ↔ MELD, and an out-of-domain test on IEMOCAP (optional).
8. **Shortcut analysis** – context-only model performance, attribution maps, and performance on a "context-misleading" subset (e.g. negative emotion in a festive scene).

### 5.3 Metrics
- **EMOTIC**: mean average precision (mAP) over 26 categories, per-category AP, VAD MAE and CCC; top-k F1 where useful.
- **MELD**: weighted F1 and macro-F1, per-class F1.
- **Calibration**: ECE (multi-label variant per category), Brier score, NLL, reliability diagrams.
- **Selective prediction**: risk–coverage curve / AURC with abstention.
- **Context-swap metrics**: swap sensitivity, directional consistency, selectivity (defined in the evaluation protocol before running).
- **Statistics**: ≥3–5 seeds, bootstrap CIs, paired tests between variants; report negative results.
- **Fairness / bias audit** (audit variables only): metrics by perceived age group, perceived gender, and skin-tone proxies where annotations exist, using EMOTIC's available person attributes and a documented, limited annotation of subsets if needed.

---

## 6. Ethics, responsible AI, and risks

| Risk | Mitigation |
|------|------------|
| **Overclaiming "mind reading"** | Outputs are hypotheses with uncertainty; keep the deck's disclaimer in every report. |
| **Validity of emotion inference** | Treat labels as *perceived/annotated* emotion; discuss limits (e.g. critiques of fixed expression-to-emotion mappings). |
| **Demographic and cultural bias** | Bias audit per subgroup; no demographic attributes as inputs; document dataset skews (e.g. Western TV-show and web-image domains). |
| **Misuse (surveillance, hiring, education, workplace)** | Research prototype only; no deployment, no released demo on real people. Emotion recognition in workplaces/education is prohibited or restricted under the **EU AI Act** and regulated elsewhere. |
| **Privacy & licences** | Only licensed research data under their terms; no redistribution of images; no new personal data collected in the core plan. |
| **Spurious context shortcuts** | Context-only baselines, swap tests, misleading-context subset, shortcut report. |
| **VLM caption leakage / hallucination** | Situation-only prompts, emotion-word filtering, leakage check; captions treated as noisy features and tested with and without. |
| **Dataset licence restrictions** | Track licence per dataset in the data register before downloading. |

(An optional human pilot, if ever added, requires informed consent, anonymised data and a check of the university's ethics requirements.)

---

## 7. Tech stack (proposed)

- **Language / framework**: Python, PyTorch, Hugging Face Transformers / PEFT (LoRA).
- **Vision**: OpenCV, MediaPipe / MMPose, an off-the-shelf person and face detector, OpenFace / py-feat (AUs), CLIP, Places365.
- **Text/audio**: Hugging Face (RoBERTa/DeBERTa, wav2vec2, Whisper), openSMILE.
- **VLM captioning**: an open-weights vision-language model run locally or on a GPU cluster; captions cached to disk.
- **Experiment tracking**: Weights & Biases or MLflow; YAML configs (Hydra).
- **Analysis**: pandas, scikit-learn, statsmodels, matplotlib/seaborn, Jupyter.
- **Compute (Hybrid: Colab GPU Feature Extraction + Local Laptop Training)**:
  - **Google Colab GPU (~15–20 min single session)**: Runs `Qwen2-VL-2B-Instruct` for situation captioning and extracts embeddings for face (`trpakov/vit-face-expression`), text (`SamLowe/roberta-base-go_emotions`), and scene (`openai/clip-vit-base-patch32`) on the 4k stratified subset. Saves `features_4k.npz` (~15 MB) to Google Drive.
  - **Local Laptop (Instant CPU Execution)**: Trains the classification and cross-attention fusion heads ($M_1, M_3, M_4$) directly on local CPU/Apple Silicon in seconds per epoch. Evaluates mAP, CCC, 15-bin equal-mass ECE, AURC, and counterfactual probe swaps.
- **Reproducibility**: fixed seeds, pinned environment file, versioned split files, cached features keyed by data/model version.

---

## 8. Work packages and timeline (semester, ~12 weeks)

Team size is not a constraint, so the work is organised into workstreams that can run in parallel; with fewer people, run them in the order listed.

### Workstreams
| WS | Content | Depends on |
|----|---------|-----------|
| WS1 | Data: dataset register, 4k stratified splits, face preprocessing, caching | – |
| WS2 | SOTA Encoders: Face ViT, Text RoBERTa, CLIP scene extraction | WS1 |
| WS3 | VLM single-target captioning, leakage checks, counterfactual probe set | WS1 |
| WS4 | Context-aware fusion (Cross-Attention & Gated MLP), uncertainty | WS2, WS3 |
| WS5 | Evaluation suite: mAP, VAD CCC, 15-bin ECE calibration, selective prediction, swap probes | parallel |
| WS6 | Analysis and portfolio documentation | all |

### Timeline
| Weeks | Milestone | Deliverable |
|-------|-----------|-------------|
| 1–2 | Literature review (context-aware emotion recognition, appraisal theory, multimodal fusion, calibration); data register and licence/access requests | Literature summary, data register |
| 3–4 | Preprocessing pipeline, **face-only baseline (M1)** and EMOTIC reference baseline; evaluation suite skeleton | Reproducible baseline + metrics |
| 4–6 | Single-channel and face+channel models (M2–M3); VLM captions generated; probe set written | Per-channel results, caption cache |
| 6–8 | Fusion (M4–M5); start Track B pipeline | Fusion results, MELD baseline |
| 8–9 | Appraisal bottleneck (M6), uncertainty/abstention (M7) | Full model + ablations |
| 9–11 | Experiments 2–8: ambiguity, swap, conflict, bottleneck study, robustness, cross-dataset, shortcuts | Result tables and plots |
| 11–12 | Bias audit, error analysis, final report and presentation | Report, slides, clean repo |

Extensions (IEMOCAP, BoLD pretraining, optional human pilot) only if there is slack.

### Milestone gates
- **G1 (week 4)**: face-only and published-style EMOTIC baselines reproduce numbers in a plausible range.
- **G2 (week 7)**: at least one context channel shows a measurable gain over face-only, or the plan is revised.
- **G3 (week 10)**: full model and core experiments complete; remaining time reserved for analysis and writing.

---

## 9. Risks to the project plan

| Risk | Likelihood | Impact | Mitigation |
|------|------------|--------|------------|
| Dataset access delays (EMOTIC / MELD request forms) | Medium | High | Request access in week 1; develop pipeline on face/text corpora that are openly downloadable meanwhile. |
| Context shows little gain over face-only | Medium | Medium | Still a valid result; ambiguity-stratified and face-absent analyses often show where context helps; report honestly. |
| Appraisal bottleneck does not help | Medium | Medium | Framed as an ablation (RQ3), not an assumption; VAD-only variant is a fallback. |
| VLM captions leak labels or hallucinate | Medium | Medium | Situation-only prompts, filtering, with/without-caption ablation. |
| Too many channels / two tracks for one semester | High | Medium | Track A (EMOTIC) is complete on its own; Track B is added once G2 is met. |
| Label-space mismatch between tracks | Medium | Medium | Coarse taxonomy + VAD; per-dataset reporting. |
| Compute limits (video, VLM, fine-tuning) | Medium | Medium | Precomputed embeddings, smaller backbones, subsample frames, caption once and cache. |
| Colab session limits (disconnects, GPU type, wiped disk) | High | Medium | Resumable jobs, checkpoints and caches on Drive, one config + seed per run, avoid multi-hour single jobs; consider Colab Pro or the university cluster as a fallback. |

---

## 10. Decisions

| # | Question | Decision |
|---|----------|----------|
| 1 | Emotion taxonomy | **EMOTIC's 26 categories (multi-label) + VAD continuous (1–10)** |
| 2 | Primary dataset | **EMOTIC** (representative stratified subset of 4,000 samples, ~3,000 images, clean 70/15/15 image-disjoint splits) |
| 3 | Image or video | **Image + Situation Text only** (Video / MELD dropped to keep scope focused and self-contained) |
| 4 | Situation descriptions | **Single target-situation description** generated by Qwen2-VL with emotion lexicon filtering |
| 5 | Encoders | **Pretrained SOTA backbones**: ViT Face Expression + RoBERTa GoEmotions + CLIP Image ViT |
| 6 | Training compute | **Hybrid**: Colab GPU for one-time feature extraction (~15–20 min) $\rightarrow$ local laptop CPU for training heads and evaluating metrics |

### Remaining small questions
- Final choice of VLM captioner and face/pose toolchain (decide after a quick pilot on ~100 EMOTIC images).
- Whether to include IEMOCAP or the optional human pilot at the end (decide at gate G3).

---

## 11. Next steps

1. Request access to EMOTIC and MELD (and check CAER); build the dataset register (licence, size, labels, splits).
2. Write the evaluation protocol: metrics, face-detectable subsets, swap-probe definitions – **before** running model experiments. → draft in [`evaluation_protocol.md`](evaluation_protocol.md).
3. ✅ (code written, tested on synthetic data) Set up repository skeleton and environment; implement the data loaders and face/body/pose preprocessing for EMOTIC. **Still to do on the real data:** `inspect-mat`, build the annotations table, run the audit, run YuNet and pose (see [`README.md`](README.md)).
4. Implement and validate the face-only baseline (M1) and the published-style EMOTIC reference baseline.
5. Pilot VLM captioning on ~100 images and check for label leakage.
