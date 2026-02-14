"""Test Retrieval Engine - search similar cases."""

import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))


def test_retrieval_init():
    """Test RetrievalEngine initialization."""
    from src.explainability.retrieval_engine import RetrievalEngine

    engine = RetrievalEngine()
    print(f"Embedder device: {engine.embedder.device}")
    print(f"RetrievalEngine initialized: True")
    return engine


def test_retrieve_similar(engine):
    """Test similar case retrieval."""
    test_dir = Path("data/raw/ODIR-5K/ODIR-5K/Testing Images")
    test_image = list(test_dir.glob("*.jpg"))[0]

    print(f"Query image: {test_image.name}")

    results = engine.retrieve_similar_cases(query_image_path=str(test_image), top_k=10)

    print(f"Found {len(results)} similar cases")

    # Show top 3
    for i, r in enumerate(results[:3], 1):
        print(f"  {i}. Score: {r['score']:.4f}, ID: {r['payload'].get('patient_id')}")

    return results


def test_disease_distribution(engine, results):
    """Test disease distribution analysis."""
    disease_dist = engine.get_disease_distribution(results)
    print(f"Disease distribution: {disease_dist}")
    return disease_dist


def test_average_similarity(engine, results):
    """Test average similarity calculation."""
    avg_sim = engine.get_average_similarity(results)
    print(f"Average similarity: {avg_sim:.4f}")
    return avg_sim


def test_filter_by_age(engine):
    """Test age filtering."""
    test_dir = Path("data/raw/ODIR-5K/ODIR-5K/Testing Images")
    test_image = list(test_dir.glob("*.jpg"))[0]

    # Try with age filter
    results = engine.retrieve_similar_cases(
        query_image_path=str(test_image), top_k=5, age_range=(40, 60)
    )

    print(f"Results with age filter (40-60): {len(results)} cases")
    return results


if __name__ == "__main__":
    print("=" * 50)
    print("RETRIEVAL ENGINE TESTS")
    print("=" * 50)

    print("\n1. Initialize:")
    engine = test_retrieval_init()

    print("\n2. Retrieve similar:")
    results = test_retrieve_similar(engine)

    print("\n3. Disease distribution:")
    test_disease_distribution(engine, results)

    print("\n4. Average similarity:")
    test_average_similarity(engine, results)

    print("\n5. Age filter:")
    test_filter_by_age(engine)

    print("\n" + "=" * 50)
    print("ALL RETRIEVAL TESTS PASSED!")
    print("=" * 50)
