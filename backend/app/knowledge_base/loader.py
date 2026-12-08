"""Knowledge base loader — single source of truth for Avengers Hospital synthetic data."""

from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path
from typing import Any

DATA_DIR = Path(__file__).resolve().parent.parent / "data"


@lru_cache(maxsize=1)
def load_hospital_knowledge_base() -> dict[str, Any]:
    """Load and cache all structured JSON files from backend/app/data/."""
    files = {
        "hospital": DATA_DIR / "hospital.json",
        "departments": DATA_DIR / "departments.json",
        "doctors": DATA_DIR / "doctors.json",
        "services": DATA_DIR / "services.json",
        "faqs": DATA_DIR / "faqs.json",
    }
    kb: dict[str, Any] = {}
    for key, path in files.items():
        if not path.exists():
            raise FileNotFoundError(f"Missing knowledge base file: {path}")
        kb[key] = json.loads(path.read_text(encoding="utf-8"))
    return kb
