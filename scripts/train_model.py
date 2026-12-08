"""Run genuine LoRA SLM fine-tuning."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR))

from training.train import main  # noqa: E402


if __name__ == "__main__":
    raise SystemExit(main())
