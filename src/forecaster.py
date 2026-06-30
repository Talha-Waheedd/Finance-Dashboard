"""
Simple spending forecast using a moving average.

This is intentionally basic — suitable for a portfolio demo, not financial advice.
"""

from __future__ import annotations

import pandas as pd


def predict_next_month(monthly_df: pd.DataFrame, window: int = 3) -> dict | None:
    """
    Predict next month's spending from the average of recent months.

    Returns predicted value plus a low/high range based on sample std deviation.
  """
    if monthly_df is None or monthly_df.empty:
        return None

    recent = monthly_df["spend"].tail(min(window, len(monthly_df)))
    predicted = float(recent.mean())
    std = float(recent.std(ddof=0)) if len(recent) > 1 else 0.0

    return {
        "predicted": predicted,
        "low": max(0.0, predicted - std),
        "high": predicted + std,
        "std": std,
        "window_used": len(recent),
    }
