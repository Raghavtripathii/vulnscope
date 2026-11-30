"""Train the TF-IDF + logistic regression model on the easy dataset and save it as JSON.

Same idea as save_lr_model.py, but trained on data/easy/random_train.csv so it learns the
patterns of the four vulnerability classes (SQL injection, XSS, hardcoded secrets, broken auth).

Run from the ml/ folder:
    python save_lr_model_easy.py

Writes: models/easy/lr_model.json
"""
import json
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression

from save_lr_model import TOKEN_PATTERN, predict_from_json

DATA = Path("data/easy")
OUT = Path("models/easy/lr_model.json")


def main():
    train = pd.read_csv(DATA / "random_train.csv")
    test = pd.read_csv(DATA / "random_test.csv")

    vectorizer = TfidfVectorizer(
        lowercase=False,
        token_pattern=TOKEN_PATTERN,
        ngram_range=(1, 2),
        max_features=20000,
        min_df=3,
        sublinear_tf=True,
    )
    x_train = vectorizer.fit_transform(train["code"].astype(str))
    logistic = LogisticRegression(class_weight="balanced", max_iter=1000, solver="liblinear")
    logistic.fit(x_train, train["label"].values)

    model = {
        "token_pattern": TOKEN_PATTERN,
        "vocabulary": {term: int(index) for term, index in vectorizer.vocabulary_.items()},
        "idf": [float(v) for v in vectorizer.idf_],
        "coef": [float(v) for v in logistic.coef_[0]],
        "intercept": float(logistic.intercept_[0]),
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(model), encoding="utf-8")
    print(f"saved {OUT} ({OUT.stat().st_size / 1024:.0f} KB, {len(model['vocabulary'])} terms)")

    # Self-check: the JSON must give the same answers as scikit-learn
    sample = test["code"].astype(str).head(300)
    expected = logistic.predict_proba(vectorizer.transform(sample))[:, 1]
    got = np.array([predict_from_json(model, c) for c in sample])
    worst = float(np.abs(expected - got).max())
    print(f"largest difference vs scikit-learn on {len(sample)} snippets: {worst:.2e}")
    if worst > 1e-6:
        raise SystemExit("MISMATCH: do not use this model file, send me this output")
    print("OK: JSON model matches scikit-learn")


if __name__ == "__main__":
    main()
