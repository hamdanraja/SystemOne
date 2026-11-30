import decision_backends as db


class FakeModel:
    def __init__(self, answer): self.answer = answer
    def system_one(self, state, questions):
        return {"answers": {db.QUESTION_ID: self.answer}}


def _decide(answer):
    b = db._D3Transformers.__new__(db._D3Transformers)
    b.model = FakeModel(answer)
    return b.decide("Convert 5 km to miles", {"convert_distance": "d", "convert_weight": "w", "NONE": "n"})


def test_per_tool_probabilities_dict():
    out = _decide({"choice": "convert_distance",
                   "probabilities": {"convert_distance": 0.9, "convert_weight": 0.08, "NONE": 0.02}})
    assert out["choice"] == "convert_distance" and out["confidence"] == 0.9
    assert set(out["probabilities"]) == {"convert_distance", "convert_weight", "NONE"}


def test_per_tool_probabilities_list_in_option_order():
    out = _decide({"choice": "convert_weight", "probabilities": [0.1, 0.85, 0.05]})
    assert out["probabilities"] == {"convert_distance": 0.1, "convert_weight": 0.85, "NONE": 0.05}
    assert out["confidence"] == 0.85
