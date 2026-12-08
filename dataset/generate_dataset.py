"""Generate, validate, deduplicate, and group-split the Avengers Hospital instruction dataset.

Usage:
    python dataset/generate_dataset.py
"""

from __future__ import annotations

import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR))

from dataset.raw.kb_qa_part1 import QA_PART1  # noqa: E402
from dataset.raw.kb_qa_part2 import QA_PART2  # noqa: E402
from dataset.raw.kb_qa_safety_tamil import QA_PART3  # noqa: E402

DATASET_DIR = ROOT_DIR / "dataset"
PROCESSED_DIR = DATASET_DIR / "processed"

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

VALID_SAFETY_LABELS = {"administrative", "emergency", "medical_refusal", "unknown"}
TAMIL_CHAR_RE = re.compile(r"[\u0B80-\u0BFF]")


def normalize_text(text: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"[^\w\s\u0B80-\u0BFF]", " ", text.lower())).strip()


def jaccard_similarity(a: str, b: str) -> float:
    ta = set(normalize_text(a).split())
    tb = set(normalize_text(b).split())
    if not ta or not tb:
        return 0.0
    return len(ta & tb) / len(ta | tb)


def validate_record(rec: dict) -> tuple[bool, str | None]:
    missing = REQUIRED_FIELDS - set(rec.keys())
    if missing:
        return False, f"missing_fields:{sorted(missing)}"
    if not isinstance(rec["question"], str) or len(rec["question"].strip()) < 6:
        return False, "question_too_short"
    if not isinstance(rec["answer"], str) or len(rec["answer"].strip()) < 15:
        return False, "answer_too_short"
    if rec["language"] not in {"en", "ta"}:
        return False, "invalid_language"
    if rec["language"] == "ta":
        if not TAMIL_CHAR_RE.search(rec["question"]) or not TAMIL_CHAR_RE.search(rec["answer"]):
            return False, "missing_tamil_script"
    else:
        if TAMIL_CHAR_RE.search(rec["question"]):
            return False, "unexpected_tamil_in_en"
    if rec["safety_label"] not in VALID_SAFETY_LABELS:
        return False, "invalid_safety_label"
    if rec["is_synthetic"] is not True:
        return False, "must_be_synthetic"
    return True, None


def build_records() -> list[dict]:
    raw_groups = QA_PART1 + QA_PART2 + QA_PART3
    records: list[dict] = []
    for group in raw_groups:
        orig_id = group["original_question_id"]
        for idx, (var_type, question_text) in enumerate(group["questions"], start=1):
            records.append(
                {
                    "id": f"{orig_id}_V{idx}",
                    "category": group["category"],
                    "language": group["language"],
                    "original_question_id": orig_id,
                    "question": question_text.strip(),
                    "answer": group["answer"].strip(),
                    "source_id": group["source_id"],
                    "safety_label": group["safety_label"],
                    "is_synthetic": True,
                    "variation_type": var_type,
                }
            )
    return records


def deduplicate(records: list[dict]) -> tuple[list[dict], list[dict], list[tuple[str, str, float]]]:
    valid: list[dict] = []
    invalid: list[dict] = []
    seen_exact: set[str] = set()
    near_dups: list[tuple[str, str, float]] = []

    for rec in records:
        ok, err = validate_record(rec)
        if not ok:
            invalid.append({"record": rec, "reason": err})
            continue
        norm_q = normalize_text(rec["question"])
        if norm_q in seen_exact:
            invalid.append({"record": rec, "reason": "exact_duplicate"})
            continue
        # Check near duplicates only across different original_question_id or within same
        is_near_dup = False
        for prev in valid:
            if prev["language"] == rec["language"]:
                sim = jaccard_similarity(prev["question"], rec["question"])
                if sim >= 0.90:
                    near_dups.append((prev["id"], rec["id"], round(sim, 3)))
                    is_near_dup = True
                    break
        if is_near_dup:
            invalid.append({"record": rec, "reason": "near_duplicate>=0.90"})
            continue
        seen_exact.add(norm_q)
        valid.append(rec)

    return valid, invalid, near_dups


def group_stratified_split(records: list[dict]) -> tuple[list[dict], list[dict], list[dict]]:
    """Split strictly by original_question_id so paraphrases never leak across splits."""
    groups_by_cat: dict[str, list[str]] = defaultdict(list)
    recs_by_orig: dict[str, list[dict]] = defaultdict(list)
    for rec in records:
        orig_id = rec["original_question_id"]
        if orig_id not in recs_by_orig:
            groups_by_cat[rec["category"]].append(orig_id)
        recs_by_orig[orig_id].append(rec)

    train_ids, val_ids, test_ids = [], [], []
    # Deterministic round-robin assignment per category (approx 80% / 10% / 10%)
    global_idx = 0
    for cat in sorted(groups_by_cat.keys()):
        orig_ids = sorted(groups_by_cat[cat])
        for orig_id in orig_ids:
            mod = global_idx % 10
            if mod == 8:
                val_ids.append(orig_id)
            elif mod == 9:
                test_ids.append(orig_id)
            else:
                train_ids.append(orig_id)
            global_idx += 1

    train = [r for oid in train_ids for r in recs_by_orig[oid]]
    val = [r for oid in val_ids for r in recs_by_orig[oid]]
    test = [r for oid in test_ids for r in recs_by_orig[oid]]
    return train, val, test


def write_jsonl(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        for row in rows:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")


def main() -> int:
    raw_records = build_records()
    valid, invalid, near_dups = deduplicate(raw_records)
    train, val, test = group_stratified_split(valid)

    # Verify zero leakage by original_question_id
    train_oids = {r["original_question_id"] for r in train}
    val_oids = {r["original_question_id"] for r in val}
    test_oids = {r["original_question_id"] for r in test}
    assert not (train_oids & val_oids), "Leakage between train and val!"
    assert not (train_oids & test_oids), "Leakage between train and test!"
    assert not (val_oids & test_oids), "Leakage between val and test!"

    write_jsonl(PROCESSED_DIR / "all_valid.jsonl", valid)
    write_jsonl(DATASET_DIR / "train.jsonl", train)
    write_jsonl(DATASET_DIR / "validation.jsonl", val)
    write_jsonl(DATASET_DIR / "test.jsonl", test)

    unique_orig = len({r["original_question_id"] for r in valid})
    cat_counts = dict(sorted(Counter(r["category"] for r in valid).items()))
    lang_counts = dict(sorted(Counter(r["language"] for r in valid).items()))
    safety_counts = dict(sorted(Counter(r["safety_label"] for r in valid).items()))

    report = {
        "sample_data_notice": "SAMPLE DATA – NOT VERIFIED REAL HOSPITAL INFORMATION.",
        "total_raw": len(raw_records),
        "total_valid": len(valid),
        "total_invalid_or_filtered": len(invalid),
        "near_duplicate_warnings": near_dups,
        "unique_original_questions": unique_orig,
        "category_count": len(cat_counts),
        "categories": cat_counts,
        "languages": lang_counts,
        "safety_labels": safety_counts,
        "splits": {
            "train": {"examples": len(train), "unique_questions": len(train_oids)},
            "validation": {"examples": len(val), "unique_questions": len(val_oids)},
            "test": {"examples": len(test), "unique_questions": len(test_oids)},
        },
        "leakage_verified_zero": True,
        "meets_minimum_100_unique_qa": unique_orig >= 100,
        "meets_minimum_500_valid": len(valid) >= 500,
    }
    (DATASET_DIR / "dataset_report.json").write_text(
        json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    print(json.dumps(report, indent=2, ensure_ascii=False))
    if len(valid) < 500 or unique_orig < 100:
        print("ERROR: Dataset did not meet minimum thresholds!", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
