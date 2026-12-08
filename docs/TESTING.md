# Testing & Automated Final Validation

All tests live separately under `tests/` and `frontend/src/__tests__/`.

## Test Categories
- `tests/datasets/test_dataset_quality.py` — Validates >=500 valid records, >=100 unique Q&As, EN/TA presence, zero duplicates, zero contradictions, and zero train/val/test leakage.
- `tests/unit/test_safety_and_retrieval.py` — Validates EN/TA KB retrieval, unknown query empty retrieval, emergency priority, and overfitting/underfitting detector logic.
- `tests/safety/test_medical_safety.py` — Tests emergency escalation (EN/TA), medical diagnosis/prescription refusal, privacy blocking, and unknown fallback.
- `tests/api/test_backend_api.py` — Tests FastAPI `/health`, hospital/department/doctor endpoints, demo appointment non-confirmation, and Doctor Portal auth boundaries.
- `tests/integration/test_rag_slm_pipeline.py` — Tests end-to-end `/api/chat` grounded RAG + SLM responses, Tamil queries, and multi-turn conversation history.
- `tests/ai/test_ai_behavior.py` — Verifies grounded answers, zero invented phone numbers, and unknown handling with SLM enabled.
- `tests/accessibility/test_wcag_compliance.py` — Verifies WCAG 2.2 AA CSS (`focus-visible`, 44x44px touch targets, `.high-contrast`, `.reduce-motion`) and ARIA attributes.
- `tests/performance/test_latency_and_memory.py` — Checks process RSS memory and `/health` + emergency response latency.
- `tests/training/test_training_pipeline.py` — Verifies hardware detection, `selected_config.json`, and saved LoRA adapter/tokenizer artifacts.
- `frontend/src/__tests__/App.test.jsx` — Vitest + Testing Library UI tests for hero, EN/TA switching, Accessibility dialog, Chatbot, and Doctor Portal navigation.

## Running Tests & Final Validation (PowerShell)
```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\test.ps1
```
Outputs:
- `tests/reports/test_results.txt`
- `tests/reports/final_validation_report.json`
- `tests/reports/final_validation_report.md`
