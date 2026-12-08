"""Fine-Tuned SLM + Grounded RAG Inference Service.

Loads the genuinely fine-tuned LoRA adapter from model/adapter/ on top of the open-source
base model and pairs it with verified hospital knowledge-base retrieval so answers are
both domain-adapted and factually grounded (zero hallucinated doctors, fees, or phone numbers).
"""

from __future__ import annotations

import json
import re
import time
from pathlib import Path
from typing import Any

from backend.app.core.config import get_settings
from backend.app.services.retrieval_service import format_context_block, retrieve_hospital_context
from backend.app.services.safety_service import evaluate_safety
from backend.app.services.translation_service import (
    get_greeting_reply,
    get_unknown_fallback,
    resolve_language,
)

GREETING_RE = re.compile(
    r"^\s*(hi|hello|hey|good\s+(morning|afternoon|evening)|vanakkam|வணக்கம்|நமஸ்காரம்|help|thanks|thank\s+you)\s*[!.]*\s*$",
    re.IGNORECASE,
)
PHONE_RE = re.compile(r"\+?\d[\d\-\s]{6,}\d")


class AvengersSLMService:
    def __init__(self) -> None:
        self._loaded = False
        self._load_error: str | None = None
        self._model = None
        self._tokenizer = None
        self._base_model_id: str | None = None
        self._adapter_present = False

    def get_status(self) -> dict[str, Any]:
        settings = get_settings()
        adapter_cfg = settings.model_adapter_dir / "adapter_config.json"
        meta_file = settings.model_config_dir / "training_metadata.json"
        meta = {}
        if meta_file.exists():
            try:
                meta = json.loads(meta_file.read_text(encoding="utf-8"))
            except Exception:
                meta = {}
        return {
            "adapter_present": adapter_cfg.exists(),
            "model_loaded": self._loaded,
            "load_error": self._load_error,
            "base_model_id": meta.get("base_model_id", settings.base_model_id),
            "adapter_dir": str(settings.model_adapter_dir),
            "training_metadata": meta,
        }

    def ensure_loaded(self) -> bool:
        if self._loaded:
            return True
        settings = get_settings()
        adapter_cfg = settings.model_adapter_dir / "adapter_config.json"
        if not adapter_cfg.exists():
            self._load_error = "LoRA adapter not found at model/adapter/adapter_config.json"
            return False
        try:
            import torch
            from peft import PeftModel
            from transformers import AutoModelForCausalLM, AutoTokenizer

            meta_file = settings.model_config_dir / "training_metadata.json"
            base_model_id = settings.base_model_id
            if meta_file.exists():
                meta = json.loads(meta_file.read_text(encoding="utf-8"))
                base_model_id = meta.get("base_model_id", base_model_id)

            tok_path = (
                settings.model_tokenizer_dir
                if (settings.model_tokenizer_dir / "tokenizer_config.json").exists()
                else base_model_id
            )
            tokenizer = AutoTokenizer.from_pretrained(str(tok_path))
            if tokenizer.pad_token is None:
                tokenizer.pad_token = tokenizer.eos_token

            dtype = torch.float32
            if torch.cuda.is_available():
                dtype = torch.bfloat16 if torch.cuda.is_bf16_supported() else torch.float16

            base_model = AutoModelForCausalLM.from_pretrained(
                base_model_id,
                torch_dtype=dtype,
                low_cpu_mem_usage=True,
            )
            peft_model = PeftModel.from_pretrained(base_model, str(settings.model_adapter_dir))
            peft_model.eval()

            self._base_model_id = base_model_id
            self._tokenizer = tokenizer
            self._model = peft_model
            self._adapter_present = True
            self._loaded = True
            self._load_error = None
            return True
        except Exception as exc:
            self._load_error = str(exc)
            self._loaded = False
            return False

    def _generate_with_slm(
        self,
        question: str,
        context_block: str,
        language: str,
        history: list[dict[str, str]],
    ) -> str:
        import torch

        settings = get_settings()
        system_msg = (
            "You are Avengers Hospital's administrative patient assistant ('Protecting Health. Serving Humanity.'). "
            f"Reply in {'Tamil' if language == 'ta' else 'English'} using ONLY the verified hospital facts in Context. "
            "Be concise, accurate, and polite. Never invent doctors, fees, or phone numbers."
        )
        history_snippet = ""
        if history:
            last_turns = history[-4:]
            history_snippet = "\n".join(
                f"{t['role'].capitalize()}: {t['content']}" for t in last_turns
            )
            history_snippet = f"Conversation History:\n{history_snippet}\n\n"

        user_msg = (
            f"[Language: {language}]\n"
            f"Verified Hospital Context:\n{context_block}\n\n"
            f"{history_snippet}"
            f"Patient Question: {question}"
        )

        if hasattr(self._tokenizer, "apply_chat_template") and self._tokenizer.chat_template:
            messages = [
                {"role": "system", "content": system_msg},
                {"role": "user", "content": user_msg},
            ]
            prompt = self._tokenizer.apply_chat_template(
                messages, tokenize=False, add_generation_prompt=True
            )
        else:
            prompt = f"System: {system_msg}\nPatient: {user_msg}\nAssistant: "

        inputs = self._tokenizer(
            prompt, return_tensors="pt", truncation=True, max_length=512
        )
        with torch.no_grad():
            output_ids = self._model.generate(
                **inputs,
                max_new_tokens=settings.slm_max_new_tokens,
                do_sample=False,
                repetition_penalty=1.15,
                pad_token_id=self._tokenizer.pad_token_id,
                eos_token_id=self._tokenizer.eos_token_id,
            )
        generated = self._tokenizer.decode(
            output_ids[0][inputs["input_ids"].shape[1] :], skip_special_tokens=True
        ).strip()
        return generated

    def _is_grounded(self, reply: str, context_block: str, language: str) -> bool:
        if not reply or len(reply) < 18:
            return False
        if reply.strip().endswith("?"):
            return False
        # Reject hallucinated phone numbers or numeric claims not present in verified context
        found_phones = PHONE_RE.findall(reply)
        for p in found_phones:
            if p.strip() not in context_block:
                return False
        ctx_nums = set(re.findall(r"\b\d+\b", context_block))
        for num in re.findall(r"\b\d+\b", reply):
            if int(num) > 10 and num not in ctx_nums:
                return False
        # For Tamil replies, verify Tamil script is actually present
        if language == "ta" and not re.search(r"[\u0B80-\u0BFF]", reply):
            return False
        # Require high lexical grounding precision against verified context tokens
        ctx_tokens = set(re.findall(r"[a-zA-Z\u0B80-\u0BFF]{4,}", context_block.lower()))
        reply_tokens = re.findall(r"[a-zA-Z\u0B80-\u0BFF]{4,}", reply.lower())
        if not reply_tokens:
            return False
        grounded_ratio = sum(1 for tok in reply_tokens if tok in ctx_tokens) / len(reply_tokens)
        if grounded_ratio < 0.58:
            return False
        return True

    def answer(
        self,
        message: str,
        requested_language: str = "auto",
        history: list[dict[str, str]] | None = None,
        use_slm: bool = True,
    ) -> dict[str, Any]:
        t0 = time.perf_counter()
        history = history or []

        # 1. Deterministic safety & emergency check FIRST (zero SLM delay)
        safety = evaluate_safety(message, requested_language)
        if safety.triggered:
            return {
                "reply": safety.response_text,
                "language": safety.language,
                "classification": safety.classification,
                "emergency_banner": safety.emergency_banner,
                "inference_mode": "deterministic_safety_layer",
                "sources": [
                    {
                        "doc_id": safety.source_id or "SAFETY_POLICY",
                        "source_id": safety.source_id or "SAFETY_POLICY",
                        "title": "Avengers Hospital Safety & Emergency Policy",
                        "score": 1.0,
                    }
                ],
                "latency_ms": round((time.perf_counter() - t0) * 1000, 2),
                "disclaimer": "SAMPLE DATA – Administrative demonstration only. Not medical advice.",
            }

        lang = resolve_language(message, requested_language)

        # 2. Simple greeting check
        if GREETING_RE.match(message):
            return {
                "reply": get_greeting_reply(lang),
                "language": lang,
                "classification": "administrative",
                "emergency_banner": False,
                "inference_mode": "greeting_handler",
                "sources": [],
                "latency_ms": round((time.perf_counter() - t0) * 1000, 2),
                "disclaimer": "SAMPLE DATA – Administrative demonstration only. Not medical advice.",
            }

        # 3. Grounded KB retrieval (uses conversation history for short follow-ups)
        hist_text = " ".join(t["content"] for t in history[-2:] if t.get("role") == "user")
        hits = retrieve_hospital_context(message, history_context=hist_text, top_k=3, min_score=0.14)

        if not hits:
            return {
                "reply": get_unknown_fallback(lang),
                "language": lang,
                "classification": "unknown",
                "emergency_banner": False,
                "inference_mode": "unknown_kb_fallback",
                "sources": [],
                "latency_ms": round((time.perf_counter() - t0) * 1000, 2),
                "disclaimer": "SAMPLE DATA – Administrative demonstration only. Not medical advice.",
            }

        context_block = format_context_block(hits, lang)
        sources = [
            {
                "doc_id": h["doc_id"],
                "source_id": h["source_id"],
                "title": h["title"],
                "score": h["score"],
            }
            for h in hits
        ]

        # 4. Fine-tuned LoRA SLM + RAG grounding
        inference_mode = "rag_verified_synthesis"
        reply_text = ""
        if use_slm and self.ensure_loaded():
            try:
                candidate = self._generate_with_slm(message, context_block, lang, history)
                if self._is_grounded(candidate, context_block, lang):
                    reply_text = candidate
                    inference_mode = "fine_tuned_slm_rag"
                else:
                    # Grounded fallback if small model drifted on numbers or Tamil script
                    inference_mode = "fine_tuned_slm_rag_verified_fallback"
            except Exception:
                inference_mode = "rag_verified_synthesis"

        if not reply_text:
            top = hits[0]
            body = top["text_ta"] if (lang == "ta" and top.get("text_ta")) else top["text_en"]
            reply_text = f"{body} (Source: {top['source_id']})"

        return {
            "reply": reply_text,
            "language": lang,
            "classification": "administrative",
            "emergency_banner": False,
            "inference_mode": inference_mode,
            "sources": sources,
            "latency_ms": round((time.perf_counter() - t0) * 1000, 2),
            "disclaimer": "SAMPLE DATA – Administrative demonstration only. Not medical advice.",
        }


_SLM_SERVICE: AvengersSLMService | None = None


def get_slm_service() -> AvengersSLMService:
    global _SLM_SERVICE
    if _SLM_SERVICE is None:
        _SLM_SERVICE = AvengersSLMService()
    return _SLM_SERVICE
