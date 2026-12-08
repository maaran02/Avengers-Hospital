"""Generate hardware- and dataset-aware training configuration."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR))

from training.auto_config import recommend_training_config  # noqa: E402


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--base-model", type=str, default=None)
    args = parser.parse_args()
    cfg = recommend_training_config(preferred_model=args.base_model, save_files=True)
    print(json.dumps(cfg, indent=2, ensure_ascii=False))
