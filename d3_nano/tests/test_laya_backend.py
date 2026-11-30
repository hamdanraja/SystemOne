import decision_backends as db


class FakeRouter:
    def __init__(self, answer): self.answer = answer
    def predict(self, state, questions):
        return {"answers": {db.QUESTION_ID: self.answer}}


def _decide(answer):
    b = db._Laya.__new__(db._Laya)
    b.router = FakeRouter(answer)
    return b.decide("q", {"convert_distance": "d", "convert_weight": "w", "NONE": "n"})


def test_laya_labels_are_stripped_to_tool_names():
    out = _decide({
        "choice": "convert_distance | d",
        "probabilities": {"convert_distance | d": 0.9, "convert_weight | w": 0.1},
    })
    assert out["choice"] == "convert_distance"
    assert out["probabilities"] == {"convert_distance": 0.9, "convert_weight": 0.1}
    assert out["confidence"] == 0.9


def test_laya_probability_list_follows_label_order():
    out = _decide({"choice": "convert_weight | w", "probabilities": [0.1, 0.8, 0.1]})
    assert out["probabilities"] == {"convert_distance": 0.1, "convert_weight": 0.8, "NONE": 0.1}
