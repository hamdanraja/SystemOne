import sys, types
import decision_backends as db


class FakeJS:
    def decide(self, state, questions):
        return {"answers": {db.QUESTION_ID: {
            "choice": "convert_distance | Convert length units.",
            "probabilities": {
                "convert_distance | Convert length units.": 0.8,
                "convert_weight | Convert mass.": 0.1,
            },
        }}}


def test_jev_style_backend(monkeypatch):
    fake = types.ModuleType("jev_style")
    fake.choice = lambda q, labels: {"q": q, "labels": labels}
    monkeypatch.setitem(sys.modules, "jev_style", fake)
    b = db._JevStyle.__new__(db._JevStyle)
    b.js = FakeJS()
    out = b.decide("Convert 5 km to miles", {"convert_distance": "d", "convert_weight": "w"})
    assert out["choice"] == "convert_distance"
    assert out["confidence"] == 0.8
    assert set(out["probabilities"]) == {"convert_distance", "convert_weight"}
