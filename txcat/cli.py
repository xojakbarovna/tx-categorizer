"""Command line: CSV in, categorized SQLite table out."""

import argparse

import pandas as pd

from txcat.clean import clean
from txcat.db import save
from txcat.model import build
from txcat.rules import categorize


def main(argv=None):
    parser = argparse.ArgumentParser(description="Categorize bank transactions.")
    parser.add_argument("csv", help="path to a transactions CSV")
    parser.add_argument("--db", default="tx.db", help="SQLite file to write")
    parser.add_argument(
        "--model",
        metavar="TRAIN_CSV",
        help="use the ML model trained on this labeled CSV instead of keyword rules",
    )
    args = parser.parse_args(argv)

    df = clean(pd.read_csv(args.csv, dtype=str))
    if args.model:
        train = clean(pd.read_csv(args.model, dtype=str))
        features = ["description", "amount"]
        model = build().fit(train[features], train["category"])
        df["category"] = model.predict(df[features])
    else:
        df["category"] = df["description"].map(categorize)

    save(df, args.db)
    print(df["category"].value_counts().to_string())
    print(f"\nSaved {len(df)} rows to {args.db}")


if __name__ == "__main__":
    main()
