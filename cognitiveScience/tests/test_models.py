"""Unit tests for emotion recognition models, fusion architectures, and training engine."""

from __future__ import annotations

import numpy as np
import pytest
import torch
from torch.utils.data import DataLoader

from ctxemo.models import (
    CrossAttentionFusionModel,
    EmotionHead,
    FaceOnlyModel,
    FeatureDataset,
    GatedFusionModel,
    LateFusionModel,
    MultiTaskEmotionLoss,
    evaluate_model,
    train_epoch,
    train_model,
)


def test_emotion_head() -> None:
    B, in_dim = 4, 128
    head = EmotionHead(in_features=in_dim, n_categories=26, hidden_dim=64)
    x = torch.randn(B, in_dim)

    out = head(x)
    assert out["cat_logits"].shape == (B, 26)
    assert out["cat_probs"].shape == (B, 26)
    assert out["vad_pred"].shape == (B, 3)
    # VAD should be in [1.0, 10.0]
    assert (out["vad_pred"] >= 1.0).all() and (out["vad_pred"] <= 10.0).all()


def test_face_only_model() -> None:
    B = 4
    model = FaceOnlyModel(face_dim=768, hidden_dim=128, n_categories=26)
    face_emb = torch.randn(B, 768)

    out = model(face_emb=face_emb)
    assert out["cat_logits"].shape == (B, 26)
    assert out["vad_pred"].shape == (B, 3)
    assert out["embedding"].shape == (B, 128)


def test_multimodal_fusion_models() -> None:
    B = 4
    face_emb = torch.randn(B, 768)
    text_emb = torch.randn(B, 768)
    scene_emb = torch.randn(B, 512)
    has_face = torch.tensor([True, True, False, True])
    has_text = torch.tensor([True, False, True, True])

    # 1. Late Fusion (M3)
    m3 = LateFusionModel(face_dim=768, text_dim=768, scene_dim=512, shared_dim=128)
    out3 = m3(face_emb, text_emb, scene_emb, has_face=has_face, has_text=has_text)
    assert out3["cat_logits"].shape == (B, 26)
    assert out3["vad_pred"].shape == (B, 3)

    # 2. Cross-Attention Fusion (M4)
    m4 = CrossAttentionFusionModel(face_dim=768, text_dim=768, scene_dim=512, shared_dim=128, n_heads=4)
    out4 = m4(face_emb, text_emb, scene_emb, has_face=has_face, has_text=has_text)
    assert out4["cat_logits"].shape == (B, 26)
    assert out4["vad_pred"].shape == (B, 3)
    assert out4["attn_weights"].shape == (B, 1, 2)

    # 3. Gated Fusion (M5)
    m5 = GatedFusionModel(face_dim=768, text_dim=768, scene_dim=512, shared_dim=128)
    out5 = m5(face_emb, text_emb, scene_emb, has_face=has_face, has_text=has_text)
    assert out5["cat_logits"].shape == (B, 26)
    assert out5["vad_pred"].shape == (B, 3)
    assert out5["gate_weights"].shape == (B, 3)
    assert torch.allclose(out5["gate_weights"].sum(dim=-1), torch.ones(B), atol=1e-5)


def test_feature_dataset_and_loader() -> None:
    N = 20
    data = {
        "face_emb": np.random.randn(N, 768).astype(np.float32),
        "text_emb": np.random.randn(N, 768).astype(np.float32),
        "scene_emb": np.random.randn(N, 512).astype(np.float32),
        "categories": (np.random.rand(N, 26) > 0.8).astype(np.float32),
        "vad": np.random.uniform(1.0, 9.0, size=(N, 3)).astype(np.float32),
        "split": np.array(["train"] * 14 + ["val"] * 3 + ["test"] * 3),
        "sample_id": np.array([f"sample_{i}" for i in range(N)]),
    }

    ds_train = FeatureDataset(data, split="train")
    ds_val = FeatureDataset(data, split="val")
    assert len(ds_train) == 14
    assert len(ds_val) == 3

    item = ds_train[0]
    assert item["face_emb"].shape == (768,)
    assert item["categories"].shape == (26,)
    assert item["vad"].shape == (3,)


def test_loss_and_training_loop() -> None:
    B = 8
    model = CrossAttentionFusionModel(face_dim=64, text_dim=64, scene_dim=32, shared_dim=32, n_heads=2)
    criterion = MultiTaskEmotionLoss()

    # Synthetic batch
    batch = {
        "face_emb": torch.randn(B, 64),
        "text_emb": torch.randn(B, 64),
        "scene_emb": torch.randn(B, 32),
        "categories": (torch.rand(B, 26) > 0.8).float(),
        "vad": torch.rand(B, 3) * 8.0 + 1.0,
    }

    out = model(**batch)
    loss, loss_dict = criterion(out, batch["categories"], batch["vad"])
    assert loss.item() > 0.0
    assert "loss_cat" in loss_dict and "loss_vad" in loss_dict

    # Check backprop
    loss.backward()
    assert model.proj_face[0].weight.grad is not None

    # Test complete end-to-end training loop for 2 epochs
    data_synth = {
        "face_emb": np.random.randn(16, 64).astype(np.float32),
        "text_emb": np.random.randn(16, 64).astype(np.float32),
        "scene_emb": np.random.randn(16, 32).astype(np.float32),
        "categories": (np.random.rand(16, 26) > 0.8).astype(np.float32),
        "vad": np.random.uniform(1.0, 9.0, size=(16, 3)).astype(np.float32),
        "split": np.array(["train"] * 12 + ["val"] * 4),
    }

    train_loader = DataLoader(FeatureDataset(data_synth, split="train"), batch_size=4)
    val_loader = DataLoader(FeatureDataset(data_synth, split="val"), batch_size=4)

    trained_model, results = train_model(model, train_loader, val_loader, epochs=2, lr=1e-3, device="cpu")
    assert "best_val_map" in results
    assert len(results["history"]) == 2
    assert "map" in results["best_metrics"]
    assert "vad_ccc" in results["best_metrics"]
    assert "macro_ece" in results["best_metrics"]
