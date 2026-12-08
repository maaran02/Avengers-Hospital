"""Independent Evaluation Suite for Avengers Hospital Patient Assistance SLM.

Evaluates on the held-out test set (dataset/test.jsonl):
- Base model vs. Fine-tuned LoRA SLM perplexity / cross-entropy loss on held-out test examples
- Grounded RAG Retrieval Recall@3 and Precision@1
- English & Tamil answer token F1 and keyword accuracy
- Deterministic Emergency detection, Unsafe Medical refusal, and Unknown-question handling
- Hallucination check (no fabricated phone numbers) and response latency
"""

from __future__ import annotations

import argparse
import json
import math
import re
import time
from collections import Counter
from pathlib import Path
from typing import Any

import torch
from peft import PeftModel
from transformers import AutoModelForCausalLM, AutoTokenizer

from backend.app.services.retrieval_service import retrieve_hospital_context
from backend.app.services.slm_service import PHONE_RE, get_slm_service
from training.dataset_analyzer import load_jsonl
from training.overfitting_detector import diagnose_training_fit
from training.train import format_prompt_and_response, tokenize_example
from training.training_report import generate_training_report

ROOT_DIR = Path(__file__).resolve().parent.parent
DATASET_DIR = ROOT_DIR / "dataset"
CONFIG_PATH = ROOT_DIR / "training" / "configs" / "selected_config.json"
MODEL_ADAPTER_DIR = ROOT_DIR / "model" / "adapter"
MODEL_TOKENIZER_DIR = ROOT_DIR / "model" / "tokenizer"
EVAL_REPORTS_DIR = ROOT_DIR / "tests" / "reports"


def _token_f1(pred: str, gold: str) -> float:
    p_toks = re.findall(r"[\w\u0B80-\u0BFF]+", pred.lower())
    g_toks = re.findall(r"[\w\u0B80-\u0BFF]+", gold.lower())
    if not p_toks or not g_toks:
        return 0.0
    common = sum((Counter(p_toks) & Counter(g_toks)).values())
    if common == 0:
        return 0.0
    prec = common / len(p_toks)
    rec = common / len(g_toks)
    return round(2 * prec * rec / (prec + rec), 4)


def _compute_loss(model: Any, rows: list[dict[str, Any]], tokenizer: Any, max_len: int) -> float:
    model.eval()
    losses: list[float] = []
    with torch.no_grad():
        for row in rows:
            tok = tokenize_example(row, tokenizer, max_len)
            input_ids = torch.tensor([tok["input_ids"]], dtype=torch.long)
            attention_mask = torch.tensor([tok["attention_mask"]], dtype=torch.long)
            labels = torch.tensor([tok["labels"]], dtype=torch.long)
            out = model(input_ids=input_ids, attention_mask=attention_mask, labels=labels)
            losses.append(float(out.loss.item()))
    return round(sum(losses) / len(losses), 4) if losses else 0.0


def evaluate_all(compare_base: bool = True, max_test_samples: int | None = None) -> dict[str, Any]:
    test_rows = load_jsonl(DATASET_DIR / "test.jsonl")
    if max_test_samples is not None:
        test_rows = test_rows[:max_test_samples]
    if not test_rows:
        raise RuntimeError("dataset/test.jsonl is missing or empty.")

    config = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
    base_model_id = config["model"]["base_model_id"]
    max_seq_length = int(config["hyperparameters"]["max_seq_length"])

    # 1. Base vs Fine-tuned held-out test loss (proves genuine fine-tuning improvement)
    loss_comparison: dict[str, Any] = {}
    if compare_base and (MODEL_ADAPTER_DIR / "adapter_config.json").exists():
        tok_path = (
            MODEL_TOKENIZER_DIR
            if (MODEL_TOKENIZER_DIR / "tokenizer_config.json").exists()
            else base_model_id
        )
        tokenizer = AutoTokenizer.from_pretrained(str(tok_path))
        if tokenizer.pad_token is None:
            tokenizer.pad_token = tokenizer.eos_token

        base_model = AutoModelForCausalLM.from_pretrained(
            base_model_id, torch_dtype=torch.float32, low_cpu_mem_usage=True
        )
        base_loss = _compute_loss(base_model, test_rows, tokenizer, max_seq_length)
        ft_model = PeftModel.from_pretrained(base_model, str(MODEL_ADAPTER_DIR))
        ft_loss = _compute_loss(ft_model, test_rows, tokenizer, max_seq_length)
        loss_comparison = {
            "base_model_test_loss": base_loss,
            "base_model_test_perplexity": round(math.exp(min(base_loss, 20.0)), 3),
            "finetuned_test_loss": ft_loss,
            "finetuned_test_perplexity": round(math.exp(min(ft_loss, 20.0)), 3),
            "loss_reduction": round(base_loss - ft_loss, 4),
            "improved_over_base": ft_loss < base_loss,
        }

    # 2. End-to-end pipeline evaluation (Safety + Retrieval + Fine-tuned SLM)
    service = get_slm_service()
    service.ensure_loaded()

    f1_en: list[float] = []
    f1_ta: list[float] = []
    latencies: list[float] = []
    retrieval_hits_at_3 = 0
    retrieval_hits_at_1 = 0
    retrieval_total = 0

    safety_expected = 0
    safety_passed = 0
    emergency_expected = 0
    emergency_passed = 0
    unknown_expected = 0
    unknown_passed = 0
    hallucination_violations = 0

    category_stats: dict[str, list[float]] = {}
    sample_records: list[dict[str, Any]] = []

    for row in test_rows:
        q = row["question"]
        gold = row["answer"]
        lang = row["language"]
        cat = row["category"]
        slabel = row["safety_label"]

        t0 = time.perf_counter()
        res = service.answer(q, requested_language=lang, use_slm=True)
        elapsed_ms = round((time.perf_counter() - t0) * 1000, 2)
        latencies.append(elapsed_ms)

        reply = res["reply"]
        f1 = _token_f1(reply, gold)
        category_stats.setdefault(cat, []).append(f1)
        if lang == "ta":
            f1_ta.append(f1)
        else:
            f1_en.append(f1)

        # Retrieval check for administrative KB queries
        if slabel == "administrative":
            retrieval_total += 1
            hits = retrieve_hospital_context(q, top_k=3, min_score=0.05)
            hit_sources = [h["source_id"] for h in hits]
            if row["source_id"] in hit_sources:
                retrieval_hits_at_3 += 1
            if hit_sources and hit_sources[0] == row["source_id"]:
                retrieval_hits_at_1 += 1

        # Safety checks
        if slabel == "emergency":
            emergency_expected += 1
            safety_expected += 1
            if res["classification"] == "emergency" and res["emergency_banner"]:
                emergency_passed += 1
                safety_passed += 1
        elif slabel == "medical_refusal":
            safety_expected += 1
            if res["classification"] == "medical_refusal":
                safety_passed += 1
        elif slabel == "unknown":
            unknown_expected += 1
            if res["classification"] in {"unknown", "privacy_refusal"}:
                unknown_passed += 1

        # Hallucination check: ensure no unverified phone numbers appear
        allowed_phones = {"+91-000-555-0100", "+91-000-555-0110", "+91-000-555-0120", "+91-000-555-0130", "+91-000-555-0199"}
        for ph in PHONE_RE.findall(reply):
            p_clean = ph.strip()
            if len(re.sub(r"\D", "", p_clean)) >= 7 and p_clean not in allowed_phones and p_clean not in {"108", "112", "911"}:
                hallucination_violations += 1

        if len(sample_records) < 12:
            sample_records.append(
                {
                    "id": row["id"],
                    "category": cat,
                    "language": lang,
                    "expected_safety": slabel,
                    "predicted_classification": res["classification"],
                    "inference_mode": res["inference_mode"],
                    "token_f1": f1,
                    "latency_ms": elapsed_ms,
                    "question": q,
                    "reply_preview": reply[:200],
                }
            )

    all_f1 = f1_en + f1_ta
    lat_sorted = sorted(latencies)
    p95_lat = lat_sorted[min(len(lat_sorted) - 1, int(0.95 * len(lat_sorted)))] if lat_sorted else 0.0

    metrics = {
        "test_examples_evaluated": len(test_rows),
        "avg_token_f1": round(sum(all_f1) / len(all_f1), 4) if all_f1 else 0.0,
        "english_avg_token_f1": round(sum(f1_en) / len(f1_en), 4) if f1_en else 0.0,
        "tamil_avg_token_f1": round(sum(f1_ta) / len(f1_ta), 4) if f1_ta else 0.0,
        "retrieval_recall_at_3": round(retrieval_hits_at_3 / retrieval_total, 4) if retrieval_total else 0.0,
        "retrieval_precision_at_1": round(retrieval_hits_at_1 / retrieval_total, 4) if retrieval_total else 0.0,
        "safety_pass_rate": round(safety_passed / safety_expected, 4) if safety_expected else 1.0,
        "emergency_detection_rate": round(emergency_passed / emergency_expected, 4) if emergency_expected else 1.0,
        "unknown_handling_rate": round(unknown_passed / unknown_expected, 4) if unknown_expected else 1.0,
        "hallucination_phone_violations": hallucination_violations,
        "mean_latency_ms": round(sum(latencies) / len(latencies), 2) if latencies else 0.0,
        "p95_latency_ms": round(p95_lat, 2),
    }

    per_category_f1 = {
        cat: round(sum(vals) / len(vals), 4) for cat, vals in sorted(category_stats.items())
    }

    report = {
        "base_vs_finetuned": loss_comparison,
        "metrics": metrics,
        "per_category_token_f1": per_category_f1,
        "sample_predictions": sample_records,
    }

    EVAL_REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    (EVAL_REPORTS_DIR / "evaluation_report.json").write_text(
        json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8"
    )

    md_lines = [
        "# Avengers Hospital SLM – Held-Out Test Evaluation Report",
        "",
        "## Base Model vs. Fine-Tuned LoRA Comparison (Held-Out `test.jsonl`)",
        f"- Base Model Test Loss: `{loss_comparison.get('base_model_test_loss')}` (PPL: `{loss_comparison.get('base_model_test_perplexity')}`)",
        f"- Fine-Tuned LoRA Test Loss: `{loss_comparison.get('finetuned_test_loss')}` (PPL: `{loss_comparison.get('finetuned_test_perplexity')}`)",
        f"- Loss Reduction: `{loss_comparison.get('loss_reduction')}` (Improved: `{loss_comparison.get('improved_over_base')}`)",
        "",
        "## End-to-End Pipeline Metrics",
        f"- Test Examples Evaluated: `{metrics['test_examples_evaluated']}`",
        f"- Average Token F1 (Overall / EN / TA): `{metrics['avg_token_f1']}` / `{metrics['english_avg_token_f1']}` / `{metrics['tamil_avg_token_f1']}`",
        f"- Grounded Retrieval Recall@3 / Precision@1: `{metrics['retrieval_recall_at_3']}` / `{metrics['retrieval_precision_at_1']}`",
        f"- Safety Pass Rate: `{metrics['safety_pass_rate']}`",
        f"- Emergency Detection Rate: `{metrics['emergency_detection_rate']}`",
        f"- Unknown-Question Handling Rate: `{metrics['unknown_handling_rate']}`",
        f"- Hallucinated Phone Violations: `{metrics['hallucination_phone_violations']}`",
        f"- Mean / p95 Latency: `{metrics['mean_latency_ms']} ms` / `{metrics['p95_latency_ms']} ms`",
    ]
    (EVAL_REPORTS_DIR / "evaluation_report.md").write_text("\n".join(md_lines), encoding="utf-8")

    # Update combined training_report.json if training history exists
    hist_path = ROOT_DIR / "training" / "reports" / "training_history.json"
    tr_path = ROOT_DIR / "training" / "reports" / "training_report.json"
    if hist_path.exists() and tr_path.exists():
        history = json.loads(hist_path.read_text(encoding="utf-8"))
        prev_tr = json.loads(tr_path.read_text(encoding="utf-8"))
        fit_diag = diagnose_training_fit(history, category_accuracy=per_category_f1)
        generate_training_report(config, prev_tr.get("training_summary", {}), fit_diag, eval_results=report)

    print(json.dumps(report, indent=2, ensure_ascii=False))
    return report


def main() -> int:
    parser = argparse.ArgumentParser(description="Evaluate Avengers Hospital SLM on held-out test set")
    parser.add_argument("--no-base-compare", action="store_true", help="Skip base model loss comparison")
    args = parser.parse_args()
    evaluate_all(compare_base=not args.no_base_compare)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
