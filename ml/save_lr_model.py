"""Train the TF-IDF + logistic regression model and save it as a small JSON file.

The backend reads this JSON with plain Python, so it does not need scikit-learn and
cannot break because of a library version mismatch.

Run from the ml/ folder:
    python save_lr_model.py

Reads:  data/processed/train_clean.csv and test_clean.csv (same files baseline_clean.py uses)
Writes: models/lr_model.json
"""
import json
import math
import re
from collections import Counter
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression

PROC = Path("data/processed")
OUT = Path("models/lr_model.json")
TOKEN_PATTERN = r"[A-Za-z_][A-Za-z0-9_]*|[^\sA-Za-z0-9_]"


def predict_from_json(model, code):
    """Score one function using only the saved JSON. The backend uses this same logic."""
    tokens = re.findall(model["token_pattern"], code)
    terms = tokens + [f"{a} {b}" for a, b in zip(tokens, tokens[1:])]
    counts = Counter(t for t in terms if t in model["vocabulary"])
    weights = {}
    for term, count in counts.items():
        index = model["vocabulary"][term]
        weights[index] = (1.0 + math.log(count)) * model["idf"][index]
    norm = math.sqrt(sum(w * w for w in weights.values()))
    score = model["intercept"]
    if norm > 0:
        score += sum(model["coef"][i] * (w / norm) for i, w in weights.items())
    return 1.0 / (1.0 + math.exp(-score))


def main():
    train = pd.read_csv(PROC / "train_clean.csv")
    test = pd.read_csv(PROC / "test_clean.csv")

    # Same settings as baseline_clean.py so the numbers match the results tables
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
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(json.dumps(model), encoding="utf-8")
    print(f"saved {OUT} ({OUT.stat().st_size / 1024:.0f} KB, {len(model['vocabulary'])} terms)")

    # Self-check: the JSON must give the same answers as scikit-learn
    sample = test["code"].astype(str).head(300)
    expected = logistic.predict_proba(vectorizer.transform(sample))[:, 1]
    got = np.array([predict_from_json(model, c) for c in sample])
    worst = float(np.abs(expected - got).max())
    print(f"largest difference vs scikit-learn on {len(sample)} functions: {worst:.2e}")
    if worst > 1e-6:
        raise SystemExit("MISMATCH: do not use this model file, send me this output")
    print("OK: JSON model matches scikit-learn")


if __name__ == "__main__":
    main()
