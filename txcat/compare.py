"""Compare the keyword baseline with two ML models on synthetic and hand-labeled data."""

import pandas as pd
from sklearn.metrics import accuracy_score, confusion_matrix, f1_score
from sklearn.model_selection import train_test_split

from txcat.clean import clean
from txcat.model import build
from txcat.rules import categorize

FEATURES = ["description", "amount"]


def load(path: str) -> pd.DataFrame:
    return clean(pd.read_csv(path, dtype=str))


def report(name: str, y_true, y_pred):
    acc = accuracy_score(y_true, y_pred)
    f1 = f1_score(y_true, y_pred, average="macro", zero_division=0)
    print(f"{name:34} accuracy={acc:.2f}  macro-F1={f1:.2f}")
    return acc, f1


def main():
    synthetic = load("data/transactions.csv")
    hand = load("data/hand_labeled.csv")
    train, test = train_test_split(
        synthetic, test_size=0.25, random_state=42, stratify=synthetic["category"]
    )
    v1 = build(use_amount=False).fit(train[FEATURES], train["category"])
    v2 = build(use_amount=True).fit(train[FEATURES], train["category"])

    for label, df in [("synthetic test", test), ("hand-labeled", hand)]:
        report(f"rules    | {label}", df["category"], df["description"].map(categorize))
        report(f"model v1 | {label}", df["category"], v1.predict(df[FEATURES]))
        report(f"model v2 | {label}", df["category"], v2.predict(df[FEATURES]))

    labels = sorted(hand["category"].unique())
    predictions = v2.predict(hand[FEATURES])
    print("\nConfusion matrix, model v2 on hand-labeled, rows = truth:", labels)
    print(confusion_matrix(hand["category"], predictions, labels=labels))

    wrong = hand.assign(predicted=predictions)[predictions != hand["category"]]
    print(f"\nModel v2 mistakes on hand-labeled rows ({len(wrong)}):")
    print(wrong[["description", "amount", "category", "predicted"]].to_string())


if __name__ == "__main__":
    main()
