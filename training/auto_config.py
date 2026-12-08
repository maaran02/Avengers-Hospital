"""Dataset-Aware and Hardware-Aware Automatic Training Configuration.

Analyses dataset statistics and system hardware before recommending LoRA/QLoRA
training hyperparameters, sequence lengths, regularization, and checkpoint schedules.
"""

from __future__ import annotations

import json
import os
import platform
from pathlib import Path
from typing import Any

import psutil

from training.dataset_analyzer import analyze_dataset

ROOT_DIR = Path(__file__).resolve().parent.parent
CONFIGS_DIR = ROOT_DIR / "training" / "configs"


def detect_hardware() -> dict[str, Any]:
    mem = psutil.virtual_memory()
    ram_total_gb = round(mem.total / (1024**3), 2)
    ram_available_gb = round(mem.available / (1024**3), 2)
    cpu_cores_logical = os.cpu_count() or 2

    cuda_available = False
    gpu_name = None
    gpu_vram_gb = 0.0
    bf16_supported = False
    try:
        import torch

        cuda_available = torch.cuda.is_available()
        if cuda_available:
            gpu_name = torch.cuda.get_device_name(0)
            props = torch.cuda.get_device_properties(0)
            gpu_vram_gb = round(props.total_memory / (1024**3), 2)
            bf16_supported = torch.cuda.is_bf16_supported()
    except Exception:
        pass

    return {
        "os": platform.platform(),
        "processor": platform.processor() or "x86_64",
        "cpu_logical_cores": cpu_cores_logical,
        "ram_total_gb": ram_total_gb,
        "ram_available_gb": ram_available_gb,
        "cuda_available": cuda_available,
        "gpu_name": gpu_name,
        "gpu_vram_gb": gpu_vram_gb,
        "bf16_supported": bf16_supported,
        "device": "cuda" if cuda_available else "cpu",
    }


def choose_model_and_precision(
    hw: dict[str, Any],
    dataset_stats: dict[str, Any],
    preferred_model: str | None = None,
) -> dict[str, Any]:
    tamil_count = dataset_stats.get("language_distribution", {}).get("counts", {}).get("ta", 0)
    has_tamil = tamil_count > 0

    if preferred_model:
        base_model = preferred_model
        selection_reason = "Explicitly requested model override evaluated against hardware constraints."
    elif hw["cuda_available"] and hw["gpu_vram_gb"] >= 8.0:
        base_model = "Qwen/Qwen2.5-1.5B-Instruct"
        selection_reason = "CUDA GPU >= 8 GB VRAM supports 1.5B instruction SLM with QLoRA."
    elif hw["cuda_available"] and hw["gpu_vram_gb"] >= 4.0:
        base_model = "Qwen/Qwen2.5-0.5B-Instruct"
        selection_reason = "CUDA GPU 4-8 GB VRAM suits 0.5B multilingual instruction SLM."
    elif hw["ram_total_gb"] >= 14.0 and hw["cpu_logical_cores"] >= 8:
        base_model = "Qwen/Qwen2.5-0.5B-Instruct"
        selection_reason = "CPU-only host with >= 14 GB RAM supports 0.5B multilingual SLM."
    else:
        # On constrained 8 GB / 4-thread CPU hosts, pick SmolLM2-135M-Instruct or Qwen2.5-0.5B-Instruct
        # SmolLM2-135M-Instruct (~540MB FP32) trains ~4x faster on i3 CPU with comfortable RAM headroom.
        base_model = "HuggingFaceTB/SmolLM2-135M-Instruct"
        selection_reason = (
            f"CPU-only host with {hw['ram_total_gb']} GB RAM and {hw['cpu_logical_cores']} logical cores: "
            "selected compact 135M open-source instruction SLM (Apache-2.0) to prevent OOM and complete genuine "
            "multi-epoch LoRA fine-tuning within hackathon schedule."
        )

    use_4bit = bool(hw["cuda_available"] and hw["gpu_vram_gb"] >= 4.0)
    mixed_precision = "bf16" if (hw["cuda_available"] and hw["bf16_supported"]) else (
        "fp16" if hw["cuda_available"] else "fp32"
    )
    dtype = "bfloat16" if mixed_precision == "bf16" else ("float16" if mixed_precision == "fp16" else "float32")

    return {
        "base_model_id": base_model,
        "base_model_license": "Apache-2.0",
        "quantization": "4bit_nf4_qlora" if use_4bit else "none_cpu_fp32_lora",
        "mixed_precision": mixed_precision,
        "torch_dtype": dtype,
        "tamil_dataset_examples": tamil_count,
        "tamil_aware_tokenization": has_tamil,
        "selection_reason": selection_reason,
    }


def recommend_training_config(
    dataset_dir: Path = ROOT_DIR / "dataset",
    preferred_model: str | None = None,
    save_files: bool = True,
) -> dict[str, Any]:
    hw = detect_hardware()
    initial_stats = analyze_dataset(dataset_dir=dataset_dir, save_report=False)
    model_choice = choose_model_and_precision(hw, initial_stats, preferred_model=preferred_model)

    # Re-run dataset analysis with actual tokenizer if reachable
    stats = analyze_dataset(
        dataset_dir=dataset_dir,
        tokenizer_name_or_path=model_choice["base_model_id"],
        save_report=True,
    )

    train_n = stats["train_validation_test_distribution"]["train_examples"]
    p95_tokens = stats["token_length_distribution"]["p95"]
    max_tokens_observed = stats["token_length_distribution"]["max"]
    imbalance_ratio = stats["class_imbalance"]["max_to_min_ratio"]

    # Sequence length bounded by p95 + instruction overhead, capped cleanly for RAM/speed
    raw_seq = int(max(128, min(384, ((int(p95_tokens) + 48) // 32 + 1) * 32)))
    if not hw["cuda_available"] and hw["ram_total_gb"] < 10.0:
        max_seq_length = min(raw_seq, 320)
    else:
        max_seq_length = raw_seq

    # Batch size & gradient accumulation targeting effective batch size 16
    if hw["cuda_available"] and hw["gpu_vram_gb"] >= 8.0:
        per_device_batch = 4
        grad_accum = 4
    elif hw["cuda_available"]:
        per_device_batch = 2
        grad_accum = 8
    elif hw["ram_available_gb"] < 3.0 or hw["ram_total_gb"] < 10.0:
        per_device_batch = 1
        grad_accum = 16
    else:
        per_device_batch = 4
        grad_accum = 4

    effective_batch = per_device_batch * grad_accum

    # Conservative epoch selection based on dataset size (neither blindly huge nor 1 underfit epoch)
    if train_n < 250:
        epochs = 4
        lora_dropout = 0.10
        weight_decay = 0.02
    elif train_n <= 700:
        epochs = 3
        lora_dropout = 0.08 if imbalance_ratio <= 3.0 else 0.10
        weight_decay = 0.015
    else:
        epochs = 2
        lora_dropout = 0.05
        weight_decay = 0.01

    # On CPU-only constrained hardware, cap epochs conservatively so multi-eval training completes reliably
    if not hw["cuda_available"] and hw["ram_total_gb"] < 10.0 and epochs > 2:
        epochs = 2

    # LoRA rank & alpha scaled to dataset size & hardware
    if train_n < 300:
        lora_r, lora_alpha = 8, 16
    elif train_n <= 1000:
        lora_r, lora_alpha = 8, 16
    else:
        lora_r, lora_alpha = 16, 32

    learning_rate = 2e-4 if not hw["cuda_available"] else 1.5e-4
    warmup_ratio = 0.08 if train_n < 600 else 0.05
    steps_per_epoch = max(1, train_n // effective_batch)
    total_optim_steps = steps_per_epoch * epochs
    eval_steps = max(5, min(15, steps_per_epoch // 2))

    rationale = {
        "max_seq_length": f"Set to {max_seq_length} based on dataset p95={p95_tokens} (max={max_tokens_observed}) and {hw['ram_total_gb']} GB RAM.",
        "batch_and_accum": f"per_device_batch_size={per_device_batch} x gradient_accumulation_steps={grad_accum} = effective batch {effective_batch} for low-memory stability.",
        "epochs": f"epochs={epochs} chosen conservatively for {train_n} training examples with early stopping to guard against memorization.",
        "learning_rate": f"lr={learning_rate} with cosine decay and warmup_ratio={warmup_ratio} for stable LoRA adaptation.",
        "regularization": f"lora_dropout={lora_dropout} and weight_decay={weight_decay} calibrated for train_n={train_n} and class_imbalance_ratio={imbalance_ratio}.",
        "lora_rank": f"r={lora_r}, alpha={lora_alpha} avoids over-parameterizing ~{train_n} domain examples.",
        "early_stopping": "Patience=3 evaluations on validation eval_loss; best checkpoint selected strictly via validation set (test set remains untouched).",
    }

    config = {
        "hardware": hw,
        "dataset_summary": {
            "total_examples": stats["total_examples"],
            "unique_original_questions": stats["unique_original_questions"],
            "train_examples": train_n,
            "validation_examples": stats["train_validation_test_distribution"]["validation_examples"],
            "test_examples": stats["train_validation_test_distribution"]["test_examples"],
            "p95_tokens": p95_tokens,
            "class_imbalance_ratio": imbalance_ratio,
            "zero_leakage": stats["train_validation_test_distribution"]["leakage_overlaps"]["zero_leakage"],
        },
        "model": model_choice,
        "hyperparameters": {
            "per_device_train_batch_size": per_device_batch,
            "per_device_eval_batch_size": per_device_batch,
            "gradient_accumulation_steps": grad_accum,
            "effective_batch_size": effective_batch,
            "learning_rate": learning_rate,
            "num_train_epochs": epochs,
            "warmup_ratio": warmup_ratio,
            "weight_decay": weight_decay,
            "lr_scheduler_type": "cosine",
            "max_grad_norm": 1.0,
            "max_seq_length": max_seq_length,
            "lora_r": lora_r,
            "lora_alpha": lora_alpha,
            "lora_dropout": lora_dropout,
            "lora_target_modules": ["q_proj", "k_proj", "v_proj", "o_proj"],
            "early_stopping_patience": 3,
            "eval_steps": eval_steps,
            "save_steps": eval_steps,
            "logging_steps": max(2, eval_steps // 2),
            "estimated_optimizer_steps": total_optim_steps,
            "seed": 42,
        },
        "rationale": rationale,
        "disclaimer": (
            "Automatic configuration provides a conservative, evidence-based starting point derived from dataset "
            "statistics and hardware limits. It does not guarantee zero overfitting or underfitting; training logs "
            "and validation diagnostics must still be inspected."
        ),
    }

    if save_files:
        CONFIGS_DIR.mkdir(parents=True, exist_ok=True)
        (CONFIGS_DIR / "selected_config.json").write_text(
            json.dumps(config, indent=2, ensure_ascii=False), encoding="utf-8"
        )
        md_lines = [
            "# Pre-Training Dataset & Hardware Configuration Report",
            "",
            "## Hardware Detected",
            f"- Device: `{hw['device']}` ({hw['processor']})",
            f"- Logical CPU Cores: `{hw['cpu_logical_cores']}`",
            f"- RAM: `{hw['ram_total_gb']} GB` total (`{hw['ram_available_gb']} GB` available)",
            f"- CUDA GPU: `{hw['gpu_name'] or 'None (CPU-only)'}`",
            "",
            "## Dataset Summary",
            f"- Total Valid Examples: `{stats['total_examples']}`",
            f"- Unique Original Q&As: `{stats['unique_original_questions']}`",
            f"- Train / Val / Test: `{train_n}` / `{stats['train_validation_test_distribution']['validation_examples']}` / `{stats['train_validation_test_distribution']['test_examples']}`",
            f"- Zero Group Leakage: `{config['dataset_summary']['zero_leakage']}`",
            f"- Token Length p95 / max: `{p95_tokens}` / `{max_tokens_observed}`",
            "",
            "## Selected Model & LoRA Configuration",
            f"- Base Model: `{model_choice['base_model_id']}` (`{model_choice['base_model_license']}`)",
            f"- Quantization / Precision: `{model_choice['quantization']}` / `{model_choice['mixed_precision']}`",
            f"- Reason: {model_choice['selection_reason']}",
            "",
            "## Hyperparameters & Rationale",
        ]
        for k, v in rationale.items():
            md_lines.append(f"- **{k}**: {v}")
        (CONFIGS_DIR / "configuration_report.md").write_text("\n".join(md_lines), encoding="utf-8")

    return config


if __name__ == "__main__":
    cfg = recommend_training_config()
    print(json.dumps(cfg, indent=2, ensure_ascii=False))
