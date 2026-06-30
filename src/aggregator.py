"""
Monthly and category-level spending aggregations.

Spending metrics use expenses only (negative amounts) unless noted otherwise.
"""

from __future__ import annotations

import pandas as pd


def add_month_column(df: pd.DataFrame) -> pd.DataFrame:
    """Normalize dates to the first day of each month for grouping."""
    result = df.copy()
    result["month"] = result["date"].dt.to_period("M").dt.to_timestamp()
    return result


def expenses_only(df: pd.DataFrame) -> pd.DataFrame:
    """Filter to spending rows and add a positive spend column."""
    out = df[df["amount"] < 0].copy()
    out["spend"] = out["amount"].abs()
    return out


def monthly_spending(df: pd.DataFrame) -> pd.DataFrame:
    """Total spending per calendar month."""
    expenses = expenses_only(df)
    if expenses.empty:
        return pd.DataFrame(columns=["month", "spend"])

    expenses = add_month_column(expenses)
    monthly = (
        expenses.groupby("month", as_index=False)["spend"]
        .sum()
        .sort_values("month")
    )
    return monthly


def monthly_spending_last_n(monthly_df: pd.DataFrame, n: int = 12) -> pd.DataFrame:
    """Restrict monthly totals to the most recent n months for charts."""
    if monthly_df.empty:
        return monthly_df
    return monthly_df.tail(n).reset_index(drop=True)


def category_totals(df: pd.DataFrame) -> pd.Series:
    """Sum spending by category, descending."""
    expenses = expenses_only(df)
    if expenses.empty or "category" not in expenses.columns:
        return pd.Series(dtype=float)

    return expenses.groupby("category")["spend"].sum().sort_values(ascending=False)


def cumulative_trend(monthly_df: pd.DataFrame) -> pd.DataFrame:
    """Running total of monthly spending over time."""
    if monthly_df.empty:
        return pd.DataFrame(columns=["month", "spend", "cumulative"])

    trend = monthly_df.sort_values("month").copy()
    trend["cumulative"] = trend["spend"].cumsum()
    return trend


def summary_metrics(df: pd.DataFrame, monthly_df: pd.DataFrame) -> dict:
    """Headline numbers for metric cards and PDF export."""
    expenses = expenses_only(df)
    total_spend = float(expenses["spend"].sum()) if not expenses.empty else 0.0
    n_months = max(len(monthly_df), 1) if not monthly_df.empty else 1
    avg_monthly = float(monthly_df["spend"].mean()) if not monthly_df.empty else 0.0

    income_df = df[df["amount"] > 0]
    total_income = float(income_df["amount"].sum()) if not income_df.empty else 0.0

    return {
        "total_spend": total_spend,
        "avg_monthly": avg_monthly,
        "total_income": total_income,
        "transaction_count": len(df),
        "expense_count": len(expenses),
        "month_count": n_months if not monthly_df.empty else 0,
    }


def top_categories(df: pd.DataFrame, n: int = 5) -> list[dict]:
    """Top n spending categories with amount and percentage of total."""
    totals = category_totals(df)
    if totals.empty:
        return []

    total = float(totals.sum())
    rows = []
    for category, spend in totals.head(n).items():
        pct = (spend / total * 100) if total > 0 else 0.0
        rows.append({"category": category, "spend": float(spend), "pct": pct})
    return rows


def filter_by_date_range(
    df: pd.DataFrame, start_date, end_date
) -> pd.DataFrame:
    """Apply inclusive date filter from sidebar widgets."""
    mask = (df["date"].dt.date >= start_date) & (df["date"].dt.date <= end_date)
    return df.loc[mask].copy()


def filter_by_categories(df: pd.DataFrame, categories: list[str]) -> pd.DataFrame:
    """Keep only rows in the selected category list."""
    if not categories or "category" not in df.columns:
        return df
    return df[df["category"].isin(categories)].copy()
