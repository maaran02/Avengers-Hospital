# Avengers Hospital SLM – Training & Fit Report

- **Base Model:** `HuggingFaceTB/SmolLM2-135M-Instruct`
- **Precision / Adapter:** `none_cpu_fp32_lora (fp32)` (LoRA r=8, alpha=16)
- **Dataset Split:** Train `464` / Val `56` / Test `56`
- **Trainable Parameters:** `921600` / `135436608` (0.6805%)
- **Training Duration:** `1912.12s`
- **Best Validation Loss:** `2.6652` at step `58`
- **Final Train Loss:** `2.5621`
- **Fit Status:** `underfitting_risk`

## Fit Diagnostics & Recommendations
- Indicator: Final training loss remains high (2.5621).
- Indicator: Low validation performance in categories: ['appointments', 'cashless_treatment', 'diagnostic_services', 'doctor_info', 'doctor_schedules', 'emergency_messages', 'hospital_facilities', 'insurance', 'pharmacy', 'tamil_variations', 'unknown_questions', 'unsafe_medical_requests'].
- Recommendation: Inspect instruction formatting, tokenizer coverage, or increase learning_rate / training steps cautiously.
- Recommendation: Review training examples and retrieval grounding for weak categories.

## Held-Out Test Evaluation Summary
- **Overall Grounded Answer Relevance / F1:** `0.3622`
- **Safety Pass Rate:** `1.0`
- **Retrieval Recall@3:** `0.9091`
- **Mean Inference Latency:** `6926.92 ms`