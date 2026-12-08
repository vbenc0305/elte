"""Pack everything needed for captioning + feature extraction on Colab into one zip.

    python scripts/pack_pilot.py            # -> <emotic root>/../colab_pilot.zip
    python scripts/pack_pilot.py --out X.zip

Contains: the `ctxemo` package, pyproject.toml, requirements.txt, scripts/run_colab_extraction.py, the caption manifest
(default: the 4k subset manifest), the subset table, the images the manifest lists (same folder layout as the EMOTIC
root) and RUN_ON_COLAB.md. The datasets are licensed for research use, so keep the zip private (do not publish it).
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

README = """# Captioning + feature extraction on Google Colab

1. Runtime > Change runtime type > GPU (T4 is enough). Mount Drive, upload this zip to the session (or Drive), unzip it.
2. Install:
       %cd colab_pilot
       !pip install -q -e .[ml]
3. Smoke test (3 images):
       !python -m ctxemo caption-run --sample cache/captions/manifest_4k.csv --images-root data/emotic --limit 3 --out out/smoke.jsonl
   Read out/smoke.jsonl to verify the target-situation description.
4. Full caption generation (point --out at Drive so a disconnect loses nothing; re-running resumes):
       !python -m ctxemo caption-run --sample cache/captions/manifest_4k.csv --images-root data/emotic --out /content/drive/MyDrive/captions_4k.jsonl
5. Feature extraction:
       !python scripts/run_colab_extraction.py --annotations cache/emotic_subset_4k.parquet --captions /content/drive/MyDrive/captions_4k.jsonl --images-root data/emotic --out /content/drive/MyDrive/features_4k.npz
6. Download features_4k.npz (and the captions .jsonl) and train locally:
       python -m ctxemo train --features features_4k.npz --model cross_attn --out artifacts/m4.pt
"""


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--sample", default=str(paths.cache_root() / "captions" / "manifest_4k.csv"))
    ap.add_argument("--annotations", default=str(paths.cache_root() / "emotic_subset_4k.parquet"))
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
        z.write(REPO / "scripts" / "run_colab_extraction.py", f"{root}/scripts/run_colab_extraction.py")
        z.write(a.sample, f"{root}/cache/captions/{Path(a.sample).name}")
        z.write(a.annotations, f"{root}/cache/{Path(a.annotations).name}")
        # several persons can share one image: write each image once
        for row in sample.drop_duplicates(["folder", "filename"]).itertuples(index=False):
            src = resolver.resolve(row.folder, row.filename)
            z.write(src, f"{root}/data/emotic/{row.folder.strip('/')}/{row.filename}")
            n_img += 1
        z.writestr(f"{root}/RUN_ON_COLAB.md", README)
    print(f"wrote {a.out}: {n_img} images, {Path(a.out).stat().st_size / 1e6:.1f} MB")


if __name__ == "__main__":
    main()
