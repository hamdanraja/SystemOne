import pandas as pd
import streamlit as st

from dummy_tools import TOOLS, get_tool_descriptions
from orchestrator import run_query
from config import DECISION_MODEL, DECISION_BACKEND


st.set_page_config(
    page_title="Laya Tool Router",
    page_icon="🧭",
    layout="wide",
)

st.title("Laya Tool Router")

st.caption(
    "Laya decision model selects tools for requests. "
    "Decision-only mode: no LLM response generation and no tool execution."
)


# --------------------------------------------------
# Sidebar
# --------------------------------------------------

with st.sidebar:

    st.header("Configuration")

    st.write(f"**Decision model:** {DECISION_MODEL} ({DECISION_BACKEND})")
    st.write(f"**Registered tools:** {len(TOOLS)}")
    st.write("**Execution:** Disabled")
    st.write("**LLM response generation:** Disabled")

    with st.expander("View registered tools"):

        for item in get_tool_descriptions():

            st.markdown(
                f"- **{item['name']}** — {item['description']}"
            )


# --------------------------------------------------
# Example queries
# --------------------------------------------------

examples = [
    "Convert 100 kilometers to miles.",
    "Calculate the compound interest on 10000 at 5 percent for 3 years.",
    "Translate hello how are you into French.",
    "Write a poem about artificial intelligence.",
    "Find the average of 12, 15, 18, 22 and 30.",
    "Calculate the area of a circle with radius 7.",
    "Check whether 2032 is a leap year.",
    "Count the words in this sentence and detect its language.",
    "Calculate my BMI using height 1.75 meters and weight 70 kilograms.",
    "Find the weekday of 25 December 2026 and calculate the difference between "
    "25 December 2026 and 1 January 2027.",
    "Calculate a 15 percent tip on a 2500 bill and generate a random number "
    "between 1 and 100.",
    "Extract keywords from this text and summarize it.",
    "Generate 5 quiz questions about Python and explain recursion at beginner level.",
    "Find the largest and smallest numbers in 10, 5, 20, 3, 40.",
    "Calculate the rectangle area with length 12 and width 8, "
    "then calculate the triangle area with base 10 and height 6.",
]


with st.expander("Try an example"):

    for i, example in enumerate(examples):

        if st.button(
            example,
            key=f"example_{i}",
            use_container_width=True,
        ):

            st.session_state["query"] = example


# --------------------------------------------------
# Query input
# --------------------------------------------------

query = st.text_area(
    "Enter your request",
    key="query",
    height=110,
)


# --------------------------------------------------
# Run
# --------------------------------------------------

if st.button(
    "Run",
    type="primary",
    use_container_width=True,
    disabled=not query.strip(),
):

    with st.spinner("Laya is deciding..."):

        try:

            st.session_state["last_result"] = run_query(query)

        except Exception as exc:

            st.session_state.pop("last_result", None)

            st.error(f"Pipeline error: {exc}")


# --------------------------------------------------
# Display results
# --------------------------------------------------

result = st.session_state.get("last_result")


if result:

    st.divider()

    if result["status"] == "selected":

        st.success(
            f"Laya selected {len(result['tools'])} tool(s)"
        )

    else:

        st.warning(
            "Laya could not confidently select a tool."
        )


    # --------------------------------------------------
    # Selected tools
    # --------------------------------------------------

    for n, tool in enumerate(result["tools"], start=1):

        confidence = tool["confidence"]

        conf_text = (
            f"{confidence:.0%}"
            if confidence is not None
            else "n/a"
        )

        st.markdown(
            f"### {n}. `{tool['tool']}` "
            f"(confidence {conf_text})"
        )

        st.caption(tool["description"])

        st.markdown("**Selected for:**")

        for segment in tool["segments"]:

            st.write(f"→ {segment}")


        with st.expander(
            f"Decision details: {tool['tool']}"
        ):

            st.json(tool["decisions"])


    # --------------------------------------------------
    # Confidence of every tool, per request segment
    # --------------------------------------------------

    details = result.get("segment_details", [])

    if details:

        st.divider()

        st.subheader("Confidence of each tool")

        for k, d in enumerate(details, start=1):

            if d["selected"]:
                outcome = f"`{d['selected']}` ({d['confidence']:.1%})" \
                    if d["confidence"] is not None else f"`{d['selected']}`"
            else:
                outcome = "not selected"

            with st.expander(
                f"{k}. {d['segment']} → {outcome}",
                expanded=(k == 1),
            ):

                ranked = d["tool_confidences"]

                if not ranked:

                    st.info("The model returned no per-tool probabilities.")

                    continue

                table = pd.DataFrame([
                    {
                        "Tool": x["tool"],
                        "Confidence": x["confidence"] * 100,
                        "Selected": "✓" if x["tool"] == d["selected"] else "",
                    }
                    for x in ranked
                ])

                st.dataframe(
                    table,
                    hide_index=True,
                    use_container_width=True,
                    column_config={
                        "Confidence": st.column_config.ProgressColumn(
                            "Confidence",
                            format="%.1f%%",
                            min_value=0,
                            max_value=100,
                        ),
                    },
                )

                if not d["selected"]:

                    st.caption(d["reason"])


    # --------------------------------------------------
    # Unresolved requests
    # --------------------------------------------------

    if result["unresolved"]:

        st.divider()

        st.subheader("Unresolved requests")

        for item in result["unresolved"]:

            st.warning(
                f"{item['segment']} — {item['reason']}"
            )


    # --------------------------------------------------
    # Metrics
    # --------------------------------------------------

    st.divider()

    c1, c2, c3 = st.columns(3)

    c1.metric(
        "Sub-requests",
        len(result["segments"]),
    )

    c2.metric(
        "Selected tools",
        len(result["tools"]),
    )

    c3.metric(
        "Decision time (s)",
        result["latency_s"],
    )


    # --------------------------------------------------
    # Request breakdown
    # --------------------------------------------------

    with st.expander("Request breakdown"):

        for i, segment in enumerate(
            result["segments"],
            start=1,
        ):

            st.write(f"{i}. {segment}")


    # --------------------------------------------------
    # Raw result
    # --------------------------------------------------

    with st.expander("Raw result"):

        st.json(result)