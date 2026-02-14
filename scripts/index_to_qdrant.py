"""Index embeddings to Qdrant vector database."""

import argparse
import json
import logging
import sys
from pathlib import Path

import numpy as np

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from src.data.data_loader import FundusDataset, PatientRecord
from src.embeddings.biomedclip_embedder import BiomedCLIPEmbedder
from src.vector_db.qdrant_manager import QdrantManager


def main() -> None:
    """Index embeddings to Qdrant."""
    parser = argparse.ArgumentParser(description="Index embeddings to Qdrant")
    parser.add_argument(
        "--embeddings-file",
        type=Path,
        default=Path("./data/embeddings/fundus_embeddings.npy"),
        help="Embeddings file (.npy or .h5)",
    )
    parser.add_argument(
        "--metadata-file",
        type=Path,
        default=Path("./data/embeddings/metadata.json"),
        help="Metadata JSON file",
    )
    parser.add_argument(
        "--recreate-collection",
        action="store_true",
        help="Recreate collection if exists",
    )

    args = parser.parse_args()

    # Load embeddings
    logger.info(f"Loading embeddings from {args.embeddings_file}...")
    embedder = BiomedCLIPEmbedder()
    embeddings = embedder.load_embeddings(args.embeddings_file)

    # Load metadata
    logger.info(f"Loading metadata from {args.metadata_file}...")
    with open(args.metadata_file) as f:
        metadata_list = json.load(f)

    # Reconstruct patient records
    records = []
    for meta in metadata_list:
        record = PatientRecord(**meta)
        records.append(record)

    logger.info(f"Loaded {len(records)} records")

    # Check consistency
    if len(records) != len(embeddings):
        logger.error(f"Mismatch: {len(records)} records vs {len(embeddings)} embeddings")
        return

    # Initialize Qdrant
    logger.info("Connecting to Qdrant...")
    qdrant = QdrantManager()

    # Create collection
    qdrant.create_collection(recreate=args.recreate_collection)

    # Upsert records
    logger.info("Indexing to Qdrant...")
    qdrant.upsert_records(records, embeddings)

    # Verify
    info = qdrant.get_collection_info()
    logger.info(f"Collection info: {info}")

    logger.info("Indexing complete!")


if __name__ == "__main__":
    main()
