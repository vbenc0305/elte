"""Unit tests for the evaluation, calibration, and selective prediction metrics suite."""

from __future__ import annotations

import numpy as np
import pytest

from ctxemo.metrics import (
    GlobalTemperatureScaler,
    PerCategoryTemperatureScaler,
    PlattScaler,
    apply_abstention_policy,
    binary_nll,
    brier_score,
    compute_aurc,
    compute_average_precision,
    compute_binary_entropy,
    compute_category_risk,
    compute_conflict_score,
    compute_context_reliance_index,
    compute_directional_consistency_categories,
    compute_directional_consistency_valence,
    compute_macro_f1,
    compute_mean_average_precision,
    compute_multi_label_ece,
    compute_risk_coverage_curve,
    compute_sample_f1,
    compute_selectivity,
    compute_swap_sensitivity,
    concordance_correlation_coefficient,
    equal_mass_ece_binary,
    evaluate_selective_prediction,
    fit_abstention_threshold,
    fit_f1_thresholds,
    logit,
    sigmoid,
    vad_mae,
)


def test_average_precision_and_map() -> None:
    # Perfect ranking: all positive labels scored higher than negatives
    y_true = np.array([1, 1, 0, 0])
    y_score = np.array([0.9, 0.8, 0.2, 0.1])
    assert compute_average_precision(y_true, y_score) == pytest.approx(1.0)

    # Inverted ranking
    y_score_inv = np.array([0.1, 0.2, 0.8, 0.9])
    ap_inv = compute_average_precision(y_true, y_score_inv)
    assert 0.0 < ap_inv < 0.5

    # Edge cases: no positives or all positives
    assert compute_average_precision(np.array([0, 0, 0]), np.array([0.1, 0.2, 0.3])) == 0.0
    assert compute_average_precision(np.array([1, 1, 1]), np.array([0.1, 0.2, 0.3])) == 1.0

    # Multi-label mAP
    y_true_mat = np.array([[1, 0], [1, 1], [0, 0], [0, 1]])
    y_score_mat = np.array([[0.9, 0.1], [0.8, 0.7], [0.2, 0.3], [0.1, 0.8]])
    mean_map, per_cat = compute_mean_average_precision(y_true_mat, y_score_mat, category_names=["A", "B"])
    assert "A" in per_cat and "B" in per_cat
    assert per_cat["A"] == pytest.approx(1.0)
    assert per_cat["B"] == pytest.approx(1.0)
    assert mean_map == pytest.approx(1.0)


def test_vad_mae_and_ccc() -> None:
    y_true = np.array([[5.0, 6.0, 7.0], [3.0, 4.0, 5.0], [7.0, 8.0, 9.0]])
    y_pred = np.array([[5.2, 5.8, 7.1], [3.1, 4.2, 4.9], [6.9, 8.1, 9.0]])

    mean_mae, per_dim = vad_mae(y_true, y_pred)
    assert mean_mae > 0.0
    assert "valence" in per_dim and "arousal" in per_dim and "dominance" in per_dim

    # CCC with identical arrays should be 1.0
    mean_ccc, ccc_dims = concordance_correlation_coefficient(y_true, y_true)
    assert mean_ccc == pytest.approx(1.0)
    assert ccc_dims["valence"] == pytest.approx(1.0)

    # CCC with shifted mean should penalize score
    y_shifted = y_true + 5.0
    mean_ccc_shifted, _ = concordance_correlation_coefficient(y_true, y_shifted)
    assert mean_ccc_shifted < 0.5


def test_f1_thresholding_and_sample_f1() -> None:
    y_true = np.array([[1, 0], [1, 1], [0, 0], [0, 1]])
    y_score = np.array([[0.8, 0.2], [0.7, 0.6], [0.3, 0.4], [0.2, 0.9]])

    thresholds = fit_f1_thresholds(y_true, y_score, steps=50)
    assert len(thresholds) == 2
    assert 0.0 < thresholds[0] < 1.0

    macro_f1, per_cat_f1 = compute_macro_f1(y_true, y_score, thresholds=thresholds)
    assert macro_f1 == pytest.approx(1.0)

    mean_s_f1, sample_f1s = compute_sample_f1(y_true, y_score, thresholds=thresholds)
    assert len(sample_f1s) == 4
    assert np.all(sample_f1s == 1.0)


def test_calibration_ece_and_recalibration() -> None:
    rng = np.random.default_rng(42)
    n = 500
    # True probabilities
    p_true = rng.uniform(0.1, 0.9, size=n)
    y_true = (rng.uniform(0.0, 1.0, size=n) < p_true).astype(int)

    # Perfectly calibrated predictions
    ece_calibrated = equal_mass_ece_binary(y_true, p_true, n_bins=15)
    assert ece_calibrated < 0.1

    # Overconfident uncalibrated predictions
    uncalibrated_probs = np.where(p_true > 0.5, 0.99, 0.01)
    ece_uncalibrated = equal_mass_ece_binary(y_true, uncalibrated_probs, n_bins=15)
    assert ece_uncalibrated > ece_calibrated

    # Test multi-label ECE and filtering
    y_true_mat = np.column_stack([y_true, y_true])
    y_prob_mat = np.column_stack([p_true, uncalibrated_probs])
    ece_dict = compute_multi_label_ece(y_true_mat, y_prob_mat, n_bins=10, min_positives=50)
    assert "macro_ece_filtered" in ece_dict
    assert "per_category_ece" in ece_dict

    # Test Brier Score & NLL
    mean_brier, per_cat_brier = brier_score(y_true_mat, y_prob_mat)
    assert mean_brier >= 0.0
    nll = binary_nll(y_true, p_true)
    assert nll > 0.0

    # Recalibration tests: Global Temperature, Per-Category, Platt Scaling
    uncal_logits = logit(uncalibrated_probs)
    uncal_logits_mat = np.column_stack([uncal_logits, uncal_logits])

    uncal_probs_mat = np.column_stack([uncalibrated_probs, uncalibrated_probs])

    # 1. Global temperature
    g_scaler = GlobalTemperatureScaler()
    g_scaler.fit(uncal_logits_mat, y_true_mat)
    p_cal_g = g_scaler.transform(uncal_logits_mat)
    assert binary_nll(y_true_mat, p_cal_g) < binary_nll(y_true_mat, uncal_probs_mat)

    # 2. Per-category temperature
    c_scaler = PerCategoryTemperatureScaler(n_categories=2)
    c_scaler.fit(uncal_logits_mat, y_true_mat)
    p_cal_c = c_scaler.transform(uncal_logits_mat)
    assert binary_nll(y_true_mat, p_cal_c) < binary_nll(y_true_mat, uncal_probs_mat)

    # 3. Platt scaler
    p_scaler = PlattScaler(n_categories=2)
    p_scaler.fit(uncal_logits_mat, y_true_mat)
    p_cal_p = p_scaler.transform(uncal_logits_mat)
    assert binary_nll(y_true_mat, p_cal_p) < binary_nll(y_true_mat, uncal_probs_mat)


def test_selective_prediction_and_abstention() -> None:
    # 4 samples: 2 certain (low entropy), 2 uncertain (high entropy)
    probs = np.array([
        [0.99, 0.01],
        [0.95, 0.05],
        [0.55, 0.45],
        [0.50, 0.50],
    ])
    uncertainties = compute_binary_entropy(probs)
    assert uncertainties[0] < uncertainties[1] < uncertainties[2] < uncertainties[3]

    y_true = np.array([[1, 0], [1, 0], [1, 0], [0, 1]])
    risks = compute_category_risk(y_true, probs, thresholds=0.5)

    covs, risks_curve = compute_risk_coverage_curve(risks, uncertainties, n_points=4)
    assert len(covs) == 4
    aurc = compute_aurc(covs, risks_curve)
    assert 0.0 <= aurc <= 1.0

    eval_res = evaluate_selective_prediction(risks, uncertainties, target_coverages=(0.50, 0.75))
    assert "aurc" in eval_res
    assert "aurc_random" in eval_res
    assert "risk_at_50" in eval_res

    # Abstention policy
    tau_u = fit_abstention_threshold(uncertainties, target_coverage=0.50)
    abstained = apply_abstention_policy(uncertainties, tau_u=tau_u)
    # The two most uncertain samples should be abstained (True)
    assert np.sum(abstained) >= 2


def test_counterfactual_swap_and_conflict_metrics() -> None:
    p_orig = np.array([[0.8, 0.1], [0.9, 0.2]])
    p_swap = np.array([[0.3, 0.6], [0.4, 0.7]])
    v_orig = np.array([[7.0, 5.0, 6.0], [8.0, 6.0, 7.0]])
    v_swap = np.array([[3.0, 5.0, 4.0], [4.0, 6.0, 5.0]])

    ss_cat, ss_vad = compute_swap_sensitivity(p_orig, p_swap, v_orig, v_swap)
    assert ss_cat == pytest.approx(0.5)
    assert ss_vad == pytest.approx(2.0)

    # Selectivity ratio
    sel = compute_selectivity(ss_far=0.5, ss_near=0.1)
    assert sel > 1.0

    # Directional consistency for valence
    dc_res = compute_directional_consistency_valence(
        v_orig_valence=np.array([7.0, 8.0]),
        v_swap_valence=np.array([3.0, 4.0]),
        v_target_gt_valence=np.array([7.5, 8.5]),
        v_donor_gt_valence=np.array([2.5, 3.5]),
        delta_v_threshold=2.0,
    )
    assert dc_res["dc_v_accuracy"] == pytest.approx(1.0)
    assert dc_res["n_evaluated"] == 2.0

    # Directional consistency for categories
    y_tgt = np.array([[1.0, 0.0], [1.0, 0.0]])
    y_don = np.array([[0.0, 1.0], [0.0, 1.0]])
    dc_cat = compute_directional_consistency_categories(p_orig, p_swap, y_tgt, y_don)
    assert dc_cat > 0.5

    # Context-Reliance Index (CRI)
    cri = compute_context_reliance_index(ss_far_all=0.4, ss_far_tgt=0.6)
    assert cri == pytest.approx(0.4)

    # Conflict score between face and context predictions
    conflict = compute_conflict_score(p_face=p_orig, p_ctx=p_swap)
    assert len(conflict) == 2
    assert np.all(conflict == 0.5)
