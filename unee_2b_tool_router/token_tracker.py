
from contextvars import ContextVar
from typing import Any


_usage: ContextVar[list | None] = ContextVar(
    "token_usage",
    default=None,
)


def reset_usage() -> None:
    _usage.set([])


def record_usage(
    stage: str,
    prompt_tokens: int,
    completion_tokens: int,
) -> None:

    entries = _usage.get()

    if entries is None:
        entries = []
        _usage.set(entries)

    entries.append({
        "stage": stage,
        "prompt_tokens": int(prompt_tokens or 0),
        "completion_tokens": int(completion_tokens or 0),
    })


def get_usage_summary() -> dict[str, Any]:

    entries = _usage.get() or []

    by_stage: dict[str, dict[str, int]] = {}

    for entry in entries:

        stage = entry["stage"]

        stats = by_stage.setdefault(
            stage,
            {
                "prompt_tokens": 0,
                "completion_tokens": 0,
                "calls": 0,
            },
        )

        stats["prompt_tokens"] += entry["prompt_tokens"]
        stats["completion_tokens"] += entry["completion_tokens"]
        stats["calls"] += 1

    prompt_total = sum(
        entry["prompt_tokens"]
        for entry in entries
    )

    completion_total = sum(
        entry["completion_tokens"]
        for entry in entries
    )

    return {
        "prompt_tokens": prompt_total,
        "completion_tokens": completion_total,
        "total_tokens": prompt_total + completion_total,
        "calls": len(entries),
        "by_stage": by_stage,
    }
