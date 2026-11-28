from unittest.mock import MagicMock

import pytest
from fastapi.testclient import TestClient

from app.core.database import get_db
from app.core.models import Lecture
from app.main import app

LECTURE = dict(id=1, week_id=1, lecture_name="Intro to Python",
               transcript_content="Basic content.", video_url="https://example.com/intro")


@pytest.fixture
def mock_db():
    """Replace the real database session with a mock for every request."""
    db = MagicMock()
    app.dependency_overrides[get_db] = lambda: db
    yield db
    app.dependency_overrides.clear()


@pytest.fixture
def client():
    return TestClient(app)


def test_get_lecture(mock_db, client):
    mock_db.query.return_value.filter.return_value.first.return_value = Lecture(**LECTURE)
    response = client.get("/api/get-lecture/1")
    assert response.status_code == 200
    assert response.json()["lecture_name"] == "Intro to Python"


def test_get_lecture_not_found(mock_db, client):
    mock_db.query.return_value.filter.return_value.first.return_value = None
    response = client.get("/api/get-lecture/999")
    assert response.status_code == 404


def test_get_lectures_by_week(mock_db, client):
    mock_db.query.return_value.filter.return_value.all.return_value = [Lecture(**LECTURE)]
    response = client.get("/api/get-lecture/week/1")
    assert response.status_code == 200
    assert len(response.json()) == 1


def test_get_lectures_by_week_empty(mock_db, client):
    mock_db.query.return_value.filter.return_value.all.return_value = []
    response = client.get("/api/get-lecture/week/999")
    assert response.status_code == 200
    assert response.json() == []
