# Initial Workspace Inspection & Implementation Plan

**Inspection Timestamp:** 2026-12-08 11:42 IST  
**Submission Deadline:** 3:30 PM IST  
**Workspace:** `c:\Asgard`

## 1. Existing Project Structure
- `c:\Asgard\Documentation\hackathon prompt.txt` (1,519 lines — full project specification).
- No `frontend/`, `backend/`, `dataset/`, `training/`, `model/`, `tests/`, or `scripts/` directories exist yet.

## 2. Existing Frontend and Backend Technologies
- **Frontend:** None present in workspace. Node.js `v24.21.0` and npm `11.19.0` (invocable via `npm.cmd`) are installed globally.
- **Backend:** None present in workspace. Python is not yet installed (only the Windows Store app execution alias exists); `winget` v1.29.380 is available to install Python 3.11/3.12 cleanly.

## 3. Available Hardware and Training Capabilities
- **CPU:** Intel(R) Core(TM) i3-8145U CPU @ 2.10 GHz (2 physical cores, 4 logical processors).
- **GPU:** Intel(R) UHD Graphics 620 (integrated GPU; no NVIDIA CUDA GPU available).
- **RAM:** ~7.88 GB physical RAM (`8,466,518,016` bytes).
- **Disk:** ~859.75 GB free on `C:`.
- **Network:** Internet connectivity verified (`huggingface.co:443` reachable).
- **Training Implication:** CPU-only training with strict ~8 GB RAM ceiling. Models >= 1.5B parameters in FP32 will exceed memory or stall past the 3:30 PM deadline. A compact open-source instruction model (~135M–500M params, e.g., `Qwen/Qwen2.5-0.5B-Instruct` or `HuggingFaceTB/SmolLM2-360M-Instruct` / `135M-Instruct`—verified via CPU tokenization and step-time benchmarking) with LoRA (PEFT) and short sequence length is optimal.

## 4. Existing Datasets and Their Quality
- No dataset files exist yet. All hospital knowledge base JSONs and the 500+ example bilingual (English + Tamil) conversational instruction dataset must be created from scratch with synthetic demonstration data and validated for schema, duplicates, near-duplicates, contradiction, and train/val/test leakage.

## 5. Current Model Status
- No base model, tokenizer, or LoRA adapter exists yet. Genuine LoRA fine-tuning, overfitting/underfitting detection, checkpoint selection, evaluation, and Hugging Face model card preparation must be built and executed.

## 6. Missing Requirements
- Full React + Tailwind + Lucide frontend (Landing, Patient Dashboard, Doctor Portal, Chatbot, WCAG 2.2 AA Accessibility Panel, English/Tamil UI).
- Full FastAPI backend (Knowledge base, RAG retriever, deterministic emergency/safety layer, fine-tuned SLM service, Pydantic schemas, Swagger APIs).
- Hospital knowledge base (`hospital.json`, `doctors.json`, `departments.json`, `services.json`, `faqs.json`) clearly marked as `SAMPLE DATA – NOT VERIFIED REAL HOSPITAL INFORMATION`.
- 500+ valid training examples across 25 categories (100+ unique Q&As × ~3+ variations + extra, English & Tamil), grouped by `original_question_id` into train/validation/test splits.
- Dataset-aware `training/` pipeline (`dataset_analyzer.py`, `auto_config.py`, `train.py`, `overfitting_detector.py`, `evaluate.py`, `training_report.py`).
- Separate `tests/` suite (unit, integration, api, frontend, ai, safety, accessibility, performance, datasets, reports).
- PowerShell automation scripts (`setup.ps1`, `train.ps1`, `test.ps1`, `run.ps1`, `publish.ps1`) and `final_validation.py`.
- Model artifacts in `model/` with Hugging Face `README.md` model card and reproducible inference script.

## 7. Critical Risks to Meeting the 3:30 PM Deadline
1. **CPU-only LoRA Training Speed & Memory:** Training on an i3-8145U with 8 GB RAM without careful sequence length / batch sizing / model sizing could either OOM or exceed 2+ hours. *Mitigation:* Benchmark candidate open-source SLMs first, use `auto_config.py` hardware-aware constraints, cap sequence length from the 95th percentile token length of the actual dataset, and use LoRA with gradient checkpointing/accumulation as needed.
2. **PowerShell Execution Policy:** Default Windows PowerShell execution policy blocks `.ps1` scripts such as `npm.ps1`. *Mitigation:* Use `npm.cmd` and document/use `-ExecutionPolicy Bypass` in PowerShell scripts.
3. **Tamil Language Support on Small Models:** Many sub-500M models tokenize Tamil into long byte sequences. *Mitigation:* Benchmark Tamil token fertility on candidate models, validate Tamil KB retrieval + fine-tuned SLM handling, and ensure verified Tamil translations in the knowledge base and safety layer.
4. **Integration Drift Across Components:** *Mitigation:* Lock a shared JSON knowledge base and Pydantic API schema early, then build backend, frontend, training, and tests against that single source of truth.

## 8. Recommended Implementation Sequence
1. Install Python 3.11/3.12, create `.venv`, and scaffold project directories.
2. Author unified synthetic Hospital Knowledge Base (`backend/app/data/*.json`) + generate and validate the 500+ bilingual instruction dataset (`dataset/`).
3. Implement `training/dataset_analyzer.py`, `training/auto_config.py`, `training/overfitting_detector.py`, `training/train.py`, `training/evaluate.py`, and `training/training_report.py`.
4. Benchmark candidate SLM on CPU, run genuine LoRA fine-tuning, select best checkpoint, and run full held-out evaluation.
5. Build FastAPI backend (`backend/app/`) integrating RAG, deterministic safety/emergency layer, fine-tuned SLM inference, and doctor/patient endpoints.
6. Build React + Tailwind + Lucide frontend (`frontend/`) with WCAG 2.2 AA accessibility controls, English/Tamil switching, Doctor Portal, Patient Dashboard, Chatbot (voice + TTS), and Model/Dataset Intelligence views.
7. Build and run separate `tests/` suite + `scripts/final_validation.py` and generate all validation reports.
8. Prepare `model/` Hugging Face package, `docs/`, and PowerShell scripts (`scripts/*.ps1`).
