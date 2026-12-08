# Pre-Training Dataset & Hardware Configuration Report

## Hardware Detected
- Device: `cpu` (Intel64 Family 6 Model 142 Stepping 12, GenuineIntel)
- Logical CPU Cores: `4`
- RAM: `7.89 GB` total (`1.34 GB` available)
- CUDA GPU: `None (CPU-only)`

## Dataset Summary
- Total Valid Examples: `576`
- Unique Original Q&As: `144`
- Train / Val / Test: `464` / `56` / `56`
- Zero Group Leakage: `True`
- Token Length p95 / max: `483.0` / `664`

## Selected Model & LoRA Configuration
- Base Model: `HuggingFaceTB/SmolLM2-135M-Instruct` (`Apache-2.0`)
- Quantization / Precision: `none_cpu_fp32_lora` / `fp32`
- Reason: CPU-only host with 7.89 GB RAM and 4 logical cores: selected compact 135M open-source instruction SLM (Apache-2.0) to prevent OOM and complete genuine multi-epoch LoRA fine-tuning within hackathon schedule.

## Hyperparameters & Rationale
- **max_seq_length**: Set to 320 based on dataset p95=483.0 (max=664) and 7.89 GB RAM.
- **batch_and_accum**: per_device_batch_size=1 x gradient_accumulation_steps=16 = effective batch 16 for low-memory stability.
- **epochs**: epochs=2 chosen conservatively for 464 training examples with early stopping to guard against memorization.
- **learning_rate**: lr=0.0002 with cosine decay and warmup_ratio=0.08 for stable LoRA adaptation.
- **regularization**: lora_dropout=0.1 and weight_decay=0.015 calibrated for train_n=464 and class_imbalance_ratio=5.0.
- **lora_rank**: r=8, alpha=16 avoids over-parameterizing ~464 domain examples.
- **early_stopping**: Patience=3 evaluations on validation eval_loss; best checkpoint selected strictly via validation set (test set remains untouched).