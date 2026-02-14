"""Evaluation metrics for medical diagnosis system."""

from typing import Dict, List, Optional, Set

import numpy as np
from sklearn.metrics import (
    accuracy_score,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
)

from ..utils import logger


def jaccard_index(y_true: Set[str], y_pred: Set[str]) -> float:
    """
    Calculate Jaccard Index (Intersection over Union) for multi-label classification.

    Args:
        y_true: Set of true labels
        y_pred: Set of predicted labels

    Returns:
        Jaccard index (0-1)
    """
    if not y_true and not y_pred:
        return 1.0  # Both empty = perfect match

    intersection = len(y_true & y_pred)
    union = len(y_true | y_pred)

    return intersection / union if union > 0 else 0.0


def calculate_jaccard_score(
    y_true_list: List[List[str]], y_pred_list: List[List[str]]
) -> float:
    """
    Calculate average Jaccard Index across multiple samples.

    Args:
        y_true_list: List of true label sets
        y_pred_list: List of predicted label sets

    Returns:
        Average Jaccard index
    """
    if len(y_true_list) != len(y_pred_list):
        raise ValueError("True and predicted lists must have same length")

    jaccard_scores = []
    for y_true, y_pred in zip(y_true_list, y_pred_list):
        score = jaccard_index(set(y_true), set(y_pred))
        jaccard_scores.append(score)

    return np.mean(jaccard_scores)


def calculate_per_disease_metrics(
    y_true_list: List[List[str]], y_pred_list: List[List[str]], all_diseases: List[str]
) -> Dict[str, Dict[str, float]]:
    """
    Calculate precision, recall, F1 for each disease.

    Args:
        y_true_list: List of true label sets
        y_pred_list: List of predicted label sets
        all_diseases: List of all possible disease labels

    Returns:
        Dictionary of metrics per disease
    """
    results = {}

    for disease in all_diseases:
        # Convert to binary classification for this disease
        y_true_binary = [1 if disease in labels else 0 for labels in y_true_list]
        y_pred_binary = [1 if disease in labels else 0 for labels in y_pred_list]

        # Calculate metrics
        if sum(y_true_binary) == 0:
            # Disease not present in true labels
            results[disease] = {
                "precision": 0.0,
                "recall": 0.0,
                "f1": 0.0,
                "support": 0,
            }
        else:
            results[disease] = {
                "precision": precision_score(
                    y_true_binary, y_pred_binary, zero_division=0
                ),
                "recall": recall_score(y_true_binary, y_pred_binary, zero_division=0),
                "f1": f1_score(y_true_binary, y_pred_binary, zero_division=0),
                "support": sum(y_true_binary),
            }

    return results


class MedicalMetricsCalculator:
    """Calculator for medical diagnosis evaluation metrics."""

    def __init__(self):
        """Initialize metrics calculator."""
        logger.info("Initialized MedicalMetricsCalculator")

    def evaluate(
        self,
        y_true_list: List[List[str]],
        y_pred_list: List[List[str]],
        all_diseases: Optional[List[str]] = None,
    ) -> Dict[str, any]:
        """
        Comprehensive evaluation of predictions.

        Args:
            y_true_list: List of true disease labels
            y_pred_list: List of predicted disease labels
            all_diseases: List of all possible diseases

        Returns:
            Dictionary with all metrics
        """
        logger.info(f"Evaluating {len(y_true_list)} predictions...")

        # Extract all diseases if not provided
        if all_diseases is None:
            all_diseases_set = set()
            for labels in y_true_list + y_pred_list:
                all_diseases_set.update(labels)
            all_diseases = sorted(list(all_diseases_set))

        # Calculate Jaccard Index
        jaccard = calculate_jaccard_score(y_true_list, y_pred_list)

        # Per-disease metrics
        per_disease = calculate_per_disease_metrics(
            y_true_list, y_pred_list, all_diseases
        )

        # Overall metrics (for single-label approximation)
        # Convert to primary disease only for standard metrics
        y_true_primary = [labels[0] if labels else "None" for labels in y_true_list]
        y_pred_primary = [labels[0] if labels else "None" for labels in y_pred_list]

        # Calculate F1, precision, recall (macro average)
        macro_f1 = f1_score(y_true_primary, y_pred_primary, average="macro", zero_division=0)
        macro_precision = precision_score(
            y_true_primary, y_pred_primary, average="macro", zero_division=0
        )
        macro_recall = recall_score(
            y_true_primary, y_pred_primary, average="macro", zero_division=0
        )

        # Accuracy (exact match)
        exact_matches = sum(
            1 for true, pred in zip(y_true_list, y_pred_list) if set(true) == set(pred)
        )
        exact_match_accuracy = exact_matches / len(y_true_list)

        results = {
            "jaccard_index": jaccard,
            "exact_match_accuracy": exact_match_accuracy,
            "macro_f1": macro_f1,
            "macro_precision": macro_precision,
            "macro_recall": macro_recall,
            "per_disease_metrics": per_disease,
            "num_samples": len(y_true_list),
        }

        logger.info(f"Evaluation complete. Jaccard Index: {jaccard:.3f}")
        return results

    def print_metrics(self, metrics: Dict[str, any]) -> None:
        """Print metrics in readable format."""
        print("\n" + "=" * 60)
        print("MEDICAL DIAGNOSIS EVALUATION METRICS")
        print("=" * 60)
        print(f"\nNumber of samples: {metrics['num_samples']}")
        print(f"\nJaccard Index:          {metrics['jaccard_index']:.3f}")
        print(f"Exact Match Accuracy:   {metrics['exact_match_accuracy']:.3f}")
        print(f"Macro F1 Score:         {metrics['macro_f1']:.3f}")
        print(f"Macro Precision:        {metrics['macro_precision']:.3f}")
        print(f"Macro Recall:           {metrics['macro_recall']:.3f}")

        print("\n" + "-" * 60)
        print("PER-DISEASE METRICS")
        print("-" * 60)
        print(f"{'Disease':<30} {'Precision':>10} {'Recall':>10} {'F1':>10} {'Support':>10}")
        print("-" * 60)

        for disease, disease_metrics in sorted(
            metrics["per_disease_metrics"].items(),
            key=lambda x: x[1]["f1"],
            reverse=True,
        ):
            print(
                f"{disease:<30} "
                f"{disease_metrics['precision']:>10.3f} "
                f"{disease_metrics['recall']:>10.3f} "
                f"{disease_metrics['f1']:>10.3f} "
                f"{disease_metrics['support']:>10.0f}"
            )

        print("=" * 60 + "\n")
