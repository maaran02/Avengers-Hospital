"""Genuine LoRA Supervised Fine-Tuning for Avengers Hospital Patient Assistance SLM.

Loads dataset/train.jsonl and dataset/validation.jsonl (never touches test.jsonl),
applies dataset-aware configuration from training/configs/selected_config.json,
monitors train/validation loss, prevents overfitting with early stopping + LoRA dropout,
and saves the best LoRA adapter checkpoint to model/adapter/.
"""

from __future__ import annotations

import argparse
import json
import math
import time
from pathlib import Path
from typing import Any

import torch
from datasets import Dataset
from peft import LoraConfig, TaskType, get_peft_model
from transformers import (
    AutoModelForCausalLM,
    AutoTokenizer,
    DataCollatorForSeq2Seq,
    EarlyStoppingCallback,
    Trainer,
    TrainingArguments,
)

from training.auto_config import recommend_training_config
from training.dataset_analyzer import load_jsonl
from training.overfitting_detector import diagnose_training_fit
from training.training_report import generate_training_report

ROOT_DIR = Path(__file__).resolve().parent.parent
DATASET_DIR = ROOT_DIR / "dataset"
CONFIG_PATH = ROOT_DIR / "training" / "configs" / "selected_config.json"
CHECKPOINTS_DIR = ROOT_DIR / "training" / "checkpoints"
MODEL_ADAPTER_DIR = ROOT_DIR / "model" / "adapter"
MODEL_TOKENIZER_DIR = ROOT_DIR / "model" / "tokenizer"
MODEL_CONFIG_DIR = ROOT_DIR / "model" / "model_config"
REPORTS_DIR = ROOT_DIR / "training" / "reports"

SYSTEM_PROMPT = (
    "You are Avengers Hospital's administrative patient assistant ('Protecting Health. Serving Humanity.'). "
    "Answer clearly in the user's language (English or Tamil) using verified hospital demonstration records. "
    "Never diagnose diseases, prescribe medicines, or invent hospital facts."
)


def format_prompt_and_response(example: dict[str, Any], tokenizer: Any) -> tuple[str, str]:
    user_content = (
        f"[Category: {example['category']} | Language: {example['language']}]\n"
        f"{example['question']}"
    )
    if hasattr(tokenizer, "apply_chat_template") and tokenizer.chat_template:
        messages = [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_content},
        ]
        prompt_text = tokenizer.apply_chat_template(
            messages, tokenize=False, add_generation_prompt=True
        )
        response_text = f"{example['answer']}{tokenizer.eos_token or ''}"
    else:
        prompt_text = (
            f"System: {SYSTEM_PROMPT}\n"
            f"Patient: {user_content}\n"
            f"Assistant: "
        )
        response_text = f"{example['answer']}{tokenizer.eos_token or ''}"
    return prompt_text, response_text


def tokenize_example(example: dict[str, Any], tokenizer: Any, max_seq_length: int) -> dict[str, Any]:
    prompt_text, response_text = format_prompt_and_response(example, tokenizer)
    prompt_ids = tokenizer.encode(prompt_text, add_special_tokens=False)
    response_ids = tokenizer.encode(response_text, add_special_tokens=False)

    # Ensure response fits even if prompt is truncated slightly, though p95 fits well within max_seq_length
    max_prompt = max(48, max_seq_length - min(len(response_ids), max_seq_length // 2))
    if len(prompt_ids) > max_prompt:
        prompt_ids = prompt_ids[:max_prompt]

    input_ids = (prompt_ids + response_ids)[:max_seq_length]
    attention_mask = [1] * len(input_ids)
    # Mask prompt tokens with -100 so training loss optimizes response generation only
    prompt_mask_len = min(len(prompt_ids), len(input_ids))
    labels = ([-100] * prompt_mask_len) + input_ids[prompt_mask_len:]

    # Safety fallback if truncation left no response tokens
    if all(lbl == -100 for lbl in labels) and len(input_ids) > 1:
        labels[-1] = input_ids[-1]

    return {
        "input_ids": input_ids,
        "attention_mask": attention_mask,
        "labels": labels,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Fine-tune Avengers Hospital SLM with LoRA")
    parser.add_argument("--base-model", type=str, default=None, help="Optional base model override")
    parser.add_argument("--max-steps", type=int, default=-1, help="Optional cap on optimizer steps (-1 = full epochs)")
    parser.add_argument("--epochs", type=int, default=None, help="Optional override on epochs")
    args = parser.parse_args()

    if CONFIG_PATH.exists() and args.base_model is None:
        config = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
    else:
        config = recommend_training_config(preferred_model=args.base_model)

    hp = config["hyperparameters"]
    base_model_id = args.base_model or config["model"]["base_model_id"]
    num_epochs = args.epochs if args.epochs is not None else hp["num_train_epochs"]
    max_seq_length = int(hp["max_seq_length"])

    train_rows = load_jsonl(DATASET_DIR / "train.jsonl")
    val_rows = load_jsonl(DATASET_DIR / "validation.jsonl")
    if not train_rows or not val_rows:
        raise RuntimeError("Missing train.jsonl or validation.jsonl. Run dataset/generate_dataset.py first.")

    print(f"[train] Base model: {base_model_id}")
    print(f"[train] Train examples: {len(train_rows)}, Validation examples: {len(val_rows)}")
    print(f"[train] Max seq len: {max_seq_length}, Epochs: {num_epochs}, LoRA r={hp['lora_r']}, alpha={hp['lora_alpha']}")

    tokenizer = AutoTokenizer.from_pretrained(base_model_id)
    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token

    train_tokenized = [tokenize_example(r, tokenizer, max_seq_length) for r in train_rows]
    val_tokenized = [tokenize_example(r, tokenizer, max_seq_length) for r in val_rows]

    train_ds = Dataset.from_list(train_tokenized)
    val_ds = Dataset.from_list(val_tokenized)

    torch_dtype = torch.float32
    if torch.cuda.is_available():
        torch_dtype = torch.bfloat16 if torch.cuda.is_bf16_supported() else torch.float16

    model = AutoModelForCausalLM.from_pretrained(
        base_model_id,
        torch_dtype=torch_dtype,
        low_cpu_mem_usage=True,
    )
    model.config.use_cache = False

    lora_config = LoraConfig(
        task_type=TaskType.CAUSAL_LM,
        r=int(hp["lora_r"]),
        lora_alpha=int(hp["lora_alpha"]),
        lora_dropout=float(hp["lora_dropout"]),
        target_modules=hp["lora_target_modules"],
        bias="none",
    )
    model = get_peft_model(model, lora_config)
    trainable_params, total_params = model.get_nb_trainable_parameters()
    trainable_pct = round((trainable_params / total_params) * 100, 4)
    print(f"[train] Trainable params: {trainable_params:,} / {total_params:,} ({trainable_pct}%)")

    steps_per_epoch = max(1, math.ceil(len(train_ds) / (int(hp["per_device_train_batch_size"]) * int(hp["gradient_accumulation_steps"]))))
    total_planned_steps = args.max_steps if args.max_steps > 0 else int(steps_per_epoch * num_epochs)
    warmup_steps = max(1, int(total_planned_steps * float(hp["warmup_ratio"])))

    CHECKPOINTS_DIR.mkdir(parents=True, exist_ok=True)
    training_args = TrainingArguments(
        output_dir=str(CHECKPOINTS_DIR),
        num_train_epochs=float(num_epochs),
        max_steps=int(args.max_steps),
        per_device_train_batch_size=int(hp["per_device_train_batch_size"]),
        per_device_eval_batch_size=int(hp["per_device_eval_batch_size"]),
        gradient_accumulation_steps=int(hp["gradient_accumulation_steps"]),
        learning_rate=float(hp["learning_rate"]),
        warmup_steps=warmup_steps,
        weight_decay=float(hp["weight_decay"]),
        lr_scheduler_type=hp["lr_scheduler_type"],
        max_grad_norm=float(hp["max_grad_norm"]),
        eval_strategy="steps",
        eval_steps=max(2, min(int(hp["eval_steps"]), max(2, args.max_steps // 2))) if args.max_steps > 0 else int(hp["eval_steps"]),
        save_strategy="steps",
        save_steps=max(2, min(int(hp["save_steps"]), max(2, args.max_steps // 2))) if args.max_steps > 0 else int(hp["save_steps"]),
        logging_steps=max(1, min(5, int(hp["logging_steps"]))),
        save_total_limit=2,
        load_best_model_at_end=True,
        metric_for_best_model="eval_loss",
        greater_is_better=False,
        fp16=bool(torch.cuda.is_available() and torch_dtype == torch.float16),
        bf16=bool(torch.cuda.is_available() and torch_dtype == torch.bfloat16),
        use_cpu=not torch.cuda.is_available(),
        dataloader_num_workers=0,
        report_to=[],
        seed=int(hp["seed"]),
    )

    data_collator = DataCollatorForSeq2Seq(
        tokenizer=tokenizer,
        model=model,
        padding=True,
        label_pad_token_id=-100,
    )

    trainer = Trainer(
        model=model,
        args=training_args,
        train_dataset=train_ds,
        eval_dataset=val_ds,
        data_collator=data_collator,
        callbacks=[EarlyStoppingCallback(early_stopping_patience=int(hp["early_stopping_patience"]))],
    )

    t0 = time.perf_counter()
    train_output = trainer.train()
    duration_sec = round(time.perf_counter() - t0, 2)

    eval_metrics = trainer.evaluate()
    eval_loss = float(eval_metrics["eval_loss"])
    eval_ppl = round(math.exp(min(eval_loss, 20.0)), 3)

    # Save best LoRA adapter + tokenizer
    MODEL_ADAPTER_DIR.mkdir(parents=True, exist_ok=True)
    MODEL_TOKENIZER_DIR.mkdir(parents=True, exist_ok=True)
    MODEL_CONFIG_DIR.mkdir(parents=True, exist_ok=True)

    trainer.model.save_pretrained(str(MODEL_ADAPTER_DIR))
    tokenizer.save_pretrained(str(MODEL_TOKENIZER_DIR))
    (MODEL_CONFIG_DIR / "training_metadata.json").write_text(
        json.dumps(
            {
                "base_model_id": base_model_id,
                "base_model_license": config["model"]["base_model_license"],
                "lora_r": hp["lora_r"],
                "lora_alpha": hp["lora_alpha"],
                "lora_dropout": hp["lora_dropout"],
                "max_seq_length": max_seq_length,
                "trainable_params": trainable_params,
                "total_params": total_params,
                "trainable_pct": trainable_pct,
                "best_eval_loss": round(eval_loss, 4),
                "best_eval_perplexity": eval_ppl,
                "duration_seconds": duration_sec,
            },
            indent=2,
        ),
        encoding="utf-8",
    )

    # Save training history & fit diagnosis
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    history = trainer.state.log_history
    (REPORTS_DIR / "training_history.json").write_text(
        json.dumps(history, indent=2), encoding="utf-8"
    )

    # Generate quick validation samples from the trained model for repetition check
    trainer.model.eval()
    sample_gens: list[str] = []
    for row in val_rows[:8]:
        prompt_text, _ = format_prompt_and_response(row, tokenizer)
        inputs = tokenizer(prompt_text, return_tensors="pt")
        with torch.no_grad():
            out_ids = trainer.model.generate(
                **inputs,
                max_new_tokens=64,
                do_sample=False,
                repetition_penalty=1.12,
                pad_token_id=tokenizer.pad_token_id,
            )
        gen = tokenizer.decode(out_ids[0][inputs["input_ids"].shape[1] :], skip_special_tokens=True)
        sample_gens.append(gen)

    fit_diagnosis = diagnose_training_fit(history, sample_generations=sample_gens)
    training_summary = {
        "global_steps": trainer.state.global_step,
        "epochs_completed": round(float(trainer.state.epoch or num_epochs), 2),
        "train_loss": round(float(train_output.training_loss), 4),
        "best_eval_loss": round(eval_loss, 4),
        "best_eval_perplexity": eval_ppl,
        "trainable_params": trainable_params,
        "total_params": total_params,
        "trainable_pct": trainable_pct,
        "duration_seconds": duration_sec,
        "best_model_checkpoint": trainer.state.best_model_checkpoint,
    }
    generate_training_report(config, training_summary, fit_diagnosis)
    print("[train] Completed:", json.dumps(training_summary, indent=2))
    print("[train] Fit diagnosis:", json.dumps(fit_diagnosis, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
