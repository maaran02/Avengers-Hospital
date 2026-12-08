"""Departments API."""

from __future__ import annotations

from fastapi import APIRouter, HTTPException

from backend.app.knowledge_base.loader import load_hospital_knowledge_base

router = APIRouter(prefix="/api", tags=["Departments"])


@router.get("/departments")
def list_departments() -> dict:
    kb = load_hospital_knowledge_base()
    return {
        "sample_data_notice": kb["departments"]["sample_data_notice"],
        "count": len(kb["departments"]["departments"]),
        "departments": kb["departments"]["departments"],
    }


@router.get("/departments/{dept_id}")
def get_department(dept_id: str) -> dict:
    kb = load_hospital_knowledge_base()
    for d in kb["departments"]["departments"]:
        if d["id"].lower() == dept_id.lower():
            docs = [doc for doc in kb["doctors"]["doctors"] if doc["department_id"] == d["id"]]
            return {
                "sample_data_notice": "SAMPLE DATA ONLY.",
                "department": d,
                "doctors": docs,
            }
    raise HTTPException(status_code=404, detail="Department not found.")
