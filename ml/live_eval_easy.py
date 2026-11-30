"""
Measures the live scoring (the exact code the website runs) on the test set.

Run from the ml folder:
    python live_eval_easy.py          # all test rows
    python live_eval_easy.py 500      # random sample of 500 rows, faster

Uses data/easy/random_test.csv plus the rule results saved earlier in
results/easy/rules_random_test.csv, so the "rules" part is the real detectors.
"""
import os
import sys
import time
import hashlib
from pathlib import Path

# Turn the ML on and point it at the models before the backend code is imported.
os.environ["ML_ENABLED"] = "true"
os.environ["ML_MODELS_DIR"] = os.environ.get("EVAL_MODELS_DIR", "D:/vulnscope-data/models_easy")

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "backend"))

import numpy as np
import pandas as pd

from app.ml import hybrid

DATA = ROOT / "ml" / "data" / "easy"
RES = ROOT / "ml" / "results" / "easy"


def metrics(y, pred):
    y = np.asarray(y)
    pred = np.asarray(pred)
    tp = int(((y == 1) & (pred == 1)).sum())
    fp = int(((y == 0) & (pred == 1)).sum())
    fn = int(((y == 1) & (pred == 0)).sum())
    tn = int(((y == 0) & (pred == 0)).sum())
    acc = (tp + tn) / max(len(y), 1)
    prec = tp / (tp + fp) if (tp + fp) else 0.0
    rec = tp / (tp + fn) if (tp + fn) else 0.0
    f1 = 2 * prec * rec / (prec + rec) if (prec + rec) else 0.0
    return {"accuracy": acc, "precision": prec, "recall": rec, "f1": f1,
            "tp": tp, "fp": fp, "fn": fn, "tn": tn}


def main():
    limit = int(sys.argv[1]) if len(sys.argv) > 1 else None

    test = pd.read_csv(DATA / "random_test.csv")
    rules = pd.read_csv(RES / "rules_random_test.csv")

    # Same fingerprint that hybrid_easy.py used, so each row finds its rule results.
    test["code_hash"] = [hashlib.sha1(c.encode()).hexdigest() for c in test["code"]]
    rules = rules.drop_duplicates("code_hash")
    df = test.merge(rules[["code_hash", "semgrep_n", "bandit_n", "eslint_n"]],
                    on="code_hash", how="left")
    df[["semgrep_n", "bandit_n", "eslint_n"]] = df[["semgrep_n", "bandit_n", "eslint_n"]].fillna(0)
    df["rule_flag"] = ((df["semgrep_n"] > 0) | (df["bandit_n"] > 0) | (df["eslint_n"] > 0)).astype(int)

    if limit and limit < len(df):
        df = df.sample(n=limit, random_state=7).reset_index(drop=True)

    print(f"Scoring {len(df)} rows with the live code...")
    rows = []
    failed = 0
    start = time.time()
    for i, r in enumerate(df.itertuples(index=False)):
        out = hybrid.assess(r.code, rule_flag=bool(r.rule_flag))
        if out is None:
            failed += 1
            continue
        rows.append({
            "label": int(r.label),
            "rules": int(r.rule_flag),
            "lr": int(out["lr_probability"] >= 0.5),
            "codebert": int(out["codebert_probability"] >= 0.5),
            "hybrid": int(out["hybrid_flag"]),
        })
        if (i + 1) % 100 == 0:
            print(f"  {i + 1}/{len(df)} done, {time.time() - start:.0f}s")

    if not rows:
        print("Nothing was scored. The ML did not run: check the models folder and the error log above.")
        return

    res = pd.DataFrame(rows)
    names = [("rules", "Rules only"), ("lr", "Logistic regression only"),
             ("codebert", "CodeBERT only"), ("hybrid", "Hybrid (live soft vote)")]

    lines = [
        "# Live scoring check on the test set",
        "",
        f"Rows scored: {len(res)} (failed to score: {failed})",
        "",
        "| Model | Accuracy | Precision | Recall | F1 |",
        "|---|---|---|---|---|",
    ]
    for col, title in names:
        m = metrics(res["label"], res[col])
        lines.append(f"| {title} | {m['accuracy']:.3f} | {m['precision']:.3f} | {m['recall']:.3f} | {m['f1']:.3f} |")
    m = metrics(res["label"], res["hybrid"])
    lines += ["", f"Hybrid counts: TP={m['tp']} FP={m['fp']} FN={m['fn']} TN={m['tn']}", ""]

    text = "\n".join(lines)
    print("\n" + text)
    (RES / "live_eval_easy.md").write_text(text, encoding="utf-8")
    print(f"Saved to {RES / 'live_eval_easy.md'}")


if __name__ == "__main__":
    main()