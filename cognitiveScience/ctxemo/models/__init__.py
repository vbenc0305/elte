"""Emotion Recognition Models, Fusion Architectures, and Training Engine."""

from ctxemo.models.face_only import FaceOnlyModel
from ctxemo.models.feature_dataset import FeatureDataset
from ctxemo.models.fusion import CrossAttentionFusionModel, GatedFusionModel, LateFusionModel
from ctxemo.models.heads import EmotionHead
from ctxemo.models.trainer import MultiTaskEmotionLoss, evaluate_model, train_epoch, train_model

__all__ = [
    "EmotionHead",
    "FaceOnlyModel",
    "LateFusionModel",
    "CrossAttentionFusionModel",
    "GatedFusionModel",
    "FeatureDataset",
    "MultiTaskEmotionLoss",
    "train_epoch",
    "evaluate_model",
    "train_model",
]
