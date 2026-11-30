"""Logistic regression second opinion, read from a small JSON file (no scikit-learn needed).

The JSON is written by ml/save_lr_model.py. The maths below is the same TF-IDF and
logistic regression calculation, so the scores match what scikit-learn gave in training.
"""
import json
import math
import re
from collections import Counter
from functools import lru_cache
from pathlib import Path


@lru_cache(maxsize=2)
def _load(path: str) -> dict:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def score(code: str, model_path: str) -> float:
    """Probability (0 to 1) that the code is vulnerable, according to the logistic regression."""
    model = _load(model_path)
    tokens = re.findall(model["token_pattern"], code)
    terms = tokens + [f"{a} {b}" for a, b in zip(tokens, tokens[1:])]
    counts = Counter(t for t in terms if t in model["vocabulary"])
    weights = {}
    for term, count in counts.items():
        index = model["vocabulary"][term]
        weights[index] = (1.0 + math.log(count)) * model["idf"][index]
    norm = math.sqrt(sum(w * w for w in weights.values()))
    total = model["intercept"]
    if norm > 0:
        total += sum(model["coef"][i] * (w / norm) for i, w in weights.items())
    return 1.0 / (1.0 + math.exp(-total))
