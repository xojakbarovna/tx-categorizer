import sqlite3

from txcat.cli import main

CSV = """date,description,amount,category
03.02.2026,KORZINKA 0042 TASHKENT +998901234567,-87 500,food
2026-02-10,SALARY 0001,4 500 000,salary
"""


def test_cli_end_to_end_masks_and_saves(tmp_path, capsys):
    src = tmp_path / "in.csv"
    src.write_text(CSV, encoding="utf-8")
    db = tmp_path / "out.db"
    main([str(src), "--db", str(db)])
    con = sqlite3.connect(db)
    rows = con.execute("SELECT description, category FROM transactions").fetchall()
    con.close()
    assert ("KORZINKA TASHKENT [PHONE]", "food") in rows
    assert all("998" not in description for description, _ in rows)
    assert "Saved 2 rows" in capsys.readouterr().out
