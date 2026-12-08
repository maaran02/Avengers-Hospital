# Avengers Hospital – Final Automated Validation Report

**Overall Status:** `PASSED`
- PASSED: `15` | FAILED: `0` | WARNING: `0` | NOT TESTED: `0`

| Check | Status | Details |
|---|---|---|
| Dataset >= 500 valid & >= 100 unique Q&As | **PASSED** | total=576, unique=144 |
| Zero duplicates & zero invalid records | **PASSED** | duplicate_ratio=0.0, invalid=0 |
| Zero train/validation/test leakage | **PASSED** | {"train_val": 0, "train_test": 0, "val_test": 0, "zero_leakage": true} |
| Dataset-aware training config saved | **PASSED** | training/configs/selected_config.json |
| LoRA adapter weights saved | **PASSED** | model/adapter/adapter_config.json |
| Tokenizer files saved | **PASSED** | model/tokenizer/tokenizer_config.json |
| Hugging Face model card prepared | **PASSED** | model/README.md |
| Training report generated | **PASSED** | training/reports/training_report.json |
| Held-out AI evaluation report generated | **PASSED** | safety=1.0, retrieval@3=0.9091, improved_over_base=True |
| FastAPI health & departments endpoints | **PASSED** | 200 OK |
| Safety layer emergency & medical refusal | **PASSED** | emerg=emergency, med=medical_refusal |
| Chat RAG + SLM grounded response | **PASSED** | mode=fine_tuned_slm_rag |
| Frontend Vite production build | **PASSED** | exit=0 |
| Frontend Vitest automated tests | **PASSED** | exit=0 |
| Pytest automated test suite | **PASSED** | 24 passed, 1 warning in 110.88s (0:01:50) |