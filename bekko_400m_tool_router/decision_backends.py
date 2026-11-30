from typing import Any

from config import (
    DECISION_BACKEND, DECISION_DEVICE, DECISION_MODEL, DECISION_URL,
)

QUESTION_ID = "selected_tool"

INSTRUCTIONS = (
    "Choose the single tool whose described purpose directly matches the "
    "user's request. If no tool fits, choose NONE."
)


def normalize(answer: dict[str, Any]) -> dict[str, Any]:
    """Tolerant parser: model cards name these keys slightly differently."""
    answer = answer or {}

    probs = next(
        (answer[k] for k in ("probabilities", "probs", "scores", "distribution")
         if isinstance(answer.get(k), dict)),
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
        return normalize(result["answers"][QUESTION_ID])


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
        return normalize(resp.json()["answers"][QUESTION_ID])


def coerce_probs(probs: Any, keys: list[str]) -> dict[str, float] | None:
    """Turn whatever a model returns for per-option probabilities into {name: float}."""
    if probs is None:
        return None
    if isinstance(probs, dict):
        return {str(k): float(v) for k, v in probs.items()}
    if isinstance(probs, (list, tuple)) and probs:
        if all(isinstance(x, (int, float)) for x in probs) and len(probs) == len(keys):
            return {k: float(p) for k, p in zip(keys, probs)}
        if all(isinstance(x, dict) for x in probs):
            out = {}
            for x in probs:
                k = x.get("id", x.get("key", x.get("choice")))
                v = x.get("probability", x.get("prob", x.get("score")))
                if k is not None and v is not None:
                    out[str(k)] = float(v)
            return out or None
    return None


class _Bekko:
    """hotchpotch/bekko-system-one-v0-* (English encoder, runs in-process)."""

    def __init__(self):
        import torch
        from transformers.dynamic_module_utils import get_class_from_dynamic_module
        device = DECISION_DEVICE or ("cuda" if torch.cuda.is_available() else "cpu")
        Model = get_class_from_dynamic_module(
            "inference_v0.BekkoSentenceTransformer", DECISION_MODEL,
        )
        self.model = Model(DECISION_MODEL, trust_remote_code=True, device=device)

    def decide(self, state: str, options: dict[str, str]) -> dict[str, Any]:
        import json
        inputs = {
            "state_json": json.dumps({"message": state}),
            "decisions": [{
                "id": QUESTION_ID,
                "kind": "judgment",
                "type": "choice",
                "instructions_json": json.dumps(INSTRUCTIONS),
                "system_prompt": "",
                "criteria": [
                    {"id": k, "description_json": json.dumps(v), "value": None}
                    for k, v in options.items()
                ],
                "documents": [],
                "scoring": None,
            }],
        }
        result = self.model.predict(inputs, show_progress_bar=False)
        r = result[QUESTION_ID]
        probs = coerce_probs(
            r.get("probabilities", r.get("probs", r.get("scores"))), list(options),
        )
        return normalize({"choice": r.get("selected_id"), "probabilities": probs})


_BACKENDS = {
    "d3_transformers": _D3Transformers,
    "systemone_http": _SystemOneHTTP,
    "bekko": _Bekko,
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
