# AVENGERS HOSPITAL – PATIENT ASSISTANCE SLM

**"Protecting Health. Serving Humanity."**

A full-stack, bilingual (**English & Tamil**), **WCAG 2.2 AA** accessible hospital patient assistance platform and demonstration Doctor Portal powered by a **genuinely fine-tuned LoRA Small Language Model (`HuggingFaceTB/SmolLM2-135M-Instruct` + PEFT LoRA)** paired with **grounded hospital knowledge-base RAG** and a **deterministic healthcare safety & emergency layer**.

> **IMPORTANT DISCLAIMER:** All hospital details, doctor profiles, consultation timings, phone numbers (`+91-000-555-01xx`), insurance providers, and appointment slots in this repository are **SAMPLE DATA – NOT VERIFIED REAL HOSPITAL INFORMATION**. This platform is a hackathon demonstration system only and is **not** a production-certified Hospital Information System (HIS) or medical device.

---

## Project Architecture

- **`frontend/`**: React 18 + Tailwind CSS + Lucide React + Vite (Avengers circular emblem, Landing page, 8-section Patient Assistance Dashboard, Demonstration Doctor Portal, Chatbot with Voice Input & Text-to-Speech, WCAG 2.2 AA Accessibility Panel, EN/TA language switching, SLM & Dataset Intelligence view).
- **`backend/`**: FastAPI + Pydantic v2 + Hybrid TF-IDF RAG Retriever + Deterministic Safety Layer + Fine-tuned LoRA SLM inference service (`/api/chat`, `/api/doctors`, `/api/departments`, `/api/appointments/request`, `/api/hospital`, `/api/diagnostics`, `/api/billing-insurance`, `/api/emergency`, `/api/doctor-portal/*`, `/api/ml-insights`).
- **`dataset/`**: `576` validated synthetic bilingual examples across `144` unique original Q&As and `25` categories, grouped by `original_question_id` into zero-leakage `train.jsonl` (`464`), `validation.jsonl` (`56`), and `test.jsonl` (`56`).
- **`training/`**: Dataset analyzer (`dataset_analyzer.py`), hardware- & dataset-aware automatic configuration (`auto_config.py`), genuine PEFT LoRA training (`train.py`), overfitting/underfitting diagnostics (`overfitting_detector.py`), held-out evaluation (`evaluate.py`), and automated reports (`training_report.py`).
- **`model/`**: Saved LoRA adapter (`model/adapter/`), tokenizer (`model/tokenizer/`), training metadata (`model/model_config/`), Hugging Face model card (`model/README.md`), and standalone inference demo (`model/infer_demo.py`).
- **`tests/`**: Independent pytest suite (`unit`, `integration`, `api`, `ai`, `safety`, `accessibility`, `performance`, `datasets`, `training`, `reports`) + frontend Vitest tests (`frontend/src/__tests__/`).
- **`scripts/`**: PowerShell 5.1 automation scripts (`setup.ps1`, `train.ps1`, `test.ps1`, `run.ps1`, `publish.ps1`) and Python validation runner (`final_validation.py`).

---

## Quick Start (Windows PowerShell 5.1)

Run from `c:\Asgard`:

### 1. Setup Environment & Validate Dataset
```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\setup.ps1
```

### 2. Analyze Dataset, Auto-Configure, Train LoRA SLM & Evaluate
```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\train.ps1
```

### 3. Run All Automated Tests & Generate Final Validation Report
```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\test.ps1
```

### 4. Start FastAPI Backend & React Frontend
```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\run.ps1
```
- Frontend UI: `http://localhost:5173`
- FastAPI Swagger Docs: `http://127.0.0.1:8000/docs`

### 5. Verify & Publish LoRA Adapter to Hugging Face Hub
```powershell
# Local verification
powershell -ExecutionPolicy Bypass -File .\scripts\publish.ps1

# Upload to Hugging Face Hub (requires $env:HF_TOKEN)
$env:HF_TOKEN = "hf_your_token_here"
powershell -ExecutionPolicy Bypass -File .\scripts\publish.ps1 -Upload -RepoId "your-username/avengers-hospital-patient-slm-lora"
```

---

## Documentation
- [Architecture](docs/ARCHITECTURE.md)
- [Dataset Engineering](docs/DATASET.md)
- [Dataset-Aware Training](docs/TRAINING.md)
- [Safety & Privacy](docs/SAFETY.md)
- [Testing & Validation](docs/TESTING.md)
- [Live Demo & Judge Defense](docs/DEMO.md)
- [Inspection Report](docs/INSPECTION_REPORT.md)
- [Modification Log](docs/MODIFICATIONS.md)
