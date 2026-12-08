"""Backend FastAPI REST endpoint tests."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT_DIR))

from fastapi.testclient import TestClient  # noqa: E402
from backend.app.main import app  # noqa: E402

client = TestClient(app)


def test_health_and_hospital_endpoints():
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"

    assert client.get("/api/hospital").status_code == 200
    assert client.get("/api/departments").json()["count"] == 8
    assert client.get("/api/services").status_code == 200
    assert client.get("/api/diagnostics").status_code == 200
    assert client.get("/api/billing-insurance").status_code == 200
    assert client.get("/api/emergency").status_code == 200


def test_doctor_search_and_filter():
    r = client.get("/api/doctors", params={"department_id": "cardiology"})
    assert r.status_code == 200
    docs = r.json()["doctors"]
    assert len(docs) >= 2
    assert all(d["department_id"] == "cardiology" for d in docs)

    r_search = client.get("/api/doctors", params={"q": "Natasha"})
    assert r_search.status_code == 200
    assert any("Natasha Menon" in d["name"] for d in r_search.json()["doctors"])


def test_demo_appointment_workflow_never_claims_confirmed():
    payload = {
        "patient_alias": "Test Visitor",
        "doctor_id": "DOC001",
        "preferred_date": "2026-12-10",
        "preferred_slot": "10:00 AM",
        "visit_reason_admin": "Cardiology Consultation",
        "language": "en",
    }
    r = client.post("/api/appointments/request", json=payload)
    assert r.status_code == 200
    data = r.json()
    assert data["status"] == "DEMO_REQUEST_SUBMITTED"
    assert data["confirmed"] is False


def test_doctor_portal_auth_boundary():
    bad = client.post("/api/doctor-portal/login", json={"username": "aarav.stark", "passcode": "wrong"})
    assert bad.status_code == 401

    unauth = client.get("/api/doctor-portal/me")
    assert unauth.status_code == 401

    good = client.post(
        "/api/doctor-portal/login",
        json={"username": "aarav.stark", "passcode": "AVENGERS-DEMO-DOC1"},
    )
    assert good.status_code == 200
    token = good.json()["access_token"]

    me = client.get("/api/doctor-portal/me", headers={"Authorization": f"Bearer {token}"})
    assert me.status_code == 200
    assert me.json()["doctor"]["id"] == "DOC001"
    assert len(me.json()["today_appointments"]) >= 1
