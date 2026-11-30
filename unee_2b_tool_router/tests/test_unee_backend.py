import sys, types
import decision_backends as db


class FakeResp:
    def raise_for_status(self): pass
    def json(self):
        return {"answers": {db.QUESTION_ID: {
            "choice": "convert_distance", "confidence": 0.9,
            "probabilities": {"convert_distance": 0.9, "convert_weight": 0.05},
        }}}


def test_unee_backend(monkeypatch):
    seen = {}
    def fake_post(url, json, timeout):
        seen["url"], seen["json"] = url, json
        return FakeResp()
    fake = types.ModuleType("requests"); fake.post = fake_post
    monkeypatch.setitem(sys.modules, "requests", fake)
    out = db._Unee().decide("Convert 5 km to miles", {"convert_distance": "d", "NONE": "n"})
    assert seen["url"].endswith("/v1/systemone")
    q = seen["json"]["questions"][db.QUESTION_ID]
    assert q["type"] == "choice" and q["criteria"] == {"convert_distance": "d", "NONE": "n"}
    assert out["choice"] == "convert_distance" and out["confidence"] == 0.9
