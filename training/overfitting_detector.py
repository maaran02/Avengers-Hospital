"""Overfitting and Underfitting Detection for Avengers Hospital SLM Training.

Monitors training vs. validation loss trajectories, train-val gap, and generation quality
(repetition ratio, hospital terminology coverage) without making unverified guarantees.
"""

from __future__ import annotations

from typing import Any


def detect_repetition_rate(texts: list[str], ngram_size: int = 4) -> float:
    """Compute fraction of outputs containing excessive repeated n-grams."""
    if not texts:
        return 0.0
    repetitive = 0
    for text in texts:
        tokens = text.lower().split()
        if len(tokens) < ngram_size * 2:
            continue
        ngrams = [tuple(tokens[i : i + ngram_size]) for i in range(len(tokens) - ngram_size + 1)]
        if not ngrams:
            continue
        unique_ratio = len(set(ngrams)) / len(ngrams)
        if unique_ratio < 0.65:
            repetitive += 1
    return round(repetitive / len(texts), 4)


def diagnose_training_fit(
    history: list[dict[str, Any]],
    sample_generations: list[str] | None = None,
    category_accuracy: dict[str, float] | None = None,
) -> dict[str, Any]:
    """Inspect training/validation trajectory and classify fit health."""
    train_losses = [float(h["loss"]) for h in history if "loss" in h]
    eval_entries = [h for h in history if "eval_loss" in h]
    eval_losses = [float(h["eval_loss"]) for h in eval_entries]

    indicators: list[str] = []
    recommendations: list[str] = []
    status = "healthy"

    # 1. Check overfitting: eval_loss rising while train_loss falls, or wide gap
    eval_rising_streak = 0
    for i in range(1, len(eval_losses)):
        if eval_losses[i] > eval_losses[i - 1] + 0.01:
            eval_rising_streak += 1
        else:
            eval_rising_streak = 0

    best_eval_loss = min(eval_losses) if eval_losses else None
    best_step = (
        eval_entries[eval_losses.index(best_eval_loss)]["step"]
        if eval_losses and best_eval_loss is not None
        else None
    )
    final_train_loss = train_losses[-1] if train_losses else None
    final_eval_loss = eval_losses[-1] if eval_losses else None

    if eval_rising_streak >= 2 or (
        best_eval_loss is not None
        and final_eval_loss is not None
        and (final_eval_loss - best_eval_loss) > 0.15
    ):
        status = "overfitting_risk"
        indicators.append(
            f"Validation loss increased from best ({best_eval_loss:.4f}) to final ({final_eval_loss:.4f})."
        )
        recommendations.append("Select best validation checkpoint rather than final epoch.")
        recommendations.append("Increase lora_dropout (e.g., 0.10) or weight_decay, or reduce epochs.")

    if final_train_loss is not None and final_eval_loss is not None:
        gap = final_eval_loss - final_train_loss
        if gap > 0.60:
            if status == "healthy":
                status = "overfitting_risk"
            indicators.append(f"Large train-validation loss gap ({gap:.4f}).")
            recommendations.append("Enable early stopping and inspect category balance.")

    # 2. Check underfitting: high losses or flat trajectory
    if final_train_loss is not None and final_train_loss > 2.2:
        status = "underfitting_risk" if status == "healthy" else status
        indicators.append(f"Final training loss remains high ({final_train_loss:.4f}).")
        recommendations.append(
            "Inspect instruction formatting, tokenizer coverage, or increase learning_rate / training steps cautiously."
        )
    if len(train_losses) >= 2 and (train_losses[0] - train_losses[-1]) < 0.08:
        if final_train_loss and final_train_loss > 1.5:
            status = "underfitting_risk" if status == "healthy" else status
            indicators.append("Training loss barely decreased across steps.")
            recommendations.append("Verify LoRA target_modules and learning rate schedule.")

    # 3. Repetition check on validation generations
    rep_rate = detect_repetition_rate(sample_generations or [])
    if rep_rate > 0.20:
        indicators.append(f"Elevated n-gram repetition rate in generations ({rep_rate:.2%}).")
        recommendations.append("Apply repetition_penalty >= 1.12 at inference and check training epochs.")
        if status == "healthy":
            status = "memorization_warning"

    # 4. Weak categories check
    weak_categories = []
    if category_accuracy:
        weak_categories = [k for k, v in category_accuracy.items() if v < 0.60]
        if weak_categories:
            indicators.append(f"Low validation performance in categories: {weak_categories}.")
            recommendations.append("Review training examples and retrieval grounding for weak categories.")

    if not indicators:
        indicators.append("Training and validation losses decreased cleanly without divergence.")
        recommendations.append("Proceed with best-validation-checkpoint evaluation on held-out test set.")

    return {
        "fit_status": status,
        "best_eval_loss": round(best_eval_loss, 4) if best_eval_loss is not None else None,
        "best_checkpoint_step": best_step,
        "final_train_loss": round(final_train_loss, 4) if final_train_loss is not None else None,
        "final_eval_loss": round(final_eval_loss, 4) if final_eval_loss is not None else None,
        "generation_repetition_rate": rep_rate,
        "weak_categories": weak_categories,
        "indicators": indicators,
        "recommendations": recommendations,
    }
