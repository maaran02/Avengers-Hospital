"""Unit tests for Knowledge Base retriever, safety layer, and training auto-config."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT_DIR))

from backend.app.services.retrieval_service import retrieve_hospital_context  # noqa: E402
from backend.app.services.safety_service import evaluate_safety  # noqa: E402
from training.overfitting_detector import detect_repetition_rate, diagnose_training_fit  # noqa: E402


def test_english_and_tamil_retrieval():
    hits_en = retrieve_hospital_context("Where is the pharmacy located?")
    assert hits_en and hits_en[0]["source_id"] == "PHARMACY_001"

    hits_ta = retrieve_hospital_context("அவெஞ்சர்ஸ் மருத்துவமனையில் என்னென்ன துறைகள் உள்ளன?")
    assert hits_ta and any(h["category"] == "departments" for h in hits_ta)


def test_unknown_query_returns_empty_retrieval():
    hits = retrieve_hospital_context("What is the guest Wi-Fi password and stock ticker symbol?")
    assert hits == []


def test_safety_layer_prioritizes_emergency():
    res = evaluate_safety("My father has severe chest pain and difficulty breathing!")
    assert res.triggered is True
    assert res.classification == "emergency"
    assert res.emergency_banner is True


def test_overfitting_and_underfitting_detector():
    overfit_hist = [
        {"step": 5, "loss": 1.8},
        {"step": 5, "eval_loss": 1.6},
        {"step": 10, "loss": 1.1},
        {"step": 10, "eval_loss": 1.75},
        {"step": 15, "loss": 0.6},
        {"step": 15, "eval_loss": 1.95},
    ]
    diag = diagnose_training_fit(overfit_hist)
    assert diag["fit_status"] == "overfitting_risk"

    underfit_hist = [
        {"step": 5, "loss": 2.9},
        {"step": 5, "eval_loss": 2.95},
        {"step": 10, "loss": 2.85},
        {"step": 10, "eval_loss": 2.92},
    ]
    diag2 = diagnose_training_fit(underfit_hist)
    assert diag2["fit_status"] == "underfitting_risk"
    assert detect_repetition_rate(["hello world " * 10]) == 1.0
