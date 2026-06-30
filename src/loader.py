"""
CSV loading and column normalization.

Keeps Streamlit out of this module so parsing logic can be tested independently.
"""

from __future__ import annotations

from pathlib import Path
from typing import BinaryIO

import pandas as pd

# Resolve sample path relative to project root (works locally and on Streamlit Cloud)
SAMPLE_PATH = Path(__file__).parent.parent / "data" / "sample_transactions.csv"

MAX_FILE_SIZE_MB = 10

COLUMN_ALIASES = {
    "date": ["date", "transaction date", "posted date", "trans date", "datetime"],
    "description": [
        "description",
        "memo",
        "narrative",
        "details",
        "payee",
        "merchant",
    ],
    "amount": ["amount", "transaction amount", "value"],
}


class LoaderError(Exception):
    """Raised when a CSV cannot be parsed into the expected shape."""


def _normalize_columns(df: pd.DataFrame) -> pd.DataFrame:
    """Lowercase and strip column names for consistent alias matching."""
    out = df.copy()
    out.columns = [str(c).strip().lower() for c in out.columns]
    return out


def _find_column(columns: list[str], aliases: list[str]) -> str | None:
    for alias in aliases:
        if alias in columns:
            return alias
    return None


def detect_columns(df: pd.DataFrame) -> pd.DataFrame:
    """
    Map varied bank-export headers to date, description, and amount.

    Supports separate debit/credit columns when a single amount column is absent.
    """
    if df.empty:
        raise LoaderError("The uploaded file is empty.")

    normalized = _normalize_columns(df)
    columns = list(normalized.columns)

    date_col = _find_column(columns, COLUMN_ALIASES["date"])
    desc_col = _find_column(columns, COLUMN_ALIASES["description"])
    amount_col = _find_column(columns, COLUMN_ALIASES["amount"])

    if date_col is None:
        raise LoaderError(
            "Could not find a date column. Expected headers like: "
            "date, transaction date, posted date."
        )

    if amount_col is None:
        debit_col = _find_column(columns, ["debit"])
        credit_col = _find_column(columns, ["credit"])
        if debit_col and credit_col:
            normalized["amount"] = normalized[credit_col].fillna(0) - normalized[
                debit_col
            ].fillna(0)
            amount_col = "amount"
        elif debit_col:
            # Expenses only in debit column — treat debits as negative amounts
            normalized["amount"] = -normalized[debit_col].fillna(0)
            amount_col = "amount"
        elif credit_col:
            normalized["amount"] = normalized[credit_col].fillna(0)
            amount_col = "amount"
        else:
            raise LoaderError(
                "Could not find an amount column. Expected headers like: "
                "amount, debit/credit, or transaction amount."
            )

    if desc_col is None:
        # Description is helpful but not required for totals
        normalized["description"] = "Unknown transaction"
        desc_col = "description"

    result = pd.DataFrame(
        {
            "date": pd.to_datetime(normalized[date_col], errors="coerce"),
            "description": normalized[desc_col].astype(str).str.strip(),
            "amount": pd.to_numeric(normalized[amount_col], errors="coerce"),
        }
    )

    result = result.dropna(subset=["date", "amount"])
    if result.empty:
        raise LoaderError(
            "No valid transactions found. Check your file format and column values."
        )

    return result.reset_index(drop=True)


def load_csv(source: BinaryIO | Path | str) -> pd.DataFrame:
    """Read a CSV file-like object or path and return a standardized DataFrame."""
    try:
        raw = pd.read_csv(source)
    except pd.errors.EmptyDataError as exc:
        raise LoaderError("The uploaded file is empty.") from exc
    except Exception as exc:
        raise LoaderError(f"Could not read CSV file: {exc}") from exc

    return detect_columns(raw)


def load_sample() -> pd.DataFrame:
    """Load bundled demo transactions so the app works without an upload."""
    if not SAMPLE_PATH.exists():
        raise LoaderError(f"Sample data not found at {SAMPLE_PATH}")
    return load_csv(SAMPLE_PATH)
