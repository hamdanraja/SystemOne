"""Print the raw answer Laya returns for one query.

    python inspect_answer.py "Convert 100 kilometers to miles"

Use this if a benchmark shows 'no per-tool probabilities found': it shows exactly
which keys Laya returned, so the parser in probs.py can be adjusted.
"""
import json
import sys

from laya_selector import get_criteria, get_router
from probs import normalize

query = " ".join(sys.argv[1:]) or "Convert 100 kilometers to miles"
criteria = get_criteria()
result = get_router().predict(query, {"selected_tool": {
    "type": "choice",
    "instructions": "Choose the single most appropriate tool for the request.",
    "criteria": criteria,
}})
answer = result.get("answers", {}).get("selected_tool", {})
parsed = normalize(answer, keys=criteria)
print("Raw answer keys :", sorted(answer) if isinstance(answer, dict) else type(answer))
print("Parsed choice   :", parsed["choice"], "| confidence:", parsed["confidence"])
print("Per-tool probs  :", "found" if parsed["probabilities"] else "NONE FOUND")
print(json.dumps(answer, indent=2, default=str)[:4000])
