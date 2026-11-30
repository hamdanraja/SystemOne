from decision_backends import coerce_probs, normalize


def test_coerce_shapes():
    assert coerce_probs({"a": 0.3, "b": {"probability": 0.7}}) == {"a": 0.3, "b": 0.7}
    assert coerce_probs([{"key": "a", "probability": 0.3}, {"label": "b", "p": 0.7}]) == {"a": 0.3, "b": 0.7}
    assert coerce_probs([0.3, 0.7], ["a", "b"]) == {"a": 0.3, "b": 0.7}
    assert coerce_probs([0.3, 0.7]) is None
    assert coerce_probs(None) is None


def test_normalize_alternate_keys_and_lists():
    n = normalize({"choice": "a", "option_probabilities": {"a": 0.6, "b": 0.4}})
    assert n["probabilities"] == {"a": 0.6, "b": 0.4} and n["confidence"] == 0.6
    n = normalize({"choice": "b", "probabilities": [0.2, 0.8]}, keys=["a", "b"])
    assert n["confidence"] == 0.8 and n["probabilities"] == {"a": 0.2, "b": 0.8}
