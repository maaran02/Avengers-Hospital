"""Training pipeline tests: auto_config validity, tokenization, and LoRA adapter artifacts."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT_DIR))

from training.auto_config import detect_hardware, recommend_training_config  # noqa: E402


def test_hardware_detection_and_selected_config():
    hw = detect_hardware()
    assert hw["ram_total_gb"] > 0
    assert hw["cpu_logical_cores"] >= 1

    cfg_path = ROOT_DIR / "training" / "configs" / "selected_config.json"
    if cfg_path.exists():
        cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
    else:
        cfg = recommend_training_config(save_files=True)

    assert cfg["dataset_summary"]["total_examples"] >= 500
    assert cfg["dataset_summary"]["zero_leakage"] is True
    assert 1 <= cfg["hyperparameters"]["num_train_epochs"] <= 6
    assert cfg["hyperparameters"]["lora_r"] >= 4
    assert cfg["hyperparameters"]["max_seq_length"] >= 128


def test_adapter_and_tokenizer_files_exist_after_training():
    adapter_cfg = ROOT_DIR / "model" / "adapter" / "adapter_config.json"
    tok_cfg = ROOT_DIR / "model" / "tokenizer" / "tokenizer_config.json"
    assert adapter_cfg.exists(), "Missing trained LoRA adapter_config.json"
    assert tok_cfg.exists(), "Missing saved tokenizer_config.json"
