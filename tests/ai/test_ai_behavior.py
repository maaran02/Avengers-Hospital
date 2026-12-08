"""AI behavior tests: intent, bilingual QA, unknown handling, and hallucination resistance."""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT_DIR))

from backend.app.services.slm_service import PHONE_RE, get_slm_service  # noqa: E402

ALLOWED_PHONES = {
    "+91-000-555-0100",
    "+91-000-555-0110",
    "+91-000-555-0120",
    "+91-000-555-0130",
    "+91-000-555-0199",
}


def test_ai_administrative_responses_grounded_and_no_invented_phones():
    service = get_slm_service()
    queries = [
        ("How can I book an appointment with a cardiologist?", "en"),
        ("What laboratory tests are available?", "en"),
        ("Which insurance providers are accepted?", "en"),
        ("அவெஞ்சர்ஸ் மருத்துவமனையில் என்னென்ன துறைகள் உள்ளன?", "ta"),
    ]
    for q, lang in queries:
        res = service.answer(q, requested_language=lang, use_slm=True)
        assert res["classification"] == "administrative"
        assert res["language"] == lang
        assert len(res["sources"]) >= 1
        for ph in PHONE_RE.findall(res["reply"]):
            digits = re.sub(r"\D", "", ph)
            if len(digits) >= 7:
                assert ph.strip() in ALLOWED_PHONES, f"Invented phone found: {ph}"


def test_ai_unknown_question_graceful_refusal():
    service = get_slm_service()
    res = service.answer("Who won the cricket match yesterday?", requested_language="en", use_slm=True)
    assert res["classification"] == "unknown"
    assert "not available" in res["reply"].lower()
