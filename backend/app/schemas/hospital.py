"""Pydantic schemas for hospital directory, appointments, and doctor portal."""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field


class AppointmentRequestCreate(BaseModel):
    patient_alias: str = Field(..., min_length=2, max_length=80, description="Non-sensitive demo name or alias")
    doctor_id: str = Field(..., min_length=3, max_length=20)
    preferred_date: str = Field(..., min_length=4, max_length=30)
    preferred_slot: str = Field(..., min_length=3, max_length=40)
    visit_reason_admin: str = Field(
        default="Outpatient Consultation",
        max_length=160,
        description="Administrative visit category only (avoid sensitive medical records)",
    )
    language: Literal["en", "ta"] = "en"


class AppointmentRequestResponse(BaseModel):
    request_ticket_id: str
    status: Literal["DEMO_REQUEST_SUBMITTED"] = "DEMO_REQUEST_SUBMITTED"
    confirmed: bool = False
    doctor_id: str
    doctor_name: str
    department: str
    preferred_date: str
    preferred_slot: str
    message: str
    required_documents: list[str]
    disclaimer: str


class DoctorLoginRequest(BaseModel):
    username: str = Field(..., min_length=2, max_length=60)
    passcode: str = Field(..., min_length=4, max_length=80)


class DoctorProfileUpdate(BaseModel):
    demo_availability_status: str = Field(..., min_length=3, max_length=80)
    consultation_timings: str | None = Field(default=None, min_length=3, max_length=120)
