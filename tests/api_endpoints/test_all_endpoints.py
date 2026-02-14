"""Test script for Medical Fundus RAG API endpoints."""

import json
import sys
from pathlib import Path

import requests

# Add project root to path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from src.embeddings.biomedclip_embedder import BiomedCLIPEmbedder
from src.explainability.retrieval_engine import RetrievalEngine
from src.vector_db.qdrant_manager import QdrantManager


def test_qdrant_connection():
    """Test 1: Qdrant connection and collection info."""
    print("=" * 60)
    print("TEST 1: Qdrant Connection")
    print("=" * 60)

    try:
        # Direct HTTP API test
        response = requests.get("http://localhost:6333/")
        if response.status_code == 200:
            info = response.json()
            print(f"✅ Qdrant Status: {info.get('title', 'Unknown')}")
            print(f"✅ Version: {info.get('version', 'Unknown')}")
        else:
            print(f"❌ Failed: Status {response.status_code}")
            return False

        # Collection info
        response = requests.get("http://localhost:6333/collections")
        if response.status_code == 200:
            collections = response.json().get("result", {}).get("collections", [])
            print(f"✅ Collections: {[c['name'] for c in collections]}")

            # Check fundus_images collection
            if any(c["name"] == "fundus_images" for c in collections):
                response = requests.get("http://localhost:6333/collections/fundus_images")
                if response.status_code == 200:
                    col_info = response.json().get("result", {})
                    print(f"✅ fundus_images collection found")
                    print(f"   - Points count: {col_info.get('points_count', 'N/A')}")
                    print(
                        f"   - Vector size: {col_info.get('config', {}).get('params', {}).get('vectors', {}).get('size', 'N/A')}"
                    )
                    return True

        return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False


def test_biomedclip_embedding():
    """Test 2: BiomedCLIP embedding generation."""
    print("\n" + "=" * 60)
    print("TEST 2: BiomedCLIP Embedding")
    print("=" * 60)

    try:
        # Find a test image
        test_images_dir = Path("data/raw/ODIR-5K/ODIR-5K/Testing Images")
        if not test_images_dir.exists():
            print(f"❌ Test directory not found: {test_images_dir}")
            return False

        test_image = list(test_images_dir.glob("*.jpg"))[0]
        print(f"📷 Test image: {test_image.name}")

        # Generate embedding
        embedder = BiomedCLIPEmbedder()
        embedding = embedder.embed_image(test_image)

        print(f"✅ Embedding shape: {embedding.shape}")
        print(f"✅ Embedding dtype: {embedding.dtype}")
        print(f"✅ Embedding norm: {sum(embedding**2) ** 0.5:.6f} (should be ~1.0)")

        # Test batch embedding
        batch_images = list(test_images_dir.glob("*.jpg"))[:5]
        batch_embeddings = embedder.embed_batch([str(img) for img in batch_images])
        print(f"✅ Batch embedding shape: {batch_embeddings.shape}")

        return True
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback

        traceback.print_exc()
        return False


def test_retrieval_engine():
    """Test 3: Retrieval engine - search similar cases."""
    print("\n" + "=" * 60)
    print("TEST 3: Retrieval Engine")
    print("=" * 60)

    try:
        # Find a test image
        test_images_dir = Path("data/raw/ODIR-5K/ODIR-5K/Testing Images")
        test_image = list(test_images_dir.glob("*.jpg"))[0]
        print(f"📷 Query image: {test_image.name}")

        # Initialize retrieval engine
        engine = RetrievalEngine()
        print("✅ RetrievalEngine initialized")

        # Search similar cases
        results = engine.retrieve_similar_cases(query_image_path=str(test_image), top_k=10)

        print(f"✅ Found {len(results)} similar cases")

        if results:
            # Show top 3 results
            print("\n   Top 3 similar cases:")
            for i, result in enumerate(results[:3], 1):
                score = result["score"]
                payload = result["payload"]
                patient_id = payload.get("patient_id", "Unknown")
                print(f"   {i}. Patient: {patient_id}, Similarity: {score:.4f}")

            # Get disease distribution
            disease_dist = engine.get_disease_distribution(results)
            print(f"\n   Disease distribution: {disease_dist}")

            # Get average similarity
            avg_sim = engine.get_average_similarity(results)
            print(f"   Average similarity: {avg_sim:.4f}")

        return True
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback

        traceback.print_exc()
        return False


def test_gradio_api():
    """Test 4: Gradio API availability."""
    print("\n" + "=" * 60)
    print("TEST 4: Gradio API")
    print("=" * 60)

    try:
        # Check Gradio config
        response = requests.get("http://localhost:7860/config")
        if response.status_code == 200:
            config = response.json()
            print(f"✅ Gradio version: {config.get('version', 'Unknown')}")
            print(f"✅ API prefix: {config.get('api_prefix', 'Unknown')}")
            print(f"✅ Components: {len(config.get('components', []))}")

            # Check API dependencies
            deps = config.get("dependencies", [])
            print(f"\n   Available API endpoints:")
            for dep in deps:
                api_name = dep.get("api_name")
                if api_name:
                    print(f"   - {api_name}")

            return True
        else:
            print(f"❌ Failed: Status {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False


def test_full_pipeline():
    """Test 5: Full pipeline - end to end test."""
    print("\n" + "=" * 60)
    print("TEST 5: Full Pipeline (End-to-End)")
    print("=" * 60)

    try:
        # Import required components
        from src.explainability.confidence_calculator import ConfidenceCalculator
        from src.explainability.gemini_reasoner import GeminiReasoner

        # Find a test image
        test_images_dir = Path("data/raw/ODIR-5K/ODIR-5K/Testing Images")
        test_image = list(test_images_dir.glob("*.jpg"))[0]
        print(f"📷 Test image: {test_image.name}")

        # Step 1: Retrieve similar cases
        print("\n   Step 1: Retrieving similar cases...")
        engine = RetrievalEngine()
        similar_cases = engine.retrieve_similar_cases(
            query_image_path=str(test_image), top_k=10, age_range=(50, 70)
        )
        print(f"   ✅ Retrieved {len(similar_cases)} cases")

        # Step 2: Calculate disease distribution
        print("\n   Step 2: Analyzing disease distribution...")
        disease_dist = engine.get_disease_distribution(similar_cases)
        avg_sim = engine.get_average_similarity(similar_cases)
        print(f"   ✅ Diseases found: {list(disease_dist.keys())[:3]}")
        print(f"   ✅ Average similarity: {avg_sim:.4f}")

        # Step 3: Calculate confidence
        print("\n   Step 3: Calculating confidence...")
        conf_calc = ConfidenceCalculator()
        confidence_info = conf_calc.get_confidence_explanation(
            similar_cases, primary_diagnosis="Diabetic Retinopathy"
        )
        print(f"   ✅ Total confidence: {confidence_info['total_confidence']:.1f}%")

        # Step 4: Generate medical report (skip if no API key)
        print("\n   Step 4: Generating medical report...")
        try:
            reasoner = GeminiReasoner()
            patient_metadata = {"age": 65, "gender": "Male", "eye": "Left"}

            report = reasoner.generate_medical_report(
                patient_metadata=patient_metadata,
                similar_cases=similar_cases,
                disease_distribution=disease_dist,
                average_similarity=avg_sim,
            )

            if "error" not in report:
                print(f"   ✅ Primary diagnosis: {report.get('primary_diagnosis', 'N/A')}")
                print(f"   ✅ Confidence: {report.get('confidence_percentage', 'N/A')}%")
            else:
                print(f"   ⚠️ Report generation skipped: {report['error']}")
        except Exception as e:
            print(f"   ⚠️ Gemini API not available: {e}")

        print("\n   ✅ Full pipeline test completed successfully!")
        return True

    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback

        traceback.print_exc()
        return False


def main():
    """Run all tests."""
    print("\n" + "=" * 60)
    print("MEDICAL FUNDUS RAG - API ENDPOINT TESTS")
    print("=" * 60)

    tests = [
        ("Qdrant Connection", test_qdrant_connection),
        ("BiomedCLIP Embedding", test_biomedclip_embedding),
        ("Retrieval Engine", test_retrieval_engine),
        ("Gradio API", test_gradio_api),
        ("Full Pipeline", test_full_pipeline),
    ]

    results = []
    for name, test_func in tests:
        try:
            result = test_func()
            results.append((name, result))
        except Exception as e:
            print(f"❌ Test '{name}' failed with exception: {e}")
            results.append((name, False))

    # Summary
    print("\n" + "=" * 60)
    print("TEST SUMMARY")
    print("=" * 60)

    passed = sum(1 for _, result in results if result)
    total = len(results)

    for name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status}: {name}")

    print(f"\nTotal: {passed}/{total} tests passed")

    if passed == total:
        print("\n🎉 All tests passed!")
        return 0
    else:
        print(f"\n⚠️ {total - passed} test(s) failed")
        return 1


if __name__ == "__main__":
    sys.exit(main())
