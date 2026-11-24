# ctxemo – context-aware emotion recognition (EMOTIC / MELD)

Code for the project described in [`project_architecture_plan.md`](project_architecture_plan.md), evaluated according to [`evaluation_protocol.md`](evaluation_protocol.md).

Status: **data layer + face/pose preprocessing + audit** (plan step 3). No models yet.

## Layout

```
ctxemo/
  paths.py               dataset / cache locations (env-var overridable)
  io_table.py            read/write .parquet or .csv
  data/
    categories.py        the 26 EMOTIC categories, multi-hot encoding
    annotations.py       Annotations.mat / CSV -> normalised table (+ validation, inspect_mat)
    crops.py             box + crop helpers
    dataset.py           EmoticDataset (map-style, torch-compatible, no torch import)
  preprocessing/
    face.py              face detection inside the target box (YuNet backend), raw scores stored
    subsets.py           F1 / F2 / F3 face subsets (protocol 2.1), thresholds tunable afterwards
    pose.py              pose backends (MediaPipe, untested) + keypoint normalisation
  audit.py               data_audit.md generator
  cli.py                 `python -m ctxemo <command>`
tests/                   synthetic-data tests (no real dataset needed)
```

## Environment

The local machine has Python 3.15 and **no NVIDIA GPU**. Everything in this repo (data layer, preprocessing, audit, tests) runs on CPU with a small dependency set. Model training later needs a CUDA GPU and, because torch/mediapipe wheels usually lag behind new Python versions, a **Python 3.10–3.12** environment. **Decision: training runs on a Google Colab GPU** (see section 7 of the plan for the resumable-jobs / cached-features / Drive workflow); the local machine is for development, tests, the data audit and CPU preprocessing.

```powershell
# venv OUTSIDE OneDrive (thousands of small files would otherwise be synced)
python -m venv "$env:LOCALAPPDATA\ctxemo-venv"
& "$env:LOCALAPPDATA\ctxemo-venv\Scripts\python.exe" -m pip install -r requirements.txt
& "$env:LOCALAPPDATA\ctxemo-venv\Scripts\python.exe" -m pytest -q
```

A venv with the core packages already exists at `%LOCALAPPDATA%\ctxemo-venv`.

### Where to keep the data (important)
This folder is inside **OneDrive**. EMOTIC and especially MELD are many GB and OneDrive would try to sync them. Prefer keeping datasets and caches outside OneDrive and pointing the code to them:

```powershell
$env:CTXEMO_EMOTIC_ROOT = "D:\data\emotic"        # images + Annotations.mat
$env:CTXEMO_MELD_ROOT   = "D:\data\meld"
$env:CTXEMO_CACHE_ROOT  = "D:\data\ctxemo_cache"  # annotation tables, detections, features
```
(`emotic/` and `meld/` inside this folder are git-ignored, but OneDrive syncing is separate from git.)

## Workflow once EMOTIC (PAMI version) is downloaded

```powershell
$py = "$env:LOCALAPPDATA\ctxemo-venv\Scripts\python.exe"

# 1. See the real structure of the annotation file (parsing assumptions are in annotations.py)
& $py -m ctxemo inspect-mat --mat <path>\Annotations.mat

# 2. Build the normalised annotations table (prints warnings from validation)
& $py -m ctxemo build-annotations --mat <path>\Annotations.mat
#    or, if the release has CSVs: --csv-dir <folder with train.csv val.csv test.csv>

# 3. Data audit -> data_audit.md (split sizes, annotators, VAD range, category counts, file spot-check)
& $py -m ctxemo audit --out data_audit.md

# 4. Face detection on the target boxes (YuNet ONNX from opencv/opencv_zoo, e.g. face_detection_yunet_2023mar.onnx)
& $py -m ctxemo detect-faces --split val --model <path>\face_detection_yunet_2023mar.onnx --out $env:CTXEMO_CACHE_ROOT\faces_val.parquet

# 5. F1/F2/F3 assignment (instant; re-run with other thresholds after the manual audit on val)
& $py -m ctxemo assign-subsets --faces <faces_val.parquet> --out <subsets_val.parquet>

# 6. Pose (needs mediapipe in a supported Python version)
& $py -m ctxemo detect-pose --split val --backend mediapipe --out <pose_val.npz>
```

Use in code:

```python
from ctxemo.data.dataset import EmoticDataset
ds = EmoticDataset("cache/emotic_annotations.parquet", images_root, split="val", crop_margin=0.1)
item = ds[0]   # image, target_crop, bbox, other_boxes, labels (26,), vad (3,), n_annotators, ...
```

## What is verified and what is not

| Part | Status |
|------|--------|
| Annotation parsing, table schema, dataset, crops, subsets, audit, CLI | Unit-tested on **synthetic** data (23 tests) |
| `.mat` loading | Tested with a real `.mat` file written by scipy, **but the field layout of the real EMOTIC release is assumed** → run `inspect-mat` first and adapt `annotations.py` if needed |
| YuNet backend | Parsing and box mapping tested with a fake detector; the real model is **not yet run** (needs the ONNX file) |
| MediaPipe pose backend | **Untested** (no mediapipe wheel for the local Python) |
| Image-size order in CSV releases | Assumed (rows, cols); the audit cross-checks it against the real images |

## Protocol parameters still to fix on validation data
Face thresholds `tau_hi`, `tau_lo`, `s_clear`, margin (defaults in `subsets.py`), and everything else listed in section 9 of the evaluation protocol. Detection scores are stored, so changing thresholds does not require re-running detection.
