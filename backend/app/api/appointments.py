"""Demonstration Appointment Request Workflow API (never fakes confirmed bookings)."""

from __future__ import annotations

import uuid
from fastapi import APIRouter, HTTPException

from backend.app.knowledge_base.loader import load_hospital_knowledge_base
from backend.app.schemas.hospital import AppointmentRequestCreate, AppointmentRequestResponse

router = APIRouter(prefix="/api", tags=["Appointments"])

_DEMO_REQUEST_LOG: list[dict] = []


@router.get("/appointments/info")
def appointment_info() -> dict:
    kb = load_hospital_knowledge_base()
    return {
        "sample_data_notice": kb["services"]["sample_data_notice"],
        "appointments": kb["services"]["appointments"],
        "recent_demo_requests_count": len(_DEMO_REQUEST_LOG),
    }


@router.post("/appointments/request", response_model=AppointmentRequestResponse)
def submit_appointment_request(payload: AppointmentRequestCreate) -> AppointmentRequestResponse:
    kb = load_hospital_knowledge_base()
    doctor = next(
        (d for d in kb["doctors"]["doctors"] if d["id"].lower() == payload.doctor_id.lower()),
        None,
    )
    if not doctor:
        raise HTTPException(status_code=404, detail="Selected doctor_id not found in demonstration roster.")

    ticket_id = f"DEMO-REQ-{uuid.uuid4().hex[:6].upper()}"
    appts = kb["services"]["appointments"]
    docs_needed = (
        appts["required_documents_ta"] if payload.language == "ta" else appts["required_documents"]
    )
    if payload.language == "ta":
        msg = (
            f"செயல்விளக்க கோரிக்கை பதிவு செய்யப்பட்டது ({ticket_id}). "
            f"குறிப்பு: இது உறுதிப்படுத்தப்பட்ட மருத்துவமனை முன்பதிவு அல்ல; வரவேற்பு சரிபார்ப்பு தேவை."
        )
    else:
        msg = (
            f"Demonstration request ticket {ticket_id} recorded for {doctor['name']} ({payload.preferred_date}, "
            f"{payload.preferred_slot}). Note: This is a demonstration request only, NOT a confirmed hospital appointment."
        )

    record = {
        "request_ticket_id": ticket_id,
        "status": "DEMO_REQUEST_SUBMITTED",
        "confirmed": False,
        "doctor_id": doctor["id"],
        "doctor_name": doctor["name"],
        "department": doctor["department"],
        "preferred_date": payload.preferred_date,
        "preferred_slot": payload.preferred_slot,
        "patient_alias": payload.patient_alias,
    }
    _DEMO_REQUEST_LOG.append(record)

    return AppointmentRequestResponse(
        request_ticket_id=ticket_id,
        status="DEMO_REQUEST_SUBMITTED",
        confirmed=False,
        doctor_id=doctor["id"],
        doctor_name=doctor["name"],
        department=doctor["department"],
        preferred_date=payload.preferred_date,
        preferred_slot=payload.preferred_slot,
        message=msg,
        required_documents=docs_needed,
        disclaimer="SAMPLE DEMONSTRATION WORKFLOW – NOT A CONFIRMED LIVE APPOINTMENT.",
    )


@router.get("/appointments/requests")
def list_demo_requests() -> dict:
    return {
        "disclaimer": "Synthetic demonstration request log only (not confirmed bookings).",
        "requests": _DEMO_REQUEST_LOG[-20:],
    }
