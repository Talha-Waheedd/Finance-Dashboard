"""Tests for moving-average spending forecast."""

import pandas as pd
import pytest

from src.forecaster import predict_next_month


def test_predict_next_month_basic():
    monthly = pd.DataFrame(
        {"month": pd.date_range("2025-01-01", periods=4, freq="MS"), "spend": [100, 200, 300, 400]}
    )
    result = predict_next_month(monthly, window=3)
    assert result is not None
    assert result["predicted"] == pytest.approx(300.0)
    assert result["window_used"] == 3


def test_predict_empty_returns_none():
    monthly = pd.DataFrame(columns=["month", "spend"])
    assert predict_next_month(monthly) is None


def test_predict_single_month():
    monthly = pd.DataFrame({"month": [pd.Timestamp("2025-01-01")], "spend": [500.0]})
    result = predict_next_month(monthly)
    assert result["predicted"] == 500.0
    assert result["std"] == 0.0
    assert result["window_used"] == 1
