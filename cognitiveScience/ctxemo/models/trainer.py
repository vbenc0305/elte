"""Multi-task training, validation, and evaluation engine for emotion models."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import numpy as np
import torch
import torch.nn as nn
from torch.utils.data import DataLoader

from ctxemo.metrics import (
    compute_mean_average_precision,
    compute_multi_label_ece,
    concordance_correlation_coefficient,
    vad_mae,
)


class MultiTaskEmotionLoss(nn.Module):
    """Combines BCEWithLogitsLoss for 26 categories with SmoothL1Loss for continuous VAD."""

    def __init__(
        self,
        pos_weight: torch.Tensor | None = None,
        vad_weight: float = 0.5,
    ) -> None:
        super().__init__()
        self.bce_loss = nn.BCEWithLogitsLoss(pos_weight=pos_weight)
        self.vad_loss = nn.SmoothL1Loss()
        self.vad_weight = vad_weight

    def forward(
        self,
        pred_dict: dict[str, torch.Tensor],
        target_cats: torch.Tensor,
        target_vad: torch.Tensor,
    ) -> tuple[torch.Tensor, dict[str, float]]:
        cat_loss = self.bce_loss(pred_dict["cat_logits"], target_cats)
        vad_loss = self.vad_loss(pred_dict["vad_pred"], target_vad)

        total_loss = cat_loss + self.vad_weight * vad_loss
        losses = {
            "loss_total": float(total_loss.item()),
            "loss_cat": float(cat_loss.item()),
            "loss_vad": float(vad_loss.item()),
        }
        return total_loss, losses


def train_epoch(
    model: nn.Module,
    dataloader: DataLoader,
    optimizer: torch.optim.Optimizer,
    criterion: MultiTaskEmotionLoss,
    device: torch.device,
) -> dict[str, float]:
    """Train for one epoch."""
    model.train()
    total_loss = 0.0
    cat_loss = 0.0
    vad_loss = 0.0
    n_batches = 0

    for batch in dataloader:
        optimizer.zero_grad()

        # Prepare inputs
        inputs = {k: v.to(device) for k, v in batch.items() if isinstance(v, torch.Tensor)}
        cats_gt = inputs["categories"]
        vad_gt = inputs["vad"]

        out = model(**inputs)
        loss, loss_dict = criterion(out, cats_gt, vad_gt)

        loss.backward()
        torch.nn.utils.clip_grad_norm_(model.parameters(), max_norm=1.0)
        optimizer.step()

        total_loss += loss_dict["loss_total"]
        cat_loss += loss_dict["loss_cat"]
        vad_loss += loss_dict["loss_vad"]
        n_batches += 1

    return {
        "train_loss": total_loss / max(n_batches, 1),
        "train_cat_loss": cat_loss / max(n_batches, 1),
        "train_vad_loss": vad_loss / max(n_batches, 1),
    }


def evaluate_model(
    model: nn.Module,
    dataloader: DataLoader,
    device: torch.device,
) -> dict[str, Any]:
    """Run full protocol evaluation on validation or test split.

    Computes:
    - Macro-mAP across 26 categories
    - VAD MAE and Lin's CCC
    - 15-bin equal-mass ECE
    """
    model.eval()
    all_preds_cat = []
    all_preds_vad = []
    all_gts_cat = []
    all_gts_vad = []

    with torch.no_grad():
        for batch in dataloader:
            inputs = {k: v.to(device) for k, v in batch.items() if isinstance(v, torch.Tensor)}
            out = model(**inputs)

            all_preds_cat.append(out["cat_probs"].cpu().numpy())
            all_preds_vad.append(out["vad_pred"].cpu().numpy())
            all_gts_cat.append(inputs["categories"].cpu().numpy())
            all_gts_vad.append(inputs["vad"].cpu().numpy())

    preds_cat = np.concatenate(all_preds_cat, axis=0)
    preds_vad = np.concatenate(all_preds_vad, axis=0)
    gts_cat = np.concatenate(all_gts_cat, axis=0)
    gts_vad = np.concatenate(all_gts_vad, axis=0)

    # 1. Macro-mAP
    map_score, per_cat_ap = compute_mean_average_precision(gts_cat, preds_cat)

    # 2. VAD MAE & CCC
    mean_mae, per_dim_mae = vad_mae(gts_vad, preds_vad)
    mean_ccc, per_dim_ccc = concordance_correlation_coefficient(gts_vad, preds_vad)

    # 3. Equal-mass ECE
    ece_dict = compute_multi_label_ece(gts_cat, preds_cat, n_bins=15)

    return {
        "map": map_score,
        "per_cat_ap": per_cat_ap,
        "vad_mae": mean_mae,
        "vad_ccc": mean_ccc,
        "per_dim_mae": per_dim_mae,
        "per_dim_ccc": per_dim_ccc,
        "macro_ece": ece_dict["macro_ece_all"],
        "preds_cat": preds_cat,
        "preds_vad": preds_vad,
    }


def train_model(
    model: nn.Module,
    train_loader: DataLoader,
    val_loader: DataLoader,
    epochs: int = 15,
    lr: float = 1e-3,
    weight_decay: float = 1e-4,
    device: str | torch.device = "cpu",
    save_path: str | Path | None = None,
) -> tuple[nn.Module, dict[str, Any]]:
    """Complete training loop with validation checkpointing."""
    dev = torch.device(device)
    model.to(dev)

    optimizer = torch.optim.AdamW(model.parameters(), lr=lr, weight_decay=weight_decay)
    scheduler = torch.optim.lr_scheduler.CosineAnnealingLR(optimizer, T_max=epochs, eta_min=1e-5)
    criterion = MultiTaskEmotionLoss()

    best_val_map = -1.0
    best_metrics: dict[str, Any] = {}
    history: list[dict[str, float]] = []

    for epoch in range(1, epochs + 1):
        train_stats = train_epoch(model, train_loader, optimizer, criterion, dev)
        val_stats = evaluate_model(model, val_loader, dev)
        scheduler.step()

        val_map = val_stats["map"]
        val_ccc = val_stats["vad_ccc"]
        val_ece = val_stats["macro_ece"]

        epoch_record = {
            "epoch": epoch,
            "train_loss": train_stats["train_loss"],
            "val_map": val_map,
            "val_ccc": val_ccc,
            "val_ece": val_ece,
        }
        history.append(epoch_record)

        if val_map > best_val_map:
            best_val_map = val_map
            best_metrics = val_stats
            if save_path:
                Path(save_path).parent.mkdir(parents=True, exist_ok=True)
                torch.save(model.state_dict(), save_path)

    return model, {"best_val_map": best_val_map, "best_metrics": best_metrics, "history": history}
