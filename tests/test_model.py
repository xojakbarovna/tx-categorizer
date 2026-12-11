import pandas as pd

from txcat.model import amount_features, build

TRAIN = pd.DataFrame(
    {
        "description": ["KORZINKA", "KORZINKA CHILONZOR", "SALARY", "PAYROLL",
                        "YANDEX GO", "YANDEX TAXI"],
        "amount": [-50_000, -80_000, 5_000_000, 6_000_000, -20_000, -25_000],
        "category": ["food", "food", "salary", "salary", "transport", "transport"],
    }
)
FEATURES = ["description", "amount"]


def test_amount_features_sign():
    feats = amount_features(pd.DataFrame({"amount": [-1000, 1000]}))
    assert list(feats[:, 0]) == [-1.0, 1.0]


def test_model_survives_a_typo_the_rules_miss():
    model = build().fit(TRAIN[FEATURES], TRAIN["category"])
    row = pd.DataFrame({"description": ["KORZNKA"], "amount": [-60_000]})
    assert model.predict(row)[0] == "food"


def test_text_only_model_trains():
    model = build(use_amount=False).fit(TRAIN[FEATURES], TRAIN["category"])
    assert set(model.predict(TRAIN[FEATURES])) <= set(TRAIN["category"])
