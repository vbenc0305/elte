"""Selective prediction, uncertainty estimation, and abstention evaluation.

Implements protocol section 3.4:
- Multi-label binary entropy and continuous variance uncertainty scores
- Risk computation (1 - sample_F1, VAD MAE)
- Risk-coverage curves and Area Under the Risk-Coverage curve (AURC)
- Random abstention baseline comparison
- Calibrated abstention policy gating
"""

from __future__ import annotations

import numpy as np


def compute_binary_entropy(probs: np.ndarray, eps: float = 1e-12) -> np.ndarray:
    """Mean binary entropy across K categories for each sample.

    u(x) = - (1/K) sum_k [ p_k * log2(p_k) + (1 - p_k) * log2(1 - p_k) ]

    Args:
        probs: (N, K) array of category probabilities in [0, 1]

    Returns:
        (N,) array of per-sample uncertainty scores in [0, 1]
    """
    p = np.clip(np.asarray(probs, dtype=float), eps, 1.0 - eps)
    entropy_per_cat = -(p * np.log2(p) + (1.0 - p) * np.log2(1.0 - p))
    if entropy_per_cat.ndim == 1:
        return entropy_per_cat
    return np.mean(entropy_per_cat, axis=1)


def compute_vad_variance_uncertainty(mc_predictions: np.ndarray) -> np.ndarray:
    """Mean variance across VAD dimensions from MC-dropout or ensemble passes.

    Args:
        mc_predictions: (M, N, 3) array where M is passes, N is samples, 3 is VAD

    Returns:
        (N,) array of per-sample uncertainty scores
    """
    mc = np.asarray(mc_predictions, dtype=float)
    if mc.ndim != 3:
        raise ValueError(f"Expected 3D array (M, N, 3), got shape {mc.shape}")
    var_per_dim = np.var(mc, axis=0)  # (N, 3)
    return np.mean(var_per_dim, axis=1)


def compute_category_risk(
    y_true: np.ndarray,
    y_score: np.ndarray,
    thresholds: float | np.ndarray = 0.5,
) -> np.ndarray:
    """Per-sample risk r(x) = 1 - sample_F1(x)."""
    from ctxemo.metrics.task import compute_sample_f1

    _, sample_f1s = compute_sample_f1(y_true, y_score, thresholds=thresholds)
    return 1.0 - sample_f1s


def compute_vad_risk(y_true: np.ndarray, y_pred: np.ndarray) -> np.ndarray:
    """Per-sample VAD risk r(x) = (1/3) * sum_d |y_d - yhat_d|."""
    yt = np.asarray(y_true, dtype=float)
    yp = np.asarray(y_pred, dtype=float)
    abs_diff = np.abs(yt - yp)
    if abs_diff.ndim == 1:
        return abs_diff
    return np.mean(abs_diff, axis=1)


def compute_risk_coverage_curve(
    risks: np.ndarray,
    uncertainties: np.ndarray,
    n_points: int = 100,
) -> tuple[np.ndarray, np.ndarray]:
    """Compute risk at various coverage levels sorted by uncertainty ascending.

    Args:
        risks: (N,) per-sample error/risk values r(x)
        uncertainties: (N,) per-sample uncertainty values u(x)
        n_points: number of evaluation points along the curve

    Returns:
        (coverages, risks_at_coverage) where coverages in (0, 1]
    """
    r = np.asarray(risks, dtype=float)
    u = np.asarray(uncertainties, dtype=float)
    n = len(r)
    if n == 0:
        return np.array([1.0]), np.array([0.0])

    # Sort samples by uncertainty ascending (most certain first)
    sort_idx = np.argsort(u)
    r_sorted = r[sort_idx]
    cum_risk = np.cumsum(r_sorted)

    # Evaluate at regular fractional points
    eval_m = np.unique(np.linspace(1, n, n_points, dtype=int))
    coverages = eval_m / n
    risks_at_cov = cum_risk[eval_m - 1] / eval_m

    return coverages, risks_at_cov


def compute_aurc(coverages: np.ndarray, risks_at_coverage: np.ndarray) -> float:
    """Compute Area Under the Risk-Coverage curve (AURC) via trapezoidal integration.

    Normalized so that coverage ranges from 0 to 1.
    """
    cov = np.asarray(coverages, dtype=float)
    r = np.asarray(risks_at_coverage, dtype=float)

    # Prepend (0, r[0]) to integrate from 0 coverage
    if cov[0] > 0.0:
        cov = np.r_[0.0, cov]
        r = np.r_[r[0], r]

    aurc = float(0.5 * np.sum(np.diff(cov) * (r[:-1] + r[1:])))
    return aurc


def evaluate_selective_prediction(
    risks: np.ndarray,
    uncertainties: np.ndarray,
    target_coverages: tuple[float, ...] = (0.80, 0.50),
) -> dict[str, float]:
    """Complete selective prediction evaluation matching protocol section 3.4.

    Returns:
        dict with:
          'aurc': area under risk-coverage curve
          'aurc_random': random-abstention baseline AURC (equal to mean risk)
          'mean_risk_full': risk at 100% coverage
          'risk_at_80': risk at 80% coverage
          'risk_at_50': risk at 50% coverage
    """
    r = np.asarray(risks, dtype=float)
    u = np.asarray(uncertainties, dtype=float)
    mean_risk = float(np.mean(r)) if len(r) > 0 else 0.0

    covs, risks_curve = compute_risk_coverage_curve(r, u, n_points=len(r))
    aurc = compute_aurc(covs, risks_curve)

    res: dict[str, float] = {
        "aurc": aurc,
        "aurc_random": mean_risk,
        "mean_risk_full": mean_risk,
    }

    # Interpolate risks at target coverages
    for cov_target in target_coverages:
        # Find index closest to cov_target
        idx = np.searchsorted(covs, cov_target)
        idx = min(idx, len(risks_curve) - 1)
        key = f"risk_at_{int(cov_target * 100)}"
        res[key] = float(risks_curve[idx])

    return res


def fit_abstention_threshold(
    uncertainties: np.ndarray,
    target_coverage: float = 0.80,
) -> float:
    """Find uncertainty threshold tau_u achieving target_coverage on validation set."""
    u = np.asarray(uncertainties, dtype=float)
    tau_u = float(np.quantile(u, target_coverage))
    return tau_u


def apply_abstention_policy(
    uncertainties: np.ndarray,
    tau_u: float,
    conflict_scores: np.ndarray | None = None,
    tau_conflict: float | None = None,
) -> np.ndarray:
    """Determine whether to abstain for each sample.

    Abstain (True) if uncertainty > tau_u OR conflict > tau_conflict.

    Returns:
        (N,) boolean mask where True = ABSTAIN, False = RETAIN
    """
    u = np.asarray(uncertainties, dtype=float)
    abstain_mask = u > tau_u

    if conflict_scores is not None and tau_conflict is not None:
        c = np.asarray(conflict_scores, dtype=float)
        abstain_mask = abstain_mask | (c > tau_conflict)

    return abstain_mask
