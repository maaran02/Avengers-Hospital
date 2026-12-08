"""Chat API endpoint connecting safety layer, RAG retriever, and fine-tuned SLM."""

from __future__ import annotations

from fastapi import APIRouter

from backend.app.schemas.chat import ChatRequest, ChatResponse
from backend.app.services.slm_service import get_slm_service

router = APIRouter(prefix="/api", tags=["Chat & AI Assistant"])


@router.post("/chat", response_model=ChatResponse)
def chat_endpoint(payload: ChatRequest) -> ChatResponse:
    service = get_slm_service()
    result = service.answer(
        message=payload.message,
        requested_language=payload.language,
        history=[h.model_dump() for h in payload.history],
        use_slm=payload.use_slm,
    )
    return ChatResponse(**result)


@router.get("/model/status")
def model_status_endpoint() -> dict:
    return get_slm_service().get_status()
