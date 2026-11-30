"""Tolerant parsing of Laya answers: pulls the choice, its confidence and the
probability of every option out of whatever shape the model returns."""
from typing import Any


_PROB_KEYS = (
    "probabilities", "probs", "scores", "distribution",
    "option_probabilities", "choice_probabilities", "options", "candidates",
)


def coerce_probs(probs: Any, keys: list[str] | None = None) -> dict[str, float] | None:
    """Turn any per-option probability shape into {name: float}, or None."""
    if probs is None:
        return None

    def num(x):
        if isinstance(x, bool):
            return None
        if isinstance(x, (int, float)):
            return float(x)
        if isinstance(x, dict):
            for k in ("probability", "prob", "score", "p"):
                if isinstance(x.get(k), (int, float)):
                    return float(x[k])
        return None

    if isinstance(probs, dict):
        out = {str(k): num(v) for k, v in probs.items()}
        out = {k: v for k, v in out.items() if v is not None}
        return out or None

    if isinstance(probs, (list, tuple)) and probs:
        if all(isinstance(x, dict) for x in probs):
            out = {}
            for x in probs:
                name = next(
                    (x[n] for n in ("key", "id", "label", "choice", "name", "option")
                     if isinstance(x.get(n), str)),
                    None,
                )
                val = num(x)
                if name is not None and val is not None:
                    out[name] = val
            return out or None
        if keys and len(probs) == len(keys) and all(num(x) is not None for x in probs):
            return {k: num(v) for k, v in zip(keys, probs)}

    return None


def normalize(answer: dict[str, Any], keys: list[str] | None = None) -> dict[str, Any]:
    """Tolerant parser: model cards name these keys slightly differently."""
    answer = answer or {}

    probs = next(
        (p for p in (coerce_probs(answer.get(k), keys) for k in _PROB_KEYS) if p),
        None,
    )
    choice = next(
        (answer[k] for k in ("choice", "answer", "prediction", "label")
         if isinstance(answer.get(k), str)),
        None,
    )
    if choice is None and probs:
        choice = max(probs, key=probs.get)

    conf = answer.get("confidence", answer.get("answer_confidence"))
    if conf is None and probs and choice in probs:
        conf = probs[choice]

    pset = answer.get("prediction_set")
    ambiguous = isinstance(pset, (list, tuple, set)) and len(pset) > 1

    return {
        "choice": choice,
        "confidence": float(conf) if conf is not None else None,
        "probabilities": probs,
        "abstain": bool(answer.get("abstain")) or ambiguous,
        "raw": answer,
    }
