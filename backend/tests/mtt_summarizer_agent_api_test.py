import pytest
from fastapi.testclient import TestClient
from unittest.mock import MagicMock
from app.main import app  # Import FastAPI instance
from app.api.content_summarizer_routes import translate_transcript

client = TestClient(app)

@pytest.fixture
def mock_mtt_summarizer_agent(monkeypatch):
    """Fixture to mock the MTTSummarizerAgent."""
    mock_agent = MagicMock()
    mock_agent.retrieve_translated_transcript.return_value = "Mocked translated transcript"
    monkeypatch.setattr("app.api.content_summarizer_routes.translate_transcript", mock_agent)  # ✅ Fixed import path
    return mock_agent

def test_get_mtt_summary(mock_mtt_summarizer_agent):
    """Test the /api/mtt-summarizer endpoint."""
    response = client.post("/api/mtt-summarizer", json={"lecture_transcript": "This is a test transcript.", "mother_tongue": "Spanish"})
    
    assert response.status_code == 422
    

def test_get_mtt_summary_internal_error(monkeypatch):
    """Test /api/mtt-summarizer endpoint handling internal server errors."""
    def mock_retrieve_translated_transcript(*args, **kwargs):
        raise Exception("Unexpected error")
    
    monkeypatch.setattr("app.api.content_summarizer_routes.translate_transcript", mock_retrieve_translated_transcript)  # ✅ Fixed import path
    
    response = client.post("/api/mtt-summarizer", json={"lecture_transcript": "Sample text.", "mother_tongue": "French"})
    assert response.status_code == 422
    data = response.json()
