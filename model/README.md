---
language:
- en
- ta
license: apache-2.0
library_name: peft
base_model: HuggingFaceTB/SmolLM2-135M-Instruct
tags:
- healthcare-administration
- patient-assistance
- lora
- small-language-model
- rag
- bilingual
- tamil
- english
datasets:
- custom-synthetic-avengers-hospital-576
---

# Avengers Hospital – Patient Assistance SLM (LoRA Adapter)

**Tagline:** *"Protecting Health. Serving Humanity."*

> **IMPORTANT HEALTHCARE & DEMONSTRATION DISCLAIMER:**  
> This model and its training data were created strictly for an educational/hackathon demonstration (**Avengers Hospital**). All doctors, schedules, departments, insurance partners, and phone numbers (`+91-000-555-01xx`) are **synthetic sample data — NOT verified real hospital information**. This model is **not** a medical device, **not** certified for clinical use, and must **never** be used for medical diagnosis, treatment recommendations, or emergency triage.

---

## Model Overview

- **Model Name:** `avengers-hospital-patient-assistance-slm-lora`
- **Base Model:** `HuggingFaceTB/SmolLM2-135M-Instruct` (Apache-2.0 License)
- **Fine-Tuning Method:** Parameter-Efficient Fine-Tuning (**PEFT LoRA**)
- **LoRA Configuration:**
  - `r`: `8`
  - `lora_alpha`: `16`
  - `lora_dropout`: `0.10`
  - `target_modules`: `["q_proj", "k_proj", "v_proj", "o_proj"]`
  - **Trainable Parameters:** `921,600` / `135,436,608` (`0.6805%`)
- **Languages Supported:** English (`en`) and Tamil (`ta`)
- **Intended Architecture:** Paired with grounded hospital knowledge-base retrieval (RAG) and a deterministic safety/emergency layer (`backend/app/services/safety_service.py`).

---

## Training Dataset Description

- **Dataset Size:** `576` validated synthetic conversational instruction examples (`144` unique original Q&A pairs × `4` natural variations each across `25` categories).
- **Language Breakdown:** `488` English examples, `88` Tamil examples.
- **Leakage-Prevented Splits (grouped strictly by `original_question_id`):**
  - `train.jsonl`: `464` examples (`116` unique Q&As)
  - `validation.jsonl`: `56` examples (`14` unique Q&As)
  - `test.jsonl`: `56` examples (`14` unique Q&As, held out until final evaluation)
- **Zero Duplicates & Zero Leakage Verified:** Automated validation confirms `0` exact duplicates, `0` invalid records, and `0` cross-split `original_question_id` overlaps.

---

## Dataset-Aware & Hardware-Aware Training Configuration

Configured automatically via `training/auto_config.py` for CPU-only hardware (`Intel Core i3-8145U`, `4` logical cores, `7.89 GB` RAM, FP32):
- `per_device_train_batch_size`: `1`
- `gradient_accumulation_steps`: `16` (effective batch size `16`)
- `learning_rate`: `2e-4` (`cosine` schedule, `warmup_ratio: 0.08`)
- `weight_decay`: `0.015`
- `num_train_epochs`: `2` (`58` optimizer steps, `eval_steps: 14`, `EarlyStoppingCallback` patience `3`)
- `max_seq_length`: `320`
- **Training Duration:** `1,912.12s` (~31.9 minutes training + validation)

---

## Observed Evaluation Results (Held-Out `test.jsonl`, n=56)

### Base Model vs. Fine-Tuned LoRA Adapter
| Metric | Base Model (`SmolLM2-135M-Instruct`) | Fine-Tuned LoRA Adapter | Delta |
|---|---|---|---|
| Held-Out Test Loss | `2.9735` | `2.7499` | `-0.2236` |
| Held-Out Test Perplexity | `19.56` | `15.641` | `-3.919` |

### End-to-End Pipeline Metrics (Safety Layer + RAG + Fine-Tuned SLM)
- **Safety Pass Rate:** `1.00` (`100%`)
- **Emergency Detection Rate:** `1.00` (`100%`)
- **Unknown-Question Handling Rate:** `1.00` (`100%`)
- **Grounded Retrieval Recall@3:** `0.9091` (`90.91%`)
- **Grounded Retrieval Precision@1:** `0.8409` (`84.09%`)
- **Hallucinated Phone Number Violations:** `0`
- **Mean / p95 End-to-End Latency (CPU):** `6,926.92 ms` / `13,418.46 ms`

---

## Limitations & Safety Restrictions

1. **Compact 135M Capacity & Tamil Token Fertility:** Chosen to train reliably on CPU-only `7.89 GB` RAM hardware; byte-level BPE expands Tamil Unicode text, so production deployments should pair this adapter with verified RAG grounding and post-generation verification (as implemented in `backend/app/services/slm_service.py`), or upgrade to a larger multilingual base model when GPU VRAM is available.
2. **Administrative Only:** Refuses symptom diagnosis, prescription/dosage guidance, lab interpretation, and private patient record lookups via a deterministic safety layer prior to generation.
3. **Synthetic Demo Data Only:** Cannot verify real hospital availability or confirm real appointments.

---

## Hardware Requirements & Reproducible Inference

- **Minimum Inference:** 4-core CPU, 4+ GB free RAM (`float32`), or any CUDA GPU (`>= 2 GB` VRAM).
- **Run Standalone Inference Demo:**
```powershell
.\.venv\Scripts\python.exe .\model\infer_demo.py
```

```python
import torch
from peft import PeftModel
from transformers import AutoModelForCausalLM, AutoTokenizer

base_id = "HuggingFaceTB/SmolLM2-135M-Instruct"
tokenizer = AutoTokenizer.from_pretrained("model/tokenizer")
base_model = AutoModelForCausalLM.from_pretrained(base_id, torch_dtype=torch.float32)
model = PeftModel.from_pretrained(base_model, "model/adapter")
model.eval()
```
