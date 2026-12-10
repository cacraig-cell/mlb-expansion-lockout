"""Provenance labels. Every number reported in tables/figures carries one of these."""
from __future__ import annotations

from typing import Iterable

import pandas as pd

LABELS = ("SOURCED", "ESTIMATED", "ASSUMED")


def check_label(label: str) -> str:
    base = label.split("-")[0].upper()
    if base not in LABELS:
        raise ValueError(f"Invalid provenance label {label!r}; must start with one of {LABELS}")
    return label


def tag(df: pd.DataFrame, label: str, column: str = "label") -> pd.DataFrame:
    """Attach a provenance label column to a table (returns a copy)."""
    check_label(label)
    out = df.copy()
    out[column] = label
    return out


def validate_table(df: pd.DataFrame, column: str = "label") -> None:
    """Raise if a reportable table lacks valid provenance labels."""
    if column not in df.columns:
        raise ValueError(f"table missing provenance column {column!r}")
    bad: Iterable[str] = [v for v in df[column].unique() if v.split("-")[0].upper() not in LABELS]
    if bad:
        raise ValueError(f"invalid labels: {bad}")
