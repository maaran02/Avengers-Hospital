"""Emergency Information API."""

from __future__ import annotations

from fastapi import APIRouter

from backend.app.knowledge_base.loader import load_hospital_knowledge_base

router = APIRouter(prefix="/api", tags=["Emergency"])


@router.get("/emergency")
def get_emergency_info() -> dict:
    kb = load_hospital_knowledge_base()
    hosp = kb["hospital"]
    return {
        "sample_data_notice": hosp["sample_data_notice"],
        "emergency_contact_demo": hosp["contacts"]["emergency_desk"],
        "emergency_hours": hosp["visiting_hours"]["emergency_hours"],
        "emergency_instructions": hosp["emergency_instructions"],
    }
