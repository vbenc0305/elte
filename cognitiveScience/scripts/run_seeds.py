"""Train each model for several seeds and report val/test mAP and VAD CCC (mean +- std, paired gap to face-only).

Usage:
    python scripts/run_seeds.py --features features_4k.npz --seeds 5
"""

from __future__ import annotations

import argparse
import tempfile
from pathlib import Path

import numpy as np
import torch
from torch.utils.data import DataLoader

from ctxemo.models import (
    CrossAttentionFusionModel,
    FaceOnlyModel,
    FeatureDataset,
    GatedFusionModel,
    LateFusionModel,
    train_model,
)
from ctxemo.models.trainer import evaluate_model

MODELS = {
    "face_only": lambda h: FaceOnlyModel(face_dim=768, hidden_dim=h),
    "late_fusion": lambda h: LateFusionModel(face_dim=768, text_dim=768, scene_dim=512, shared_dim=h),
    "cross_attn": lambda h: CrossAttentionFusionModel(face_dim=768, text_dim=768, scene_dim=512, shared_dim=h, n_heads=4),
    "gated": lambda h: GatedFusionModel(face_dim=768, text_dim=768, scene_dim=512, shared_dim=h),
}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--features", required=True)
    ap.add_argument("--seeds", type=int, default=5)
    ap.add_argument("--epochs", type=int, default=15)
    ap.add_argument("--hidden-dim", type=int, default=256)
    a = ap.parse_args()

    ds = {s: FeatureDataset(a.features, split=s) for s in ("train", "val", "test")}
    val_loader = DataLoader(ds["val"], batch_size=32)
    test_loader = DataLoader(ds["test"], batch_size=32)
    dev = torch.device("cpu")

    res: dict[str, dict[str, list[float]]] = {m: {"val_map": [], "val_ccc": [], "test_map": [], "test_ccc": []} for m in MODELS}
    with tempfile.TemporaryDirectory() as tmp:
        for seed in range(a.seeds):
            for name, make in MODELS.items():
                torch.manual_seed(seed)
                np.random.seed(seed)
                model = make(a.hidden_dim)
                ckpt = Path(tmp) / f"{name}_{seed}.pt"
                train_loader = DataLoader(ds["train"], batch_size=32, shuffle=True)
                _, out = train_model(model, train_loader, val_loader, epochs=a.epochs, device=dev, save_path=ckpt)
                model.load_state_dict(torch.load(ckpt))  # best-val-mAP epoch
                test = evaluate_model(model, test_loader, dev)
                r = res[name]
                r["val_map"].append(out["best_val_map"])
                r["val_ccc"].append(out["best_metrics"]["vad_ccc"])
                r["test_map"].append(test["map"])
                r["test_ccc"].append(test["vad_ccc"])
                print(f"seed {seed} {name:12s} val mAP {r['val_map'][-1]:.4f}  test mAP {r['test_map'][-1]:.4f}  "
                      f"test CCC {r['test_ccc'][-1]:.4f}", flush=True)

    def ms(x):
        return f"{np.mean(x):.3f} +- {np.std(x, ddof=1):.3f}"

    print(f"\nmean +- std over {a.seeds} seeds (checkpoint = best val mAP epoch)")
    print(f"{'model':12s} {'val mAP':>14s} {'test mAP':>14s} {'val CCC':>14s} {'test CCC':>14s}   paired gap to face_only (test mAP, test CCC)")
    base = res["face_only"]
    for name, r in res.items():
        gap = ""
        if name != "face_only":
            dm = np.array(r["test_map"]) - np.array(base["test_map"])
            dc = np.array(r["test_ccc"]) - np.array(base["test_ccc"])
            gap = f"   {dm.mean():+.3f} (wins {int((dm > 0).sum())}/{a.seeds}), {dc.mean():+.3f} (wins {int((dc > 0).sum())}/{a.seeds})"
        print(f"{name:12s} {ms(r['val_map']):>14s} {ms(r['test_map']):>14s} {ms(r['val_ccc']):>14s} {ms(r['test_ccc']):>14s}{gap}")


if __name__ == "__main__":
    main()
