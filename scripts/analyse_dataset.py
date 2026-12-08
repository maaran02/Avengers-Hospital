"""Run dataset analyzer and save dataset/dataset_analysis_report.json."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR))

from training.dataset_analyzer import analyze_dataset  # noqa: E402


if __name__ == "__main__":
    report = analyze_dataset(save_report=True)
    print(json.dumps(report, indent=2, ensure_ascii=False))
