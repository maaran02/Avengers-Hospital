"""Pydantic schemas for chat, RAG sources, and safety responses."""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field


class ChatHistoryTurn(BaseModel):
    role: Literal["user", "assistant"]
    content: str = Field(..., min_length=1, max_length=2000)


class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=1000)
    language: Literal["en", "ta", "auto"] = "auto"
    history: list[ChatHistoryTurn] = Field(default_factory=list, max_length=10)
    use_slm: bool = True


class SourceReference(BaseModel):
    doc_id: str
    source_id: str
    title: str
    score: float


class ChatResponse(BaseModel):
    reply: str
    language: Literal["en", "ta"]
    classification: Literal["administrative", "emergency", "medical_refusal", "privacy_refusal", "unknown"]
    emergency_banner: bool = False
    inference_mode: str
    sources: list[SourceReference] = Field(default_factory=list)
    latency_ms: float
    disclaimer: str
