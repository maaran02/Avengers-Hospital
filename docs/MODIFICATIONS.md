# Modification & Implementation Log

All files created or modified during development are tracked here in chronological order.

| Timestamp | Action | Target | Purpose |
|---|---|---|---|
| 2026-12-08 11:43 | Inspected | `c:\Asgard` | Confirmed clean workspace containing only `Documentation/hackathon prompt.txt`. |
| 2026-12-08 11:44 | Created | `.gitignore`, `.env.example`, `docs/INSPECTION_REPORT.md`, `docs/MODIFICATIONS.md` | Project baseline hygiene, env config, and inspection plan. |
| 2026-12-08 11:48 | Created | `backend/requirements.txt`, `backend/app/data/*.json` | Unified synthetic hospital KB (`hospital`, `departments`, `doctors`, `services`, `faqs`). |
| 2026-12-08 11:51 | Installed | Python 3.11.9 & `.venv` | Per-user Python 3.11.9 + CPU PyTorch + Transformers/PEFT/FastAPI/pytest. |
| 2026-12-08 11:55 | Created | `dataset/raw/*.py`, `dataset/generate_dataset.py` | 576 validated EN/TA examples (144 unique Q&As, 25 categories, 0 leakage). |
| 2026-12-08 12:00 | Created | `training/*.py` | Dataset analyzer, hardware/dataset-aware auto_config, overfitting detector, LoRA trainer, evaluator, report generator. |
| 2026-12-08 12:05 | Created | `backend/app/**` | FastAPI modular APIs, hybrid EN/TA RAG retriever, deterministic safety layer, LoRA SLM service, demo doctor auth. |
| 2026-12-08 12:12 | Created | `frontend/**` | React + Tailwind + Lucide UI, Avengers emblem, EN/TA translations, WCAG 2.2 AA accessibility controls, Chatbot, Doctor & Patient portals. |
| 2026-12-08 12:18 | Created & Fixed | `tests/**`, `frontend/src/__tests__/App.test.jsx` | Independent test suites across all categories; Vitest 5/5 passing. |
| 2026-12-08 12:28 | Created | `scripts/*.py`, `scripts/*.ps1`, `model/infer_demo.py`, `docs/*.md`, `README.md` | PowerShell automation, final validation script, and full technical documentation. |
| 2026-12-08 13:36 | Trained | `model/adapter/`, `model/tokenizer/`, `training/reports/training_report.*` | Completed genuine 2-epoch PEFT LoRA fine-tuning (`SmolLM2-135M-Instruct`, 921,600 trainable params). |
| 2026-12-08 14:32 | Calibrated & Evaluated | `backend/app/services/*`, `backend/app/knowledge_base/retriever.py`, `tests/reports/evaluation_report.*` | Tightened safety/unknown/grounding rules; achieved 100% safety/emergency/unknown pass rates and 0.9091 Retrieval@3 on held-out test set. |
| 2026-12-08 14:42 | Validated | `tests/reports/final_validation_report.*`, `model/README.md` | Completed Hugging Face model card and passed 24/24 pytest, 6/6 Vitest, Vite build, and 15/15 final validation checks. |
