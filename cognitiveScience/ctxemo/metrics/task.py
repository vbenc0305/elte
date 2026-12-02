"""Task evaluation metrics for Track A (EMOTIC) and continuous VAD.

Includes:
- Average Precision (AP) and Mean Average Precision (mAP)
- Continuous VAD metrics: Mean Absolute Error (MAE) and Lin's Concordance Correlation Coefficient (CCC)
- Macro-F1, Sample-F1, and per-category threshold optimizer (fitted on validation data)
"""

from __future__ import annotations

import numpy as np


def compute_average_precision(y_true: np.ndarray, y_score: np.ndarray) -> float:
    """Compute Average Precision (AP) for binary labels, identical to sklearn's average_precision_score.

    AP = sum_n (R_n - R_{n-1}) * P_n
    where P_n and R_n are precision and recall at the n-th distinct score threshold.
    """
    y_true = np.asarray(y_true).astype(bool)
    y_score = np.asarray(y_score, dtype=float)

    n_pos = np.sum(y_true)
    if n_pos == 0:
        return 0.0
    if n_pos == len(y_true):
        return 1.0

    # Sort by score descending
    sort_idx = np.argsort(-y_score, kind="mergesort")
    y_true_sorted = y_true[sort_idx]
    y_score_sorted = y_score[sort_idx]

    # Find distinct value indices (thresholds)
    distinct_indices = np.where(np.diff(y_score_sorted))[0]
    threshold_indices = np.r_[distinct_indices, len(y_true_sorted) - 1]

    # Cumulative true positives and total predictions
    tps = np.cumsum(y_true_sorted)[threshold_indices]
    fps = (threshold_indices + 1) - tps

    precisions = tps / (tps + fps)
    recalls = tps / n_pos

    # Prepend 0 to recall for trapezoid steps
    recalls_with_zero = np.r_[0.0, recalls]
    recall_diffs = np.diff(recalls_with_zero)

    ap = float(np.sum(recall_diffs * precisions))
    return float(np.clip(ap, 0.0, 1.0))


def compute_mean_average_precision(
    y_true: np.ndarray,
    y_score: np.ndarray,
    category_names: list[str] | None = None,
) -> tuple[float, dict[str, float]]:
    """Compute per-category AP and macro-mean average precision (mAP).

    Args:
        y_true: (N, K) binary ground-truth array
        y_score: (N, K) predicted probabilities or scores
        category_names: optional list of K category strings

    Returns:
        (mAP, dict of {cat: ap})
    """
    y_true = np.asarray(y_true)
    y_score = np.asarray(y_score)
    if y_true.ndim == 1:
        y_true = y_true[:, None]
        y_score = y_score[:, None]

    n_samples, n_classes = y_true.shape
    if category_names is None:
        category_names = [f"cat_{i}" for i in range(n_classes)]
    elif len(category_names) != n_classes:
        raise ValueError(f"Length of category_names ({len(category_names)}) must match number of columns ({n_classes})")

    per_cat_ap: dict[str, float] = {}
    for i, name in enumerate(category_names):
        per_cat_ap[name] = compute_average_precision(y_true[:, i], y_score[:, i])

    map_score = float(np.mean(list(per_cat_ap.values()))) if per_cat_ap else 0.0
    return map_score, per_cat_ap


def vad_mae(y_true: np.ndarray, y_pred: np.ndarray) -> tuple[float, dict[str, float]]:
    """Mean Absolute Error per VAD dimension and overall mean MAE.

    Args:
        y_true: (N, 3) or (N,) array
        y_pred: (N, 3) or (N,) array

    Returns:
        (mean_mae, {"valence": mae_v, "arousal": mae_a, "dominance": mae_d})
    """
    y_true = np.asarray(y_true, dtype=float)
    y_pred = np.asarray(y_pred, dtype=float)

    if y_true.ndim == 1:
        dim_mae = float(np.mean(np.abs(y_true - y_pred)))
        return dim_mae, {"val": dim_mae}

    dims = ["valence", "arousal", "dominance"]
    n_dims = min(len(dims), y_true.shape[1])
    res: dict[str, float] = {}
    for i in range(n_dims):
        res[dims[i]] = float(np.mean(np.abs(y_true[:, i] - y_pred[:, i])))

    mean_mae = float(np.mean(list(res.values())))
    return mean_mae, res


def concordance_correlation_coefficient(y_true: np.ndarray, y_pred: np.ndarray) -> tuple[float, dict[str, float]]:
    """Lin's Concordance Correlation Coefficient (CCC) per dimension and macro-average.

    CCC = (2 * cov(x, y)) / (var(x) + var(y) + (mean(x) - mean(y))^2)
    """
    y_true = np.asarray(y_true, dtype=float)
    y_pred = np.asarray(y_pred, dtype=float)

    if y_true.ndim == 1:
        y_true = y_true[:, None]
        y_pred = y_pred[:, None]

    dims = ["valence", "arousal", "dominance"]
    n_dims = min(len(dims), y_true.shape[1])
    res: dict[str, float] = {}

    for i in range(n_dims):
        x = y_true[:, i]
        y = y_pred[:, i]
        n = len(x)
        if n < 2:
            res[dims[i]] = 0.0
            continue

        mean_x = np.mean(x)
        mean_y = np.mean(y)
        var_x = np.var(x, ddof=0)
        var_y = np.var(y, ddof=0)
        cov_xy = np.mean((x - mean_x) * (y - mean_y))

        denom = var_x + var_y + (mean_x - mean_y) ** 2
        if denom <= 1e-12:
            res[dims[i]] = 1.0 if np.allclose(x, y) else 0.0
        else:
            ccc = (2.0 * cov_xy) / denom
            res[dims[i]] = float(np.clip(ccc, -1.0, 1.0))

    mean_ccc = float(np.mean(list(res.values())))
    return mean_ccc, res


def fit_f1_thresholds(
    y_true: np.ndarray,
    y_score: np.ndarray,
    steps: int = 101,
) -> np.ndarray:
    """Find per-category probability thresholds theta_k in [0, 1] maximizing F1 on validation data.

    Returns:
        thresholds: (K,) array of optimal thresholds
    """
    y_true = np.asarray(y_true).astype(bool)
    y_score = np.asarray(y_score, dtype=float)
    if y_true.ndim == 1:
        y_true = y_true[:, None]
        y_score = y_score[:, None]

    n_samples, n_classes = y_true.shape
    candidates = np.linspace(0.01, 0.99, steps)
    best_thresholds = np.full(n_classes, 0.5)

    for k in range(n_classes):
        yt = y_true[:, k]
        ys = y_score[:, k]
        pos_gt = np.sum(yt)
        if pos_gt == 0:
            best_thresholds[k] = 0.5
            continue

        best_f1 = -1.0
        best_t = 0.5
        for t in candidates:
            yp = ys >= t
            tp = np.sum(yt & yp)
            fp = np.sum(~yt & yp)
            fn = np.sum(yt & ~yp)

            precision = tp / (tp + fp) if (tp + fp) > 0 else 0.0
            recall = tp / (tp + fn) if (tp + fn) > 0 else 0.0
            if precision + recall > 0:
                f1 = 2 * precision * recall / (precision + recall)
            else:
                f1 = 0.0

            if f1 > best_f1:
                best_f1 = f1
                best_t = float(t)
        best_thresholds[k] = best_t

    return best_thresholds


def compute_macro_f1(
    y_true: np.ndarray,
    y_score: np.ndarray,
    thresholds: float | np.ndarray = 0.5,
) -> tuple[float, np.ndarray]:
    """Compute per-category binary F1 and macro-averaged F1."""
    y_true = np.asarray(y_true).astype(bool)
    y_score = np.asarray(y_score, dtype=float)
    if y_true.ndim == 1:
        y_true = y_true[:, None]
        y_score = y_score[:, None]

    n_classes = y_true.shape[1]
    if np.isscalar(thresholds):
        thresh_arr = np.full(n_classes, float(thresholds))
    else:
        thresh_arr = np.asarray(thresholds, dtype=float)

    y_pred = y_score >= thresh_arr[None, :]
    f1_scores = np.zeros(n_classes, dtype=float)

    for k in range(n_classes):
        yt = y_true[:, k]
        yp = y_pred[:, k]
        tp = np.sum(yt & yp)
        fp = np.sum(~yt & yp)
        fn = np.sum(yt & ~yp)

        prec = tp / (tp + fp) if (tp + fp) > 0 else 0.0
        rec = tp / (tp + fn) if (tp + fn) > 0 else 0.0
        if prec + rec > 0:
            f1_scores[k] = 2 * prec * rec / (prec + rec)
        else:
            f1_scores[k] = 1.0 if (tp == 0 and fp == 0 and fn == 0) else 0.0

    return float(np.mean(f1_scores)), f1_scores


def compute_sample_f1(
    y_true: np.ndarray,
    y_score: np.ndarray,
    thresholds: float | np.ndarray = 0.5,
) -> tuple[float, np.ndarray]:
    """Compute per-sample F1 score across categories and mean sample-F1.

    For sample i:
        F1_i = 2 * |Y_i cap Yhat_i| / (|Y_i| + |Yhat_i|)
        F1_i = 1.0 if both Y_i and Yhat_i are empty.
    """
    y_true = np.asarray(y_true).astype(bool)
    y_score = np.asarray(y_score, dtype=float)
    if y_true.ndim == 1:
        y_true = y_true[:, None]
        y_score = y_score[:, None]

    n_samples, n_classes = y_true.shape
    if np.isscalar(thresholds):
        thresh_arr = np.full(n_classes, float(thresholds))
    else:
        thresh_arr = np.asarray(thresholds, dtype=float)

    y_pred = y_score >= thresh_arr[None, :]

    sample_f1s = np.zeros(n_samples, dtype=float)
    for i in range(n_samples):
        yt = y_true[i]
        yp = y_pred[i]
        tp = np.sum(yt & yp)
        n_true = np.sum(yt)
        n_pred = np.sum(yp)
        denom = n_true + n_pred
        if denom == 0:
            sample_f1s[i] = 1.0
        else:
            sample_f1s[i] = 2.0 * tp / denom

    return float(np.mean(sample_f1s)), sample_f1s
