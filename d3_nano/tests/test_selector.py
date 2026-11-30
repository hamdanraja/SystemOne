import selector
from decision_backends import normalize


class Fake:
    def __init__(self, out): self.out = out
    def decide(self, state, options): return self.out


def run(monkeypatch, out, q="x"):
    monkeypatch.setattr(selector, "get_backend", lambda: Fake(out))
    return selector.select_tool(q)


def test_selected(monkeypatch):
    r = run(monkeypatch, normalize({"choice": "convert_distance", "confidence": 0.93}))
    assert r["status"] == "selected" and r["selected"] == "convert_distance"


def test_probs_argmax():
    n = normalize({"probabilities": {"a": 0.2, "b": 0.8}})
    assert n["choice"] == "b" and n["confidence"] == 0.8


def test_none_and_low_conf_and_unknown(monkeypatch):
    assert run(monkeypatch, normalize({"choice": "NONE", "confidence": 0.9}))["status"] == "review"
    assert run(monkeypatch, normalize({"choice": "convert_distance", "confidence": 0.2}))["status"] == "review"
    assert run(monkeypatch, normalize({"choice": "bogus", "confidence": 0.9}))["status"] == "review"


def test_split_multi(monkeypatch):
    outs = iter(["convert_distance", "convert_weight"])
    monkeypatch.setattr(selector, "get_backend",
        lambda: Fake(normalize({"choice": next(outs), "confidence": 0.9})))
    r = selector.select_tools("Convert 5 km to miles and then convert 20 kg to pounds")
    assert {t["tool"] for t in r["tools"]} == {"convert_distance", "convert_weight"}


def test_confidence_details_per_segment(monkeypatch):
    answers = iter([
        {"choice": "convert_distance",
         "probabilities": {"convert_weight": 0.1, "convert_distance": 0.85, "NONE": 0.05}},
        {"choice": "convert_weight",
         "probabilities": {"convert_weight": 0.7, "convert_distance": 0.2, "NONE": 0.1}},
    ])
    monkeypatch.setattr(selector, "get_backend",
                        lambda: Fake(normalize(next(answers))))
    r = selector.select_tools("Convert 5 km to miles and then convert 20 kg to pounds")

    d = r["segment_details"]
    assert len(d) == 2
    assert d[0]["selected"] == "convert_distance" and d[0]["confidence"] == 0.85
    # every tool listed, highest first
    assert [x["tool"] for x in d[0]["tool_confidences"]] == [
        "convert_distance", "convert_weight", "NONE"]
    assert d[0]["tool_confidences"][0]["confidence"] == 0.85
    assert d[1]["selected"] == "convert_weight"
    # existing output is unchanged
    assert {t["tool"]: t["confidence"] for t in r["tools"]} == {
        "convert_distance": 0.85, "convert_weight": 0.7}


def test_review_keeps_confidences(monkeypatch):
    out = normalize({"choice": "convert_distance",
                     "probabilities": {"convert_distance": 0.2, "convert_weight": 0.1}})
    r = run(monkeypatch, out)
    assert r["status"] == "review" and r["confidences"][0]["tool"] == "convert_distance"
