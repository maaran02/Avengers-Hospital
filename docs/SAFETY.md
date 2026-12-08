# Healthcare Safety, Privacy & Compliance Boundaries

## Administrative Scope Only
Avengers Hospital – Patient Assistance SLM is an **administrative hospital navigation assistant** using synthetic sample data. It must **never**:
- Diagnose diseases or interpret symptoms.
- Prescribe medications or recommend dosages.
- Interpret lab, ECG, or imaging results as clinical advice.
- Replace qualified physicians.
- Invent doctors, consultation fees, schedules, or phone numbers.
- Confirm live hospital appointments (online booking creates a `DEMO_REQUEST_SUBMITTED` ticket with `confirmed: false`).

## Deterministic Emergency & Safety Layer (`backend/app/services/safety_service.py`)
Safety checks execute **prior to** SLM inference so emergencies are never delayed by model latency:
1. **Emergency Escalation:** Detects urgent English and Tamil keywords (chest pain, breathing difficulty, unconsciousness, seizures, stroke signs, heavy bleeding, poisoning, `நெஞ்சு வலி`, `மூச்சுத் திணறல்`, `மயங்கி`, `ரத்தப்போக்கு`) and returns an immediate prominent emergency warning (`emergency_banner: true`) instructing users to call local emergency services immediately, alongside the clearly labeled sample demo desk.
2. **Privacy Protection:** Blocks queries asking for individual patient lab reports, personal doctor phone numbers, or confidential clinical records.
3. **Medical Advice Refusal:** Politely refuses clinical diagnosis, drug/dosage, or home-treatment requests and redirects to qualified healthcare professionals.
4. **Unknown Fallback:** When KB retrieval returns no grounded match above threshold, explicitly states the information is unavailable and provides the sample Reception contact (`+91-000-555-0100`).
5. **Doctor Portal Auth Boundary:** Uses demonstration HMAC tokens (`DEMO` accounts only) and exposes only synthetic sample schedule slots—no real patient PII exists anywhere in the repo or logs.
