import sys, types
import decision_backends as db

A, B = "convert_distance | d", "convert_weight | w"


class FakeJS:
    def __init__(self, ans): self.ans = ans
    def decide(self, state, questions): return {"answers": {db.QUESTION_ID: self.ans}}


def _decide(monkeypatch, ans):
    fake = types.ModuleType("jev_style"); fake.choice = lambda q, labels: {"q": q, "labels": labels}
    monkeypatch.setitem(sys.modules, "jev_style", fake)
    b = db._JevStyle.__new__(db._JevStyle); b.js = FakeJS(ans)
    return b.decide("Convert 5 km to miles", {"convert_distance": "d", "convert_weight": "w"})


def test_probabilities_keyed_by_label_are_mapped_to_tool_names(monkeypatch):
    out = _decide(monkeypatch, {"choice": A, "probabilities": {A: 0.8, B: 0.2}})
    assert out["choice"] == "convert_distance" and out["confidence"] == 0.8
    assert out["probabilities"] == {"convert_distance": 0.8, "convert_weight": 0.2}


def test_probabilities_as_list_in_label_order(monkeypatch):
    out = _decide(monkeypatch, {"choice": B, "probabilities": [0.3, 0.7]})
    assert out["probabilities"] == {"convert_distance": 0.3, "convert_weight": 0.7} and out["confidence"] == 0.7
