"""Multi-task prediction heads for EMOTIC 26 categories and continuous VAD."""

from __future__ import annotations

import torch
import torch.nn as nn


class EmotionHead(nn.Module):
    """Multi-task prediction head.

    Outputs:
    - 26 binary emotion logits (multi-label)
    - 3 continuous VAD predictions (Valence, Arousal, Dominance on 1-10 scale)
    """

    def __init__(
        self,
        in_features: int,
        n_categories: int = 26,
        hidden_dim: int = 256,
        dropout: float = 0.2,
    ) -> None:
        super().__init__()
        self.n_categories = n_categories

        self.shared = nn.Sequential(
            nn.Linear(in_features, hidden_dim),
            nn.LayerNorm(hidden_dim),
            nn.GELU(),
            nn.Dropout(dropout),
        )

        # 26 emotion logits
        self.cat_head = nn.Linear(hidden_dim, n_categories)

        # 3 VAD regression outputs
        self.vad_head = nn.Sequential(
            nn.Linear(hidden_dim, 64),
            nn.GELU(),
            nn.Linear(64, 3),
        )

    def forward(self, x: torch.Tensor) -> dict[str, torch.Tensor]:
        """Args:

        x: (B, in_features) representation tensor.

        Returns:
            dict containing:
              - 'cat_logits': (B, 26) unnormalized logits for BCEWithLogitsLoss
              - 'cat_probs': (B, 26) sigmoid probabilities in [0, 1]
              - 'vad_pred': (B, 3) predicted Valence, Arousal, Dominance values
        """
        feat = self.shared(x)
        cat_logits = self.cat_head(feat)
        cat_probs = torch.sigmoid(cat_logits)

        # Continuous VAD scaled roughly in [1, 10] range
        raw_vad = self.vad_head(feat)
        vad_pred = 1.0 + 9.0 * torch.sigmoid(raw_vad)

        return {
            "cat_logits": cat_logits,
            "cat_probs": cat_probs,
            "vad_pred": vad_pred,
            "feature": feat,
        }
