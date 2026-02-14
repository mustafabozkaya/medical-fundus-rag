"""Run evaluation on test dataset."""

import argparse
from pathlib import Path

from src.data.data_loader import FundusDataset
from src.evaluation.benchmark import BenchmarkEvaluator
from src.utils import logger


def main() -> None:
    """Run benchmark evaluation."""
    parser = argparse.ArgumentParser(description="Run evaluation benchmark")
    parser.add_argument(
        "--data-dir",
        type=Path,
        default=Path("./data/raw"),
        help="Data directory",
    )
    parser.add_argument(
        "--metadata-csv",
        type=Path,
        required=True,
        help="Metadata CSV file",
    )
    parser.add_argument(
        "--test-split",
        type=float,
        default=0.2,
        help="Test split ratio",
    )
    parser.add_argument(
        "--top-k",
        type=int,
        default=10,
        help="Number of similar cases to retrieve",
    )
    parser.add_argument(
        "--use-gemini",
        action="store_true",
        help="Use Gemini for prediction (slower)",
    )
    parser.add_argument(
        "--output-file",
        type=Path,
        default=Path("./evaluation_results.json"),
        help="Output results file",
    )

    args = parser.parse_args()

    # Load dataset
    logger.info("Loading dataset...")
    dataset = FundusDataset(args.data_dir)
    dataset.load_from_csv(args.metadata_csv)

    # Split train/test
    logger.info(f"Splitting data: {args.test_split*100:.0f}% test")
    train_dataset, test_dataset = dataset.split_train_test(
        test_ratio=args.test_split, random_state=42
    )

    logger.info(
        f"Train: {len(train_dataset)} samples, Test: {len(test_dataset)} samples"
    )

    # Initialize evaluator
    evaluator = BenchmarkEvaluator()

    # Run evaluation
    logger.info("Running evaluation...")
    metrics = evaluator.evaluate_dataset(
        test_dataset=test_dataset, top_k=args.top_k, use_gemini=args.use_gemini
    )

    # Print results
    from src.evaluation.metrics import MedicalMetricsCalculator

    calc = MedicalMetricsCalculator()
    calc.print_metrics(metrics)

    # Save results
    evaluator.save_results(metrics, args.output_file)

    logger.info(f"Results saved to {args.output_file}")


if __name__ == "__main__":
    main()
