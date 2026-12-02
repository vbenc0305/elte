"""Context-Aware Multimodal Fusion Models (M3, M4, M5).

Combines:
1. Target Face Embedding (ViT Face Expression, 768-dim)
2. Situation Text Description (RoBERTa GoEmotions, 768-dim)
3. Visual Scene Context (CLIP ViT-B/32, 512-dim)

Supports:
- Missing channel masking with learned [MISSING] tokens
- Modality dropout during training
- Face-Queried Multi-Head Cross-Attention (M4)
- Gated Multimodal Channel Fusion (M5)
"""

from __future__ import annotations

import torch
import torch.nn as nn

from ctxemo.models.heads import EmotionHead


class BaseMultimodalModel(nn.Module):
    """Base module managing projections, modality tokens, and missing channel replacement."""

    def __init__(
        self,
        face_dim: int = 768,
        text_dim: int = 768,
        scene_dim: int = 512,
        shared_dim: int = 256,
        modality_dropout: float = 0.1,
    ) -> None:
        super().__init__()
        self.shared_dim = shared_dim
        self.modality_dropout = modality_dropout

        # Linear projections to common embedding space
        self.proj_face = nn.Sequential(nn.Linear(face_dim, shared_dim), nn.LayerNorm(shared_dim), nn.GELU())
        self.proj_text = nn.Sequential(nn.Linear(text_dim, shared_dim), nn.LayerNorm(shared_dim), nn.GELU())
        self.proj_scene = nn.Sequential(nn.Linear(scene_dim, shared_dim), nn.LayerNorm(shared_dim), nn.GELU())

        # Learned [MISSING] tokens
        self.missing_face = nn.Parameter(torch.randn(1, shared_dim) * 0.02)
        self.missing_text = nn.Parameter(torch.randn(1, shared_dim) * 0.02)
        self.missing_scene = nn.Parameter(torch.randn(1, shared_dim) * 0.02)

    def _prepare_tokens(
        self,
        face_emb: torch.Tensor,
        text_emb: torch.Tensor,
        scene_emb: torch.Tensor,
        has_face: torch.Tensor | None = None,
        has_text: torch.Tensor | None = None,
        has_scene: torch.Tensor | None = None,
    ) -> tuple[torch.Tensor, torch.Tensor, torch.Tensor]:
        """Project embeddings and replace missing / dropped modalities with learned tokens."""
        B = face_emb.shape[0]

        f = self.proj_face(face_emb)
        t = self.proj_text(text_emb)
        s = self.proj_scene(scene_emb)

        # Apply presence masks
        if has_face is not None:
            mask_f = has_face.view(B, 1).float()
            f = mask_f * f + (1.0 - mask_f) * self.missing_face.expand(B, -1)
        if has_text is not None:
            mask_t = has_text.view(B, 1).float()
            t = mask_t * t + (1.0 - mask_t) * self.missing_text.expand(B, -1)
        if has_scene is not None:
            mask_s = has_scene.view(B, 1).float()
            s = mask_s * s + (1.0 - mask_s) * self.missing_scene.expand(B, -1)

        # Modality dropout during training (randomly drop non-face context)
        if self.training and self.modality_dropout > 0.0:
            drop_t = (torch.rand(B, 1, device=t.device) < self.modality_dropout).float()
            t = (1.0 - drop_t) * t + drop_t * self.missing_text.expand(B, -1)

            drop_s = (torch.rand(B, 1, device=s.device) < self.modality_dropout).float()
            s = (1.0 - drop_s) * s + drop_s * self.missing_scene.expand(B, -1)

        return f, t, s


class LateFusionModel(BaseMultimodalModel):
    """M3 Baseline: Concatenates Face + Text + Scene projections -> MLP -> EmotionHead."""

    def __init__(
        self,
        face_dim: int = 768,
        text_dim: int = 768,
        scene_dim: int = 512,
        shared_dim: int = 256,
        n_categories: int = 26,
        dropout: float = 0.2,
        modality_dropout: float = 0.1,
    ) -> None:
        super().__init__(
            face_dim=face_dim,
            text_dim=text_dim,
            scene_dim=scene_dim,
            shared_dim=shared_dim,
            modality_dropout=modality_dropout,
        )
        self.fusion_mlp = nn.Sequential(
            nn.Linear(shared_dim * 3, shared_dim),
            nn.LayerNorm(shared_dim),
            nn.GELU(),
            nn.Dropout(dropout),
        )
        self.head = EmotionHead(
            in_features=shared_dim,
            n_categories=n_categories,
            hidden_dim=shared_dim,
            dropout=dropout,
        )

    def forward(
        self,
        face_emb: torch.Tensor,
        text_emb: torch.Tensor,
        scene_emb: torch.Tensor,
        has_face: torch.Tensor | None = None,
        has_text: torch.Tensor | None = None,
        has_scene: torch.Tensor | None = None,
        **kwargs,
    ) -> dict[str, torch.Tensor]:
        f, t, s = self._prepare_tokens(face_emb, text_emb, scene_emb, has_face, has_text, has_scene)
        concat = torch.cat([f, t, s], dim=-1)
        fused = self.fusion_mlp(concat)
        out = self.head(fused)
        out["embedding"] = fused
        return out


class CrossAttentionFusionModel(BaseMultimodalModel):
    """M4 Primary: Face-Queried Cross-Attention over Context (Situation Text + Scene).

    Implements the cognitive design:
    - Face is Query (Q)
    - Context tokens (Text, Scene) are Keys/Values (K, V)
    - Cross-attention modulates the facial representation using the situation context.
    """

    def __init__(
        self,
        face_dim: int = 768,
        text_dim: int = 768,
        scene_dim: int = 512,
        shared_dim: int = 256,
        n_heads: int = 4,
        n_categories: int = 26,
        dropout: float = 0.2,
        modality_dropout: float = 0.1,
    ) -> None:
        super().__init__(
            face_dim=face_dim,
            text_dim=text_dim,
            scene_dim=scene_dim,
            shared_dim=shared_dim,
            modality_dropout=modality_dropout,
        )
        self.cross_attn = nn.MultiheadAttention(
            embed_dim=shared_dim,
            num_heads=n_heads,
            dropout=dropout,
            batch_first=True,
        )
        self.norm1 = nn.LayerNorm(shared_dim)
        self.norm2 = nn.LayerNorm(shared_dim)

        self.ffn = nn.Sequential(
            nn.Linear(shared_dim, shared_dim * 2),
            nn.GELU(),
            nn.Dropout(dropout),
            nn.Linear(shared_dim * 2, shared_dim),
            nn.Dropout(dropout),
        )
        self.head = EmotionHead(
            in_features=shared_dim,
            n_categories=n_categories,
            hidden_dim=shared_dim,
            dropout=dropout,
        )

    def forward(
        self,
        face_emb: torch.Tensor,
        text_emb: torch.Tensor,
        scene_emb: torch.Tensor,
        has_face: torch.Tensor | None = None,
        has_text: torch.Tensor | None = None,
        has_scene: torch.Tensor | None = None,
        **kwargs,
    ) -> dict[str, torch.Tensor]:
        f, t, s = self._prepare_tokens(face_emb, text_emb, scene_emb, has_face, has_text, has_scene)

        # Query = Face (B, 1, d)
        q = f.unsqueeze(1)
        # Context Keys/Values = [Text, Scene] (B, 2, d)
        kv = torch.stack([t, s], dim=1)

        # Multi-Head Cross Attention
        attn_out, attn_weights = self.cross_attn(query=q, key=kv, value=kv)
        # Residual + Norm
        x = self.norm1(q + attn_out).squeeze(1)
        # FFN + Norm
        x = self.norm2(x + self.ffn(x))

        out = self.head(x)
        out["embedding"] = x
        out["attn_weights"] = attn_weights  # (B, 1, 2) attention over [text, scene]
        return out


class GatedFusionModel(BaseMultimodalModel):
    """M5: Gated Multimodal Fusion with learned per-sample channel weights."""

    def __init__(
        self,
        face_dim: int = 768,
        text_dim: int = 768,
        scene_dim: int = 512,
        shared_dim: int = 256,
        n_categories: int = 26,
        dropout: float = 0.2,
        modality_dropout: float = 0.1,
    ) -> None:
        super().__init__(
            face_dim=face_dim,
            text_dim=text_dim,
            scene_dim=scene_dim,
            shared_dim=shared_dim,
            modality_dropout=modality_dropout,
        )
        self.gate_net = nn.Sequential(
            nn.Linear(shared_dim * 3, shared_dim),
            nn.GELU(),
            nn.Linear(shared_dim, 3),
            nn.Softmax(dim=-1),
        )
        self.fusion_norm = nn.LayerNorm(shared_dim)
        self.head = EmotionHead(
            in_features=shared_dim,
            n_categories=n_categories,
            hidden_dim=shared_dim,
            dropout=dropout,
        )

    def forward(
        self,
        face_emb: torch.Tensor,
        text_emb: torch.Tensor,
        scene_emb: torch.Tensor,
        has_face: torch.Tensor | None = None,
        has_text: torch.Tensor | None = None,
        has_scene: torch.Tensor | None = None,
        **kwargs,
    ) -> dict[str, torch.Tensor]:
        f, t, s = self._prepare_tokens(face_emb, text_emb, scene_emb, has_face, has_text, has_scene)

        # Compute dynamic gating weights (B, 3)
        concat = torch.cat([f, t, s], dim=-1)
        weights = self.gate_net(concat)  # (B, 3) -> w_face, w_text, w_scene

        w_f = weights[:, 0:1]
        w_t = weights[:, 1:2]
        w_s = weights[:, 2:3]

        fused = self.fusion_norm(w_f * f + w_t * t + w_s * s)
        out = self.head(fused)
        out["embedding"] = fused
        out["gate_weights"] = weights  # (B, 3)
        return out
