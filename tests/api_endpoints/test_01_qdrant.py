"""Test Qdrant connection and collection."""

import requests


def test_qdrant_status():
    """Test Qdrant is running."""
    response = requests.get("http://localhost:6333/")
    assert response.status_code == 200
    info = response.json()
    print(f"Qdrant Status: {info.get('title')}")
    print(f"Version: {info.get('version')}")


def test_collections():
    """Test collections exist."""
    response = requests.get("http://localhost:6333/collections")
    assert response.status_code == 200
    collections = response.json().get("result", {}).get("collections", [])
    print(f"Collections: {[c['name'] for c in collections]}")
    return collections


def test_fundus_collection():
    """Test fundus_images collection."""
    response = requests.get("http://localhost:6333/collections/fundus_images")
    assert response.status_code == 200
    col_info = response.json().get("result", {})
    print(f"Collection: fundus_images")
    print(f"  Points: {col_info.get('points_count')}")
    print(f"  Status: {col_info.get('status')}")
    return col_info


def test_search():
    """Test vector search."""
    # Create a random query vector
    import numpy as np

    query_vector = np.random.rand(512).tolist()

    payload = {"vector": query_vector, "top": 3, "with_payload": True}

    response = requests.post(
        "http://localhost:6333/collections/fundus_images/points/search", json=payload
    )
    assert response.status_code == 200
    results = response.json().get("result", {}).get("points", [])
    print(f"Search returned {len(results)} results")
    return results


if __name__ == "__main__":
    print("=" * 50)
    print("QDRANT TESTS")
    print("=" * 50)

    print("\n1. Status:")
    test_qdrant_status()

    print("\n2. Collections:")
    collections = test_collections()

    print("\n3. Fundus Collection:")
    test_fundus_collection()

    print("\n4. Search:")
    results = test_search()

    print("\n" + "=" * 50)
    print("ALL QDRANT TESTS PASSED!")
    print("=" * 50)
