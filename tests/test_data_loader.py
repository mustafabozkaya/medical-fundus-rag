"""Unit tests for data loading functionality."""

import tempfile
from pathlib import Path

import pytest
from PIL import Image

from src.data.data_loader import FundusDataset, PatientRecord


def test_patient_record_creation():
    """Test PatientRecord model."""
    record = PatientRecord(
        patient_id="P001",
        age=65,
        gender="Male",
        image_path=Path("test.jpg"),
        diseases=["Diabetic Retinopathy"],
    )

    assert record.patient_id == "P001"
    assert record.age == 65
    assert len(record.diseases) == 1


def test_dataset_initialization():
    """Test FundusDataset initialization."""
    with tempfile.TemporaryDirectory() as tmpdir:
        dataset = FundusDataset(Path(tmpdir))
        assert len(dataset) == 0


def test_dataset_load_from_directory():
    """Test loading images from directory."""
    with tempfile.TemporaryDirectory() as tmpdir:
        tmppath = Path(tmpdir)

        # Create test images
        for i in range(3):
            img = Image.new("RGB", (100, 100), color="red")
            img.save(tmppath / f"test_{i}.png")

        dataset = FundusDataset(tmppath)
        dataset.load_from_directory(pattern="*.png")

        assert len(dataset) == 3


def test_dataset_validation():
    """Test image validation."""
    with tempfile.TemporaryDirectory() as tmpdir:
        tmppath = Path(tmpdir)

        # Create valid image
        img = Image.new("RGB", (100, 100))
        img.save(tmppath / "valid.png")

        # Create invalid file
        (tmppath / "invalid.png").write_text("not an image")

        dataset = FundusDataset(tmppath)
        dataset.load_from_directory(pattern="*.png")

        valid, invalid = dataset.validate_images()
        assert valid == 1
        assert invalid == 1


def test_disease_statistics():
    """Test disease statistics calculation."""
    with tempfile.TemporaryDirectory() as tmpdir:
        dataset = FundusDataset(Path(tmpdir))

        # Add test records
        dataset.records = [
            PatientRecord(
                patient_id="P1",
                image_path=Path("p1.jpg"),
                diseases=["Diabetic Retinopathy"],
            ),
            PatientRecord(
                patient_id="P2",
                image_path=Path("p2.jpg"),
                diseases=["Diabetic Retinopathy", "Glaucoma"],
            ),
            PatientRecord(
                patient_id="P3", image_path=Path("p3.jpg"), diseases=["Glaucoma"]
            ),
        ]

        stats = dataset.get_disease_statistics()

        assert stats["Diabetic Retinopathy"] == 2
        assert stats["Glaucoma"] == 2
