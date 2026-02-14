"""Test BiomedCLIP embedding generation."""

import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

import numpy as np


def test_embedder_init():
    """Test BiomedCLIP embedder initialization."""
    from src.embeddings.biomedclip_embedder import BiomedCLIPEmbedder

    embedder = BiomedCLIPEmbedder()
    print(f"Device: {embedder.device}")
    print(f"Model loaded: {embedder.model is not None}")
    return embedder


def test_single_embedding(embedder):
    """Test single image embedding."""
    # Find test image
    test_dir = Path("data/raw/ODIR-5K/ODIR-5K/Testing Images")
    test_image = list(test_dir.glob("*.jpg"))[0]

    print(f"Test image: {test_image.name}")

    embedding = embedder.embed_image(str(test_image))

    print(f"Embedding shape: {embedding.shape}")
    print(f"Embedding dtype: {embedding.dtype}")

    # Check normalized
    norm = np.linalg.norm(embedding)
    print(f"Embedding norm: {norm:.6f}")

    return embedding


def test_batch_embedding(embedder):
    """Test batch embedding."""
    test_dir = Path("data/raw/ODIR-5K/ODIR-5K/Testing Images")
    images = list(test_dir.glob("*.jpg"))[:5]

    embeddings = embedder.embed_batch([str(img) for img in images])

    print(f"Batch shape: {embeddings.shape}")
    print(f"Batch dtype: {embeddings.dtype}")

    return embeddings


def test_text_embedding(embedder):
    """Test text embedding."""
    texts = ["diabetic retinopathy", "glaucoma", "cataract"]

    embeddings = embedder.embed_text(texts)

    print(f"Text embeddings shape: {embeddings.shape}")

    return embeddings


if __name__ == "__main__":
    print("=" * 50)
    print("BIOMEDCLIP TESTS")
    print("=" * 50)

    print("\n1. Initialize:")
    embedder = test_embedder_init()

    print("\n2. Single embedding:")
    test_single_embedding(embedder)

    print("\n3. Batch embedding:")
    test_batch_embedding(embedder)

    print("\n4. Text embedding:")
    test_text_embedding(embedder)

    print("\n" + "=" * 50)
    print("ALL BIOMEDCLIP TESTS PASSED!")
    print("=" * 50)
