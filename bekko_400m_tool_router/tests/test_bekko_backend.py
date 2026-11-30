import decision_backends as db


class FakeModel:
    def predict(self, inputs, **kw):
        crit = inputs["decisions"][0]["criteria"]
        assert crit[0]["value"] is None and "description_json" in crit[0]
        return {db.QUESTION_ID: {
            "selected_id": "convert_distance",
            "probabilities": {"convert_distance": 0.7, "convert_weight": 0.1},
        }}


def test_bekko_backend():
    b = db._Bekko.__new__(db._Bekko)
    b.model = FakeModel()
    out = b.decide("Convert 5 km to miles", {"convert_distance": "d", "convert_weight": "w"})
    assert out["choice"] == "convert_distance" and out["confidence"] == 0.7


def test_coerce_probs_shapes():
    keys = ["a", "b"]
    assert db.coerce_probs({"a": 0.3, "b": 0.7}, keys) == {"a": 0.3, "b": 0.7}
    assert db.coerce_probs([0.3, 0.7], keys) == {"a": 0.3, "b": 0.7}
    assert db.coerce_probs([{"id": "a", "probability": 0.3}, {"id": "b", "prob": 0.7}], keys) == {"a": 0.3, "b": 0.7}
    assert db.coerce_probs(None, keys) is None
    assert db.coerce_probs([0.1], keys) is None
