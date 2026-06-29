import json
import re
from copy import deepcopy
from typing import Any, Dict


TEXTBOOK_REFERENCE_RE = re.compile(
    r"(\bActivity\s*\d+\b|\bActivities\s*\d+\s*[–-]\s*\d+\b|"
    r"\bAtividade\s*\d+\b|\bAtividades\s*\d+\s*[–-]\s*\d+\b|"
    r"\bAudio\s*\d+(?:\.\d+)?\b|\bÁudio\s*\d+(?:\.\d+)?\b|"
    r"\btextbook\s+checklist\b|\btextbook\s+glossary\b|"
    r"\bp\.\s*\d+\b|\bpp\.\s*\d+\s*[–-]\s*\d+\b|"
    r"\bpage\s*\d+\b|\bpages\s*\d+\s*[–-]\s*\d+\b|"
    r"\bChapter\s*\d+.*?\bp\.?\s*\d+\b|"
    r"\bChapter\s*\d+.*?\bpp\.?\s*\d+\s*[–-]\s*\d+\b)",
    flags=re.IGNORECASE,
)

OFFICIAL_CLAIM_RE = re.compile(
    r"(\bofficial\s+time\b|\bofficial\s+time\s+limit\b|"
    r"\bofficial\s+criteria\b|\bofficial\s+guidelines\b|"
    r"\bexam\s+timing\b|\btiming\s+norms\b|"
    r"\bofficial\s+exam\s+benchmarks\b)",
    flags=re.IGNORECASE,
)

SOFT_QUANTITY_RE = re.compile(
    r"(\b\d+\s*min\b|\b\d+\s*minutes\b|\b\d+\s*minutos\b|"
    r"\b\d+\s*word\b|\b\d+\s*words\b|\b\d+\s*palavras\b)",
    flags=re.IGNORECASE,
)

CONDITIONAL_PHRASES = [
    "after manually checking",
    "manual check required",
    "if the uploaded material contains",
    "if confirmed",
    "if it is present",
    "需人工核对",
    "人工核对",
]

ALLOWED_SOURCE_TYPES = {
    "textbook_based",
    "sample_exam_based",
    "combined_inference",
    "ai_generated_extension",
    "uncertain",
}

GUARD_EVIDENCE_TEXTBOOK = (
    "This item contains a specific textbook/sample reference, page, activity, audio, "
    "textbook checklist, or textbook glossary claim. Manual verification is required before use."
)

GUARD_EVIDENCE_OFFICIAL = (
    "This item contains an official exam timing, criteria, or guideline claim. "
    "Manual verification against uploaded official material is required before use."
)

GUARD_EVIDENCE_QUANTITY = (
    "This item contains a word-count or timing requirement attached to a textbook/sample-based task. "
    "Manual verification is required before treating it as an exam or textbook requirement."
)

GUARD_TASK_PREFIX = (
    "After manually checking the uploaded material, use this reference only if it is confirmed; "
    "otherwise replace it with an AI-generated C1 practice task. Original task: "
)


def _as_text(value: Any) -> str:
    if value is None:
        return ""
    if isinstance(value, str):
        return value
    try:
        return json.dumps(value, ensure_ascii=False)
    except Exception:
        return str(value)


def _joined_text(*values: Any) -> str:
    return " ".join(_as_text(value) for value in values)


def _has_textbook_reference(*values: Any) -> bool:
    return bool(TEXTBOOK_REFERENCE_RE.search(_joined_text(*values)))


def _has_official_claim(*values: Any) -> bool:
    return bool(OFFICIAL_CLAIM_RE.search(_joined_text(*values)))


def _has_soft_quantity(*values: Any) -> bool:
    return bool(SOFT_QUANTITY_RE.search(_joined_text(*values)))


def _already_conditional(value: Any) -> bool:
    text = _as_text(value).lower()
    return any(phrase in text for phrase in CONDITIONAL_PHRASES)


def _normalize_source_type(item: Dict[str, Any]) -> str:
    source_type = item.get("source_type") or "combined_inference"
    return source_type if source_type in ALLOWED_SOURCE_TYPES else "combined_inference"


def _mark_item_for_manual_check(item: Dict[str, Any], text_key: str, evidence_text: str):
    item["manual_check_required"] = True

    if item.get("source_type") != "ai_generated_extension":
        item["source_type"] = "uncertain"

    item["source_evidence"] = evidence_text

    current_text = item.get(text_key, "")
    if text_key in {"task", "item"} and not _already_conditional(current_text):
        item[text_key] = f"{GUARD_TASK_PREFIX}{current_text}"


def _guard_plan_item(item: Any, text_key: str) -> Dict[str, Any]:
    if isinstance(item, str):
        guarded_item = {
            text_key: item,
            "source_type": "combined_inference",
            "source_evidence": "Converted from legacy string item; source not explicitly structured.",
            "manual_check_required": True,
        }
    elif isinstance(item, dict):
        guarded_item = dict(item)
    else:
        guarded_item = {
            text_key: _as_text(item),
            "source_type": "uncertain",
            "source_evidence": "Unsupported item format; manual verification required.",
            "manual_check_required": True,
        }

    guarded_item.setdefault(text_key, guarded_item.get("task") or guarded_item.get("item") or "")
    guarded_item["source_type"] = _normalize_source_type(guarded_item)
    guarded_item.setdefault("source_evidence", "No explicit source evidence provided.")
    guarded_item.setdefault("manual_check_required", False)

    item_text = guarded_item.get(text_key, "")
    evidence = guarded_item.get("source_evidence", "")
    source_type = guarded_item.get("source_type", "combined_inference")

    # 1. Activity / page / chapter-page / audio / textbook checklist must be checked.
    if _has_textbook_reference(item_text, evidence):
        _mark_item_for_manual_check(guarded_item, text_key, GUARD_EVIDENCE_TEXTBOOK)
        return guarded_item

    # 2. Official timing / official criteria claims must be checked.
    if _has_official_claim(item_text, evidence):
        _mark_item_for_manual_check(guarded_item, text_key, GUARD_EVIDENCE_OFFICIAL)
        return guarded_item

    # 3. Quantity alone should NOT block AI-generated practice.
    #    Example allowed:
    #    - ai_generated_extension + "listen to 3 minutes"
    #    - ai_generated_extension + "write 300 words"
    #    - ai_generated_extension + "record 2-minute monologue"
    if _has_soft_quantity(item_text, evidence) and source_type != "ai_generated_extension":
        _mark_item_for_manual_check(guarded_item, text_key, GUARD_EVIDENCE_QUANTITY)
        return guarded_item

    return guarded_item


def guard_daily_plan(plan_result: Dict[str, Any]) -> Dict[str, Any]:
    guarded = deepcopy(plan_result or {})
    days = guarded.get("days", [])

    if not isinstance(days, list):
        guarded["days"] = []
        return guarded

    for day in days:
        if not isinstance(day, dict):
            continue

        pages = day.get("pages", "")
        if (_has_textbook_reference(pages) or _has_official_claim(pages)) and "需人工核对" not in _as_text(pages):
            day["pages"] = f"{pages}（具体页码需人工核对）"

        day["tasks"] = [_guard_plan_item(item, "task") for item in day.get("tasks", [])]
        day["ai_tasks"] = [_guard_plan_item(item, "task") for item in day.get("ai_tasks", [])]
        day["checklist"] = [_guard_plan_item(item, "item") for item in day.get("checklist", [])]

    return guarded
