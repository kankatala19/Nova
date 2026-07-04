"""Local CSV storage and retrieval."""
from __future__ import annotations

import io
import uuid
from pathlib import Path

import pandas as pd

from app.config import get_settings


def _path_for(dataset_id: str) -> Path:
    return get_settings().upload_dir / f"{dataset_id}.csv"


def save_dataset(filename: str, contents: bytes) -> tuple[str, pd.DataFrame]:
    """Persist uploaded CSV bytes and return (id, dataframe)."""
    try:
        df = pd.read_csv(io.BytesIO(contents))
    except Exception as exc:
        raise ValueError(f"Could not parse CSV ({filename}): {exc}") from exc

    if df.empty:
        raise ValueError("CSV appears to be empty.")

    dataset_id = uuid.uuid4().hex
    df.to_csv(_path_for(dataset_id), index=False)
    return dataset_id, df


def load_dataset(dataset_id: str) -> pd.DataFrame:
    path = _path_for(dataset_id)
    if not path.exists():
        raise FileNotFoundError(f"Dataset {dataset_id} not found. Please upload again.")
    return pd.read_csv(path)
