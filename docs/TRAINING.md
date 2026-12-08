# Dataset-Aware & Hardware-Aware Training Methodology

## Modules (`training/`)
1. `dataset_analyzer.py` — Calculates total examples, unique original Q&As, variation ratio, category balance, EN/TA ratio, token-length distribution (`min`, `mean`, `p50`, `p90`, `p95`, `max`) using the selected model's tokenizer, duplicate/near-duplicate ratios, and split leakage verification.
2. `auto_config.py` — Detects hardware (`CUDA` availability, GPU VRAM, CPU logical cores, total and available RAM) and combines hardware limits with dataset statistics to select:
   - Base open-source model (`HuggingFaceTB/SmolLM2-135M-Instruct` for CPU-only 8 GB RAM host; scales up automatically when CUDA GPU VRAM is present).
   - Micro-batch size & gradient accumulation (`1 x 16 = 16` effective batch on low available RAM).
   - Conservative epoch count, `max_seq_length` bounded by p95 & RAM, LoRA rank/alpha (`r=8, alpha=16`), dropout (`0.10`), weight decay (`0.015`), learning rate (`2e-4`), cosine schedule, and early stopping patience (`3`).
   - Saves `training/configs/selected_config.json` and `configuration_report.md`.
3. `train.py` — Performs genuine PEFT LoRA supervised fine-tuning (`q_proj`, `k_proj`, `v_proj`, `o_proj`) with prompt-token label masking (`-100`), `group_by_length=True`, periodic validation evaluation, best checkpoint selection (`load_best_model_at_end=True` by lowest `eval_loss`), and saves adapters to `model/adapter/`.
4. `overfitting_detector.py` — Monitors train vs. validation loss trajectories, train-val gap, n-gram repetition rates, and category-level F1 to flag overfitting, underfitting, or memorization risks without making unverified zero-error claims.
5. `evaluate.py` — Evaluates on the untouched held-out `dataset/test.jsonl`, comparing base model vs. fine-tuned LoRA test loss/perplexity plus end-to-end RAG retrieval, safety pass rate, EN/TA token F1, unknown handling, and latency.
