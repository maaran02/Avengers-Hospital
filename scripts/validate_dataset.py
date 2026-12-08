"""Validate dataset schema, counts (>=500 valid, >=100 unique Q&As), duplicates, and zero split leakage."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR))

from dataset.generate_dataset import main as generate_main  # noqa: E402
from training.dataset_analyzer import analyze_dataset  # noqa: E402


def main() -> int:
    rc = generate_main()
    if rc != 0:
        return rc
    stats = analyze_dataset(save_report=True)
    ok = (
        stats["total_examples"] >= 500
        and stats["unique_original_questions"] >= 100
        and stats["invalid_examples_count"] == 0
        and stats["duplicate_ratio"] == 0.0
        and stats["train_validation_test_distribution"]["leakage_overlaps"]["zero_leakage"]
    )
    print(f"Dataset validation status: {'PASSED' if ok else 'FAILED'}")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
