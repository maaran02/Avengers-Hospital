"""FastAPI Main Application for Avengers Hospital - Patient Assistance SLM."""

from __future__ import annotations

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.app.api import (
    appointments,
    chat,
    departments,
    doctors,
    emergency,
    hospital,
)
from backend.app.core.config import get_settings
from backend.app.services.slm_service import get_slm_service

settings = get_settings()

app = FastAPI(
    title=settings.app_name,
    description=(
        "Avengers Hospital – Patient Assistance SLM ('Protecting Health. Serving Humanity.'). "
        "Demonstration hospital knowledge base, grounded RAG, deterministic safety layer, and fine-tuned LoRA SLM."
    ),
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(chat.router)
app.include_router(doctors.router)
app.include_router(departments.router)
app.include_router(appointments.router)
app.include_router(hospital.router)
app.include_router(emergency.router)


@app.get("/health", tags=["Health"])
def health_check() -> dict:
    slm = get_slm_service().get_status()
    return {
        "status": "ok",
        "service": settings.app_name,
        "environment": settings.environment,
        "adapter_present": slm["adapter_present"],
        "model_loaded": slm["model_loaded"],
    }
