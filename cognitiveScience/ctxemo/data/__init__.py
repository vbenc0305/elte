"""EMOTIC data layer: categories, annotations table, crops, dataset, and subset splitting."""

from ctxemo.data.annotations import (
    load_csv_annotations,
    load_mat_annotations,
    read_annotations,
    validate_annotations,
    write_annotations,
)
from ctxemo.data.categories import CATEGORIES, CATEGORY_TO_ID, multi_hot_encode
from ctxemo.data.crops import clip_bbox, crop_with_padding, expand_bbox, target_mask
from ctxemo.data.dataset import EmoticDataset, ImageResolver
from ctxemo.data.subset_split import sample_representative_subset

__all__ = [
    "CATEGORIES",
    "CATEGORY_TO_ID",
    "multi_hot_encode",
    "clip_bbox",
    "expand_bbox",
    "crop_with_padding",
    "target_mask",
    "load_mat_annotations",
    "load_csv_annotations",
    "read_annotations",
    "write_annotations",
    "validate_annotations",
    "EmoticDataset",
    "ImageResolver",
    "sample_representative_subset",
]
