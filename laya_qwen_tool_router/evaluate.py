import argparse
import os
import time
import csv
from laya_selector import select_tools
from config import DECISION_BACKEND, DECISION_MODEL


# ==========================================================
# BENCHMARK CASES
# Format: (category, query, expected_tool_names)
# ==========================================================
CASES = [

    # ------------------------------------------------------
    # SINGLE-TOOL QUERIES (10)
    # ------------------------------------------------------

    (
        "Single",
        "Convert 100 kilometers to miles",
        {"convert_distance"},
    ),

    (
        "Single",
        "Convert 35 Celsius to Fahrenheit",
        {"convert_temperature"},
    ),

    (
        "Single",
        "Calculate 15 percent of 2500",
        {"calculate_percentage"},
    ),

    (
        "Single",
        "Calculate compound interest on 10000 at 5 percent for 3 years",
        {"calculate_compound_interest"},
    ),

    (
        "Single",
        "Calculate the age of someone born on 2000-05-15",
        {"calculate_age"},
    ),

    (
        "Single",
        "Count the words in this sentence: Python is a powerful programming language",
        {"count_words"},
    ),

    (
        "Single",
        "Translate hello how are you into French",
        {"translate_text"},
    ),

    (
        "Single",
        "Write a poem about artificial intelligence",
        {"generate_poem"},
    ),

    (
        "Single",
        "Check whether 2032 is a leap year",
        {"check_leap_year"},
    ),

    (
        "Single",
        "Find the weekday of 25 December 2026",
        {"find_weekday"},
    ),


    # ------------------------------------------------------
    # MULTI-TOOL QUERIES (10)
    # ------------------------------------------------------

    (
        "Multi",
        "Calculate the tip on a bill  "
        "and then calculate the percentage of 500 that is 20 percent",
        {"calculate_tip", "calculate_percentage"},
    ),

    (
        "Multi",
        "Convert 5 kilometers to miles and then convert 20 kilograms to pounds",
        {"convert_distance", "convert_weight"},
    ),

    (
        "Multi",
        "Count the words in this text and then detect its language: "
        "Artificial intelligence is transforming technology",
        {"count_words", "detect_language"},
    ),

    (
        "Multi",
        "Extract keywords from this text and then summarize it: "
        "Artificial intelligence is changing the way people work",
        {"extract_keywords", "generate_summary"},
    ),

    (
        "Multi",
        "Find the maximum value in 10, 20, 5, 40 and then find the minimum value "
        "in 10, 20, 5, 40",
        {"find_maximum_value", "find_minimum_value"},
    ),

    (
        "Multi",
        "Calculate the rectangle area with length 12 and width 8 "
        "and also calculate the triangle area with base 10 and height 6",
        {"calculate_rectangle_area", "calculate_triangle_area"},
    ),

    (
        "Multi",
        "Check whether 2028 is a leap year and also find the weekday "
        "of 25 December 2026",
        {"check_leap_year", "find_weekday"},
    ),

    (
        "Multi",
        "Calculate the average of 10, 20, 30 and 40 "
        "and also find the maximum value in 10, 20, 30 and 40",
        {"calculate_average", "find_maximum_value"},
    ),

    (
        "Multi",
        "Validate the email address hamdan@example.com "
        "and then generate five usernames from Hamdan Raja",
        {"validate_email_address", "generate_username"},
    ),

    (
        "Multi",
        "Calculate BMI using height 1.75 meters and weight 70 kilograms "
        "and then convert 70 kilograms to pounds",
        {"calculate_bmi", "convert_weight"},
    ),


    # ------------------------------------------------------
    # COMPLEX QUERIES (10)
    # ------------------------------------------------------

    (
        "Complex",
        "Convert 100 kilometers to miles, then convert 30 Celsius "
        "to Fahrenheit, and also calculate 20 percent of 500",
        {"convert_distance", "convert_temperature", "calculate_percentage"},
    ),

    (
        "Complex",
        "Count the words in this text, then detect its language, "
        "and extract its keywords: Python is used for artificial intelligence",
        {"count_words", "detect_language", "extract_keywords"},
    ),

    (
        "Complex",
        "Calculate compound interest on 50000 at 8 percent for 5 years, "
        "then calculate 10 percent of 50000",
        {"calculate_compound_interest", "calculate_percentage"},
    ),

    (
        "Complex",
        "Find the weekday of 25 December 2026 and also calculate the difference "
        "between 25 December 2026 and 1 January 2027",
        {"find_weekday", "calculate_date_difference"},
    ),

    (
        "Complex",
        "Calculate the area of a circle with radius 7, "
        "then calculate the rectangle area with length 10 and width 5, "
        "and also calculate the triangle area with base 8 and height 4",
        {"calculate_circle_area", "calculate_rectangle_area",
         "calculate_triangle_area"},
    ),

    (
        "Complex",
        "Generate five quiz questions about Python, "
        "then explain recursion at beginner level, "
        "and write a poem about programming",
        {"generate_quiz", "explain_concept", "generate_poem"},
    ),

    (
        "Complex",
        "Calculate the average of 5, 10, 15, 20, 25, "
        "then find the maximum value in the same list, "
        "and also find the minimum value in the same list",
        {"calculate_average", "find_maximum_value", "find_minimum_value"},
    ),

    (
        "Complex",
        "Calculate the age of someone born on 1998-03-15, "
        "find the weekday of 2026-12-25, "
        "and check whether 2028 is a leap year",
        {"calculate_age", "find_weekday", "check_leap_year"},
    ),

   (
        "Complex",
        "Calculate BMI for a person with height 1.80 meters and weight "
        "85 kilograms then convert 85 kilograms to pounds, "
        "and also calculate 15 percent of 850",
        {"calculate_bmi", "convert_weight", "calculate_percentage"},
    ),

    (
        "Complex",
        "Count the words in this text,and summarize it then translate it into French, "
        "and also analyze its sentiment: Artificial intelligence is amazing "
        "and has improved many industries",
        {"count_words", "generate_summary", "translate_text",
         "sentiment_analysis"},
    ),
]


# ==========================================================
# HELPERS
# ==========================================================

def format_tools(tool_names):
    if not tool_names:
        return "NONE"

    return ", ".join(sorted(tool_names))


def calculate_metrics(expected, actual):

    tp = len(expected & actual)
    fp = len(actual - expected)
    fn = len(expected - actual)

    precision = tp / (tp + fp) if (tp + fp) else 0
    recall = tp / (tp + fn) if (tp + fn) else 0

    exact_match = expected == actual

    return exact_match, precision, recall, tp, fp, fn


def fmt_pct(value):
    return "n/a" if value is None else f"{value:.1%}"


def fmt_num(value):
    return "n/a" if value is None else f"{value:.4f}"


def selected_confidence_text(tools):
    """CSV text: confidence of each tool that was actually selected."""
    if not tools:
        return "NONE"

    return "; ".join(
        f"{t['tool']}={fmt_num(t.get('confidence'))}"
        for t in sorted(tools, key=lambda t: t["tool"])
    )


def per_tool_confidences(details):
    """{tool: highest probability it got in any segment of the query}."""
    best = {}
    for d in details or []:
        for x in d.get("tool_confidences") or []:
            if x["tool"] not in best or x["confidence"] > best[x["tool"]]:
                best[x["tool"]] = x["confidence"]
    return best


def tool_column_order(names):
    """Registry order, then any extra names, NONE last."""
    from dummy_tools import TOOL_BY_NAME
    ordered = [t for t in TOOL_BY_NAME if t in names]
    ordered += sorted(n for n in names if n not in TOOL_BY_NAME and n != "NONE")
    if "NONE" in names:
        ordered.append("NONE")
    return ordered


def all_confidences_text(details):
    """CSV text: confidence of every tool, per query segment, highest first."""
    if not details:
        return "NONE"

    parts = []

    for k, d in enumerate(details, start=1):

        ranked = d.get("tool_confidences") or []

        body = (
            "; ".join(
                f"{x['tool']}={fmt_num(x['confidence'])}" for x in ranked
            )
            or "no probabilities returned"
        )

        parts.append(f"[{k}] {d['segment']} :: {body}")

    return " || ".join(parts)


def print_tool_confidences(details, top=0):
    """Console table: every tool's confidence for every query segment."""
    for k, d in enumerate(details, start=1):

        print(f"Tool confidences, segment {k}: {d['segment']}")

        ranked = d.get("tool_confidences") or []

        if not ranked:
            keys = ", ".join(d.get("answer_keys") or []) or "none"
            print(
                "   (no per-tool probabilities found in the model's answer; "
                f"answer keys: {keys})"
            )
            continue

        shown = ranked[:top] if top else ranked

        for rank, x in enumerate(shown, start=1):

            if x["tool"] == d.get("selected"):
                mark = "  <-- selected"
            elif x["tool"] == d.get("model_choice"):
                mark = f"  <-- model choice, not selected ({d.get('reason')})"
            else:
                mark = ""

            print(
                f"   {rank:>2}. {x['tool']:<32} "
                f"{x['confidence']:>7.2%}{mark}"
            )

        if top and len(ranked) > top:
            print(
                f"   ... {len(ranked) - top} more tools "
                f"(run with --top 0 to show all)"
            )


# ==========================================================
# MAIN BENCHMARK
# ==========================================================

def main(top=0):

    total_exact = 0

    total_tp = 0
    total_fp = 0
    total_fn = 0

    category_stats = {}

    warm_times = []

    conf_exact = []
    conf_other = []

    rows = []
    conf_by_row = []

    print("=" * 100)
    print(f"TOOL SELECTION BENCHMARK ({DECISION_BACKEND}: {DECISION_MODEL})")
    print("=" * 100)

    for i, (category, query, expected) in enumerate(CASES, start=1):

        start = time.perf_counter()

        result = select_tools(query)

        elapsed = time.perf_counter() - start

        actual = {
            tool["tool"]
            for tool in result.get("tools", [])
        }

        exact, precision, recall, tp, fp, fn = calculate_metrics(
            expected,
            actual,
        )

        tools = result.get("tools", [])
        details = result.get("segment_details", [])

        selected_confs = [
            t["confidence"] for t in tools
            if t.get("confidence") is not None
        ]

        (conf_exact if exact else conf_other).extend(selected_confs)

        if exact:
            total_exact += 1

        total_tp += tp
        total_fp += fp
        total_fn += fn

        if i > 1:
            warm_times.append(elapsed)

        if category not in category_stats:

            category_stats[category] = {
                "total": 0,
                "correct": 0,
            }

        category_stats[category]["total"] += 1

        if exact:
            category_stats[category]["correct"] += 1

        status = "PASS" if exact else "FAIL"

        print(f"\n[{i}/{len(CASES)}] {status} | {category}")
        print(f"Query          : {query}")
        print(f"Expected       : {format_tools(expected)}")
        print(f"Actual         : {format_tools(actual)}")
        print(f"Exact match    : {'YES' if exact else 'NO'}")
        print(f"Precision      : {precision:.1%}")
        print(f"Recall         : {recall:.1%}")
        print(f"Time           : {elapsed:.3f} seconds")

        print(
            "Confidence     : "
            + (
                ", ".join(
                    f"{t['tool']} = {fmt_pct(t.get('confidence'))}"
                    for t in sorted(tools, key=lambda t: t["tool"])
                )
                or "NONE"
            )
        )

        print_tool_confidences(details, top)

        if not exact:

            print(f"Missing        : {format_tools(expected - actual)}")
            print(f"Extra           : {format_tools(actual - expected)}")

        unresolved = result.get("unresolved", [])

        if unresolved:

            print("Unresolved     :")

            for item in unresolved:

                print(
                    f"                 {item.get('segment')} "
                    f"| {item.get('reason')}"
                )

        conf_by_row.append(per_tool_confidences(details))

        rows.append({
            "No": i,
            "Category": category,
            "Query": query,
            "Expected Tools": format_tools(expected),
            "Actual Tools": format_tools(actual),
            "Exact Match": "YES" if exact else "NO",
            "Precision": round(precision, 4),
            "Recall": round(recall, 4),
            "Latency (seconds)": round(elapsed, 4),
            "Missing Tools": format_tools(expected - actual),
            "Extra Tools": format_tools(actual - expected),
            "Unresolved": " | ".join(
                item.get("segment", "")
                for item in unresolved
            ),
            "Actual Result Confidence": selected_confidence_text(tools),
            "Confidence of Each Tool": all_confidences_text(details),
        })


    # ======================================================
    # SUMMARY
    # ======================================================

    total = len(CASES)

    overall_precision = (
        total_tp / (total_tp + total_fp)
        if total_tp + total_fp
        else 0
    )

    overall_recall = (
        total_tp / (total_tp + total_fn)
        if total_tp + total_fn
        else 0
    )

    print("\n")
    print("=" * 100)
    print("BENCHMARK SUMMARY")
    print("=" * 100)

    print(
        f"Exact-match accuracy : {total_exact}/{total} "
        f"= {total_exact / total:.1%}"
    )

    print(f"Precision            : {overall_precision:.1%}")
    print(f"Recall               : {overall_recall:.1%}")

    if warm_times:

        print(
            f"Warm average latency : "
            f"{sum(warm_times) / len(warm_times):.3f} seconds"
        )

    if conf_exact:

        print(
            f"Avg confidence       : {sum(conf_exact) / len(conf_exact):.1%} "
            f"(selected tools in exact-match queries)"
        )

    if conf_other:

        print(
            f"Avg confidence       : {sum(conf_other) / len(conf_other):.1%} "
            f"(selected tools in queries that missed)"
        )

    print("\nCATEGORY RESULTS")

    for category, stats in category_stats.items():

        accuracy = stats["correct"] / stats["total"]

        print(
            f"{category:10} : "
            f"{stats['correct']}/{stats['total']} "
            f"= {accuracy:.1%}"
        )


    # ======================================================
    # EXPORT RESULTS TO CSV
    # ======================================================

    # One column per tool right after "Actual Result Confidence", then the
    # packed text column (kept: export_excel.py reads it for the By Segment sheet).
    from dummy_tools import TOOL_BY_NAME
    tool_cols = tool_column_order(
        set(TOOL_BY_NAME) | {t for c in conf_by_row for t in c}
    )   # all registry tools always get a column, even if blank
    new_rows = []
    for row, conf in zip(rows, conf_by_row):
        packed = row.pop("Confidence of Each Tool")
        new = dict(row)
        for t in tool_cols:
            new[t] = f"{conf[t]:.4f}" if t in conf else ""
        new["Confidence of Each Tool"] = packed
        new_rows.append(new)
    rows = new_rows

    output_file = f"benchmark_{DECISION_BACKEND}_{DECISION_MODEL.replace('/', '_')}.csv"

    with open(
        output_file,
        "w",
        newline="",
        encoding="utf-8-sig",  # opens correctly in Excel
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=rows[0].keys(),
        )

        writer.writeheader()
        writer.writerows(rows)

    print(f"\nDetailed results saved to: {output_file}")

    # Excel copy with one column per tool (needs: pip install openpyxl)
    try:
        from export_excel import export_excel

        print(f"Excel with one column per tool saved to: {export_excel(output_file)}")

    except Exception as exc:
        print(f"(Excel export skipped: {exc})")


if __name__ == "__main__":

    parser = argparse.ArgumentParser(
        description="Run the tool-selection benchmark."
    )

    parser.add_argument(
        "--top",
        type=int,
        default=int(os.getenv("EVAL_TOP", "0")),
        help="Console only: show the top N tool confidences per segment "
             "(0 = show all tools; can also be set with the EVAL_TOP "
             "environment variable). The CSV always contains every tool.",
    )

    main(parser.parse_args().top)