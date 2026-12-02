"""Calibration metrics and post-hoc recalibration methods.

Implements protocol section 3.3:
- 15 equal-mass bin Expected Calibration Error (ECE) for multi-label sigmoid outputs
- Brier score and binary negative log-likelihood (NLL)
- Post-hoc recalibration: Global temperature scaling, per-category temperature scaling,
  and per-category affine (Platt) scaling fitted on validation data.
"""

from __future__ import annotations

import numpy as np
from scipy.optimize import minimize, minimize_scalar


def sigmoid(z: np.ndarray) -> np.ndarray:
    """Numerically stable sigmoid."""
    z = np.asarray(z, dtype=float)
    return np.where(z >= 0, 1.0 / (1.0 + np.exp(-z)), np.exp(z) / (1.0 + np.exp(z)))


def logit(p: np.ndarray, eps: float = 1e-7) -> np.ndarray:
    """Numerically clipped logit function."""
    p_clipped = np.clip(p, eps, 1.0 - eps)
    return np.log(p_clipped / (1.0 - p_clipped))


def binary_nll(y_true: np.ndarray, y_prob: np.ndarray, eps: float = 1e-15) -> float:
    """Binary negative log-likelihood."""
    yt = np.asarray(y_true, dtype=float)
    yp = np.clip(np.asarray(y_prob, dtype=float), eps, 1.0 - eps)
    if yt.ndim == 2 and yp.ndim == 1:
        yp = yp[:, None]
    elif yt.ndim == 1 and yp.ndim == 2 and yp.shape[1] == 1:
        yp = yp.squeeze(axis=1)
    return float(-np.mean(yt * np.log(yp) + (1.0 - yt) * np.log(1.0 - yp)))


def brier_score(y_true: np.ndarray, y_prob: np.ndarray) -> tuple[float, np.ndarray]:
    """Brier score (mean squared error) per category and overall macro-average."""
    yt = np.asarray(y_true, dtype=float)
    yp = np.asarray(y_prob, dtype=float)
    if yt.ndim == 1:
        yt = yt[:, None]
        yp = yp[:, None]

    per_cat = np.mean((yp - yt) ** 2, axis=0)
    return float(np.mean(per_cat)), per_cat


def equal_mass_ece_binary(
    y_true: np.ndarray,
    y_prob: np.ndarray,
    n_bins: int = 15,
) -> float:
    """Compute Expected Calibration Error (ECE) with equal-mass (quantile) bins for 1D binary labels.

    Args:
        y_true: (N,) binary array {0, 1}
        y_prob: (N,) predicted probabilities in [0, 1]
        n_bins: number of equal-mass bins (protocol default: 15)
    """
    yt = np.asarray(y_true, dtype=float)
    yp = np.asarray(y_prob, dtype=float)
    n = len(yt)
    if n == 0:
        return 0.0

    n_bins = min(n_bins, n)
    sort_idx = np.argsort(yp)
    yt_sorted = yt[sort_idx]
    yp_sorted = yp[sort_idx]

    bin_splits = np.array_split(np.arange(n), n_bins)
    ece = 0.0

    for split in bin_splits:
        if len(split) == 0:
            continue
        bin_prob = yp_sorted[split]
        bin_true = yt_sorted[split]
        conf = np.mean(bin_prob)
        acc = np.mean(bin_true)
        weight = len(split) / n
        ece += weight * np.abs(acc - conf)

    return float(ece)


def compute_multi_label_ece(
    y_true: np.ndarray,
    y_prob: np.ndarray,
    n_bins: int = 15,
    min_positives: int = 50,
    category_names: list[str] | None = None,
) -> dict[str, float | dict[str, float]]:
    """Compute per-category equal-mass ECE and macro-averages.

    Args:
        y_true: (N, K) binary array
        y_prob: (N, K) probabilities in [0, 1]
        n_bins: 15
        min_positives: threshold for filtered macro-ECE (protocol N_min = 50)
        category_names: optional names for K categories

    Returns:
        dict with keys:
          'macro_ece_filtered': average over categories with >= min_positives
          'macro_ece_all': unweighted average over all K categories
          'per_category_ece': {category_name: ece_value}
          'n_positives': {category_name: count}
    """
    yt = np.asarray(y_true, dtype=float)
    yp = np.asarray(y_prob, dtype=float)
    if yt.ndim == 1:
        yt = yt[:, None]
        yp = yp[:, None]

    n_samples, n_classes = yt.shape
    if category_names is None:
        category_names = [f"cat_{i}" for i in range(n_classes)]

    per_cat_ece: dict[str, float] = {}
    n_pos: dict[str, int] = {}
    valid_eces: list[float] = []

    for k, name in enumerate(category_names):
        pos_count = int(np.sum(yt[:, k]))
        n_pos[name] = pos_count
        ece_k = equal_mass_ece_binary(yt[:, k], yp[:, k], n_bins=n_bins)
        per_cat_ece[name] = ece_k
        if pos_count >= min_positives:
            valid_eces.append(ece_k)

    macro_filtered = float(np.mean(valid_eces)) if valid_eces else float(np.mean(list(per_cat_ece.values())))
    macro_all = float(np.mean(list(per_cat_ece.values())))

    return {
        "macro_ece_filtered": macro_filtered,
        "macro_ece_all": macro_all,
        "per_category_ece": per_cat_ece,
        "n_positives": n_pos,
    }


class GlobalTemperatureScaler:
    """Scales all logits by a single global temperature T: p = sigmoid(logits / T)."""

    def __init__(self) -> None:
        self.temperature: float = 1.0

    def fit(self, logits: np.ndarray, y_true: np.ndarray) -> GlobalTemperatureScaler:
        logits = np.asarray(logits, dtype=float)
        y_true = np.asarray(y_true, dtype=float)

        def objective(t: float) -> float:
            scaled_logits = logits / max(t, 1e-4)
            probs = sigmoid(scaled_logits)
            return binary_nll(y_true, probs)

        res = minimize_scalar(objective, bounds=(0.01, 10.0), method="bounded")
        self.temperature = float(res.x)
        return self

    def transform(self, logits: np.ndarray) -> np.ndarray:
        return sigmoid(np.asarray(logits, dtype=float) / max(self.temperature, 1e-4))


class PerCategoryTemperatureScaler:
    """Scales each category logit by an independent temperature T_k: p_k = sigmoid(logit_k / T_k)."""

    def __init__(self, n_categories: int | None = None) -> None:
        self.temperatures: np.ndarray = np.ones(n_categories or 1, dtype=float)

    def fit(self, logits: np.ndarray, y_true: np.ndarray) -> PerCategoryTemperatureScaler:
        logits = np.asarray(logits, dtype=float)
        y_true = np.asarray(y_true, dtype=float)
        if logits.ndim == 1:
            logits = logits[:, None]
            y_true = y_true[:, None]

        n_classes = logits.shape[1]
        temps = np.ones(n_classes, dtype=float)

        for k in range(n_classes):
            l_k = logits[:, k]
            y_k = y_true[:, k]

            def objective(t: float) -> float:
                p_k = sigmoid(l_k / max(t, 1e-4))
                return binary_nll(y_k, p_k)

            res = minimize_scalar(objective, bounds=(0.01, 10.0), method="bounded")
            temps[k] = float(res.x)

        self.temperatures = temps
        return self

    def transform(self, logits: np.ndarray) -> np.ndarray:
        logits = np.asarray(logits, dtype=float)
        return sigmoid(logits / np.maximum(self.temperatures[None, :], 1e-4))


class PlattScaler:
    """Per-category affine recalibration: logit'_k = a_k * logit_k + b_k, p_k = sigmoid(logit'_k)."""

    def __init__(self, n_categories: int | None = None) -> None:
        self.params: np.ndarray = np.tile([1.0, 0.0], (n_categories or 1, 1))

    def fit(self, logits: np.ndarray, y_true: np.ndarray) -> PlattScaler:
        logits = np.asarray(logits, dtype=float)
        y_true = np.asarray(y_true, dtype=float)
        if logits.ndim == 1:
            logits = logits[:, None]
            y_true = y_true[:, None]

        n_classes = logits.shape[1]
        params = np.zeros((n_classes, 2), dtype=float)

        for k in range(n_classes):
            l_k = logits[:, k]
            y_k = y_true[:, k]

            def objective(w: np.ndarray) -> float:
                a, b = w
                p_k = sigmoid(a * l_k + b)
                return binary_nll(y_k, p_k)

            res = minimize(objective, x0=np.array([1.0, 0.0]), method="L-BFGS-B", bounds=[(1e-4, 10.0), (-10.0, 10.0)])
            params[k] = res.x

        self.params = params
        return self

    def transform(self, logits: np.ndarray) -> np.ndarray:
        logits = np.asarray(logits, dtype=float)
        a = self.params[:, 0][None, :]
        b = self.params[:, 1][None, :]
        return sigmoid(a * logits + b)
