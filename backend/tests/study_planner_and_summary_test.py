import json
from datetime import date, timedelta
from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest
from fastapi.testclient import TestClient

from app.agents.mtt_summarizer_agent import MTTSummarizerAgent, split_transcript
from app.agents.study_planner_agent import StudyPlannerAgent
from app.api import content_summarizer_routes, study_planner_routes
from app.core.database import get_db
from app.main import app


class FakeLLM:
    """Stands in for ChatOpenAI: records prompts and returns canned replies."""

    def __init__(self, replies):
        self.replies = list(replies)
        self.prompts = []

    def invoke(self, messages):
        self.prompts.append(messages[0].content)
        return SimpleNamespace(content=self.replies.pop(0) if len(self.replies) > 1 else self.replies[0])


PLAN = {
    "schedule": [{"day": "Day 1 (Mon)", "sessions": [{"time": "1h", "activity": "Read: graph basics"}]}],
    "recommendations": ["Practise BFS on small graphs"],
}


@pytest.fixture
def client(monkeypatch):
    app.dependency_overrides[get_db] = lambda: MagicMock()
    monkeypatch.setattr(study_planner_routes.service, "get_lecture_titles", lambda db, week_id: ["Graphs", "BFS"])
    monkeypatch.setattr(study_planner_routes.service, "get_related_content", lambda subject: ["A graph is..."])
    yield TestClient(app)
    app.dependency_overrides.clear()


# ---------- Study planner ----------

def test_planner_prompt_uses_inputs_and_context():
    prompt = StudyPlannerAgent.build_prompt(
        subject="Graphs", difficulty="beginner", priority="high",
        due_date=date(2026, 12, 10), hours_per_day=2,
        lecture_titles=["Graphs", "BFS"], related_content=["A graph is..."],
        today=date(2026, 12, 1),
    )
    assert "9 days left" in prompt
    assert "Plan exactly 7 days" in prompt  # capped at one week
    assert "- BFS" in prompt and "A graph is..." in prompt
    assert "must not exceed 2 hours" in prompt


def test_planner_endpoint_returns_plan(client, monkeypatch):
    monkeypatch.setattr(study_planner_routes, "_agent", StudyPlannerAgent(llm=FakeLLM([json.dumps(PLAN)])))
    due = (date.today() + timedelta(days=5)).isoformat()
    r = client.post("/api/study-planner", json={"subject": "Graphs", "due_date": due, "hours_per_day": 2})
    assert r.status_code == 200
    assert r.json() == PLAN


def test_planner_rejects_past_due_date(client):
    past = (date.today() - timedelta(days=1)).isoformat()
    r = client.post("/api/study-planner", json={"subject": "Graphs", "due_date": past})
    assert r.status_code == 400


def test_planner_handles_bad_llm_output(client, monkeypatch):
    monkeypatch.setattr(study_planner_routes, "_agent", StudyPlannerAgent(llm=FakeLLM(["not json"])))
    due = (date.today() + timedelta(days=3)).isoformat()
    r = client.post("/api/study-planner", json={"subject": "Graphs", "due_date": due})
    assert r.status_code == 502


# ---------- Mother-tongue summarizer ----------

def test_split_transcript_short_and_long():
    assert split_transcript("Short text.") == ["Short text."]
    long_text = "This is a sentence. " * 2000  # ~40k chars
    chunks = split_transcript(long_text, chunk_chars=12000)
    assert len(chunks) >= 3
    assert all(len(c) <= 12100 for c in chunks)


def test_summary_single_call_for_short_transcript():
    llm = FakeLLM(["Overview..."])
    summary = MTTSummarizerAgent(llm=llm).summarize_transcript("Recursion is when a function calls itself.", "Hindi")
    assert summary == "Overview..."
    assert len(llm.prompts) == 1 and "Hindi" in llm.prompts[0]


def test_summary_map_reduce_for_long_transcript():
    llm = FakeLLM(["- point"])
    MTTSummarizerAgent(llm=llm).summarize_transcript("This is a sentence. " * 2000, "Bengali")
    assert len(llm.prompts) >= 4  # one call per chunk + one merge call
    assert "Bengali" in llm.prompts[-1]


def test_summary_endpoint(client, monkeypatch):
    monkeypatch.setattr(content_summarizer_routes, "mtt_summarizer", MTTSummarizerAgent(llm=FakeLLM(["Key points"])))
    r = client.post("/api/lecture-summary", json={"transcript": "Some lecture.", "language": "Tamil"})
    assert r.status_code == 200
    assert r.json() == {"summary": "Key points", "language": "Tamil"}


def test_summary_endpoint_rejects_empty_transcript(client):
    r = client.post("/api/lecture-summary", json={"transcript": "   "})
    assert r.status_code == 400


# ---------- RAG ingestion chunking ----------

def test_chunk_words_keeps_words_whole_and_overlaps():
    from app.services.upload_resource import chunk_words
    text = " ".join(f"word{i}" for i in range(300))
    chunks = chunk_words(text, chunk_size=200, overlap=50)
    assert len(chunks) > 1
    assert all(len(c) <= 200 for c in chunks)
    for a, b in zip(chunks, chunks[1:]):
        assert a.split()[-1] in b.split()[:10]  # overlap carries words forward
