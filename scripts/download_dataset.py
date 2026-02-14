"""Download fundus photography dataset from Kaggle."""

import argparse
import logging
import sys
from pathlib import Path

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

try:
    import kagglehub
except ImportError:
    print("kagglehub not installed. Run: pip install kagglehub")
    exit(1)


def download_dataset(dataset_name: str, output_dir: Path) -> None:
    """
    Download dataset from Kaggle.

    Args:
        dataset_name: Kaggle dataset identifier (e.g., "username/dataset-name")
        output_dir: Output directory
    """
    logger.info(f"Downloading dataset: {dataset_name}")

    try:
        # Download using kagglehub
        download_path = kagglehub.dataset_download(dataset_name)

        logger.info(f"Dataset downloaded to: {download_path}")
        logger.info(f"Please move/copy the data to {output_dir} and update metadata accordingly")

    except Exception as e:
        logger.error(f"Download failed: {e}")
        logger.info("\nPlease ensure:")
        logger.info("1. Kaggle credentials are configured (~/.kaggle/kaggle.json)")
        logger.info("2. Dataset name is correct")
        logger.info("3. You have accepted the dataset's terms on Kaggle")
        raise


def main() -> None:
    """Main entry point."""
    parser = argparse.ArgumentParser(description="Download fundus photography dataset")
    parser.add_argument(
        "--dataset",
        type=str,
        default="andrewmvd/ocular-disease-recognition-odir5k",
        help="Kaggle dataset name (default: ODIR-5K)",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path("./data/raw"),
        help="Output directory",
    )

    args = parser.parse_args()

    # Create output directory
    args.output_dir.mkdir(parents=True, exist_ok=True)

    # Download
    download_dataset(args.dataset, args.output_dir)


if __name__ == "__main__":
    main()
