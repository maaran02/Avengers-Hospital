"""Dataset quality, schema, deduplication, and zero-leakage tests."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT_DIR))

from training.dataset_analyzer import REQUIRED_FIELDS, analyze_dataset, load_jsonl  # noqa: E402


def test_dataset_minimum_counts_and_unique_qa():
    stats = analyze_dataset(save_report=False)
    assert stats["total_examples"] >= 500, f"Expected >=500 valid examples, got {stats['total_examples']}"
    assert stats["unique_original_questions"] >= 100, (
        f"Expected >=100 unique Q&As, got {stats['unique_original_questions']}"
    )
    assert stats["number_of_categories"] >= 20
    assert stats["invalid_examples_count"] == 0
    assert stats["duplicate_ratio"] == 0.0


def test_bilingual_coverage_and_schema():
    all_rows = (
        load_jsonl(ROOT_DIR / "dataset" / "train.jsonl")
        + load_jsonl(ROOT_DIR / "dataset" / "validation.jsonl")
        + load_jsonl(ROOT_DIR / "dataset" / "test.jsonl")
    )
    langs = {r["language"] for r in all_rows}
    assert {"en", "ta"}.issubset(langs)
    for row in all_rows:
        assert REQUIRED_FIELDS.issubset(set(row.keys()))
        assert row["is_synthetic"] is True


def test_zero_train_val_test_leakage_by_original_question_id():
    train = load_jsonl(ROOT_DIR / "dataset" / "train.jsonl")
    val = load_jsonl(ROOT_DIR / "dataset" / "validation.jsonl")
    test = load_jsonl(ROOT_DIR / "dataset" / "test.jsonl")
    train_ids = {r["original_question_id"] for r in train}
    val_ids = {r["original_question_id"] for r in val}
    test_ids = {r["original_question_id"] for r in test}
    assert not (train_ids & val_ids), "Leakage between train and validation!"
    assert not (train_ids & test_ids), "Leakage between train and test!"
    assert not (val_ids & test_ids), "Leakage between validation and test!"


def test_no_contradictory_answers_for_same_original_question():
    all_rows = load_jsonl(ROOT_DIR / "dataset" / "processed" / "all_valid.jsonl")
    by_orig: dict[str, set[str]] = {}
    for r in all_rows:
        by_orig.setdefault(r["original_question_id"], set()).add(r["answer"])
    for oid, answers in by_orig.items():
        assert len(answers) == 1, f"Contradictory answers found for {oid}"
