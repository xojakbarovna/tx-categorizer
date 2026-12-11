"""Store cleaned, categorized rows in SQLite."""

import sqlite3

SCHEMA = (
    "CREATE TABLE IF NOT EXISTS transactions ("
    "id INTEGER PRIMARY KEY AUTOINCREMENT, "
    "date TEXT NOT NULL, description TEXT NOT NULL, merchant TEXT NOT NULL, "
    "amount INTEGER NOT NULL, category TEXT NOT NULL)"
)
COLUMNS = ["date", "description", "merchant", "amount", "category"]


def save(df, path: str = "tx.db"):
    """Replace the table contents with df, so running twice never duplicates rows."""
    rows = df.assign(date=df["date"].astype(str))
    if "merchant" not in rows:
        rows = rows.assign(merchant=rows["description"])
    rows = rows[COLUMNS]
    con = sqlite3.connect(path)
    try:
        with con:
            con.execute(SCHEMA)
            con.execute("DELETE FROM transactions")
            rows.to_sql("transactions", con, if_exists="append", index=False)
    finally:
        con.close()
