"""
Rule-based transaction categorization via keyword matching.

Income is categorized separately so spending charts can exclude it easily.
"""

from __future__ import annotations

import pandas as pd

DEFAULT_CATEGORY = "Other"

# Order matters: first match wins. Income is checked before spending categories
# so payroll deposits are not mislabeled as shopping, etc.
CATEGORY_RULES: dict[str, list[str]] = {
    "Income": [
        "payroll",
        "salary",
        "direct dep",
        "interest earned",
        "refund",
        "reimbursement",
        "dividend",
        "venmo cashout",
        "transfer from",
        "wage",
        "stipend",
        "bonus",
        "tax refund",
        "government benefit",
        "pension",
        "freelance payment",
        "client payment",
        "invoice paid",
        "credit salary",
        "deposit",
    ],
    "Groceries": [
        "walmart",
        "whole foods",
        "trader joe",
        "kroger",
        "safeway",
        "costco",
        "aldi",
        "publix",
        "heb",
        "target grocery",
        "food lion",
        "sprouts",
        "market basket",
        "grocery",
        "supermarket",
        "fresh market",
        "wegmans",
        "save mart",
        "food basics",
        "loblaws",
        "metro grocery",
    ],
    "Bills": [
        "electric",
        "gas bill",
        "water bill",
        "internet",
        "comcast",
        "verizon",
        "at&t",
        "t-mobile",
        "rent",
        "mortgage",
        "insurance",
        "utility",
        "spectrum",
        "xfinity",
        "duke energy",
        "pg&e",
        "hydro",
        "council tax",
        "phone bill",
        "broadband",
        "direct debit",
    ],
    "Entertainment": [
        "netflix",
        "spotify",
        "hulu",
        "disney",
        "youtube",
        "steam",
        "playstation",
        "xbox",
        "cinema",
        "movie",
        "theater",
        "concert",
        "ticketmaster",
        "amusement",
        "bowling",
        "gaming",
        "apple music",
        "prime video",
        "hbo",
        "peacock",
        "eventbrite",
    ],
    "Transport": [
        "uber",
        "lyft",
        "shell",
        "bp",
        "exxon",
        "chevron",
        "gas station",
        "fuel",
        "parking",
        "metro",
        "transit",
        "bus pass",
        "train",
        "taxi",
        "cab",
        "auto pay toll",
        "ez pass",
        "car wash",
        "oil change",
        "jiffy lube",
        "petro",
    ],
    "Dining": [
        "starbucks",
        "mcdonald",
        "burger",
        "pizza",
        "restaurant",
        "cafe",
        "coffee",
        "chipotle",
        "subway",
        "domino",
        "kfc",
        "taco",
        "dine",
        "grubhub",
        "doordash",
        "ubereats",
        "deli",
        "bistro",
        "sushi",
        "dunkin",
    ],
    "Shopping": [
        "amazon",
        "ebay",
        "best buy",
        "ikea",
        "home depot",
        "lowes",
        "mall",
        "retail",
        "fashion",
        "clothing",
        "zara",
        "h&m",
        "nike",
        "adidas",
        "target",
        "walmart.com",
        "etsy",
        "sephora",
        "ulta",
        "apple store",
        "paypal purchase",
    ],
    "Health": [
        "pharmacy",
        "cvs",
        "walgreens",
        "doctor",
        "hospital",
        "dental",
        "medical",
        "clinic",
        "gym",
        "fitness",
        "peloton",
        "optician",
        "lenscrafters",
        "health insurance",
        "lab",
        "prescription",
        "therapy",
        "wellness",
        "urgent care",
        "boots pharmacy",
    ],
}


def categorize(description: str) -> str:
    """Return the first category whose keyword appears in the description."""
    text = str(description).upper()
    for category, keywords in CATEGORY_RULES.items():
        if any(kw.upper() in text for kw in keywords):
            return category
    return DEFAULT_CATEGORY


def categorize_transactions(df: pd.DataFrame) -> pd.DataFrame:
    """Add a category column; uncategorized rows become Other."""
    result = df.copy()
    result["category"] = result["description"].apply(categorize)
    return result


def category_counts(df: pd.DataFrame) -> pd.Series:
    """Count transactions per category for sidebar breakdown."""
    return df["category"].value_counts().sort_values(ascending=False)
