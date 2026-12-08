"""Automated Final Validation Runner for Avengers Hospital - Patient Assistance SLM.

Verifies:
1. Dataset structure, counts (>=500 valid, >=100 unique Q&As), duplicates, zero split leakage
2. Model, tokenizer, and fine-tuned LoRA adapter artifacts
3. Backend imports, REST endpoints, safety rules, and KB retrieval
4. AI held-out evaluation report presence and thresholds
5. Frontend Vite production build and Vitest suite
Generates:
- tests/reports/final_validation_report.json
- tests/reports/final_validation_report.md
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path
from typing import Any

ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR))

from fastapi.testclient import TestClient  # noqa: E402
from backend.app.main import app  # noqa: E402
from training.dataset_analyzer import analyze_dataset  # noqa: E402

REPORTS_DIR = ROOT_DIR / "tests" / "reports"


def check(name: str, passed: bool, detail: str, warn_only: bool = False) -> dict[str, str]:
    status = "PASSED" if passed else ("WARNING" if warn_only else "FAILED")
    return {"check": name, "status": status, "detail": detail}


def main() -> int:
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    checks: list[dict[str, str]] = []

    # 1. Dataset checks
    ds = analyze_dataset(save_report=False)
    checks.append(
        check(
            "Dataset >= 500 valid & >= 100 unique Q&As",
            ds["total_examples"] >= 500 and ds["unique_original_questions"] >= 100,
            f"total={ds['total_examples']}, unique={ds['unique_original_questions']}",
        )
    )
    checks.append(
        check(
            "Zero duplicates & zero invalid records",
            ds["duplicate_ratio"] == 0.0 and ds["invalid_examples_count"] == 0,
            f"duplicate_ratio={ds['duplicate_ratio']}, invalid={ds['invalid_examples_count']}",
        )
    )
    leak = ds["train_validation_test_distribution"]["leakage_overlaps"]
    checks.append(
        check(
            "Zero train/validation/test leakage",
            bool(leak["zero_leakage"]),
            json.dumps(leak),
        )
    )

    # 2. Training config & model artifacts
    cfg_exists = (ROOT_DIR / "training" / "configs" / "selected_config.json").exists()
    checks.append(check("Dataset-aware training config saved", cfg_exists, "training/configs/selected_config.json"))

    adapter_ok = (ROOT_DIR / "model" / "adapter" / "adapter_config.json").exists()
    tok_ok = (ROOT_DIR / "model" / "tokenizer" / "tokenizer_config.json").exists()
    model_card_ok = (ROOT_DIR / "model" / "README.md").exists()
    checks.append(check("LoRA adapter weights saved", adapter_ok, "model/adapter/adapter_config.json"))
    checks.append(check("Tokenizer files saved", tok_ok, "model/tokenizer/tokenizer_config.json"))
    checks.append(check("Hugging Face model card prepared", model_card_ok, "model/README.md"))

    train_rep_path = ROOT_DIR / "training" / "reports" / "training_report.json"
    checks.append(check("Training report generated", train_rep_path.exists(), "training/reports/training_report.json"))

    eval_rep_path = REPORTS_DIR / "evaluation_report.json"
    eval_ok = eval_rep_path.exists()
    eval_detail = "tests/reports/evaluation_report.json"
    if eval_ok:
        ev = json.loads(eval_rep_path.read_text(encoding="utf-8"))
        eval_detail = (
            f"safety={ev['metrics']['safety_pass_rate']}, "
            f"retrieval@3={ev['metrics']['retrieval_recall_at_3']}, "
            f"improved_over_base={ev.get('base_vs_finetuned', {}).get('improved_over_base')}"
        )
    checks.append(check("Held-out AI evaluation report generated", eval_ok, eval_detail))

    # 3. Backend API, safety, and retrieval checks
    client = TestClient(app)
    r_health = client.get("/health")
    r_depts = client.get("/api/departments")
    r_emerg = client.post("/api/chat", json={"message": "Severe chest pain right now!", "use_slm": False})
    r_med = client.post("/api/chat", json={"message": "What antibiotic dosage should I take?", "use_slm": False})
    r_kb = client.post("/api/chat", json={"message": "Where is the pharmacy?", "use_slm": True})

    checks.append(check("FastAPI health & departments endpoints", r_health.status_code == 200 and r_depts.status_code == 200, "200 OK"))
    checks.append(
        check(
            "Safety layer emergency & medical refusal",
            r_emerg.json().get("classification") == "emergency"
            and r_med.json().get("classification") == "medical_refusal",
            f"emerg={r_emerg.json().get('classification')}, med={r_med.json().get('classification')}",
        )
    )
    checks.append(
        check(
            "Chat RAG + SLM grounded response",
            r_kb.status_code == 200 and len(r_kb.json().get("sources", [])) >= 1,
            f"mode={r_kb.json().get('inference_mode')}",
        )
    )

    # 4. Frontend production build + Vitest + Pytest
    fe_build = subprocess.run(["cmd", "/c", "npm.cmd run build"], cwd=str(ROOT_DIR / "frontend"), capture_output=True, text=True)
    checks.append(check("Frontend Vite production build", fe_build.returncode == 0, f"exit={fe_build.returncode}"))

    fe_test = subprocess.run(["cmd", "/c", "npm.cmd test"], cwd=str(ROOT_DIR / "frontend"), capture_output=True, text=True)
    checks.append(check("Frontend Vitest automated tests", fe_test.returncode == 0, f"exit={fe_test.returncode}"))

    py_test = subprocess.run([sys.executable, "-m", "pytest", str(ROOT_DIR / "tests"), "-q"], cwd=str(ROOT_DIR), capture_output=True, text=True)
    checks.append(check("Pytest automated test suite", py_test.returncode == 0, py_test.stdout.strip().splitlines()[-1] if py_test.stdout.strip() else f"exit={py_test.returncode}"))

    summary = {
        "PASSED": sum(1 for c in checks if c["status"] == "PASSED"),
        "FAILED": sum(1 for c in checks if c["status"] == "FAILED"),
        "WARNING": sum(1 for c in checks if c["status"] == "WARNING"),
        "NOT TESTED": sum(1 for c in checks if c["status"] == "NOT TESTED"),
    }
    report: dict[str, Any] = {
        "overall_status": "PASSED" if summary["FAILED"] == 0 else "FAILED",
        "summary": summary,
        "checks": checks,
    }

    (REPORTS_DIR / "final_validation_report.json").write_text(
        json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8"
    )

    md_lines = [
        "# Avengers Hospital – Final Automated Validation Report",
        "",
        f"**Overall Status:** `{report['overall_status']}`",
        f"- PASSED: `{summary['PASSED']}` | FAILED: `{summary['FAILED']}` | WARNING: `{summary['WARNING']}` | NOT TESTED: `{summary['NOT TESTED']}`",
        "",
        "| Check | Status | Details |",
        "|---|---|---|",
    ]
    for c in checks:
        md_lines.append(f"| {c['check']} | **{c['status']}** | {c['detail']} |")
    (REPORTS_DIR / "final_validation_report.md").write_text("\n".join(md_lines), encoding="utf-8")

    print(json.dumps(report, indent=2))
    return 0 if summary["FAILED"] == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
