import csv

from export_excel import CONF_COL, export_excel, parse_confidences
from openpyxl import load_workbook

CELL = ("[1] Convert 5 km to miles :: convert_distance=0.9; convert_weight=0.08; NONE=0.02 "
        "|| [2] convert 20 kg to pounds :: convert_weight=0.7; convert_distance=0.2; NONE=0.1")


def test_parse_confidences():
    segs = parse_confidences(CELL)
    assert [s[0] for s in segs] == [1, 2]
    assert segs[0][1] == "Convert 5 km to miles"
    assert segs[1][2]["convert_weight"] == 0.7
    assert parse_confidences("[1] x :: no probabilities returned") == [(1, "x", {})]


def test_export_columns(tmp_path):
    base = {"No": "1", "Category": "Multi", "Query": "q", "Expected Tools": "convert_distance, convert_weight",
            "Actual Tools": "convert_distance, convert_weight", "Exact Match": "YES", "Precision": "1.0",
            "Recall": "1.0", "Latency (seconds)": "1.5", "Missing Tools": "NONE", "Extra Tools": "NONE",
            "Unresolved": "", "Actual Result Confidence": "convert_distance=0.9000; convert_weight=0.7000",
            CONF_COL: CELL}
    p = tmp_path / "b.csv"
    with open(p, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(base)); w.writeheader(); w.writerow(base)
    wb = load_workbook(export_excel(str(p)))
    assert wb.sheetnames == ["By Query", "By Segment", "Notes"]
    q, s = wb["By Query"], wb["By Segment"]
    hq = [c.value for c in q[1]]
    assert q.cell(2, hq.index("convert_distance") + 1).value == 0.9      # max over segments
    assert q.cell(2, hq.index("convert_weight") + 1).value == 0.7
    assert s.max_row == 3                                                  # 2 segments + header
    hs = [c.value for c in s[1]]
    assert s.cell(3, hs.index("convert_distance") + 1).value == 0.2        # exact per-segment value
    assert s.cell(2, 6).value == "convert_distance" and s.cell(2, 8).value == "YES"
