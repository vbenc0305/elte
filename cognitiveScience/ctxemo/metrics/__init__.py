"""Evaluation metrics, calibration, selective prediction, and counterfactual probe analysis."""

from ctxemo.metrics.calibration import (
    GlobalTemperatureScaler,
    PerCategoryTemperatureScaler,
    PlattScaler,
    binary_nll,
    brier_score,
    compute_multi_label_ece,
    equal_mass_ece_binary,
    logit,
    sigmoid,
)
from ctxemo.metrics.selective import (
    apply_abstention_policy,
    compute_aurc,
    compute_binary_entropy,
    compute_category_risk,
    compute_risk_coverage_curve,
    compute_vad_risk,
    compute_vad_variance_uncertainty,
    evaluate_selective_prediction,
    fit_abstention_threshold,
)
from ctxemo.metrics.swaps import (
    compute_conflict_score,
    compute_context_reliance_index,
    compute_directional_consistency_categories,
    compute_directional_consistency_valence,
    compute_selectivity,
    compute_swap_sensitivity,
)
from ctxemo.metrics.task import (
    compute_average_precision,
    compute_macro_f1,
    compute_mean_average_precision,
    compute_sample_f1,
    concordance_correlation_coefficient,
    fit_f1_thresholds,
    vad_mae,
)

__all__ = [
    # Task
    "compute_average_precision",
    "compute_mean_average_precision",
    "vad_mae",
    "concordance_correlation_coefficient",
    "fit_f1_thresholds",
    "compute_macro_f1",
    "compute_sample_f1",
    # Calibration
    "sigmoid",
    "logit",
    "binary_nll",
    "brier_score",
    "equal_mass_ece_binary",
    "compute_multi_label_ece",
    "GlobalTemperatureScaler",
    "PerCategoryTemperatureScaler",
    "PlattScaler",
    # Selective
    "compute_binary_entropy",
    "compute_vad_variance_uncertainty",
    "compute_category_risk",
    "compute_vad_risk",
    "compute_risk_coverage_curve",
    "compute_aurc",
    "evaluate_selective_prediction",
    "fit_abstention_threshold",
    "apply_abstention_policy",
    # Swaps
    "compute_swap_sensitivity",
    "compute_selectivity",
    "compute_directional_consistency_valence",
    "compute_directional_consistency_categories",
    "compute_context_reliance_index",
    "compute_conflict_score",
]
