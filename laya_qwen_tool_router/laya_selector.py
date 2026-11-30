import re
from functools import lru_cache
from typing import Any

from config import LAYA_PRELOAD, MIN_CONFIDENCE
from dummy_tools import get_laya_choice_criteria, TOOL_BY_NAME
from probs import normalize

INSTRUCTIONS = (
    "Choose the single most appropriate tool for the request. "
    "Choose only a tool whose described purpose directly matches "
    "the user's task. If no tool is suitable or the request is "
    "ambiguous, abstain or request review."
)


@lru_cache(maxsize=1)
def get_router():
    """Create one reusable Laya Router instance."""
    from laya import Router  # lazy: heavy import, keeps tests/tools light
    return Router(preload=LAYA_PRELOAD)


@lru_cache(maxsize=1)
def get_criteria() -> list[str]:
    """Cache tool criteria ("tool_name | description")."""
    return get_laya_choice_criteria()


def _label_name(label: Any) -> Any:
    """'tool_name | description' -> 'tool_name' (non-strings pass through)."""
    return label.split(" | ", 1)[0].strip() if isinstance(label, str) else label


def _prediction_is_ambiguous(answer: dict[str, Any]) -> bool:
    if answer.get("abstain") is True:
        return True

    prediction_set = answer.get("prediction_set")

    if isinstance(prediction_set, (list, tuple, set)):
        if len(prediction_set) > 1:
            return True

    return False


def _extract_tool_name(choice: Any) -> str | None:
    """Extract the registered tool name from a choice label."""

    if not isinstance(choice, str):
        return None

    name = _label_name(choice)

    return name if name in TOOL_BY_NAME else None


def _ranked(probs: dict[str, float] | None) -> list[dict[str, Any]]:
    """Every option with its probability, highest first."""
    if not probs:
        return []
    return [
        {"tool": name, "confidence": float(p)}
        for name, p in sorted(probs.items(), key=lambda kv: kv[1], reverse=True)
    ]


def select_tool(user_query: str) -> dict[str, Any]:
    """Select one registered tool using Laya."""

    criteria = get_criteria()

    questions = {
        "selected_tool": {
            "type": "choice",
            "instructions": INSTRUCTIONS,
            "criteria": criteria,
        }
    }

    result = get_router().predict(user_query, questions)

    answer = result.get("answers", {}).get("selected_tool", {})
    routing = result.get("routing", {})

    # Probability lists follow the criteria order, so pass the labels as keys.
    parsed = normalize(answer, keys=criteria)
    probs = (
        {_label_name(k): v for k, v in parsed["probabilities"].items()}
        if parsed["probabilities"] else None
    )

    selected_choice = parsed["choice"]
    selected_name = _extract_tool_name(selected_choice)
    confidence = parsed["confidence"]

    base = {
        "raw_answer": {
            **answer,
            "choice": selected_name or selected_choice,
            "confidence": confidence,
            "probabilities": probs,
        },
        "routing": routing,
        "confidence": confidence,
        "confidences": _ranked(probs),
        "answer_keys": sorted(answer) if isinstance(answer, dict) else [],
    }

    if _prediction_is_ambiguous(answer):
        return {**base, "selected": None, "status": "review",
                "reason": "Laya abstained or returned an ambiguous prediction."}

    if not selected_name:
        return {**base, "selected": None, "status": "review",
                "reason": f"Unknown or empty tool choice: {selected_choice!r}"}

    if MIN_CONFIDENCE and confidence is not None and confidence < MIN_CONFIDENCE:
        return {**base, "selected": None, "status": "review",
                "reason": f"Low confidence {confidence:.2f} < "
                          f"{MIN_CONFIDENCE:.2f} for {selected_name}."}

    return {**base, "selected": selected_name, "status": "selected",
            "reason": "Laya selected a registered tool."}


# --------------------------------------------------
# Multi-request query splitting
# --------------------------------------------------

_ACTION_VERBS = (
    "find|search|read|open|show|list|get|extract|summarize|summarise|"
    "classify|compare|run|add|insert|update|change|delete|remove|send|"
    "email|draft|write|prepare|check|look|calculate|compute|sort|filter|"
    "create|generate|fetch|tell|give|download|analyze|analyse|review"
)

_QUOTE_RE = re.compile(
    r'"[^"]*"|(?<!\w)\'[^\']*\'(?!\w)'
)

_STRONG_SPLIT_RE = re.compile(
    r"\s*(?:;|\.\s+(?=[A-Z])|"
    r"\b(?:and then|then|also|after that|afterwards|next)\b)\s*",
    re.IGNORECASE,
)

_VERB_SPLIT_RE = re.compile(
    rf"\s*(?:,\s*(?:and\s+)?|\s+and\s+)"
    rf"(?=(?:please\s+)?(?:{_ACTION_VERBS})\b)",
    re.IGNORECASE,
)


def split_query(query: str) -> list[str]:
    """Split a query into individual action segments."""

    protected_quotes: list[str] = []

    def mask(match: re.Match) -> str:
        protected_quotes.append(match.group(0))
        return f"__Q{len(protected_quotes) - 1}__"

    masked = _QUOTE_RE.sub(mask, query)

    parts: list[str] = []

    for chunk in _STRONG_SPLIT_RE.split(masked):
        parts.extend(_VERB_SPLIT_RE.split(chunk))

    def restore(text: str) -> str:
        return re.sub(
            r"__Q(\d+)__",
            lambda match: protected_quotes[int(match.group(1))],
            text,
        )

    return [
        restore(part).strip(" .,")
        for part in parts
        if part and part.strip(" .,")
    ]


def select_tools(user_query: str) -> dict[str, Any]:
    """
    Select tools for each query segment.

    This function only makes decisions.
    It does not execute tools.
    """

    segments = split_query(user_query) or [user_query]

    tools: dict[str, dict[str, Any]] = {}
    unresolved: list[dict[str, Any]] = []
    segment_details: list[dict[str, Any]] = []

    for segment in segments:

        result = select_tool(segment)

        segment_details.append({
            "segment": segment,
            "selected": result["selected"],
            "status": result["status"],
            "reason": result["reason"],
            "model_choice": (result.get("raw_answer") or {}).get("choice"),
            "confidence": result.get("confidence"),
            "tool_confidences": result.get("confidences", []),
            "answer_keys": result.get("answer_keys", []),
        })

        if result["status"] != "selected":
            unresolved.append({
                "segment": segment,
                "reason": result["reason"],
            })
            continue

        name = result["selected"]
        raw = result.get("raw_answer") or {}

        confidence = raw.get(
            "answer_confidence",
            raw.get("confidence"),
        )

        if name in tools:

            tools[name]["segments"].append(segment)

            if confidence is not None:
                old_confidence = tools[name]["confidence"] or 0
                tools[name]["confidence"] = max(
                    old_confidence,
                    confidence,
                )

            tools[name]["decisions"].append(raw)

        else:

            tools[name] = {
                "tool": name,
                "description": TOOL_BY_NAME[name].description,
                "segments": [segment],
                "confidence": confidence,
                "decisions": [raw],
            }

    return {
        "status": "selected" if tools else "review",
        "tools": list(tools.values()),
        "unresolved": unresolved,
        "segments": segments,
        "segment_details": segment_details,
    }
