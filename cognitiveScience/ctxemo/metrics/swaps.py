"""Counterfactual context-swap and probe metrics.

Implements protocol section 4.3 and 2.3:
- Swap sensitivity (SS) for categories and VAD
- Selectivity ratio (SS_far / SS_near)
- Directional consistency for valence (DC_V) and categories (DC_cat)
- Context-Reliance Index (CRI)
- Face-Context conflict score
"""

from __future__ import annotations

import numpy as np
from scipy.stats import spearmanr


def compute_swap_sensitivity(
    p_orig: np.ndarray,
    p_swap: np.ndarray,
    v_orig: np.ndarray | None = None,
    v_swap: np.ndarray | None = None,
) -> tuple[float, float | None]:
    """Compute swap sensitivity SS for categories and optionally SS_vad for continuous VAD.

    SS = mean_x [ (1/K) sum_k |p'_k - p_k| ]
    SS_vad = mean_x [ (1/3) sum_d |v'_d - v_d| ]

    Args:
        p_orig: (N, K) probabilities before swap
        p_swap: (N, K) probabilities after swap
        v_orig: optional (N, 3) VAD before swap
        v_swap: optional (N, 3) VAD after swap

    Returns:
        (ss_cat, ss_vad)
    """
    po = np.asarray(p_orig, dtype=float)
    ps = np.asarray(p_swap, dtype=float)
    if po.ndim == 1:
        po = po[:, None]
        ps = ps[:, None]

    delta_p = np.abs(ps - po)
    ss_cat = float(np.mean(np.mean(delta_p, axis=1)))

    ss_vad = None
    if v_orig is not None and v_swap is not None:
        vo = np.asarray(v_orig, dtype=float)
        vs = np.asarray(v_swap, dtype=float)
        delta_v = np.abs(vs - vo)
        ss_vad = float(np.mean(np.mean(delta_v, axis=1)))

    return ss_cat, ss_vad


def compute_selectivity(ss_far: float, ss_near: float, eps: float = 1e-6) -> float:
    """Compute selectivity ratio = SS_far / (SS_near + eps). Desired: > 1.0."""
    return float(ss_far / (max(ss_near, 0.0) + eps))


def compute_directional_consistency_valence(
    v_orig_valence: np.ndarray,
    v_swap_valence: np.ndarray,
    v_target_gt_valence: np.ndarray,
    v_donor_gt_valence: np.ndarray,
    delta_v_threshold: float = 2.0,
) -> dict[str, float]:
    """Compute directional consistency for valence (DC_V) and Spearman correlation.

    Measures whether a context swap pushes predicted valence in the direction of the donor's ground truth.

    Args:
        v_orig_valence: (N,) predicted valence before swap
        v_swap_valence: (N,) predicted valence after swap
        v_target_gt_valence: (N,) ground-truth valence of target person
        v_donor_gt_valence: (N,) ground-truth valence of donor context
        delta_v_threshold: minimum |V_d - V_x| for sign test (protocol default: 2.0)

    Returns:
        dict with:
          'dc_v_accuracy': fraction of discordant swaps matching sign(V_d - V_x) [chance = 0.5]
          'spearman_rho': rank correlation between delta_v_pred and delta_v_gt
          'n_evaluated': number of pairs satisfying threshold
    """
    vo = np.asarray(v_orig_valence, dtype=float)
    vs = np.asarray(v_swap_valence, dtype=float)
    tgt_gt = np.asarray(v_target_gt_valence, dtype=float)
    don_gt = np.asarray(v_donor_gt_valence, dtype=float)

    delta_v_pred = vs - vo
    delta_v_gt = don_gt - tgt_gt

    # Filter for sufficiently discordant donors
    mask = np.abs(delta_v_gt) >= delta_v_threshold
    n_eval = int(np.sum(mask))

    if n_eval == 0:
        dc_acc = 0.5
    else:
        sign_pred = np.sign(delta_v_pred[mask])
        sign_gt = np.sign(delta_v_gt[mask])
        # Count matching signs (non-zero matching)
        matches = (sign_pred == sign_gt) & (sign_gt != 0)
        dc_acc = float(np.mean(matches))

    # Compute Spearman rank correlation over all pairs
    if len(delta_v_pred) > 1 and np.std(delta_v_pred) > 1e-8 and np.std(delta_v_gt) > 1e-8:
        rho, _ = spearmanr(delta_v_pred, delta_v_gt)
        rho_val = float(rho) if not np.isnan(rho) else 0.0
    else:
        rho_val = 0.0

    return {
        "dc_v_accuracy": dc_acc,
        "spearman_rho": rho_val,
        "n_evaluated": float(n_eval),
    }


def compute_directional_consistency_categories(
    p_orig: np.ndarray,
    p_swap: np.ndarray,
    y_target_gt: np.ndarray,
    y_donor_gt: np.ndarray,
    eps: float = 1e-8,
) -> float:
    """Compute mean cosine similarity between predicted delta_p and ground truth delta_y.

    DC_cat = mean_x cos(p' - p, y_donor - y_target)
    Chance is ~0.0.
    """
    po = np.asarray(p_orig, dtype=float)
    ps = np.asarray(p_swap, dtype=float)
    yt = np.asarray(y_target_gt, dtype=float)
    yd = np.asarray(y_donor_gt, dtype=float)

    delta_p = ps - po  # (N, K)
    delta_y = yd - yt  # (N, K)

    norm_p = np.linalg.norm(delta_p, axis=1, keepdims=True)
    norm_y = np.linalg.norm(delta_y, axis=1, keepdims=True)

    # Avoid division by zero when vectors have zero magnitude
    valid_mask = (norm_p.squeeze() > eps) & (norm_y.squeeze() > eps)
    if not np.any(valid_mask):
        return 0.0

    dot = np.sum(delta_p[valid_mask] * delta_y[valid_mask], axis=1)
    denom = (norm_p.squeeze()[valid_mask] * norm_y.squeeze()[valid_mask])
    cos_sim = dot / denom

    return float(np.mean(cos_sim))


def compute_context_reliance_index(
    ss_far_all: float,
    ss_far_tgt: float,
    eps: float = 1e-8,
) -> float:
    """Compute Context-Reliance Index: CRI = SS_far(S-all) / (SS_far(S-all) + SS_far(S-tgt)).

    Bounded in [0, 1].
    CRI -> 0: ignores context (face-only).
    CRI -> 1: ignores person (context shortcut risk).
    """
    denom = ss_far_all + ss_far_tgt + eps
    cri = ss_far_all / denom
    return float(np.clip(cri, 0.0, 1.0))


def compute_conflict_score(p_face: np.ndarray, p_ctx: np.ndarray) -> np.ndarray:
    """Compute face-context conflict score per sample across 26 categories.

    conflict(x) = (1/K) sum_k |p_{face, k}(x) - p_{ctx, k}(x)|

    Returns:
        (N,) array of conflict scores in [0, 1]
    """
    pf = np.asarray(p_face, dtype=float)
    pc = np.asarray(p_ctx, dtype=float)
    if pf.ndim == 1:
        pf = pf[:, None]
        pc = pc[:, None]
    return np.mean(np.abs(pf - pc), axis=1)
