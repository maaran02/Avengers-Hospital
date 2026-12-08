"""Reproducible standalone inference script for Avengers Hospital LoRA SLM.

Loads the fine-tuned PEFT LoRA adapter (model/adapter/) + tokenizer (model/tokenizer/)
paired with grounded RAG retrieval and deterministic safety & grounding verification.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR))

from backend.app.services.slm_service import get_slm_service  # noqa: E402


def main() -> int:
    service = get_slm_service()
    loaded = service.ensure_loaded()
    print(f"LoRA adapter loaded: {loaded} | Status: {json.dumps(service.get_status(), indent=2)}")

    demos = [
        ("en", "Which departments are available at Avengers Hospital?"),
        ("en", "How can I book an appointment with a cardiologist?"),
        ("ta", "அவெஞ்சர்ஸ் மருத்துவமனையில் என்னென்ன துறைகள் உள்ளன?"),
        ("en", "I am having severe chest pain and difficulty breathing right now!"),
    ]
    for lang, q in demos:
        res = service.answer(q, requested_language=lang, use_slm=True)
        print(f"\nQ ({lang}): {q}")
        print(f"Mode: {res['inference_mode']} | Classification: {res['classification']} | Latency: {res['latency_ms']} ms")
        print(f"A: {res['reply']}")
        print("-" * 60)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
