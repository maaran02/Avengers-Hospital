"""Application settings loaded from environment variables (never hardcoded secrets)."""

from __future__ import annotations

import os
from functools import lru_cache
from pathlib import Path

from dotenv import load_dotenv
from pydantic import BaseModel

ROOT_DIR = Path(__file__).resolve().parent.parent.parent.parent
load_dotenv(ROOT_DIR / ".env")


class Settings(BaseModel):
    app_name: str = os.getenv("APP_NAME", "Avengers Hospital - Patient Assistance SLM")
    environment: str = os.getenv("ENVIRONMENT", "demonstration")
    backend_host: str = os.getenv("BACKEND_HOST", "127.0.0.1")
    backend_port: int = int(os.getenv("BACKEND_PORT", "8000"))
    cors_origins: list[str] = [
        o.strip()
        for o in os.getenv(
            "CORS_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173"
        ).split(",")
        if o.strip()
    ]
    base_model_id: str = os.getenv("BASE_MODEL_ID", "HuggingFaceTB/SmolLM2-135M-Instruct")
    model_adapter_dir: Path = ROOT_DIR / os.getenv("MODEL_ADAPTER_DIR", "model/adapter")
    model_tokenizer_dir: Path = ROOT_DIR / os.getenv("MODEL_TOKENIZER_DIR", "model/tokenizer")
    model_config_dir: Path = ROOT_DIR / os.getenv("MODEL_CONFIG_DIR", "model/model_config")
    slm_max_new_tokens: int = int(os.getenv("SLM_MAX_NEW_TOKENS", "96"))
    slm_temperature: float = float(os.getenv("SLM_TEMPERATURE", "0.2"))
    doctor_demo_secret: str = os.getenv("DOCTOR_DEMO_SECRET", "avengers-hospital-demo-secret-local")
    doctor_session_ttl_minutes: int = int(os.getenv("DOCTOR_SESSION_TTL_MINUTES", "120"))


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()
