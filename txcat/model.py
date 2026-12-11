"""ML categorizers.

v1 reads only the description: character n-gram TF-IDF + logistic regression.
v2 adds two amount features (sign and log size), because income vs spending is
the strongest signal the text alone cannot see. Both take a DataFrame with
"description" and "amount" columns.
"""

import numpy as np
from sklearn.compose import ColumnTransformer
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import FunctionTransformer


def amount_features(X):
    """Sign (+1 income, -1 spending) and order of magnitude, scaled to about 0..1."""
    amount = np.asarray(X, dtype=float).ravel()
    return np.c_[np.sign(amount), np.log10(np.abs(amount) + 1) / 7]


def text_vectorizer():
    return TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 4))


def build(use_amount: bool = True):
    columns = [("text", text_vectorizer(), "description")]
    if use_amount:
        columns.append(("amount", FunctionTransformer(amount_features), ["amount"]))
    return make_pipeline(
        ColumnTransformer(columns),
        LogisticRegression(max_iter=1000),
    )
