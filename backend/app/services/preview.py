"""Dataset preview + schema summary helpers."""
from __future__ import annotations

import pandas as pd


def build_preview(df: pd.DataFrame, n: int = 10) -> dict:
    head = df.head(n).fillna("").astype(str)
    return {
        "rows": int(df.shape[0]),
        "cols": int(df.shape[1]),
        "columns": list(df.columns),
        "dtypes": {c: str(t) for c, t in df.dtypes.items()},
        "head": head.to_dict(orient="records"),
    }


def schema_summary(df: pd.DataFrame, sample_rows: int = 5) -> str:
    """Compact textual schema for the LLM prompt."""
    lines = [f"Shape: {df.shape[0]} rows x {df.shape[1]} cols", "Columns:"]
    for col in df.columns:
        sample = df[col].dropna().head(3).tolist()
        lines.append(f"- {col} ({df[col].dtype}) e.g. {sample}")
    lines.append("\nFirst rows:")
    lines.append(df.head(sample_rows).to_csv(index=False))
    return "\n".join(lines)
