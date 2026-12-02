# Dataset register

Plan step 1 ([`project_architecture_plan.md`](project_architecture_plan.md), section "Next steps"). One entry per dataset: licence, size, labels, splits.

Legend: **[verified]** = measured from the downloaded files on 2026-11-18; **[plan]** = taken from the architecture plan or the dataset papers, not yet checked against the files; **TBD** = must be filled in by hand.

Raw data lives in `emotic/` and `meld/` and is git-ignored (see [`.gitignore`](.gitignore)). Never commit or redistribute it.

## Overview

| | EMOTIC (Primary Dataset) | EMOTIC 4k Benchmark (Stratified Subset) | MELD (Deferred / Out of Scope) |
|---|---|---|---|
| **Status** | Downloaded, verified, complete | Generated (`ctxemo create-subset`) | Excluded to keep project scope clean |
| **Modality** | Images (person + scene context) | Images + VLM Situation Captions | Video + audio + dialogue |
| **Size** | 34,320 persons / 23,171 images | 4,000 persons / ~3,000 images | 13,708 utterances |
| **Splits** | Official PAMI splits | Clean 70% Train / 15% Val / 15% Test | 9,989 train / 1,109 dev / 2,610 test |
| **Image Leakage** | 383 images overlap train & val | **Zero (0) image overlap** across splits | N/A |

## EMOTIC

**Access / licence**
- Requested via: TBD (form / date requested / date granted)
- Licence terms: academic / research use only, as reported by the project owner (not yet checked against the licence text). Assume no redistribution. Keep the access email or terms page as proof, and fill in the request and grant dates.
- Release: the PAMI version (Kosti et al., TPAMI 2019), as confirmed by the project owner. The `README_demo.txt` shipped with the annotations still cites the earlier CVPR 2017 paper, which is only the citation text in that file. The size is consistent with the PAMI release: 34,320 people with 26 categories, matching the plan's "~34k annotated people".
- Cite both papers (CVPR 2017 and TPAMI 2019).
- Downloaded files [verified], both downloaded 2026-11-18:
  - `emotic/emotic.zip`, 3,600,529,213 bytes (3.35 GiB), images only.
  - `emotic/Annotations.zip`, 6,397,109 bytes, extracted to `emotic/Annotations/` (contains `Annotations.mat`, MATLAB demo scripts, `README_EMOTIC_annotationsStructure.pdf`).

**Size** [verified]
- 23,185 `.jpg` images in the zip, 3.66 GB uncompressed. 23,171 of them are annotated; the other 14 are unannotated and every annotated image is in the zip.
- 34,320 annotated people (rows in `cache/emotic_annotations.parquet`).
- By source folder (images in zip): `mscoco` 16,510; `framesdb` 4,869; `emodb_small` 1,374; `ade20k` 432.
- Layout: `emotic/<source>/images/*.jpg`, with macOS `.DS_Store` files that can be ignored.
- Person attributes: gender Male 22,149 / Female 12,171; age Adult 27,981 / Kid 3,204 / Teenager 3,135.

**Labels** [verified]
- 26 discrete categories, multi-label. Most frequent: Engagement 21,800, Anticipation 11,786, Happiness 11,534. Least frequent: Embarrassment 455, Pain 499, Anger 506 (counts over all people and annotators' combined labels).
- Valence, arousal, dominance (VAD), integer 1-10.
- Per person: body bounding box.
- Annotators: train has 1 annotator per person; val has on average 5.0 (max 16) and test 2.9 (max 5), with the combined label stored.

**Splits** [verified]

| Split | People | Images | Annotators / person | Label source |
|---|---|---|---|---|
| train | 23,706 | 17,077 | 1 | single |
| val | 3,334 | 2,088 | 5.0 avg | combined |
| test | 7,280 | 4,389 | 2.9 avg | combined |

- Splits are by person, not by image. 383 images appear in both train and val (different people on the same image); train/test and val/test do not overlap. Be careful with leakage when using scene context.
- Image split by source (train / val / test): `mscoco` 11,806 / 1,498 / 3,192; `framesdb` 4,162 / 383 / 707; `emodb_small` 812 / 163 / 399; `ade20k` 297 / 44 / 91.

**Known data issues** (reported by `build-annotations`)
- 230 boxes extend outside the recorded image size.
- 359 train rows have no VAD values (valence, arousal, dominance).
- 1 test row has no category.

**Local copy and audit** [verified]
- Images and `Annotations.mat` are extracted to `C:\data\emotic` (outside OneDrive). Set `CTXEMO_EMOTIC_ROOT` to that folder.
- `python -m ctxemo audit` ran and wrote [`data_audit.md`](data_audit.md). A spot check of 300 images found all of them, with no image size mismatches against the annotations.
- Target boxes are large: median short side 169 px, and only 0.2% are under 32 px.
- No category has fewer than 50 test positives.

## MELD

**Access / licence**
- Requested via: TBD (the dataset is distributed from https://affective-meld.github.io)
- Licence terms: TBD. The plan assumes a research dataset with access terms and no redistribution. The content is copyrighted *Friends* footage.
- Citation (from the dataset README) [verified]:
  - Poria et al., *MELD: A Multimodal Multi-Party Dataset for Emotion Recognition in Conversations* (2018).
  - Chen et al., *EmotionLines: An Emotion Corpus of Multi-Party Conversations*, arXiv:1802.08379 (2018).
- Version: 1.0, September 30th, 2018 (README) [verified].
- Downloaded file: `meld/MELD.Raw.tar.gz`, 10,878,146,150 bytes (10.1 GiB), downloaded 2026-11-18 [verified].

**Size** [verified]
- Nested archive: `MELD.Raw/{train,dev,test}.tar.gz` plus `README.txt`, `dev_sent_emo.csv` and `test_sent_emo.csv`. `train_sent_emo.csv` is inside `train.tar.gz`.
- 13,708 utterances in 1,432 dialogues; videos are `.mp4`.

| Split | Utterances (CSV rows) | Dialogues | Speakers | `.mp4` clips in archive | Video size |
|---|---|---|---|---|---|
| train | 9,989 | 1,038 | 260 | 9,989 | 7.88 GB |
| dev | 1,109 | 114 | 47 | 1,112 | 0.78 GB |
| test | 2,610 | 280 | 100 | 2,747 (+2,060 macOS `._*` files) | 2.24 GB (includes the `._*` files) |

- Clip counts differ from CSV rows in dev (+3) and test (+137). Test clips are in the folder `output_repeated_splits_test/`. Use the CSV rows as the ground truth and match clips by `dia<Dialogue_ID>_utt<Utterance_ID>`. Skip files starting with `._`.

**Labels** [verified]
- Emotion (7 classes, single label): neutral, joy, sadness, anger, surprise, fear, disgust.
- Sentiment (3 classes): positive, neutral, negative.
- CSV columns: `Sr No.`, `Utterance`, `Speaker`, `Emotion`, `Sentiment`, `Dialogue_ID`, `Utterance_ID`, `Season`, `Episode`, `StartTime`, `EndTime`.

| Emotion | train | dev | test |
|---|---|---|---|
| neutral | 4,710 | 470 | 1,256 |
| joy | 1,743 | 163 | 402 |
| surprise | 1,205 | 150 | 281 |
| anger | 1,109 | 153 | 345 |
| sadness | 683 | 111 | 208 |
| disgust | 271 | 22 | 68 |
| fear | 268 | 40 | 50 |

- Neutral makes up about 47% of train, so use weighted CE and macro-F1 as planned.

| Sentiment | train | dev | test |
|---|---|---|---|
| neutral | 4,710 | 470 | 1,256 |
| positive | 2,334 | 233 | 521 |
| negative | 2,945 | 406 | 833 |

**Splits**
- Official train / dev / test, as in the table above. No further splitting is needed.

## CAER / CAER-S (optional)

- **Decision: not used.** No access request, licence check or download is needed.

## Open items

1. Fill in the access dates and licence terms for EMOTIC and MELD.
