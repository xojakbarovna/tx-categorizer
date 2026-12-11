# tx-categorizer

![CI](https://github.com/xojakbarovna/tx-categorizer/actions/workflows/ci.yml/badge.svg)

**Live demo:** [https://tx-categorizer-yfy7kvozvggxwyc9uemtqr.streamlit.app/](https://tx-categorizer-yfy7kvozvggxwyc9uemtqr.streamlit.app/)

A command-line tool that reads a messy bank statement, masks card numbers, phones and emails, sorts every payment into a category, stores it in SQLite and answers spending questions with SQL. No paid API, no cloud, no GPU.

## Example run

```
$ python -m txcat.cli data/transactions.csv
category
food             61
other            58
shopping         58
transport        58
utilities        56
salary           55
entertainment    54

Saved 400 rows to tx.db
$ python -m sqlite3 tx.db < analysis.sql
```

Without `--model` the CLI uses the keyword rules. With `--model TRAIN_CSV` it trains the ML model (v2) on that labeled file first.

## Pipeline

```
data/*.csv ──► pii.py ──► clean.py ──► rules.py / model.py ──► db.py (tx.db) ──► analysis.sql
 raw rows      mask        parse dates,   categorize              SQLite            reports
               [CARD]      amounts, strip
               [PHONE]     store numbers
               [EMAIL]
```

Masking runs before cleaning on purpose: cleaning deletes digits, which would destroy the phone and card numbers before they could be detected. `tests/test_clean.py::test_clean_masks_before_normalizing` guards this order.

## Data

| File | Rows | Source |
|---|---|---|
| `data/transactions.csv` | 400 | `python -m txcat.generate` (seed 42). 6 categories, 20% merchant typos, two date formats, spaces in amounts, some phone and card numbers in the text. |
| `data/hand_labeled.csv` | 100 | Written by hand with merchants and wording the generator never uses (Havas, Uzum, Ucell, ZP ZA YANVAR, ISH HAQI...). 13 to 18 rows per category. |

No real bank data is in this repo.

## Results

`python -m txcat.compare`. The models train on 75% of the synthetic data (300 rows). Scores are on the held-out 100 synthetic rows and on all 100 hand-labeled rows.

| | Synthetic test (100) | | Hand-labeled (100) | |
|---|---|---|---|---|
| | accuracy | macro-F1 | accuracy | macro-F1 |
| Keyword rules (baseline) | 0.93 | 0.83 | 0.33 | 0.42 |
| Model v1: TF-IDF char n-grams + logistic regression | 1.00 | 1.00 | 0.57 | 0.58 |
| Model v2: v1 + amount sign and size | 1.00 | 1.00 | **0.69** | **0.69** |

**The synthetic score is meaningless as a quality claim.** The generator draws from 23 fixed merchant names, so any text model memorizes them. The hand-labeled column is the honest number.

Confusion matrix for model v2 on the hand-labeled rows (rows = truth):

```
               ent  food  sal  shop  trans  util
entertainment   10     2    0     1      2     2
food             4    11    0     0      2     0
salary           0     0   18     0      0     0
shopping         1     4    0     9      2     0
transport        0     3    0     1     10     2
utilities        0     4    0     0      1    11
```

## What failed and what I changed

1. **Rules lose every typo.** On synthetic data the rules mark 58 of 400 rows as `other`, almost all typos like `TENOMART` or `SOTIFY`. The character n-gram model fixes these, which is why it scores 1.00 against 0.93 on synthetic test data.
2. **Salary was the worst category for model v1:** only 6 of 13 salary rows were right in the first hand-labeled run. `ZP ZA YANVAR`, `ZARPLATA FEVRAL`, `AVANS MART` and `ISH HAQI OYLIK` share no characters with `SALARY`/`PAYROLL`, so v1 guessed food or shopping for a 4 500 000 UZS deposit. **Change:** v2 adds the amount sign and its order of magnitude as features. Salary went to 18 of 18 and overall hand-labeled accuracy went from 0.57 to 0.69.
3. **Unknown merchants are still the main failure (31 mistakes left).** Every remaining error is a merchant the training data never shows: `HAVAS SUPERMARKET`, `SAFIA CAFE`, `FELIX COFFEE` (food predicted as entertainment), `AZS LUKOIL`, `METAN ZAPRAVKA` (fuel, the model never saw `AZS` or `METAN`), `UCELL OPLATA`, `SUVSOZ`, `KOMMUNAL XIZMATLAR` (utilities), `WILDBERRIES`, `LC WAIKIKI`, `DEFACTO` (shopping), `KINOPOISK`, `PLAYSTATION NETWORK`, `BOWLING CENTER` (entertainment). No text model can know a word it has never seen; the fix is more varied training data, not a bigger model.
4. **Top-merchants report counted the same shop several times.** Grouping by full description split `OLX TASHKENT` and `OLX BUKHARA`. **Change:** `clean.py` adds a `merchant` column with cities and PII tags removed, and query 2 groups by it. Typos still split shops (`TEXNOMART` 13 visits vs `TENOMART` 1).
5. **Tried and rejected:** using the `merchant` column instead of `description` as model input made hand-labeled accuracy slightly worse (0.67 vs 0.69), so the model keeps the full description.

## Live demo

[Open the demo](https://tx-categorizer-yfy7kvozvggxwyc9uemtqr.streamlit.app/). `demo/streamlit_app.py` is a small web page: type one payment and watch it go raw → masked → cleaned → rules vs model (with the model's confidence per category), or upload a whole statement CSV and get a table plus spending by category.

```bash
pip install -r demo/requirements.txt
streamlit run demo/streamlit_app.py
```

The demo model trains on all 500 labeled rows. On 10 new statement-style rows written after the evaluation (`data/demo_statement.csv`: Humo, Payme, Paynet, Uzum...), the rules got 7/10 and the model 10/10. That set is small and easy, since most of its shops appear in training; the 0.69 above is the honest number. One telling rules miss: `AZS UZBEKNEFTEGAZ` (a fuel station) became `utilities` because `NEFTEGAZ` contains the keyword `GAZ`.

## Limits

- **Synthetic training data.** 23 merchants, generated by me. Real statements have thousands.
- **Regex masking.** Catches card numbers (with Luhn check), emails and phone numbers with 10+ digits. It does not catch names, addresses or short local phone numbers. A long reference number can be masked as a phone (false positive).
- **Keyword rules** only know exact spellings. First match wins, so a description containing two keywords takes the first category in the dict.
- **No `other` class in the model.** It always picks one of 6 categories, even for a payment that fits none.
- **SQLite** is single-file and single-writer. Fine for one person's statements, not for a multi-user service.

## How to run

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt

python -m txcat.generate                 # writes data/transactions.csv
python -m txcat.compare                  # scores table, confusion matrix, mistakes
python -m txcat.cli data/transactions.csv
python -m sqlite3 tx.db < analysis.sql   # Python 3.12+

ruff check .
pytest -q                                # 32 tests

docker build -t tx-categorizer .
docker run --rm tx-categorizer
```

CI (GitHub Actions) runs ruff, pytest and the comparison on every push, then builds and runs the Docker image.
