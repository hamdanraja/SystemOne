
import time
from typing import Any

from selector import select_tools


def run_query(user_query: str) -> dict[str, Any]:
    """Decision-only pipeline: the configured decision model selects the tools."""

    if not user_query.strip():
        raise ValueError("Please enter a user query.")

    start = time.perf_counter()

    result = select_tools(user_query)

    result["latency_s"] = round(
        time.perf_counter() - start,
        3,
    )

    return result
