"""Hospital Information, Services, Diagnostics, Billing/Insurance, and ML Insights APIs."""

from __future__ import annotations

import json
from pathlib import Path
from fastapi import APIRouter

from backend.app.knowledge_base.loader import load_hospital_knowledge_base
from backend.app.services.slm_service import get_slm_service

ROOT_DIR = Path(__file__).resolve().parent.parent.parent.parent
router = APIRouter(prefix="/api", tags=["Hospital & Services"])


def _read_json_if_exists(path: Path) -> dict | None:
    if path.exists():
        try:
            return json.loads(path.read_text(encoding="utf-8"))
        except Exception:
            return None
    return None


@router.get("/hospital")
def get_hospital_overview() -> dict:
    kb = load_hospital_knowledge_base()
    return {
        "hospital": kb["hospital"],
        "faqs": kb["faqs"]["faqs"],
    }


@router.get("/services")
def get_services() -> dict:
    kb = load_hospital_knowledge_base()
    return kb["services"]


@router.get("/diagnostics")
def get_diagnostics() -> dict:
    kb = load_hospital_knowledge_base()
    return {
        "sample_data_notice": kb["services"]["sample_data_notice"],
        "laboratory": kb["services"]["laboratory"],
        "diagnostics": kb["services"]["diagnostics"],
    }


@router.get("/billing-insurance")
def get_billing_insurance() -> dict:
    kb = load_hospital_knowledge_base()
    return {
        "sample_data_notice": kb["services"]["sample_data_notice"],
        "insurance_billing": kb["services"]["insurance_billing"],
    }


@router.get("/ml-insights")
def get_ml_insights() -> dict:
    """Expose real dataset analysis, auto-config, training, and evaluation artifacts."""
    return {
        "slm_status": get_slm_service().get_status(),
        "dataset_analysis": _read_json_if_exists(ROOT_DIR / "dataset" / "dataset_analysis_report.json"),
        "selected_config": _read_json_if_exists(ROOT_DIR / "training" / "configs" / "selected_config.json"),
        "training_report": _read_json_if_exists(ROOT_DIR / "training" / "reports" / "training_report.json"),
        "training_history": _read_json_if_exists(ROOT_DIR / "training" / "reports" / "training_history.json"),
        "evaluation_report": _read_json_if_exists(ROOT_DIR / "tests" / "reports" / "evaluation_report.json"),
    }
