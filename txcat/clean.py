"""Turn raw statement rows into a consistent shape."""

import re
from datetime import datetime

import pandas as pd

from txcat.pii import mask_pii

DATE_FORMATS = ("%d.%m.%Y", "%Y-%m-%d")
CITIES = ("TASHKENT", "SAMARKAND", "BUKHARA")
SPACES = (" ", " ", " ")  # normal, non-breaking and narrow spaces


def parse_date(value: str):
    for fmt in DATE_FORMATS:
        try:
            return datetime.strptime(value.strip(), fmt).date()
        except ValueError:
            continue
    raise ValueError(f"Unrecognized date: {value!r}")


def parse_amount(value: str) -> int:
    for space in SPACES:
        value = value.replace(space, "")
    return int(value)


def normalize_description(text: str) -> str:
    text = re.sub(r"\d+", " ", str(text).upper())  # store numbers are noise
    return re.sub(r"\s+", " ", text).strip()


def merchant_key(description: str) -> str:
    """Description without PII tags and city names, for grouping by shop."""
    text = re.sub(r"\[(CARD|PHONE|EMAIL)\]", " ", description)
    text = re.sub(r"\b(" + "|".join(CITIES) + r")\b", " ", text)
    text = re.sub(r"\b(CARD|PAY)\b", " ", text)
    return re.sub(r"\s+", " ", text).strip() or description


def clean(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()
    out["date"] = out["date"].map(parse_date)
    out["amount"] = out["amount"].map(parse_amount)
    # Order matters: mask first, because normalizing deletes the digits PII needs.
    out["description"] = (
        out["description"].fillna("").map(mask_pii).map(normalize_description)
    )
    out["merchant"] = out["description"].map(merchant_key)
    return out
