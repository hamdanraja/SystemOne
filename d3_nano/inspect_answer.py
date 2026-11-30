"""Print the raw answer the decision model returns for one query.

    python inspect_answer.py "Convert 100 kilometers to miles"

Use this if a benchmark shows 'no per-tool probabilities found': it shows exactly
which keys the model returned, so the parser in decision_backends.py can be adjusted.
"""
import json
import sys

from decision_backends import get_backend
from selector import _options

query = " ".join(sys.argv[1:]) or "Convert 100 kilometers to miles"
out = get_backend().decide(query, _options())
print("Raw answer keys :", sorted(out["raw"]) if isinstance(out["raw"], dict) else type(out["raw"]))
print("Parsed choice   :", out["choice"], "| confidence:", out["confidence"])
print("Per-tool probs  :", "found" if out["probabilities"] else "NONE FOUND")
print(json.dumps(out["raw"], indent=2, default=str)[:4000])
