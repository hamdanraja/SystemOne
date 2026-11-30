"""Pluggable decision models. Each backend answers ONE typed choice question
and returns a normalised dict:
    {"choice": str|None, "confidence": float|None,
     "probabilities": dict|None, "abstain": bool, "raw": <original answer>}
"""
from typing import Any

from config import (
    DECISION_BACKEND, DECISION_DEVICE, DECISION_MODEL, DECISION_URL,
    LAYA_PRELOAD,
)

QUESTION_ID = "selected_tool"

INSTRUCTIONS = (
    "Choose the single tool whose described purpose directly matches the "
    "user's request. If no tool fits, choose NONE."
)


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


class _D3Transformers:
    def __init__(self):
        import torch
        from transformers import AutoModel  # lazy: heavy import
        # Plain load (no device_map="auto": it can offload layers to disk on
        # low-RAM machines and crash with meta-tensor errors).
        device = DECISION_DEVICE or ("cuda" if torch.cuda.is_available() else "cpu")
        model = AutoModel.from_pretrained(DECISION_MODEL, trust_remote_code=True)
        try:  # some System One wrappers manage their own device
            model = model.to(device)
        except Exception:
            pass
        self.model = model

    def decide(self, state: str, options: dict[str, str]) -> dict[str, Any]:
        result = self.model.system_one(
            state=state,
            questions={QUESTION_ID: {
                "type": "choice",
                "instructions": INSTRUCTIONS,
                "criteria": options,
            }},
        )
        return normalize(result["answers"][QUESTION_ID], keys=list(options))


class _SystemOneHTTP:
    def decide(self, state: str, options: dict[str, str]) -> dict[str, Any]:
        import requests
        resp = requests.post(
            f"{DECISION_URL.rstrip('/')}/v1/systemone",
            json={
                "model": DECISION_MODEL,
                "state": state,
                "questions": {QUESTION_ID: {
                    "type": "choice",
                    "instructions": INSTRUCTIONS,
                    "criteria": options,
                }},
            },
            timeout=60,
        )
        resp.raise_for_status()
        return normalize(resp.json()["answers"][QUESTION_ID], keys=list(options))


def _strip_label(label: Any) -> Any:
    """Laya labels look like 'tool_name | description'; keep the name."""
    return label.split(" | ", 1)[0].strip() if isinstance(label, str) else label


class _Laya:
    """Original Laya router, kept for A/B comparison against D3 models."""

    def __init__(self):
        from laya import Router  # lazy: only needed for this backend
        self.router = Router(preload=LAYA_PRELOAD)

    def decide(self, state: str, options: dict[str, str]) -> dict[str, Any]:
        labels = [f"{k} | {v}" for k, v in options.items()]
        result = self.router.predict(state, {QUESTION_ID: {
            "type": "choice",
            "instructions": INSTRUCTIONS,
            "criteria": labels,
        }})
        answer = (result.get("answers") or {}).get(QUESTION_ID, {})
        # Probability lists follow the label order, so pass the labels as keys
        out = normalize(answer, keys=labels)
        out["choice"] = _strip_label(out["choice"])
        if out["probabilities"]:
            out["probabilities"] = {
                _strip_label(k): v for k, v in out["probabilities"].items()
            }
        return out


_BACKENDS = {
    "d3_transformers": _D3Transformers,
    "systemone_http": _SystemOneHTTP,
    "laya": _Laya,
}
_instance = None


def get_backend():
    global _instance
    if _instance is None:
        if DECISION_BACKEND not in _BACKENDS:
            raise ValueError(
                f"Unknown DECISION_BACKEND {DECISION_BACKEND!r}; "
                f"choose from {sorted(_BACKENDS)}"
            )
        _instance = _BACKENDS[DECISION_BACKEND]()
    return _instance
