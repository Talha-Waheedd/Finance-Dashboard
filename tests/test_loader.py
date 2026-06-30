"""Tests for CSV loading and column detection."""

from pathlib import Path

import pandas as pd
import pytest

from src.loader import LoaderError, detect_columns, load_csv

FIXTURES = Path(__file__).parent / "fixtures"


def test_load_valid_bank_csv():
    df = load_csv(FIXTURES / "valid_bank.csv")
    assert list(df.columns) == ["date", "description", "amount"]
    assert len(df) == 8
    assert df["amount"].iloc[0] == pytest.approx(-45.99)


def test_load_alternate_headers_debit_credit():
    df = load_csv(FIXTURES / "alternate_headers.csv")
    assert len(df) == 3
    assert df.loc[df["description"].str.contains("PAYROLL"), "amount"].iloc[0] == 3000.0
    assert df.loc[df["description"].str.contains("GROCERY"), "amount"].iloc[0] == -55.2


def test_missing_columns_raises():
    raw = pd.read_csv(FIXTURES / "missing_columns.csv")
    with pytest.raises(LoaderError, match="date column"):
        detect_columns(raw)


def test_empty_csv_raises():
    with pytest.raises(LoaderError):
        load_csv(FIXTURES / "empty.csv")


def test_special_characters_utf8():
    df = load_csv(FIXTURES / "special_chars.csv")
    assert len(df) == 2
    assert "Café" in df["description"].iloc[0]


def test_load_sample_data():
    from src.loader import load_sample

    df = load_sample()
    assert len(df) > 50
    assert "date" in df.columns
