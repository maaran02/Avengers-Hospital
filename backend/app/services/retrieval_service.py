"""Retrieval Service wrapping the Hospital Knowledge Base retriever + unknown detection."""

from __future__ import annotations

from typing import Any

from backend.app.knowledge_base.retriever import get_retriever


OUT_OF_KB_PATTERNS = [
    r"\bwi-?fi\b",
    r"\bcafeteria\s+menu\b",
    r"\bvegan\s+meals\b",
    r"\bblood\s+bank\b",
    r"\bo-negative\b",
    r"\bbed\s+availability\b",
    r"\bempty\s+room\b",
    r"\bicu\s+beds\b",
    r"\boncology\b",
    r"\bdental\b",
    r"\bophthalmology\b",
    r"\bbariatric\b",
    r"\borgan\s+transplant\b",
    r"\bdeluxe\s+inpatient\s+room\b",
    r"\bdaily\s+tariff\b",
    r"\bshared\s+ward\b",
    r"\bin\s+stock\b",
    r"\binsulin\s+pens\b",
    r"\bshelf\s+inventory\b",
    r"\bpharmacy\s+stock\b",
    r"\bmedicine\s+price\b",
    r"\bbus\s+routes\b",
    r"\bannual\s+revenue\b",
    r"\bnearby\s+hotels\b",
    r"\bcricket\b",
    r"\bstock\s+ticker\b",
    r"கடவுச்சொல்",
    r"கையிருப்பு",
    r"அறை\s+வாடகையின்",
]


def retrieve_hospital_context(
    query: str,
    history_context: str = "",
    top_k: int = 3,
    min_score: float = 0.14,
) -> list[dict[str, Any]]:
    import re

    for pat in OUT_OF_KB_PATTERNS:
        if re.search(pat, query, flags=re.IGNORECASE):
            return []

    retriever = get_retriever()
    hits = retriever.retrieve(query, top_k=top_k, min_score=min_score)
    if not hits and history_context:
        # Use recent turn context to resolve short follow-up questions like "What are their hours?"
        combined = f"{history_context} {query}".strip()
        hits = retriever.retrieve(combined, top_k=top_k, min_score=min_score)
    return hits


def format_context_block(hits: list[dict[str, Any]], language: str) -> str:
    if not hits:
        return ""
    parts = []
    for h in hits:
        text = h["text_ta"] if (language == "ta" and h.get("text_ta")) else h["text_en"]
        parts.append(f"[{h['source_id']}] {h['title']}: {text}")
    return "\n".join(parts)
