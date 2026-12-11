from txcat.rules import categorize


def test_known_merchant():
    assert categorize("KORZINKA TASHKENT") == "food"


def test_unknown_merchant_is_other():
    assert categorize("RANDOM SHOP") == "other"


def test_empty_description_is_other():
    assert categorize("") == "other"


def test_rules_miss_a_typo():
    # A known limitation. The ML model in compare.py is meant to handle this.
    assert categorize("KORZNKA TASHKENT") == "other"
