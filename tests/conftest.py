import pytest
from fastapi.testclient import TestClient
from backend.src.main import app


@pytest.fixture(scope="module")
def client():
    """Create a test client for the FastAPI app"""
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture
def mock_cohere_response():
    """Mock response for Cohere API calls"""
    return {
        "text": "This is a mocked response from Cohere.",
        "meta": {"api_version": {"version": "1.0"}},
        "id": "test-id"
    }


@pytest.fixture
def mock_qdrant_results():
    """Mock results for Qdrant similarity search"""
    return [
        {
            "id": "1",
            "payload": {
                "content": "This is relevant content from the book.",
                "title": "Chapter 1: Introduction",
                "source_path": "/docs/intro.md"
            },
            "score": 0.9
        }
    ]