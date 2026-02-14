"""Data loader for fundus photography datasets."""

import json
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import pandas as pd
from PIL import Image
from pydantic import BaseModel

from ..utils import logger


class PatientRecord(BaseModel):
    """Patient record with metadata and diagnosis."""

    patient_id: str
    age: Optional[int] = None
    gender: Optional[str] = None
    eye: Optional[str] = None  # "left" or "right"
    image_path: Path
    diseases: List[str] = []
    diagnosis_text: Optional[str] = None


class FundusDataset:
    """
    Fundus photography dataset loader.

    Supports multiple dataset formats from Kaggle:
    - APTOS 2019 Blindness Detection
    - Ocular Disease Recognition
    - Retinal Disease Classification
    """

    def __init__(self, data_dir: Path, metadata_file: Optional[Path] = None):
        """
        Initialize dataset loader.

        Args:
            data_dir: Directory containing fundus images
            metadata_file: Optional CSV/JSON file with patient metadata
        """
        self.data_dir = Path(data_dir)
        self.metadata_file = metadata_file
        self.records: List[PatientRecord] = []

        if not self.data_dir.exists():
            raise FileNotFoundError(f"Data directory not found: {self.data_dir}")

        logger.info(f"Initialized FundusDataset at {self.data_dir}")

    def load_from_csv(
        self,
        csv_path: Path,
        image_col: str = "image_path",
        disease_col: Optional[str] = "diagnosis",
        patient_id_col: str = "id",
        age_col: Optional[str] = "age",
        gender_col: Optional[str] = "gender",
    ) -> None:
        """
        Load dataset from CSV file.

        Args:
            csv_path: Path to CSV metadata file
            image_col: Column name for image paths
            disease_col: Column name for disease labels (can be comma-separated)
            patient_id_col: Column name for patient ID
            age_col: Column name for age
            gender_col: Column name for gender
        """
        logger.info(f"Loading dataset from CSV: {csv_path}")
        df = pd.read_csv(csv_path)

        for idx, row in df.iterrows():
            # Construct image path
            image_filename = row[image_col]
            if not image_filename.endswith((".jpg", ".jpeg", ".png")):
                image_filename = f"{image_filename}.png"

            image_path = self.data_dir / image_filename
            if not image_path.exists():
                logger.warning(f"Image not found: {image_path}")
                continue

            # Parse diseases (handle comma-separated or single label)
            diseases = []
            if disease_col and pd.notna(row.get(disease_col)):
                disease_value = str(row[disease_col])
                if "," in disease_value:
                    diseases = [d.strip() for d in disease_value.split(",")]
                else:
                    diseases = [disease_value.strip()]

            # Create patient record
            record = PatientRecord(
                patient_id=str(row[patient_id_col]),
                age=int(row[age_col]) if age_col and pd.notna(row.get(age_col)) else None,
                gender=str(row[gender_col]) if gender_col and pd.notna(row.get(gender_col)) else None,
                image_path=image_path,
                diseases=diseases,
            )
            self.records.append(record)

        logger.info(f"Loaded {len(self.records)} records from CSV")

    def load_from_directory(
        self,
        pattern: str = "*.png",
        recursive: bool = False,
    ) -> None:
        """
        Load images from directory structure.

        Args:
            pattern: Glob pattern for images
            recursive: Search recursively
        """
        logger.info(f"Loading images from directory: {self.data_dir}")

        if recursive:
            image_files = list(self.data_dir.rglob(pattern))
        else:
            image_files = list(self.data_dir.glob(pattern))

        for image_path in image_files:
            patient_id = image_path.stem
            record = PatientRecord(
                patient_id=patient_id,
                image_path=image_path,
            )
            self.records.append(record)

        logger.info(f"Loaded {len(self.records)} images from directory")

    def validate_images(self) -> Tuple[int, int]:
        """
        Validate all images are readable and non-corrupt.

        Returns:
            Tuple of (valid_count, invalid_count)
        """
        logger.info("Validating images...")
        valid_count = 0
        invalid_count = 0
        invalid_records = []

        for record in self.records:
            try:
                with Image.open(record.image_path) as img:
                    img.verify()
                valid_count += 1
            except Exception as e:
                logger.warning(f"Invalid image {record.image_path}: {e}")
                invalid_count += 1
                invalid_records.append(record)

        # Remove invalid records
        for record in invalid_records:
            self.records.remove(record)

        logger.info(f"Validation complete: {valid_count} valid, {invalid_count} invalid")
        return valid_count, invalid_count

    def get_disease_statistics(self) -> Dict[str, int]:
        """Get disease label distribution."""
        disease_counts: Dict[str, int] = {}

        for record in self.records:
            for disease in record.diseases:
                disease_counts[disease] = disease_counts.get(disease, 0) + 1

        return disease_counts

    def split_train_test(
        self, test_ratio: float = 0.2, random_state: int = 42
    ) -> Tuple["FundusDataset", "FundusDataset"]:
        """
        Split dataset into train and test sets.

        Args:
            test_ratio: Proportion of test set
            random_state: Random seed

        Returns:
            Tuple of (train_dataset, test_dataset)
        """
        import random

        random.seed(random_state)

        # Shuffle records
        shuffled_records = self.records.copy()
        random.shuffle(shuffled_records)

        # Split
        split_idx = int(len(shuffled_records) * (1 - test_ratio))
        train_records = shuffled_records[:split_idx]
        test_records = shuffled_records[split_idx:]

        # Create new datasets
        train_dataset = FundusDataset(self.data_dir)
        train_dataset.records = train_records

        test_dataset = FundusDataset(self.data_dir)
        test_dataset.records = test_records

        logger.info(f"Split dataset: {len(train_records)} train, {len(test_records)} test")
        return train_dataset, test_dataset

    def save_metadata(self, output_path: Path) -> None:
        """Save dataset metadata to JSON."""
        metadata = [record.model_dump(mode="json") for record in self.records]

        with open(output_path, "w") as f:
            json.dump(metadata, f, indent=2, default=str)

        logger.info(f"Saved metadata to {output_path}")

    def __len__(self) -> int:
        """Get number of records."""
        return len(self.records)

    def __getitem__(self, idx: int) -> PatientRecord:
        """Get record by index."""
        return self.records[idx]
