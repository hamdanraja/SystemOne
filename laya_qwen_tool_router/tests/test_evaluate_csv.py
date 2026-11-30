import csv
import os
import tempfile

import evaluate


def _fake_select_tools(query):
    d = {"segment": query, "selected": "convert_distance", "status": "selected",
         "reason": "", "model_choice": "convert_distance", "confidence": 0.9,
         "tool_confidences": [{"tool": "convert_distance", "confidence": 0.9},
                              {"tool": "convert_weight", "confidence": 0.07},
                              {"tool": "calculate_tip", "confidence": 0.03}],
         "answer_keys": []}
    return {"status": "selected", "segments": [query], "unresolved": [], "segment_details": [d],
            "tools": [{"tool": "convert_distance", "confidence": 0.9, "segments": [query],
                       "description": "", "decisions": []}]}


def test_csv_has_one_column_per_tool_and_actual_confidence():
    old_cwd, old_sel, old_cases = os.getcwd(), evaluate.select_tools, evaluate.CASES
    tmp = tempfile.mkdtemp()
    try:
        os.chdir(tmp)
        evaluate.select_tools = _fake_select_tools
        evaluate.CASES = [("Single", "Convert 100 kilometers to miles", {"convert_distance"})]
        evaluate.main()
        name = [f for f in os.listdir(tmp) if f.endswith(".csv")][0]
        with open(name, newline="", encoding="utf-8-sig") as f:
            rows = list(csv.DictReader(f))
    finally:
        os.chdir(old_cwd)
        evaluate.select_tools, evaluate.CASES = old_sel, old_cases
    r = rows[0]
    assert r["Expected Tools"] == "convert_distance" and r["Exact Match"] == "YES"
    assert r["Actual Result Confidence"] == "convert_distance=0.9000"
    assert r["convert_distance"] == "0.9000" and r["convert_weight"] == "0.0700"
    assert r["calculate_tip"] == "0.0300"
    assert r["calculate_percentage"] == ""            # not returned -> blank
    header = list(r)
    assert header.index("Actual Result Confidence") < header.index("convert_distance") < header.index("Confidence of Each Tool")
