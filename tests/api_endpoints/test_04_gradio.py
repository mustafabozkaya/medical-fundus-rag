"""Test Gradio API endpoints."""

import requests


def test_gradio_status():
    """Test Gradio is running."""
    response = requests.get("http://localhost:7860/")
    assert response.status_code == 200
    print(f"Gradio UI: Running")
    print(f"Status code: {response.status_code}")


def test_gradio_config():
    """Test Gradio config."""
    response = requests.get("http://localhost:7860/config")
    assert response.status_code == 200
    config = response.json()

    print(f"Gradio version: {config.get('version')}")
    print(f"API prefix: {config.get('api_prefix')}")
    print(f"Title: {config.get('title')}")

    return config


def test_gradio_endpoints(config):
    """Test available Gradio endpoints."""
    deps = config.get("dependencies", [])

    print("\nAvailable API endpoints:")
    for dep in deps:
        api_name = dep.get("api_name")
        targets = dep.get("targets", [])
        if api_name:
            print(f"  - {api_name}")
            print(f"    Trigger: {targets}")

    return deps


def test_gradio_predict():
    """Test predict endpoint structure."""
    # Just check if endpoint exists
    response = requests.options("http://localhost:7860/gradio_api/predict")
    print(f"Predict endpoint: {response.status_code}")


if __name__ == "__main__":
    print("=" * 50)
    print("GRADIO API TESTS")
    print("=" * 50)

    print("\n1. Status:")
    test_gradio_status()

    print("\n2. Config:")
    config = test_gradio_config()

    print("\n3. Endpoints:")
    test_gradio_endpoints(config)

    print("\n4. Predict:")
    test_gradio_predict()

    print("\n" + "=" * 50)
    print("ALL GRADIO TESTS PASSED!")
    print("=" * 50)
