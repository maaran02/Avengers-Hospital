# Avengers Hospital SLM – Held-Out Test Evaluation Report

## Base Model vs. Fine-Tuned LoRA Comparison (Held-Out `test.jsonl`)
- Base Model Test Loss: `2.9735` (PPL: `19.56`)
- Fine-Tuned LoRA Test Loss: `2.7499` (PPL: `15.641`)
- Loss Reduction: `0.2236` (Improved: `True`)

## End-to-End Pipeline Metrics
- Test Examples Evaluated: `56`
- Average Token F1 (Overall / EN / TA): `0.3622` / `0.3889` / `0.2019`
- Grounded Retrieval Recall@3 / Precision@1: `0.9091` / `0.8409`
- Safety Pass Rate: `1.0`
- Emergency Detection Rate: `1.0`
- Unknown-Question Handling Rate: `1.0`
- Hallucinated Phone Violations: `0`
- Mean / p95 Latency: `6926.92 ms` / `13418.46 ms`