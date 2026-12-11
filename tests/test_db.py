import sqlite3
from datetime import date

import pandas as pd

from txcat.db import save


def make_df():
    return pd.DataFrame(
        {
            "date": [date(2026, 1, 5), date(2026, 1, 9)],
            "description": ["KORZINKA", "SALARY"],
            "amount": [-1000, 5000],
            "category": ["food", "salary"],
        }
    )


def test_save_writes_rows(tmp_path):
    path = str(tmp_path / "t.db")
    save(make_df(), path)
    con = sqlite3.connect(path)
    assert con.execute("SELECT SUM(amount) FROM transactions").fetchone()[0] == 4000
    con.close()


def test_save_twice_does_not_duplicate(tmp_path):
    path = str(tmp_path / "t.db")
    save(make_df(), path)
    save(make_df(), path)
    con = sqlite3.connect(path)
    assert con.execute("SELECT COUNT(*) FROM transactions").fetchone()[0] == 2
    con.close()


def test_dates_stored_as_iso_text(tmp_path):
    path = str(tmp_path / "t.db")
    save(make_df(), path)
    con = sqlite3.connect(path)
    assert con.execute("SELECT MIN(date) FROM transactions").fetchone()[0] == "2026-01-05"
    con.close()
