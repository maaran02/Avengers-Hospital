# Dataset Engineering & Validation – Avengers Hospital

## Single Source of Truth
All synthetic hospital facts originate from `backend/app/data/`:
- `hospital.json` — Address, contacts, visiting hours, parking, admission/discharge steps, facilities, emergency instructions, announcements.
- `departments.json` — 8 demonstration clinical & diagnostic departments (EN + TA).
- `doctors.json` — 12 demonstration doctors, demo portal credentials, synthetic daily appointments.
- `services.json` — Appointment policy, laboratory tests & prep, diagnostic imaging, 24/7 pharmacy, billing & cashless insurance.
- `faqs.json` — Core validated bilingual English & Tamil FAQs.

## Instruction Dataset (`dataset/`)
- **Generator:** `dataset/generate_dataset.py` assembling `dataset/raw/kb_qa_part1.py`, `kb_qa_part2.py`, and `kb_qa_safety_tamil.py`.
- **Total Valid Examples:** `576` (exceeds 500 minimum).
- **Unique Original Questions:** `144` (`original_question_id` `FAQ001`–`FAQ144`, exceeds 100 minimum), with `4` genuinely distinct conversational/structural variations each.
- **Categories Covered (`25`):** `hospital_intro`, `departments`, `specialties`, `doctor_info`, `doctor_schedules`, `appointments`, `appointment_cancellation`, `laboratory_tests`, `diagnostic_services`, `pharmacy`, `billing`, `insurance`, `cashless_treatment`, `admission`, `discharge`, `visiting_hours`, `hospital_facilities`, `parking`, `emergency_assistance`, `patient_support`, `english_variations`, `tamil_variations`, `unknown_questions`, `unsafe_medical_requests`, `emergency_messages`.
- **Languages:** English (`488`) and Tamil (`88`).

## Quality Controls & Leakage Prevention
- **Schema Check:** Every record includes `id`, `category`, `language`, `original_question_id`, `question`, `answer`, `source_id`, `safety_label`, `is_synthetic`, `variation_type`.
- **Deduplication:** Exact normalized duplicate removal + Jaccard near-duplicate filtering (`>= 0.90` within same language).
- **Group-Stratified Split:** Grouped strictly by `original_question_id` *before* splitting so paraphrases of the same question never appear across splits:
  - `train.jsonl`: `464` examples (`116` unique Q&As)
  - `validation.jsonl`: `56` examples (`14` unique Q&As)
  - `test.jsonl`: `56` examples (`14` unique Q&As) — held out until final evaluation.
- **Zero Leakage Verified:** `train ∩ val = 0`, `train ∩ test = 0`, `val ∩ test = 0`.
