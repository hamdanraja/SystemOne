import sys, types
import decision_backends as db


class Resp:
    def __init__(self, ans): self.ans = ans
    def raise_for_status(self): pass
    def json(self): return {"answers": {db.QUESTION_ID: self.ans}}


def _decide(monkeypatch, ans):
    fake = types.ModuleType("requests"); fake.post = lambda url, json, timeout: Resp(ans)
    monkeypatch.setitem(sys.modules, "requests", fake)
    return db._Unee().decide("Convert 5 km to miles", {"convert_distance": "d", "convert_weight": "w", "NONE": "n"})


def test_per_tool_probabilities_dict(monkeypatch):
    out = _decide(monkeypatch, {"choice": "convert_distance",
                                "probabilities": {"convert_distance": 0.9, "convert_weight": 0.08, "NONE": 0.02}})
    assert out["confidence"] == 0.9 and set(out["probabilities"]) == {"convert_distance", "convert_weight", "NONE"}


def test_per_tool_probabilities_list_of_dicts(monkeypatch):
    out = _decide(monkeypatch, {"choice": "convert_weight", "options": [
        {"key": "convert_distance", "probability": 0.1},
        {"key": "convert_weight", "probability": 0.85},
        {"key": "NONE", "probability": 0.05}]})
    assert out["confidence"] == 0.85 and out["probabilities"]["convert_distance"] == 0.1
