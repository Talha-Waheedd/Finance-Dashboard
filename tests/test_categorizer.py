"""Tests for rule-based transaction categorization."""

import pandas as pd

from src.categorizer import DEFAULT_CATEGORY, categorize, categorize_transactions


def test_categorize_groceries():
    assert categorize("WHOLE FOODS MARKET") == "Groceries"


def test_categorize_dining():
    assert categorize("STARBUCKS COFFEE") == "Dining"


def test_categorize_income():
    assert categorize("PAYROLL DEPOSIT") == "Income"


def test_categorize_other_fallback():
    assert categorize("RANDOM UNKNOWN VENDOR XYZ") == DEFAULT_CATEGORY


def test_categorize_transactions_adds_column():
    df = pd.DataFrame(
        {
            "date": pd.to_datetime(["2025-01-01", "2025-01-02"]),
            "description": ["NETFLIX", "MYSTERY CHARGE"],
            "amount": [-15.99, -10.0],
        }
    )
    result = categorize_transactions(df)
    assert "category" in result.columns
    assert result["category"].tolist() == ["Entertainment", "Other"]
    assert result["category"].isna().sum() == 0


def test_keyword_count_per_category():
    from src.categorizer import CATEGORY_RULES

    for category, keywords in CATEGORY_RULES.items():
        assert len(keywords) >= 20, f"{category} has fewer than 20 keywords"
