"""Benchmark evaluation script."""

import json
from pathlib import Path
from typing import Dict, List, Optional

from ..data.data_loader import FundusDataset
from ..embeddings.biomedclip_embedder import BiomedCLIPEmbedder
from ..explainability.retrieval_engine import RetrievalEngine
from..explainability.gemini_reasoner import GeminiReasoner
from .metrics import MedicalMetricsCalculator

from ..utils import logger


class BenchmarkEvaluator:
    """Benchmark evaluator for the RAG system."""

    def __init__(
        self,
        embedder: Optional[BiomedCLIPEmbedder] = None,
        retrieval_engine: Optional[RetrievalEngine] = None,
        reasoner: Optional[GeminiReasoner] = None,
    ):
        """
        Initialize benchmark evaluator.

        Args:
            embedder: BiomedCLIP embedder
            retrieval_engine: Retrieval engine
            reasoner: Gemini reasoner
        """
        self.embedder = embedder or BiomedCLIPEmbedder()
        self.retrieval_engine = retrieval_engine or RetrievalEngine(embedder=self.embedder)
        self.reasoner = reasoner or GeminiReasoner()
        self.metrics_calculator = MedicalMetricsCalculator()

        logger.info("Initialized BenchmarkEvaluator")

    def evaluate_dataset(
        self,
        test_dataset: FundusDataset,
        top_k: int = 10,
        use_gemini: bool = False,
    ) -> Dict:
        """
        Evaluate on test dataset.

        Args:
            test_dataset: Test dataset
            top_k: Number of similar cases to retrieve
            use_gemini: Whether to use Gemini for diagnosis (slower but more accurate)

        Returns:
            Evaluation results
        """
        y_true_list = []
        y_pred_list = []

        logger.info(f"Evaluating on {len(test_dataset)} test samples...")

        for idx, record in enumerate(test_dataset.records):
            # Get ground truth
            y_true = record.diseases

            # Retrieve similar cases
            similar_cases = self.retrieval_engine.retrieve_similar_cases(
                query_image_path=str(record.image_path),
                top_k=top_k,
            )

            # Predict diagnosis
            if use_gemini and similar_cases:
                # Use Gemini for prediction
                disease_dist = self.retrieval_engine.get_disease_distribution(similar_cases)
                avg_sim = self.retrieval_engine.get_average_similarity(similar_cases)

                report = self.reasoner.generate_medical_report(
                    patient_metadata={
                        "age": record.age,
                        "gender": record.gender,
                        "eye": record.eye,
                    },
                    similar_cases=similar_cases,
                    disease_distribution=disease_dist,
                    average_similarity=avg_sim,
                )

                y_pred = [report.get("primary_diagnosis", "Unknown")]
            else:
                # Simple majority vote from similar cases
                disease_dist = self.retrieval_engine.get_disease_distribution(similar_cases)
                if disease_dist:
                    # Top disease by frequency
                    y_pred = [max(disease_dist.items(), key=lambda x: x[1])[0]]
                else:
                    y_pred = ["Unknown"]

            y_true_list.append(y_true)
            y_pred_list.append(y_pred)

            if (idx + 1) % 10 == 0:
                logger.info(f"Evaluated {idx + 1}/{len(test_dataset)} samples")

        # Calculate metrics
        metrics = self.metrics_calculator.evaluate(y_true_list, y_pred_list)

        return metrics

    def save_results(self, metrics: Dict, output_path: Path) -> None:
        """Save evaluation results to JSON."""
        with open(output_path, "w") as f:
            json.dump(metrics, f, indent=2)

        logger.info(f"Saved evaluation results to {output_path}")
