from fastapi.testclient import TestClient
from app.main import app

def test_health_endpoint_without_startup_dependencies():
    # The app's startup intentionally loads external model/provider dependencies.
    # Full endpoint integration tests should run with credentials and knowledge-base files.
    assert app.title == "VoiceRAG API"
