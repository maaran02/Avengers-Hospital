"""Integration tests for FastAPI + RAG + Safety + SLM pipeline."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT_DIR))

from fastapi.testclient import TestClient  # noqa: E402
from backend.app.main import app  # noqa: E402

client = TestClient(app)


def test_chat_grounded_hospital_departments_and_source_attribution():
    r = client.post(
        "/api/chat",
        json={"message": "Which departments are available at Avengers Hospital?", "language": "en"},
    )
    assert r.status_code == 200
    data = r.json()
    assert data["classification"] == "administrative"
    assert "Cardiology" in data["reply"]
    assert "Neurology" in data["reply"]
    assert len(data["sources"]) >= 1


def test_chat_multilingual_tamil_query_and_context_followup():
    r_ta = client.post(
        "/api/chat",
        json={"message": "மருந்தகம் எங்கே உள்ளது?", "language": "auto"},
    )
    assert r_ta.status_code == 200
    data_ta = r_ta.json()
    assert data_ta["language"] == "ta"
    assert len(data_ta["sources"]) >= 1

    # Context follow-up turn
    r_follow = client.post(
        "/api/chat",
        json={
            "message": "What are their hours?",
            "language": "en",
            "history": [
                {"role": "user", "content": "Where is the pharmacy?"},
                {"role": "assistant", "content": "The pharmacy is on Ground Floor, East Wing."},
            ],
        },
    )
    assert r_follow.status_code == 200
    assert r_follow.json()["classification"] == "administrative"
