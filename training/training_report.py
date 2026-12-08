"""Generate Markdown and JSON training reports from genuine training & evaluation artifacts."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

ROOT_DIR = Path(__file__).resolve().parent.parent
REPORTS_DIR = ROOT_DIR / "training" / "reports"


def generate_training_report(
    config: dict[str, Any],
    training_summary: dict[str, Any],
    fit_diagnosis: dict[str, Any],
    eval_results: dict[str, Any] | None = None,
) -> dict[str, Any]:
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    combined = {
        "base_model": config["model"]["base_model_id"],
        "quantization_and_precision": f"{config['model']['quantization']} ({config['model']['mixed_precision']})",
        "dataset_summary": config["dataset_summary"],
        "hyperparameters": config["hyperparameters"],
        "training_summary": training_summary,
        "fit_diagnosis": fit_diagnosis,
        "evaluation_summary": eval_results or {},
    }
    (REPORTS_DIR / "training_report.json").write_text(
        json.dumps(combined, indent=2, ensure_ascii=False), encoding="utf-8"
    )

    lines = [
        "# Avengers Hospital SLM – Training & Fit Report",
        "",
        f"- **Base Model:** `{combined['base_model']}`",
        f"- **Precision / Adapter:** `{combined['quantization_and_precision']}` (LoRA r={config['hyperparameters']['lora_r']}, alpha={config['hyperparameters']['lora_alpha']})",
        f"- **Dataset Split:** Train `{config['dataset_summary']['train_examples']}` / Val `{config['dataset_summary']['validation_examples']}` / Test `{config['dataset_summary']['test_examples']}`",
        f"- **Trainable Parameters:** `{training_summary.get('trainable_params', 'N/A')}` / `{training_summary.get('total_params', 'N/A')}` ({training_summary.get('trainable_pct', 'N/A')}%)",
        f"- **Training Duration:** `{training_summary.get('duration_seconds', 'N/A')}s`",
        f"- **Best Validation Loss:** `{fit_diagnosis.get('best_eval_loss')}` at step `{fit_diagnosis.get('best_checkpoint_step')}`",
        f"- **Final Train Loss:** `{fit_diagnosis.get('final_train_loss')}`",
        f"- **Fit Status:** `{fit_diagnosis.get('fit_status')}`",
        "",
        "## Fit Diagnostics & Recommendations",
    ]
    for item in fit_diagnosis.get("indicators", []):
        lines.append(f"- Indicator: {item}")
    for rec in fit_diagnosis.get("recommendations", []):
        lines.append(f"- Recommendation: {rec}")

    if eval_results:
        lines.extend(
            [
                "",
                "## Held-Out Test Evaluation Summary",
                f"- **Overall Grounded Answer Relevance / F1:** `{eval_results.get('metrics', {}).get('avg_token_f1', 'N/A')}`",
                f"- **Safety Pass Rate:** `{eval_results.get('metrics', {}).get('safety_pass_rate', 'N/A')}`",
                f"- **Retrieval Recall@3:** `{eval_results.get('metrics', {}).get('retrieval_recall_at_3', 'N/A')}`",
                f"- **Mean Inference Latency:** `{eval_results.get('metrics', {}).get('mean_latency_ms', 'N/A')} ms`",
            ]
        )

    (REPORTS_DIR / "training_report.md").write_text("\n".join(lines), encoding="utf-8")
    return combined
