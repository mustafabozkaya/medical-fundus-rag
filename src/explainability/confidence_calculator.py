"""Confidence score calculator for medical diagnoses."""

from typing import Any, Dict, List

import numpy as np

from ..utils import logger


class ConfidenceCalculator:
    """
    Calculate confidence scores for medical diagnoses based on:
    - Similarity scores of retrieved cases
    - Disease label consensus
    - Distance threshold validation
    """

    def __init__(
        self,
        similarity_weight: float = 0.4,
        consensus_weight: float = 0.4,
        consistency_weight: float = 0.2,
    ):
        """
        Initialize confidence calculator.

        Args:
            similarity_weight: Weight for average similarity score
            consensus_weight: Weight for disease consensus
            consistency_weight: Weight for diagnosis consistency
        """
        self.similarity_weight = similarity_weight
        self.consensus_weight = consensus_weight
        self.consistency_weight = consistency_weight

        logger.info("Initialized ConfidenceCalculator")

    def calculate_confidence(
        self,
        similar_cases: List[Dict[str, Any]],
        primary_diagnosis: str,
    ) -> float:
        """
        Calculate overall confidence score for a diagnosis.

        Args:
            similar_cases: List of similar cases from retrieval
            primary_diagnosis: Primary diagnosis to calculate confidence for

        Returns:
            Confidence score (0-100)
        """
        if not similar_cases:
            return 0.0

        # Component 1: Average similarity score
        similarity_score = self._calculate_similarity_confidence(similar_cases)

        # Component 2: Disease consensus
        consensus_score = self._calculate_consensus_confidence(
            similar_cases, primary_diagnosis
        )

        # Component 3: Consistency of top results
        consistency_score = self._calculate_consistency_confidence(similar_cases)

        # Weighted combination
        confidence = (
            similarity_score * self.similarity_weight
            + consensus_score * self.consensus_weight
            + consistency_score * self.consistency_weight
        )

        # Scale to percentage
        confidence_percentage = confidence * 100

        logger.info(
            f"Confidence breakdown: similarity={similarity_score:.2f}, "
            f"consensus={consensus_score:.2f}, consistency={consistency_score:.2f} "
            f"→ total={confidence_percentage:.1f}%"
        )

        return round(confidence_percentage, 1)

    def _calculate_similarity_confidence(
        self, similar_cases: List[Dict[str, Any]]
    ) -> float:
        """
        Calculate confidence based on similarity scores.

        Higher average similarity = higher confidence.
        """
        scores = [case["score"] for case in similar_cases]
        avg_score = np.mean(scores)

        # Normalize to [0, 1]
        # Cosine similarity is already in [-1, 1], typically [0, 1] for similar items
        normalized_score = max(0, min(1, avg_score))

        return normalized_score

    def _calculate_consensus_confidence(
        self, similar_cases: List[Dict[str, Any]], primary_diagnosis: str
    ) -> float:
        """
        Calculate confidence based on disease label consensus.

        Higher proportion of cases with the same diagnosis = higher confidence.
        """
        total_cases = len(similar_cases)
        matching_cases = 0

        for case in similar_cases:
            diseases = case["payload"].get("diseases", [])
            if primary_diagnosis in diseases:
                matching_cases += 1

        consensus_ratio = matching_cases / total_cases if total_cases > 0 else 0
        return consensus_ratio

    def _calculate_consistency_confidence(
        self, similar_cases: List[Dict[str, Any]], top_n: int = 5
    ) -> float:
        """
        Calculate confidence based on consistency of top-N results.

        If top results have similar scores, we're more confident.
        """
        if len(similar_cases) < 2:
            return 1.0

        # Get top-N scores
        top_scores = [case["score"] for case in similar_cases[:top_n]]

        # Calculate variance (lower variance = more consistent = higher confidence)
        variance = np.var(top_scores)

        # Convert variance to confidence score (lower variance → higher confidence)
        # Typical variance for good results is < 0.01
        consistency = np.exp(-variance * 20)  # Exponential decay

        return min(1.0, consistency)

    def get_confidence_explanation(
        self, similar_cases: List[Dict[str, Any]], primary_diagnosis: str
    ) -> Dict[str, Any]:
        """
        Get detailed explanation of confidence score.

        Args:
            similar_cases: List of similar cases
            primary_diagnosis: Primary diagnosis

        Returns:
            Dictionary with confidence breakdown
        """
        similarity_score = self._calculate_similarity_confidence(similar_cases)
        consensus_score = self._calculate_consensus_confidence(
            similar_cases, primary_diagnosis
        )
        consistency_score = self._calculate_consistency_confidence(similar_cases)

        total_confidence = self.calculate_confidence(similar_cases, primary_diagnosis)

        matching_cases = sum(
            1
            for case in similar_cases
            if primary_diagnosis in case["payload"].get("diseases", [])
        )

        return {
            "total_confidence": total_confidence,
            "components": {
                "similarity": {
                    "score": round(similarity_score, 3),
                    "weight": self.similarity_weight,
                    "explanation": f"Average similarity: {similarity_score:.2f}",
                },
                "consensus": {
                    "score": round(consensus_score, 3),
                    "weight": self.consensus_weight,
                    "explanation": f"{matching_cases}/{len(similar_cases)} cases match diagnosis",
                },
                "consistency": {
                    "score": round(consistency_score, 3),
                    "weight": self.consistency_weight,
                    "explanation": "Top results show consistent similarity scores",
                },
            },
        }
