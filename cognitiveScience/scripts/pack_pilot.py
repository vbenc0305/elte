"""Pack everything needed for the caption pilot on Colab into one zip.

    python scripts/pack_pilot.py            # -> <emotic root>/../colab_pilot.zip  (default: C:\\data\\colab_pilot.zip)
    python scripts/pack_pilot.py --out X.zip

Contains: the `ctxemo` package, pyproject.toml, requirements.txt, the pilot sample table, the ~100 images it lists
(same folder layout as the EMOTIC root) and RUN_ON_COLAB.md. The datasets are licensed for research use, so keep the
zip private (do not publish it).
"""

from __future__ import annotations

import argparse
import sys
import zipfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))

from ctxemo import paths  # noqa: E402
from ctxemo.data.dataset import ImageResolver  # noqa: E402
from ctxemo.io_table import read_table  # noqa: E402

README = """# Caption pilot on Colab

1. Runtime > Change runtime type > GPU (T4 is enough). Upload this zip to the session (or Drive) and unzip it.
2. Install:
       %cd colab_pilot
       !pip install -q -e .[ml]
3. Smoke test (3 images, both variants):
       !python -m ctxemo caption-run --sample cache/captions/pilot_val_100.csv --images-root data/emotic --limit 3 --out out/smoke.jsonl
   Read out/smoke.jsonl. If the wrapper in ctxemo/captioning/vlm.py fails, send the traceback back.
4. Full pilot (100 images x 2 variants). Point --out at Drive so a disconnect loses nothing; re-running resumes:
       !python -m ctxemo caption-run --sample cache/captions/pilot_val_100.csv --images-root data/emotic --out /content/drive/MyDrive/pilot_qwen2vl2b.jsonl
5. Download the .jsonl. Locally:
       python -m ctxemo caption-report --captions pilot_qwen2vl2b.jsonl --audit-out cache/captions/audit_pilot.csv
6. Another VLM: add --model <hf id> (the wrapper is written for Qwen2-VL models) and use a different --out.
"""


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--sample", default=str(paths.cache_root() / "captions" / "pilot_val_100.csv"))
    ap.add_argument("--images-root", default=str(paths.emotic_root()))
    ap.add_argument("--out", default=str(paths.emotic_root().parent / "colab_pilot.zip"))
    a = ap.parse_args()

    sample = read_table(a.sample)
    resolver = ImageResolver(a.images_root)
    root = "colab_pilot"
    n_img = 0
    with zipfile.ZipFile(a.out, "w", zipfile.ZIP_DEFLATED) as z:
        for f in sorted((REPO / "ctxemo").rglob("*")):
            if f.is_file() and "__pycache__" not in f.parts and f.suffix != ".pyc":
                z.write(f, f"{root}/{f.relative_to(REPO).as_posix()}")
        for name in ("pyproject.toml", "requirements.txt"):
            z.write(REPO / name, f"{root}/{name}")
        z.write(a.sample, f"{root}/cache/captions/pilot_val_100.csv")
        for row in sample.itertuples(index=False):
            src = resolver.resolve(row.folder, row.filename)
            z.write(src, f"{root}/data/emotic/{row.folder.strip('/')}/{row.filename}")
            n_img += 1
        z.writestr(f"{root}/RUN_ON_COLAB.md", README)
    print(f"wrote {a.out}: {n_img} images, {Path(a.out).stat().st_size / 1e6:.1f} MB")


if __name__ == "__main__":
    main()
