"""Turn a benchmark CSV (from evaluate.py) into an Excel file with one column per tool.

    python export_excel.py benchmark_bekko_....csv [output.xlsx]

Sheets:
  By Query    one row per benchmark query; each tool has its own column holding the
              highest probability that tool received in any segment of the query.
  By Segment  one row per query segment; each tool has its own column with the
              exact probability the model gave it for that segment.
  Notes       how to read the sheets.
"""
import csv
import re
import sys

from openpyxl import Workbook
from openpyxl.formatting.rule import CellIsRule, ColorScaleRule, FormulaRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

NONE_KEY = "NONE"
CONF_COL = "Confidence of Each Tool"
BASE_COLS = [
    "No", "Category", "Query", "Expected Tools", "Actual Tools", "Exact Match",
    "Precision", "Recall", "Latency (seconds)", "Missing Tools", "Extra Tools",
    "Unresolved", "Actual Result Confidence",
]

_PART_RE = re.compile(r"^\[(\d+)\] (.*?) :: (.*)$", re.S)

FONT = "Arial"
F_BODY = Font(name=FONT, size=10)
F_BOLD = Font(name=FONT, size=10, bold=True)
F_HEAD = Font(name=FONT, size=10, bold=True, color="FFFFFF")
FILL_HEAD = PatternFill("solid", fgColor="1F3864")
THIN = Side(style="thin", color="D9D9D9")
BORDER = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)
GREEN = PatternFill("solid", bgColor="C6EFCE", fgColor="C6EFCE")
RED = PatternFill("solid", bgColor="FFC7CE", fgColor="FFC7CE")


def parse_confidences(cell):
    """'[1] seg :: tool=0.9; ... || [2] ...' -> [(1, 'seg', {'tool': 0.9, ...}), ...]"""
    out = []
    for part in (cell or "").split(" || "):
        m = _PART_RE.match(part.strip())
        if not m:
            continue
        probs = {}
        for kv in m.group(3).split("; "):
            if "=" not in kv:
                continue
            name, val = kv.rsplit("=", 1)
            try:
                probs[name.strip()] = float(val)
            except ValueError:
                pass  # "n/a" or "no probabilities returned"
        out.append((int(m.group(1)), m.group(2).strip(), probs))
    return out


def _tool_order(names):
    """Registry order when available, then any extra names, NONE last."""
    try:
        from dummy_tools import TOOL_BY_NAME
        registry = list(TOOL_BY_NAME)
    except Exception:
        registry = []
    ordered = [t for t in registry if t in names]
    ordered += sorted(n for n in names if n not in registry and n != NONE_KEY)
    if NONE_KEY in names:
        ordered.append(NONE_KEY)
    return ordered


def _split_tools(text):
    return {t.strip() for t in (text or "").split(",") if t.strip() and t.strip() != "NONE"}


def _head(ws, row, col, text, rotate=False):
    c = ws.cell(row=row, column=col, value=text)
    c.font, c.fill, c.border = F_HEAD, FILL_HEAD, BORDER
    c.alignment = Alignment(horizontal="center", vertical="bottom" if rotate else "center",
                            wrap_text=not rotate, text_rotation=90 if rotate else 0)
    return c


def build_workbook(rows):
    parsed = [parse_confidences(r.get(CONF_COL, "")) for r in rows]
    names = {t for segs in parsed for _, _, p in segs for t in p}
    tools = _tool_order(names)
    if not tools:
        raise ValueError(f"No per-tool probabilities found in the '{CONF_COL}' column.")
    n_t = len(tools)

    wb = Workbook()

    # ------------------------------------------------ By Query
    q = wb.active
    q.title = "By Query"
    t0 = len(BASE_COLS) + 1                       # first tool column
    widths = [5, 10, 48, 34, 34, 10, 9, 8, 11, 20, 18, 24, 40]
    for j, h in enumerate(BASE_COLS, 1):
        _head(q, 1, j, h)
        q.column_dimensions[get_column_letter(j)].width = widths[j - 1]
    for k, t in enumerate(tools):
        _head(q, 1, t0 + k, t, rotate=True)
        q.column_dimensions[get_column_letter(t0 + k)].width = 7.5
    q.row_dimensions[1].height = 165

    for i, (row, segs) in enumerate(zip(rows, parsed), start=2):
        for j, h in enumerate(BASE_COLS, 1):
            v = row.get(h, "")
            if h in ("No",):
                v = int(v)
            elif h in ("Precision", "Recall", "Latency (seconds)"):
                v = float(v) if v not in ("", None) else None
            c = q.cell(row=i, column=j, value=v)
            c.font, c.border = F_BODY, BORDER
            wrap = h in ("Query", "Expected Tools", "Actual Tools", "Missing Tools",
                         "Extra Tools", "Unresolved", "Actual Result Confidence")
            c.alignment = Alignment(vertical="top", wrap_text=wrap,
                                    horizontal="center" if h in ("No", "Exact Match") else None)
            if h in ("Precision", "Recall"):
                c.number_format = "0.00"
            elif h == "Latency (seconds)":
                c.number_format = "#,##0.00"
        for k, t in enumerate(tools):
            vals = [p[t] for _, _, p in segs if t in p]
            c = q.cell(row=i, column=t0 + k, value=max(vals) if vals else None)
            c.font, c.border = F_BODY, BORDER
            c.number_format = "0.0000"
            c.alignment = Alignment(vertical="top", horizontal="center")

    last_q = len(rows) + 1
    first, last = get_column_letter(t0), get_column_letter(t0 + n_t - 1)
    rng = f"{first}2:{last}{last_q}"
    q.conditional_formatting.add(rng, ColorScaleRule(
        start_type="num", start_value=0, start_color="FFFFFF",
        end_type="num", end_value=1, end_color="63BE7B"))
    q.conditional_formatting.add(rng, FormulaRule(
        formula=[f'ISNUMBER(SEARCH(", "&{first}$1&",", ", "&$E2&","))'],
        font=Font(name=FONT, size=10, bold=True)))
    q.conditional_formatting.add(f"F2:F{last_q}", CellIsRule(operator="equal", formula=['"YES"'], fill=GREEN))
    q.conditional_formatting.add(f"F2:F{last_q}", CellIsRule(operator="equal", formula=['"NO"'], fill=RED))
    q.freeze_panes = "D2"
    q.auto_filter.ref = f"A1:{last}{last_q}"

    # ------------------------------------------------ By Segment
    s = wb.create_sheet("By Segment")
    seg_heads = ["No", "Category", "Seg #", "Segment", "Expected Tools (query)",
                 "Top tool", "Top probability", "Top tool in expected set?"]
    seg_w = [5, 10, 6, 48, 34, 28, 11, 13]
    s0 = len(seg_heads) + 1
    for j, h in enumerate(seg_heads, 1):
        _head(s, 1, j, h)
        s.column_dimensions[get_column_letter(j)].width = seg_w[j - 1]
    for k, t in enumerate(tools):
        _head(s, 1, s0 + k, t, rotate=True)
        s.column_dimensions[get_column_letter(s0 + k)].width = 7.5
    s.row_dimensions[1].height = 165

    r = 2
    for row, segs in zip(rows, parsed):
        expected = _split_tools(row.get("Expected Tools"))
        for seg_no, seg_text, probs in segs:
            top = max(probs, key=probs.get) if probs else None
            vals = [int(row["No"]), row["Category"], seg_no, seg_text, row["Expected Tools"],
                    top, probs.get(top) if top else None,
                    ("YES" if top in expected else "NO") if top else None]
            for j, v in enumerate(vals, 1):
                c = s.cell(row=r, column=j, value=v)
                c.font, c.border = F_BODY, BORDER
                c.alignment = Alignment(vertical="top", wrap_text=j in (4, 5),
                                        horizontal="center" if j in (1, 3, 8) else None)
                if j == 7:
                    c.number_format = "0.0000"
            for k, t in enumerate(tools):
                c = s.cell(row=r, column=s0 + k, value=probs.get(t))
                c.font, c.border = F_BODY, BORDER
                c.number_format = "0.0000"
                c.alignment = Alignment(vertical="top", horizontal="center")
            r += 1

    last_s = r - 1
    sf, sl = get_column_letter(s0), get_column_letter(s0 + n_t - 1)
    srng = f"{sf}2:{sl}{last_s}"
    s.conditional_formatting.add(srng, ColorScaleRule(
        start_type="num", start_value=0, start_color="FFFFFF",
        end_type="num", end_value=1, end_color="63BE7B"))
    s.conditional_formatting.add(srng, FormulaRule(
        formula=[f"AND({sf}2<>\"\",{sf}2=MAX(${sf}2:${sl}2))"],
        font=Font(name=FONT, size=10, bold=True)))
    s.conditional_formatting.add(f"H2:H{last_s}", CellIsRule(operator="equal", formula=['"YES"'], fill=GREEN))
    s.conditional_formatting.add(f"H2:H{last_s}", CellIsRule(operator="equal", formula=['"NO"'], fill=RED))
    s.freeze_panes = "E2"
    s.auto_filter.ref = f"A1:{sl}{last_s}"

    # ------------------------------------------------ Notes
    n = wb.create_sheet("Notes")
    n.column_dimensions["A"].width = 120
    lines = [
        ("How to read this workbook", True),
        ("Every tool column holds the probability the decision model gave that tool (0 to 1). "
         "Each segment's probabilities add up to about 1 across all tool columns, including NONE.", False),
        ("By Query: one row per benchmark query. A multi-tool query has one set of probabilities per segment, "
         "so each tool column shows the HIGHEST probability that tool received in any segment of that query "
         "(the same rule the router uses when two segments pick the same tool).", False),
        ("By Query: bold numbers are the tools that were actually selected (listed in 'Actual Tools').", False),
        ("By Segment: one row per segment, with the exact probabilities for that segment. The bold number in "
         "each row is the highest probability, and 'Top tool' is that tool.", False),
        ("'Top tool in expected set?' checks the segment's top tool against the query's expected tools. "
         "It is a quick check only: the query-level Exact Match column is the official result.", False),
        ("Colours: white = 0, green = 1. NONE is the 'no tool fits' option the router adds to every question.", False),
        ("A segment goes to review (not selected) when its top probability is below MIN_CONFIDENCE or the top tool is NONE.", False),
    ]
    for i, (text, bold) in enumerate(lines, 1):
        c = n.cell(row=i, column=1, value=text)
        c.font = Font(name=FONT, size=12 if bold else 10, bold=bold)
        c.alignment = Alignment(wrap_text=True, vertical="top")
    return wb


def export_excel(csv_path, xlsx_path=None):
    with open(csv_path, newline="", encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    if not rows or CONF_COL not in rows[0]:
        raise ValueError(
            f"'{CONF_COL}' column not found in {csv_path}. "
            "Re-run evaluate.py from the updated project to create it."
        )
    xlsx_path = xlsx_path or re.sub(r"\.csv$", "", csv_path) + ".xlsx"
    build_workbook(rows).save(xlsx_path)
    return xlsx_path


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit("usage: python export_excel.py <benchmark.csv> [output.xlsx]")
    print("Saved:", export_excel(*sys.argv[1:3]))
