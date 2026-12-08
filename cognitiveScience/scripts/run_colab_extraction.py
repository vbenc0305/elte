"""1-Click Google Colab Multimodal Feature Extraction Pipeline.

Extracts pretrained representations for the 4k stratified EMOTIC subset:
1. Target Face Embedding: ViT Face Expression (trpakov/vit-face-expression, 768-dim)
2. Situation Text Embedding: RoBERTa GoEmotions (SamLowe/roberta-base-go_emotions, 768-dim)
3. Scene Context Embedding: CLIP ViT-B/32 (openai/clip-vit-base-patch32, 512-dim)

Saves a compact ~15 MB `features_4k.npz` archive directly to Google Drive.
Run time on Colab GPU: ~10-15 minutes for 4,000 samples.

Usage on Colab:
    python scripts/run_colab_extraction.py \
        --annotations cache/emotic_subset_4k.parquet \
        --captions /content/drive/MyDrive/captions_4k.jsonl \
        --images-root data/emotic \
        --out /content/drive/MyDrive/features_4k.npz
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd
from PIL import Image

from ctxemo.data.categories import encode_categories
from ctxemo.data.crops import clip_bbox, crop_with_padding
from ctxemo.data.dataset import ImageResolver, load_image_rgb
from ctxemo.io_table import read_table


def extract_features(
    annotations_path: str,
    captions_path: str,
    images_root: str,
    out_path: str,
    batch_size: int = 32,
    device: str = "cuda",
) -> None:
    import torch
    from transformers import (
        AutoModel,
        AutoProcessor,
        AutoTokenizer,
        CLIPModel,
        CLIPProcessor,
    )

    dev = torch.device(device if torch.cuda.is_available() else "cpu")
    print(f"Using device: {dev}")

    df = read_table(annotations_path)
    resolver = ImageResolver(images_root)

    # 1. Load situation captions
    print(f"Loading captions from {captions_path}...")
    captions_map: dict[str, str] = {}
    if Path(captions_path).exists():
        with open(captions_path, encoding="utf-8") as f:
            for line in f:
                if line.strip():
                    r = json.loads(line)
                    if r.get("variant") in ("target", None):
                        captions_map[r["sample_id"]] = r["caption"]

    # 2. Initialize Pretrained Backbones
    print("Loading pretrained SOTA backbones...")
    # Face ViT
    face_model_id = "trpakov/vit-face-expression"
    face_proc = AutoProcessor.from_pretrained(face_model_id)
    face_model = AutoModel.from_pretrained(face_model_id).to(dev).eval()

    # Text RoBERTa
    text_model_id = "SamLowe/roberta-base-go_emotions"
    text_tok = AutoTokenizer.from_pretrained(text_model_id)
    text_model = AutoModel.from_pretrained(text_model_id).to(dev).eval()

    # Scene CLIP
    clip_model_id = "openai/clip-vit-base-patch32"
    clip_proc = CLIPProcessor.from_pretrained(clip_model_id)
    clip_model = CLIPModel.from_pretrained(clip_model_id).to(dev).eval()

    # Pre-allocate feature containers
    n = len(df)
    face_embs = np.zeros((n, 768), dtype=np.float32)
    text_embs = np.zeros((n, 768), dtype=np.float32)
    scene_embs = np.zeros((n, 512), dtype=np.float32)
    cats_mat = np.zeros((n, 26), dtype=np.float32)
    vad_mat = np.zeros((n, 3), dtype=np.float32)
    splits = []
    sample_ids = []
    has_face_arr = np.ones(n, dtype=bool)

    print(f"Extracting features across {n} samples in batches of {batch_size}...")

    with torch.no_grad():
        for i in range(0, n, batch_size):
            batch_df = df.iloc[i : i + batch_size]
            batch_face_imgs = []
            batch_scene_imgs = []
            batch_texts = []

            for row in batch_df.itertuples():
                # Load image
                img_path = resolver.resolve(row.folder, row.filename)
                full_img_rgb = load_image_rgb(img_path)
                h, w = full_img_rgb.shape[:2]

                # Bounding box crop
                box = clip_bbox((row.x1, row.y1, row.x2, row.y2), h, w)
                crop, _ = crop_with_padding(full_img_rgb, box)
                face_crop_pil = Image.fromarray(crop)
                scene_pil = Image.fromarray(full_img_rgb)

                batch_face_imgs.append(face_crop_pil)
                batch_scene_imgs.append(scene_pil)

                # Text description
                cap_text = captions_map.get(row.sample_id, "A person in a scene.")
                batch_texts.append(cap_text)

            # 1. Face ViT forward
            face_inputs = face_proc(images=batch_face_imgs, return_tensors="pt").to(dev)
            face_out = face_model(**face_inputs)
            # Take pooler output or mean token
            f_emb = face_out.last_hidden_state[:, 0].cpu().numpy()

            # 2. Text RoBERTa forward
            text_inputs = text_tok(batch_texts, padding=True, truncation=True, max_length=128, return_tensors="pt").to(dev)
            text_out = text_model(**text_inputs)
            t_emb = text_out.last_hidden_state[:, 0].cpu().numpy()

            # 3. Scene CLIP forward
            clip_inputs = clip_proc(images=batch_scene_imgs, return_tensors="pt").to(dev)
            pooled = clip_model.vision_model(pixel_values=clip_inputs["pixel_values"]).pooler_output
            s_emb = clip_model.visual_projection(pooled).cpu().numpy()

            # Store in pre-allocated arrays
            end_idx = min(i + batch_size, n)
            face_embs[i:end_idx] = f_emb
            text_embs[i:end_idx] = t_emb
            scene_embs[i:end_idx] = s_emb

            for j, row in enumerate(batch_df.itertuples()):
                idx = i + j
                cats_mat[idx] = encode_categories(list(row.categories))
                vad_mat[idx] = [
                    float(getattr(row, "valence", 5.0) or 5.0),
                    float(getattr(row, "arousal", 5.0) or 5.0),
                    float(getattr(row, "dominance", 5.0) or 5.0),
                ]
                splits.append(row.split)
                sample_ids.append(row.sample_id)

            if (i + batch_size) % (batch_size * 5) == 0 or (i + batch_size) >= n:
                print(f"Processed {min(i + batch_size, n)}/{n} samples...")

    # Save compact NPZ archive
    Path(out_path).parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(
        out_path,
        face_emb=face_embs,
        text_emb=text_embs,
        scene_emb=scene_embs,
        categories=cats_mat,
        vad=vad_mat,
        split=np.array(splits),
        sample_id=np.array(sample_ids),
        has_face=has_face_arr,
    )

    size_mb = Path(out_path).stat().st_size / (1024 * 1024)
    print(f"Successfully extracted {n} samples -> {out_path} ({size_mb:.2f} MB)")


def main() -> None:
    parser = argparse.ArgumentParser(description="Extract multimodal embeddings on Google Colab")
    parser.add_argument("--annotations", required=True, help="Path to emotic_subset_4k.parquet")
    parser.add_argument("--captions", required=True, help="Path to captions_4k.jsonl")
    parser.add_argument("--images-root", required=True, help="Path to EMOTIC images root folder")
    parser.add_argument("--out", required=True, help="Path for output features_4k.npz")
    parser.add_argument("--batch-size", type=int, default=32)
    args = parser.parse_args()

    extract_features(
        annotations_path=args.annotations,
        captions_path=args.captions,
        images_root=args.images_root,
        out_path=args.out,
        batch_size=args.batch_size,
    )


if __name__ == "__main__":
    main()
