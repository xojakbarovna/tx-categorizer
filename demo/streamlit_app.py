"""Streamlit demo: type a payment or upload a statement and watch every stage.

Run locally:  streamlit run demo/streamlit_app.py
"""

import sys
from pathlib import Path

import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from txcat.clean import clean, normalize_description, parse_amount
from txcat.model import build
from txcat.pii import mask_pii
from txcat.rules import categorize

FEATURES = ["description", "amount"]
EXAMPLES = [
    ("HUMO KORZNKA 0042 TASHKENT +998901234567", "-87 500"),
    ("OYLIK ISH HAQI DEKABR", "5 400 000"),
    ("AZS UZBEKNEFTEGAZ 17", "-210 000"),
    ("Payme *Yandex Go CARD 4111 1111 1111 1111", "-23 000"),
    ("SAFIA CAFE", "-58 000"),
]


@st.cache_resource
def load_model():
    frames = [
        clean(pd.read_csv(ROOT / "data" / name, dtype=str))
        for name in ("transactions.csv", "hand_labeled.csv")
    ]
    train = pd.concat(frames, ignore_index=True)
    return build().fit(train[FEATURES], train["category"]), len(train)


st.set_page_config(page_title="Transaction categorizer", page_icon=":bank:")
st.title("Bank transaction categorizer")
st.caption(
    "Masks card numbers, phones and emails, cleans the text, then compares a "
    "keyword-rule baseline with a TF-IDF + logistic regression model. "
    "[Source code](https://github.com/xojakbarovna/tx-categorizer)"
)

model, n_train = load_model()

tab_one, tab_file = st.tabs(["One payment", "Whole statement"])

with tab_one:
    pick = st.selectbox(
        "Try an example or write your own below",
        range(len(EXAMPLES)),
        format_func=lambda i: EXAMPLES[i][0],
    )
    description = st.text_input("Description", EXAMPLES[pick][0])
    amount_text = st.text_input("Amount in UZS (negative = money out)", EXAMPLES[pick][1])

    try:
        amount = parse_amount(amount_text)
    except ValueError:
        st.error("Amount must be a whole number, for example -45 000")
        st.stop()

    masked = mask_pii(description)
    cleaned = normalize_description(masked)
    row = pd.DataFrame({"description": [cleaned], "amount": [amount]})
    probs = pd.Series(model.predict_proba(row)[0], index=model.classes_)

    st.markdown("#### Pipeline")
    st.markdown(f"1. **Raw:** `{description}`")
    st.markdown(f"2. **After masking:** `{masked}`")
    st.markdown(f"3. **After cleaning:** `{cleaned}`")

    left, right = st.columns(2)
    left.metric("Keyword rules say", categorize(cleaned))
    right.metric(
        "Model says", probs.idxmax(), f"{probs.max():.0%} confident", delta_color="off"
    )
    st.bar_chart(probs.sort_values(ascending=False), horizontal=True)

with tab_file:
    st.write(
        "Upload a CSV with `date`, `description` and `amount` columns. "
        "Dates as `31.12.2026` or `2026-12-31`, amounts like `-45 000`. "
        "Nothing is stored."
    )
    upload = st.file_uploader("Statement CSV", type="csv")
    source = upload if upload is not None else ROOT / "data" / "demo_statement.csv"
    if upload is None:
        st.caption("Showing the built-in sample statement.")
    try:
        df = clean(pd.read_csv(source, dtype=str))
    except (KeyError, ValueError) as err:
        st.error(f"Could not read that file: {err}")
        st.stop()

    df["rules"] = df["description"].map(categorize)
    df["model"] = model.predict(df[FEATURES])
    st.dataframe(
        df[["date", "description", "amount", "rules", "model"]],
        hide_index=True,
        width="stretch",
    )
    spent = df[df["amount"] < 0].groupby("model")["amount"].sum().mul(-1)
    st.markdown("#### Money out by category (model), UZS")
    st.bar_chart(spent.sort_values(ascending=False))

st.divider()
st.caption(
    f"Model trained on {n_train} labeled rows (400 synthetic + 100 hand-written). "
    "On held-out hand-written rows it scores macro-F1 0.69, against 0.42 for the "
    "keyword rules. It has never seen most real shop names, so expect mistakes."
)
