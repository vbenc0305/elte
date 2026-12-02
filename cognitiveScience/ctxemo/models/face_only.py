"""Face-Only Emotion Recognition Baseline (Model M1).

Uses pretrained face embeddings (e.g. 768-dim from ViT Face Expression)
to predict EMOTIC 26 categories and continuous VAD.
"""

from __future__ import annotations

import torch
import torch.nn as nn

from ctxemo.models.heads import EmotionHead


class FaceOnlyModel(nn.Module):
    """M1 Baseline: Face embedding -> EmotionHead."""

    def __init__(
        self,
        face_dim: int = 768,
        hidden_dim: int = 256,
        n_categories: int = 26,
        dropout: float = 0.2,
    ) -> None:
        super().__init__()
        self.face_proj = nn.Sequential(
            nn.Linear(face_dim, hidden_dim),
            nn.LayerNorm(hidden_dim),
            nn.GELU(),
            nn.Dropout(dropout),
        )
        self.head = EmotionHead(
            in_features=hidden_dim,
            n_categories=n_categories,
            hidden_dim=hidden_dim,
            dropout=dropout,
        )

    def forward(
        self,
        face_emb: torch.Tensor,
        **kwargs,
    ) -> dict[str, torch.Tensor]:
        """Args:

        face_emb: (B, face_dim) face crop feature vectors.

        Returns:
            dict containing cat_logits, cat_probs, vad_pred.
        """
        feat = self.face_proj(face_emb)
        out = self.head(feat)
        out["embedding"] = feat
        return out
