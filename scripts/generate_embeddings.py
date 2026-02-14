"""Generate embeddings for all fundus images."""

import argparse
import json
import logging
import sys
from pathlib import Path

import numpy as np
import pandas as pd

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from src.config import get_config
from src.data.data_loader import FundusDataset, PatientRecord
from src.embeddings.biomedclip_embedder import BiomedCLIPEmbedder


def load_odir5k_metadata(data_dir: Path, excel_path: Path) -> list[PatientRecord]:
    """Load ODIR-5K dataset metadata from Excel file."""
    logger.info(f"Loading ODIR-5K metadata from {excel_path}")

    # Try Excel first, then CSV
    try:
        df = pd.read_excel(excel_path)
    except:
        df = pd.read_csv(excel_path)

    records = []

    # Map diagnostic keywords to diseases
    diagnosis_mapping = {
        "N": "Normal",
        "D": "Diabetic Retinopathy",
        "G": "Glaucoma",
        "C": "Cataract",
        "A": "Age-related Macular Degeneration",
        "H": "Hypertension",
        "M": "Myopia",
        "O": "Other",
    }

    # Determine column names (handle both Excel and CSV formats)
    id_col = "ID"
    age_col = "Patient Age"
    sex_col = "Patient Sex"
    left_col = "Left-Fundus"
    right_col = "Right-Fundus"

    # Check for CSV-specific columns
    if "filepath" in df.columns:
        # CSV format - use filename column
        filename_col = "filename"
    else:
        filename_col = None

    # Process both left and right eyes
    for _, row in df.iterrows():
        patient_id = str(row[id_col])
        age = int(row[age_col]) if pd.notna(row.get(age_col)) else None
        gender = str(row[sex_col]) if pd.notna(row.get(sex_col)) else None

        # Left eye
        left_image = row.get(left_col)
        if pd.notna(left_image):
            left_diseases = []
            for code, disease in diagnosis_mapping.items():
                if row.get(code, 0) == 1:
                    left_diseases.append(disease)

            # Handle different path formats
            if filename_col and pd.notna(row.get(filename_col)):
                # CSV format - use LEFT-FUNDUS column for left eye
                img_name = str(row[left_col])  # Use Left-Fundus for left eye
                img_path = data_dir / img_name
            else:
                # Excel format - construct path
                img_name = str(left_image)
                img_path = data_dir / img_name

            record = PatientRecord(
                patient_id=f"{patient_id}_left",
                age=age,
                gender=gender,
                eye="left",
                image_path=img_path,
                diseases=left_diseases,
                diagnosis_text=row.get("Left-Diagnostic Keywords", ""),
            )
            if record.image_path.exists():
                records.append(record)

        # Right eye
        right_image = row.get(right_col)
        if pd.notna(right_image):
            right_diseases = []
            for code, disease in diagnosis_mapping.items():
                if row.get(code, 0) == 1:
                    right_diseases.append(disease)

            # Handle different path formats
            if filename_col and pd.notna(row.get(filename_col)):
                # CSV format - use RIGHT-FUNDUS column for right eye
                img_name = str(row[right_col])  # Use Right-Fundus for right eye
                img_path = data_dir / img_name
            else:
                img_name = str(right_image)
                img_path = data_dir / img_name

            record = PatientRecord(
                patient_id=f"{patient_id}_right",
                age=age,
                gender=gender,
                eye="right",
                image_path=img_path,
                diseases=right_diseases,
                diagnosis_text=row.get("Right-Diagnostic Keywords", ""),
            )
            if record.image_path.exists():
                records.append(record)

    logger.info(f"Loaded {len(records)} records from metadata")
    return records


def main() -> None:
    """Generate embeddings for dataset."""
    parser = argparse.ArgumentParser(description="Generate BiomedCLIP embeddings")
    parser.add_argument(
        "--data-dir",
        type=Path,
        default=Path("./data/raw"),
        help="Directory containing images",
    )
    parser.add_argument(
        "--metadata-csv",
        type=Path,
        default=None,
        help="CSV file with metadata",
    )
    parser.add_argument(
        "--metadata-excel",
        type=Path,
        default=None,
        help="Excel file with ODIR-5K metadata",
    )
    parser.add_argument(
        "--output-file",
        type=Path,
        default=Path("./data/embeddings/fundus_embeddings.npy"),
        help="Output embeddings file",
    )
    parser.add_argument(
        "--batch-size",
        type=int,
        default=32,
        help="Batch size for embedding generation",
    )
    parser.add_argument(
        "--pattern",
        type=str,
        default="*.jpg",
        help="Image file pattern (default: *.jpg)",
    )

    args = parser.parse_args()

    # Load dataset
    logger.info("Loading dataset...")

    records = []

    # Check for ODIR-5K Excel format
    if args.metadata_excel:
        records = load_odir5k_metadata(args.data_dir, args.metadata_excel)
    elif args.metadata_csv:
        dataset = FundusDataset(args.data_dir)
        dataset.load_from_csv(args.metadata_csv)
        records = dataset.records
    else:
        # Fallback to directory scan
        dataset = FundusDataset(args.data_dir)
        dataset.load_from_directory(pattern=args.pattern, recursive=True)
        records = dataset.records

    logger.info(f"Loaded {len(records)} records")

    # Validate images
    valid_records = [r for r in records if r.image_path.exists()]
    logger.info(f"Valid images: {len(valid_records)}")

    # Initialize embedder
    config = get_config()
    config.embedding.batch_size = args.batch_size
    embedder = BiomedCLIPEmbedder(config.embedding)

    # Generate embeddings
    image_paths = [str(record.image_path) for record in valid_records]
    logger.info(f"Generating embeddings for {len(image_paths)} images...")
    embeddings = embedder.embed_batch(image_paths, batch_size=args.batch_size)

    # Save embeddings
    args.output_file.parent.mkdir(parents=True, exist_ok=True)
    embedder.save_embeddings(
        embeddings,
        args.output_file,
        metadata={"num_images": len(image_paths), "embedding_dim": embeddings.shape[1]},
    )

    # Save dataset metadata with age and gender
    metadata_out = args.output_file.parent / "metadata.json"
    metadata_list = [
        {
            "patient_id": r.patient_id,
            "age": r.age,
            "gender": r.gender,
            "eye": r.eye,
            "image_path": str(r.image_path),
            "diseases": r.diseases,
            "diagnosis_text": r.diagnosis_text,
        }
        for r in valid_records
    ]
    with open(metadata_out, "w") as f:
        json.dump(metadata_list, f, indent=2)

    logger.info("Embedding generation complete!")


if __name__ == "__main__":
    main()
