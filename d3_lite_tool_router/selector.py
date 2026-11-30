import re
from typing import Any

from config import MIN_CONFIDENCE, DESCRIPTION_MODE
from decision_backends import get_backend
from dummy_tools import TOOL_BY_NAME

NONE_KEY = "NONE"
NONE_DESC = "No listed tool fits this request."


def _options() -> dict[str, str]:
    opts = {
        name: (t.description if DESCRIPTION_MODE == "full"
               else t.description.split("\n\n")[0].strip())
        for name, t in TOOL_BY_NAME.items()
    }
    opts[NONE_KEY] = NONE_DESC
    return opts


def _ranked(probs: dict[str, float] | None) -> list[dict[str, Any]]:
    """Every option with its probability, highest first."""
    if not probs:
        return []
    return [
        {"tool": name, "confidence": float(p)}
        for name, p in sorted(probs.items(), key=lambda kv: kv[1], reverse=True)
    ]


def select_tool(user_query: str) -> dict[str, Any]:
    """Select one registered tool with the configured decision model."""
    out = get_backend().decide(user_query, _options())
    raw = {
        "choice": out["choice"],
        "confidence": out["confidence"],
        "probabilities": out["probabilities"],
    }
    base = {
        "raw_answer": raw,
        "routing": {},
        "confidence": out["confidence"],
        "confidences": _ranked(out["probabilities"]),
        "answer_keys": sorted(out["raw"]) if isinstance(out.get("raw"), dict) else [],
    }

    if out["abstain"]:
        return {**base, "selected": None, "status": "review",
                "reason": "Model abstained or returned an ambiguous prediction."}

    name = out["choice"]
    if name == NONE_KEY:
        return {**base, "selected": None, "status": "review",
                "reason": "Model chose NONE: no tool fits."}
    if name not in TOOL_BY_NAME:
        return {**base, "selected": None, "status": "review",
                "reason": f"Unknown or empty tool choice: {name!r}"}

    conf = out["confidence"]
    if conf is not None and conf < MIN_CONFIDENCE:
        return {**base, "selected": None, "status": "review",
                "reason": f"Low confidence {conf:.2f} < {MIN_CONFIDENCE:.2f} for {name}."}

    return {**base, "selected": name, "status": "selected",
            "reason": "Decision model selected a registered tool."}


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
