from datetime import date

import pandas as pd
import pytest

from txcat.clean import (
    clean,
    merchant_key,
    normalize_description,
    parse_amount,
    parse_date,
)


def test_parse_date_dotted():
    assert parse_date("03.02.2026") == date(2026, 2, 3)


def test_parse_date_iso():
    assert parse_date("2026-02-03") == date(2026, 2, 3)


def test_parse_date_rejects_garbage():
    with pytest.raises(ValueError):
        parse_date("yesterday")


def test_parse_date_rejects_impossible_day():
    with pytest.raises(ValueError):
        parse_date("31.02.2026")


def test_parse_amount_with_spaces():
    assert parse_amount("-45 000") == -45000


def test_parse_amount_million():
    assert parse_amount("1 000 000") == 1_000_000


def test_parse_amount_non_breaking_space():
    assert parse_amount("-12 500") == -12500


def test_normalize_strips_digits_and_case():
    assert normalize_description("korzinka 0042  tashkent") == "KORZINKA TASHKENT"


def test_merchant_key_drops_city_and_tags():
    assert merchant_key("KORZINKA SAMARKAND [PHONE]") == "KORZINKA"


def make_row(description):
    return pd.DataFrame(
        {
            "date": ["03.02.2026"],
            "description": [description],
            "amount": ["-1 000"],
            "category": ["other"],
        }
    )


def test_clean_masks_before_normalizing():
    assert clean(make_row("pay +998901234567")).loc[0, "description"] == "PAY [PHONE]"


def test_clean_handles_missing_description():
    assert clean(make_row(None)).loc[0, "description"] == ""
