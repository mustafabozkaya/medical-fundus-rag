"""Unit tests for metrics calculation."""

import pytest

from src.evaluation.metrics import (
    MedicalMetricsCalculator,
    calculate_jaccard_score,
    jaccard_index,
)


def test_jaccard_index_perfect_match():
    """Test Jaccard Index with perfect match."""
    y_true = {"Diabetes", "Hypertension"}
    y_pred = {"Diabetes", "Hypertension"}

    score = jaccard_index(y_true, y_pred)
    assert score == 1.0


def test_jaccard_index_no_overlap():
    """Test Jaccard Index with no overlap."""
    y_true = {"Diabetes"}
    y_pred = {"Glaucoma"}

    score = jaccard_index(y_true, y_pred)
    assert score == 0.0


def test_jaccard_index_partial_overlap():
    """Test Jaccard Index with partial overlap."""
    y_true = {"Diabetes", "Hypertension"}
    y_pred = {"Diabetes", "Glaucoma"}

    score = jaccard_index(y_true, y_pred)
    # Intersection: 1 (Diabetes), Union: 3 (Diabetes, Hypertension, Glaucoma)
    assert score == pytest.approx(1 / 3)


def test_calculate_jaccard_score():
    """Test average Jaccard score calculation."""
    y_true_list = [
        ["Diabetes", "Hypertension"],
        ["Glaucoma"],
        ["Normal"],
    ]
    y_pred_list = [
        ["Diabetes", "Hypertension"],  # Perfect match
        ["Glaucoma", "Cataract"],  # Partial overlap
        ["Normal"],  # Perfect match
    ]

    avg_score = calculate_jaccard_score(y_true_list, y_pred_list)

    # (1.0 + 0.5 + 1.0) / 3 = 0.833
    assert avg_score == pytest.approx(0.833, rel=0.01)


def test_metrics_calculator():
    """Test MedicalMetricsCalculator."""
    calculator = MedicalMetricsCalculator()

    y_true_list = [
        ["Diabetic Retinopathy"],
        ["Glaucoma"],
        ["Normal"],
    ]
    y_pred_list = [
        ["Diabetic Retinopathy"],
        ["Glaucoma"],
        ["Normal"],
    ]

    metrics = calculator.evaluate(y_true_list, y_pred_list)

    assert metrics["jaccard_index"] == 1.0
    assert metrics["exact_match_accuracy"] == 1.0
    assert metrics["num_samples"] == 3
