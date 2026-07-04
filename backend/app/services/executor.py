"""Restricted executor for LLM-generated pandas snippets."""

from __future__ import annotations

import json
from typing import Any

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go


SAFE_GLOBALS: dict[str, Any] = {
    "__builtins__": {
        "len": len,
        "range": range,
        "min": min,
        "max": max,
        "sum": sum,
        "abs": abs,
        "round": round,
        "sorted": sorted,
        "list": list,
        "dict": dict,
        "set": set,
        "tuple": tuple,
        "any": any,
        "all": all,
        "enumerate": enumerate,
        "zip": zip,
        "float": float,
        "int": int,
        "str": str,
        "bool": bool,
    },
    "pd": pd,
    "np": np,
    "px": px,
    "go": go,
}


BLOCKED_KEYWORDS = [
    "import ",
    "__import__",
    "open(",
    "eval(",
    "exec(",
    "subprocess",
    "os.",
    "sys.",
    "socket",
]


def run_analysis(code: str, df: pd.DataFrame) -> dict:
    """Run LLM-generated analyze(df) function safely."""

    # Block dangerous code
    for keyword in BLOCKED_KEYWORDS:
        if keyword in code:
            raise ValueError(f"Unsafe keyword detected: {keyword}")

    local_ns: dict[str, Any] = {}

    try:
        exec(code, SAFE_GLOBALS, local_ns)  # noqa: S102

    except Exception as exc:
        return {
            "answer": f"Code execution failed: {exc}",
            "table": None,
            "chart": None,
        }

    fn = local_ns.get("analyze")

    if not callable(fn):
        raise ValueError(
            "Generated code did not define an `analyze(df)` function."
        )

    try:
        raw = fn(df.copy())

    except Exception as exc:
        return {
            "answer": f"Analysis execution failed: {exc}",
            "table": None,
            "chart": None,
        }

    if not isinstance(raw, dict):
        raw = {"answer": str(raw)}

    answer = str(raw.get("answer", "")).strip()

    table = raw.get("table")
    chart = raw.get("chart")

    # Convert dataframe/series to JSON-safe format
    table_payload = None

    if isinstance(table, pd.DataFrame):
        table_payload = json.loads(
            table.head(50).to_json(orient="split")
        )

    elif isinstance(table, pd.Series):
        table_payload = json.loads(
            table.head(50).to_frame().to_json(orient="split")
        )

    # Convert plotly chart to JSON
    chart_payload = None

    if isinstance(chart, go.Figure):
        chart_payload = json.loads(chart.to_json())

    return {
        "answer": answer,
        "table": table_payload,
        "chart": chart_payload,
    }