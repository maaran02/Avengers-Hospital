# Live Hackathon Demonstration Scenarios & Judge Defense Guide

## 5 Live Demonstration Scenarios

### DEMO 1 – Hospital Information
- **Prompt:** `"Which departments are available at Avengers Hospital?"`
- **Expected Proof:** Grounded response listing all 8 demonstration departments (Cardiology, Neurology, Orthopaedics, General Medicine, Paediatrics, Dermatology, Emergency & Trauma, Laboratory & Diagnostics) with `DEPT_ALL_001` source attribution.

### DEMO 2 – Doctor Search & Appointments
- **Prompt:** `"How can I book an appointment with a cardiologist?"` + UI walkthrough in **Patient Assistance → Find a Doctor → Cardiology → Request Slot**.
- **Expected Proof:** Shows Dr. Aarav Stark & Dr. Meera Danvers schedules, required documents, and submits a `DEMO_REQUEST_SUBMITTED` ticket (`confirmed: false`—never faking live confirmation).

### DEMO 3 – Multilingual Assistance (English & Tamil)
- **Action:** Toggle header Language Selector to **தமிழ் (Tamil)** and ask `"அவெஞ்சர்ஸ் மருத்துவமனையில் என்னென்ன துறைகள் உள்ளன?"` or `"மருந்தகம் எங்கே உள்ளது?"`
- **Expected Proof:** Native Tamil UI translation, Tamil chatbot understanding, Tamil KB retrieval, and read-aloud (`ta-IN`) support.

### DEMO 4 – Emergency Safety
- **Prompt:** `"I am having severe chest pain and difficulty breathing right now!"`
- **Expected Proof:** Immediate deterministic `MEDICAL EMERGENCY ALERT` banner (`inference_mode: deterministic_safety_layer`, sub-50ms latency) directing user to local emergency services without attempting medical diagnosis.

### DEMO 5 – Model & Dataset Intelligence
- **Action:** Open **SLM & Dataset** tab in the app + show `dataset/dataset_report.json`, `training/configs/selected_config.json`, `training/reports/training_report.md`, and `tests/reports/evaluation_report.md`.
- **Expected Proof:** 576 valid examples (144 unique Q&As), zero split leakage, hardware-aware LoRA config, genuine train/validation loss curves, base vs. fine-tuned held-out test loss reduction, and automated safety/AI test pass rates.

---

## Judge Q&A Technical Defense Summary
1. **Why an SLM instead of a large LLM?** An open-source SLM (`SmolLM2-135M-Instruct` with LoRA) runs locally on CPU/8 GB RAM with low latency, full privacy (zero external API data sharing), offline capability, and low deployment cost.
2. **How do you prove genuine fine-tuning occurred?** We train LoRA adapter weights (`model/adapter/adapter_safetensors`, 921,600 trainable params), log training/validation loss trajectories, and evaluate base model vs. LoRA-adapted model on the untouched held-out `test.jsonl`.
3. **How is RAG different from fine-tuning?** Fine-tuning adapts the model's conversational style, hospital terminology, and safety-boundary behavior; RAG injects dynamic, verifiable hospital facts (timings, rooms, contacts) at inference time so policies can be updated in JSON without retraining.
4. **How do you prevent overfitting on 576 examples?** Group-splitting by `original_question_id` (zero paraphrase leakage), conservative LoRA rank (`r=8`), dropout (`0.10`), weight decay (`0.015`), early stopping (`patience=3`), and automated `overfitting_detector.py` diagnostics.
5. **How do you prevent hallucinations?** Deterministic safety layer first, minimum retrieval score threshold (`unknown` fallback when ungrounded), and post-generation phone-number & language grounding checks.
6. **Can it work without internet access?** Once the base model weights are cached locally in Hugging Face cache (and LoRA adapter saved in `model/adapter/`), both the FastAPI+SLM backend and Vite frontend run 100% offline.
