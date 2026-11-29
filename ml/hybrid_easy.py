"""Combine rules + TF-IDF/logistic regression + CodeBERT on the easy dataset.

Two steps, both run from the ml/ folder:

  python hybrid_easy.py prepare
      Writes data/easy/<split>_test_for_rules.csv, the input format that
      run_detectors.py expects. Run run_detectors.py on these inside the backend
      container (commands are in the commit notes / chat), then put its output
      CSVs in results/easy/ as rules_random_test.csv and rules_heldout_test.csv.

  python hybrid_easy.py combine
      Needs in results/easy/:
        codebert_easy_test_probs.csv   (from the Kaggle notebook)
        rules_random_test.csv, rules_heldout_test.csv   (from run_detectors.py)
      Trains the TF-IDF + logistic regression model, then scores every detector and
      the combined votes. Writes results/easy/hybrid_easy.md and .json.
"""
import hashlib
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, precision_recall_fscore_support, roc_auc_score

DATA = Path("data/easy")
RES = Path("results/easy")
SPLITS = ["random", "heldout"]


def prepare():
    for split in SPLITS:
        test = pd.read_csv(DATA / f"{split}_test.csv")
        out = pd.DataFrame(
            {
                "code_hash": [hashlib.sha1(c.encode()).hexdigest() for c in test["code"]],
                "repo_url": "easy",
                "lang": test["lang"],
                "category": test["category"],
                "label": test["label"],
                "code": test["code"],
            }
        )
        path = DATA / f"{split}_test_for_rules.csv"
        out.to_csv(path, index=False)
        print(f"wrote {path} ({len(out)} rows)")


def metrics(y, pred, prob=None):
    precision, recall, f1, _ = precision_recall_fscore_support(y, pred, average="binary", pos_label=1, zero_division=0)
    row = {
        "accuracy": round(float(accuracy_score(y, pred)), 4),
        "precision": round(float(precision), 4),
        "recall": round(float(recall), 4),
        "f1": round(float(f1), 4),
        "roc_auc": None,
    }
    if prob is not None:
        row["roc_auc"] = round(float(roc_auc_score(y, prob)), 4)
    return row


def combine():
    probs_all = pd.read_csv(RES / "codebert_easy_test_probs.csv")
    report = {}

    for split in SPLITS:
        train = pd.read_csv(DATA / f"{split}_train.csv")
        test = pd.read_csv(DATA / f"{split}_test.csv")
        y = test["label"].values.astype(int)

        # Classical ML: TF-IDF over code tokens + logistic regression
        vectorizer = TfidfVectorizer(token_pattern=r"[A-Za-z_]+|[^\sA-Za-z_0-9]", ngram_range=(1, 2), max_features=20000, lowercase=False)
        x_train = vectorizer.fit_transform(train["code"])
        model = LogisticRegression(max_iter=2000, random_state=42)
        model.fit(x_train, train["label"])
        lr_prob = model.predict_proba(vectorizer.transform(test["code"]))[:, 1]

        # CodeBERT: average the probabilities of all seeds for the same test row
        part = probs_all[probs_all["split"] == split]
        cb_prob = part.groupby("row_id")["prob"].mean().sort_index().values
        assert len(cb_prob) == len(test), f"CodeBERT rows ({len(cb_prob)}) do not match {split}_test.csv ({len(test)})"

        # Rules: any finding from Semgrep or Bandit/ESLint counts as a flag
        rules = pd.read_csv(RES / f"rules_{split}_test.csv")
        assert len(rules) == len(test), f"rule rows ({len(rules)}) do not match {split}_test.csv ({len(test)})"
        assert (rules["label"].values == y).all(), "rule file rows are in a different order than the test file"
        for col in ["semgrep_n", "bandit_n", "eslint_n"]:
            rules[col] = rules[col].fillna(0).astype(int)
        rule_flag = ((rules["semgrep_n"] > 0) | (rules["bandit_n"] > 0) | (rules["eslint_n"] > 0)).astype(int).values

        lr_flag = (lr_prob >= 0.5).astype(int)
        cb_flag = (cb_prob >= 0.5).astype(int)
        votes = rule_flag + lr_flag + cb_flag
        soft = (rule_flag + lr_prob + cb_prob) / 3.0

        report[split] = {
            "Rules (Semgrep + Bandit/ESLint)": metrics(y, rule_flag),
            "TF-IDF + Logistic Regression": metrics(y, lr_flag, lr_prob),
            "CodeBERT (seed average)": metrics(y, cb_flag, cb_prob),
            "Hybrid: majority vote (2 of 3)": metrics(y, (votes >= 2).astype(int)),
            "Hybrid: soft vote (average score)": metrics(y, (soft >= 0.5).astype(int), soft),
            "Hybrid: ML only (LR + CodeBERT average)": metrics(y, (((lr_prob + cb_prob) / 2) >= 0.5).astype(int), (lr_prob + cb_prob) / 2),
        }

    (RES / "hybrid_easy.json").write_text(json.dumps(report, indent=2))

    lines = ["# Detector comparison and hybrid on the easy dataset", ""]
    lines.append("Template-generated Python/JavaScript snippets (see make_easy_dataset.py). Threshold 0.5. Test split only.")
    for split in SPLITS:
        lines += ["", f"## {split} split", "", "| Detector | Accuracy | Precision | Recall | F1 | ROC-AUC |", "|---|---|---|---|---|---|"]
        for name, m in report[split].items():
            auc = "-" if m["roc_auc"] is None else m["roc_auc"]
            lines.append(f"| {name} | {m['accuracy']} | {m['precision']} | {m['recall']} | {m['f1']} | {auc} |")
    (RES / "hybrid_easy.md").write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    if len(sys.argv) != 2 or sys.argv[1] not in ("prepare", "combine"):
        sys.exit("usage: python hybrid_easy.py prepare|combine")
    RES.mkdir(parents=True, exist_ok=True)
    prepare() if sys.argv[1] == "prepare" else combine()
