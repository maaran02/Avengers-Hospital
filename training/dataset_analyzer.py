"""Dataset Analyzer for Avengers Hospital Patient Assistance SLM.

Computes structural, lexical, balance, duplicate, leakage, and token-length statistics
before training configuration is selected.
"""

from __future__ import annotations

import json
import math
import re
from collections import Counter
from pathlib import Path
from typing import Any

ROOT_DIR = Path(__file__).resolve().parent.parent
DATASET_DIR = ROOT_DIR / "dataset"

TAMIL_RE = re.compile(r"[\u0B80-\u0BFF]")
REQUIRED_FIELDS = {
    "id",
    "category",
    "language",
    "original_question_id",
    "question",
    "answer",
    "source_id",
    "safety_label",
    "is_synthetic",
    "variation_type",
}


def load_jsonl(path: Path) -> list[dict[str, Any]]:
    if not path.exists():
        return []
    rows: list[dict[str, Any]] = []
    with path.open("r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                rows.append(json.loads(line))
    return rows


def _norm(text: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"[^\w\s\u0B80-\u0BFF]", " ", text.lower())).strip()


def _jaccard(a: str, b: str) -> float:
    sa, sb = set(_norm(a).split()), set(_norm(b).split())
    if not sa or not sb:
        return 0.0
    return len(sa & sb) / len(sa | sb)


def _percentile(sorted_vals: list[int], pct: float) -> float:
    if not sorted_vals:
        return 0.0
    k = (len(sorted_vals) - 1) * pct
    f = math.floor(k)
    c = math.ceil(k)
    if f == c:
        return float(sorted_vals[int(k)])
    return sorted_vals[f] * (c - k) + sorted_vals[c] * (k - f)


def _estimate_tokens(text: str, tokenizer: Any | None = None) -> int:
    if tokenizer is not None:
        return len(tokenizer.encode(text, add_special_tokens=True))
    # Conservative fallback estimate accounting for Tamil UTF-8 byte expansion
    tamil_chars = len(TAMIL_RE.findall(text))
    words = len(text.split())
    return max(1, int(words * 1.45 + tamil_chars * 0.45))


def analyze_dataset(
    dataset_dir: Path = DATASET_DIR,
    tokenizer_name_or_path: str | None = None,
    save_report: bool = True,
) -> dict[str, Any]:
    train = load_jsonl(dataset_dir / "train.jsonl")
    val = load_jsonl(dataset_dir / "validation.jsonl")
    test = load_jsonl(dataset_dir / "test.jsonl")
    all_rows = train + val + test
    if not all_rows:
        all_rows = load_jsonl(dataset_dir / "processed" / "all_valid.jsonl")

    tokenizer = None
    tokenizer_source = "heuristic_estimate"
    if tokenizer_name_or_path:
        try:
            from transformers import AutoTokenizer

            tokenizer = AutoTokenizer.from_pretrained(tokenizer_name_or_path)
            tokenizer_source = tokenizer_name_or_path
        except Exception:
            tokenizer = None

    invalid_examples: list[dict[str, str]] = []
    seen_q: set[str] = set()
    exact_dups = 0
    near_dups = 0

    for idx, row in enumerate(all_rows):
        missing = REQUIRED_FIELDS - set(row.keys())
        if missing:
            invalid_examples.append({"id": str(row.get("id", idx)), "reason": f"missing:{sorted(missing)}"})
            continue
        q = str(row["question"]).strip()
        a = str(row["answer"]).strip()
        if len(q) < 6 or len(a) < 15:
            invalid_examples.append({"id": str(row["id"]), "reason": "too_short"})
            continue
        nq = _norm(q)
        if nq in seen_q:
            exact_dups += 1
        seen_q.add(nq)

    # Pairwise near-duplicate check within same language
    by_lang: dict[str, list[dict[str, Any]]] = {"en": [], "ta": []}
    for row in all_rows:
        by_lang.setdefault(row.get("language", "en"), []).append(row)
    for lang_rows in by_lang.values():
        for i in range(len(lang_rows)):
            for j in range(i + 1, len(lang_rows)):
                if _jaccard(lang_rows[i]["question"], lang_rows[j]["question"]) >= 0.85:
                    near_dups += 1
                    break

    total = len(all_rows)
    orig_ids = {r["original_question_id"] for r in all_rows if "original_question_id" in r}
    cat_counts = dict(sorted(Counter(r["category"] for r in all_rows).items()))
    lang_counts = dict(sorted(Counter(r["language"] for r in all_rows).items()))
    safety_counts = dict(sorted(Counter(r["safety_label"] for r in all_rows).items()))

    q_char_lens = [len(r["question"]) for r in all_rows]
    a_char_lens = [len(r["answer"]) for r in all_rows]
    q_word_lens = [len(r["question"].split()) for r in all_rows]
    a_word_lens = [len(r["answer"].split()) for r in all_rows]

    combined_token_lens = sorted(
        _estimate_tokens(f"Question: {r['question']}\nAnswer: {r['answer']}", tokenizer)
        for r in all_rows
    )

    counts_list = list(cat_counts.values())
    max_cat = max(counts_list) if counts_list else 0
    min_cat = min(counts_list) if counts_list else 0
    imbalance_ratio = round(max_cat / min_cat, 2) if min_cat > 0 else float("inf")

    train_oids = {r["original_question_id"] for r in train}
    val_oids = {r["original_question_id"] for r in val}
    test_oids = {r["original_question_id"] for r in test}
    leak_tv = len(train_oids & val_oids)
    leak_tt = len(train_oids & test_oids)
    leak_vt = len(val_oids & test_oids)

    report = {
        "total_examples": total,
        "unique_original_questions": len(orig_ids),
        "number_of_variations": max(0, total - len(orig_ids)),
        "avg_variations_per_question": round(total / len(orig_ids), 2) if orig_ids else 0.0,
        "number_of_categories": len(cat_counts),
        "examples_per_category": cat_counts,
        "language_distribution": {
            "counts": lang_counts,
            "percentages": {
                k: round((v / total) * 100, 2) if total else 0.0 for k, v in lang_counts.items()
            },
        },
        "safety_label_distribution": safety_counts,
        "average_question_length": {
            "chars": round(sum(q_char_lens) / total, 2) if total else 0.0,
            "words": round(sum(q_word_lens) / total, 2) if total else 0.0,
        },
        "average_answer_length": {
            "chars": round(sum(a_char_lens) / total, 2) if total else 0.0,
            "words": round(sum(a_word_lens) / total, 2) if total else 0.0,
        },
        "token_length_distribution": {
            "tokenizer_source": tokenizer_source,
            "min": combined_token_lens[0] if combined_token_lens else 0,
            "mean": round(sum(combined_token_lens) / total, 2) if total else 0.0,
            "p50": _percentile(combined_token_lens, 0.50),
            "p90": _percentile(combined_token_lens, 0.90),
            "p95": _percentile(combined_token_lens, 0.95),
            "max": combined_token_lens[-1] if combined_token_lens else 0,
        },
        "duplicate_ratio": round(exact_dups / total, 4) if total else 0.0,
        "near_duplicate_ratio": round(near_dups / total, 4) if total else 0.0,
        "class_imbalance": {
            "min_category_count": min_cat,
            "max_category_count": max_cat,
            "max_to_min_ratio": imbalance_ratio,
            "severity": "moderate" if imbalance_ratio > 3.0 else "balanced",
        },
        "invalid_examples_count": len(invalid_examples),
        "invalid_examples": invalid_examples[:20],
        "train_validation_test_distribution": {
            "train_examples": len(train),
            "validation_examples": len(val),
            "test_examples": len(test),
            "train_pct": round((len(train) / total) * 100, 2) if total else 0.0,
            "validation_pct": round((len(val) / total) * 100, 2) if total else 0.0,
            "test_pct": round((len(test) / total) * 100, 2) if total else 0.0,
            "leakage_overlaps": {
                "train_val": leak_tv,
                "train_test": leak_tt,
                "val_test": leak_vt,
                "zero_leakage": (leak_tv + leak_tt + leak_vt) == 0,
            },
        },
    }

    if save_report:
        out_path = dataset_dir / "dataset_analysis_report.json"
        out_path.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")

    return report


if __name__ == "__main__":
    print(json.dumps(analyze_dataset(), indent=2, ensure_ascii=False))
