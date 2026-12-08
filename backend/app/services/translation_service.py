"""Language detection and verified bilingual hospital terminology helpers."""

from __future__ import annotations

import re

TAMIL_RE = re.compile(r"[\u0B80-\u0BFF]")


def resolve_language(message: str, requested_language: str = "auto") -> str:
    if TAMIL_RE.search(message):
        return "ta"
    if requested_language in {"en", "ta"}:
        return requested_language
    return "en"


def get_unknown_fallback(language: str) -> str:
    if language == "ta":
        return (
            "மன்னிக்கவும், அந்தத் தகவல் அவெஞ்சர்ஸ் மருத்துவமனை மாதிரி அறிவுத் தளத்தில் இல்லை. "
            "மேலும் நிர்வாக உதவிக்கு பொது வரவேற்பு மையத்தை +91-000-555-0100 (மாதிரி எண்) "
            "அல்லது helpdesk@avengers-hospital.demo.invalid வழியாகத் தொடர்பு கொள்ளவும்."
        )
    return (
        "That information is not available in the Avengers Hospital demonstration knowledge base. "
        "Please contact General Reception at +91-000-555-0100 (Sample Demo Number) or email "
        "helpdesk@avengers-hospital.demo.invalid for further assistance."
    )


def get_greeting_reply(language: str) -> str:
    if language == "ta":
        return (
            "வணக்கம்! அவெஞ்சர்ஸ் மருத்துவமனைக்கு நல்வரவு. நான் உங்கள் AI மருத்துவமனை உதவியாளர். "
            "மருத்துவர்கள், துறைகள், சந்திப்பு முன்பதிவு, ஆய்வகம், மருந்தகம், காப்பீடு அல்லது அவசரத் தகவல் குறித்து எவ்வாறு உதவ முடியும்?"
        )
    return (
        "Hello! Welcome to Avengers Hospital. I'm your AI hospital assistant. "
        "How can I help you today with doctors, departments, appointments, laboratory tests, pharmacy, insurance, or hospital information?"
    )
