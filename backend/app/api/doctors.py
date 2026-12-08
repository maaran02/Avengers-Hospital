"""Doctor Directory & Demonstration Doctor Portal APIs."""

from __future__ import annotations

from fastapi import APIRouter, Header, HTTPException, Query

from backend.app.core.security import create_demo_token, verify_demo_token
from backend.app.knowledge_base.loader import load_hospital_knowledge_base
from backend.app.schemas.hospital import DoctorLoginRequest, DoctorProfileUpdate

router = APIRouter(prefix="/api", tags=["Doctors & Doctor Portal"])

# In-memory demonstration overrides (does not mutate source JSON on disk)
_DEMO_DOCTOR_OVERRIDES: dict[str, dict] = {}


def _get_doctors_with_overrides() -> list[dict]:
    kb = load_hospital_knowledge_base()
    result = []
    for doc in kb["doctors"]["doctors"]:
        merged = dict(doc)
        if doc["id"] in _DEMO_DOCTOR_OVERRIDES:
            merged.update(_DEMO_DOCTOR_OVERRIDES[doc["id"]])
        result.append(merged)
    return result


@router.get("/doctors")
def list_doctors(
    q: str | None = Query(default=None, description="Search by doctor name or specialty"),
    department_id: str | None = Query(default=None, description="Filter by department ID"),
    specialty: str | None = Query(default=None, description="Filter by specialty substring"),
    available_today: bool | None = Query(default=None),
) -> dict:
    doctors = _get_doctors_with_overrides()
    filtered = []
    for d in doctors:
        if department_id and d["department_id"].lower() != department_id.lower():
            continue
        if specialty and specialty.lower() not in d["specialty"].lower():
            continue
        if available_today is True and "available today" not in d["demo_availability_status"].lower():
            continue
        if q:
            ql = q.lower()
            hay = f"{d['name']} {d['name_ta']} {d['specialty']} {d['specialty_ta']} {d['department']}".lower()
            if ql not in hay:
                continue
        filtered.append(d)
    return {
        "sample_data_notice": "SAMPLE DATA – NOT VERIFIED REAL HOSPITAL INFORMATION.",
        "count": len(filtered),
        "doctors": filtered,
    }


@router.get("/doctors/{doctor_id}")
def get_doctor(doctor_id: str) -> dict:
    for d in _get_doctors_with_overrides():
        if d["id"].lower() == doctor_id.lower():
            return {"sample_data_notice": "SAMPLE DATA ONLY.", "doctor": d}
    raise HTTPException(status_code=404, detail="Doctor not found in demonstration directory.")


@router.post("/doctor-portal/login")
def doctor_portal_login(payload: DoctorLoginRequest) -> dict:
    kb = load_hospital_knowledge_base()
    accounts = kb["doctors"].get("demo_doctor_portal_accounts", [])
    matched = None
    for acc in accounts:
        if acc["username"].lower() == payload.username.strip().lower() and acc["demo_passcode"] == payload.passcode:
            matched = acc
            break
    if not matched:
        raise HTTPException(
            status_code=401,
            detail="Invalid demonstration doctor credentials. Use a listed demo account.",
        )
    token = create_demo_token(matched["doctor_id"], matched["username"])
    doctor = next(d for d in _get_doctors_with_overrides() if d["id"] == matched["doctor_id"])
    return {
        "access_token": token,
        "token_type": "bearer",
        "demo_auth_notice": "DEMONSTRATION AUTHENTICATION ONLY – NOT PRODUCTION HOSPITAL SECURITY.",
        "doctor": doctor,
    }


def _require_demo_doctor(authorization: str | None) -> str:
    if not authorization or not authorization.lower().startswith("bearer "):
        raise HTTPException(status_code=401, detail="Missing Bearer demonstration token.")
    token = authorization.split(" ", 1)[1].strip()
    payload = verify_demo_token(token)
    if not payload or "doctor_id" not in payload:
        raise HTTPException(status_code=401, detail="Invalid or expired demonstration token.")
    return str(payload["doctor_id"])


@router.get("/doctor-portal/me")
def doctor_portal_me(authorization: str | None = Header(default=None)) -> dict:
    doctor_id = _require_demo_doctor(authorization)
    kb = load_hospital_knowledge_base()
    doctor = next((d for d in _get_doctors_with_overrides() if d["id"] == doctor_id), None)
    if not doctor:
        raise HTTPException(status_code=404, detail="Doctor profile not found.")
    appointments = [
        a for a in kb["doctors"].get("demo_today_appointments", []) if a["doctor_id"] == doctor_id
    ]
    return {
        "demo_auth_notice": "SYNTHETIC DEMONSTRATION PORTAL – NO REAL PATIENT RECORDS EXPOSED.",
        "doctor": doctor,
        "today_appointments": appointments,
        "announcements": kb["hospital"].get("announcements", []),
        "faq_reference": kb["faqs"].get("faqs", []),
    }


@router.patch("/doctor-portal/me")
def doctor_portal_update(
    payload: DoctorProfileUpdate,
    authorization: str | None = Header(default=None),
) -> dict:
    doctor_id = _require_demo_doctor(authorization)
    update_data: dict[str, str] = {"demo_availability_status": payload.demo_availability_status}
    if payload.consultation_timings:
        update_data["consultation_timings"] = payload.consultation_timings
    _DEMO_DOCTOR_OVERRIDES.setdefault(doctor_id, {}).update(update_data)
    updated = next(d for d in _get_doctors_with_overrides() if d["id"] == doctor_id)
    return {
        "message": "Demonstration profile status updated for current session.",
        "doctor": updated,
    }
