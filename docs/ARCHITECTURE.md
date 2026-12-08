# Architecture – Avengers Hospital Patient Assistance SLM

**Tagline:** *"Protecting Health. Serving Humanity."*  
**Notice:** All hospital data, doctors, schedules, and contacts in this repository are `SAMPLE DATA – NOT VERIFIED REAL HOSPITAL INFORMATION`.

## System Overview

```text
React + Tailwind Frontend (Vite, WCAG 2.2 AA, EN/TA)
        │  REST JSON (fetch /api/*)
        ▼
FastAPI Backend (backend/app/main.py)
  ├── Deterministic Safety Layer (safety_service.py)  ──► Emergency Escalation / Medical Refusal / Privacy Block
  ├── Grounded RAG Retriever (retriever.py)           ──► Hybrid word + char_wb TF-IDF over backend/app/data/*.json
  ├── Fine-Tuned LoRA SLM (slm_service.py)            ──► HuggingFaceTB/SmolLM2-135M-Instruct + model/adapter/
  ├── Directory & Demo Workflows                      ──► Doctors, Departments, Labs, Pharmacy, Billing, Demo Appointments
  └── Doctor Portal (demo HMAC auth)                  ──► Synthetic today's slots, schedule status management
```

## Four-Layer Trust & Grounding Pipeline (`/api/chat`)
1. **Deterministic Safety Layer (`safety_service.py`):** Runs *before* any model inference. Immediately catches emergency symptoms (English & Tamil), unsafe diagnostic/prescription/dosage requests, and confidential patient record queries.
2. **Bilingual Language & Greeting Handler (`translation_service.py`):** Detects Tamil Unicode (`\u0B80-\u0BFF`) or user-selected language (`en` / `ta`).
3. **Grounded Knowledge Base Retrieval (`retriever.py`):** Indexes a single source of truth (`hospital.json`, `departments.json`, `doctors.json`, `services.json`, `faqs.json`) using both word bigrams and character n-grams (`char_wb`) so English and Tamil queries retrieve exact `source_id` records. Queries with no relevant match return an honest unknown fallback.
4. **Fine-Tuned LoRA SLM (`slm_service.py`):** Loads the PEFT LoRA adapter (`model/adapter/`) trained on 464 hospital examples, generates grounded responses conditioned on retrieved context and recent conversation turns, and enforces post-generation grounding verification (rejecting unverified phone numbers or wrong-language drift).

## Four-Member Team Workstream Mapping
- **Member 1 (Frontend & UI/UX):** `frontend/` — Avengers circular emblem, Landing, Patient Dashboard, Doctor Portal, Chatbot with Voice/TTS, WCAG 2.2 AA controls, EN/TA localization.
- **Member 2 (Dataset & Knowledge Base):** `backend/app/data/*.json`, `dataset/raw/*.py`, `dataset/generate_dataset.py` — 576 validated examples, 144 unique Q&As, 25 categories, bilingual EN+TA.
- **Member 3 (SLM & Model Training):** `training/*.py`, `model/` — Hardware & dataset analyzer, `auto_config.py`, genuine LoRA fine-tuning, overfitting/underfitting diagnostics, evaluation, HF model card.
- **Member 4 (Backend, Integration & Testing):** `backend/app/`, `tests/`, `scripts/` — FastAPI endpoints, RAG + safety integration, pytest + Vitest suites, `final_validation.py`, PowerShell orchestration.
