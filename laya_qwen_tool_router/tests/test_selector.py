import laya_selector as ls


class FakeRouter:
    """Returns queued Laya-style answers (labels are 'name | description')."""
    def __init__(self, answers): self.answers = iter(answers)
    def predict(self, state, questions):
        return {"answers": {"selected_tool": next(self.answers)}, "routing": {}}


def use(monkeypatch, *answers):
    router = FakeRouter(answers)          # one router: answers are consumed in order
    monkeypatch.setattr(ls, "get_router", lambda: router)
    monkeypatch.setattr(ls, "get_criteria", lambda: ["convert_distance | d", "convert_weight | w"])


def test_selected_with_probabilities(monkeypatch):
    use(monkeypatch, {"choice": "convert_distance | d",
                      "probabilities": {"convert_distance | d": 0.9, "convert_weight | w": 0.1}})
    r = ls.select_tool("x")
    assert r["status"] == "selected" and r["selected"] == "convert_distance"
    assert r["confidence"] == 0.9
    assert [c["tool"] for c in r["confidences"]] == ["convert_distance", "convert_weight"]


def test_probability_list_uses_label_order(monkeypatch):
    use(monkeypatch, {"choice": "convert_weight | w", "probabilities": [0.2, 0.8]})
    r = ls.select_tool("x")
    assert r["selected"] == "convert_weight" and r["confidence"] == 0.8


def test_abstain_and_prediction_set_go_to_review(monkeypatch):
    use(monkeypatch, {"choice": "convert_distance | d", "abstain": True},
        {"choice": "convert_distance | d", "prediction_set": ["a", "b"]})
    assert ls.select_tool("x")["status"] == "review"
    assert ls.select_tool("x")["status"] == "review"


def test_unknown_choice_goes_to_review(monkeypatch):
    use(monkeypatch, {"choice": "bogus | z"})
    r = ls.select_tool("x")
    assert r["status"] == "review" and "Unknown" in r["reason"]


def test_no_probabilities_keeps_working(monkeypatch):
    use(monkeypatch, {"choice": "convert_distance | d", "confidence": 0.7})
    r = ls.select_tool("x")
    assert r["selected"] == "convert_distance" and r["confidences"] == []
    assert r["answer_keys"] == ["choice", "confidence"]


def test_min_confidence_off_by_default_and_on_when_set(monkeypatch):
    use(monkeypatch, {"choice": "convert_distance | d", "confidence": 0.2})
    assert ls.select_tool("x")["status"] == "selected"          # MIN_CONFIDENCE = 0
    monkeypatch.setattr(ls, "MIN_CONFIDENCE", 0.5)
    use(monkeypatch, {"choice": "convert_distance | d", "confidence": 0.2})
    assert ls.select_tool("x")["status"] == "review"


def test_multi_segment_details(monkeypatch):
    use(monkeypatch,
        {"choice": "convert_distance | d", "probabilities": {"convert_distance | d": 0.85, "convert_weight | w": 0.15}},
        {"choice": "convert_weight | w", "probabilities": {"convert_distance | d": 0.3, "convert_weight | w": 0.7}})
    r = ls.select_tools("Convert 5 km to miles and then convert 20 kg to pounds")
    assert {t["tool"]: t["confidence"] for t in r["tools"]} == {"convert_distance": 0.85, "convert_weight": 0.7}
    d = r["segment_details"]
    assert len(d) == 2 and d[0]["selected"] == "convert_distance"
    assert d[1]["tool_confidences"][0] == {"tool": "convert_weight", "confidence": 0.7}
