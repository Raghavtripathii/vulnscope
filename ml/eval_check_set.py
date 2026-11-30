"""
Scores the hand-written check set through the running backend (the real /scan
endpoint), so the numbers include the real detectors and the live ML together.

Needs the backend up with ML_ENABLED=true. Run from the ml folder:
    python eval_check_set.py
"""
import json
import time
import urllib.error
import urllib.request
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent
URL = "http://localhost:8000/scan"
CSV = ROOT / "data" / "easy" / "check_set.csv"
OUT = ROOT / "results" / "easy"


def scan(code, lang):
    body = json.dumps({"code": code, "language": lang}).encode()
    for attempt in range(6):
        req = urllib.request.Request(URL, data=body, headers={"Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=60) as resp:
                return json.loads(resp.read())
        except urllib.error.HTTPError as err:
            if err.code == 429:
                print("  rate limited, waiting 30s...")
                time.sleep(30)
                continue
            raise
    raise RuntimeError("still rate limited after 6 tries")


def metrics(y, pred):
    tp = sum(1 for a, b in zip(y, pred) if a == 1 and b == 1)
    fp = sum(1 for a, b in zip(y, pred) if a == 0 and b == 1)
    fn = sum(1 for a, b in zip(y, pred) if a == 1 and b == 0)
    tn = sum(1 for a, b in zip(y, pred) if a == 0 and b == 0)
    acc = (tp + tn) / max(len(y), 1)
    prec = tp / (tp + fp) if (tp + fp) else 0.0
    rec = tp / (tp + fn) if (tp + fn) else 0.0
    f1 = 2 * prec * rec / (prec + rec) if (prec + rec) else 0.0
    return acc, prec, rec, f1, tp, fp, fn, tn


def main():
    df = pd.read_csv(CSV)
    print(f"Scoring {len(df)} snippets through {URL} ...")
    rows = []
    for i, r in enumerate(df.itertuples(index=False), start=1):
        result = scan(r.code, r.lang)
        ml = result.get("ml")
        if ml is None:
            raise SystemExit("The backend returned no ML result. Is ML_ENABLED=true and the backend restarted?")
        rows.append({
            "category": r.category, "lang": r.lang, "label": int(r.label),
            "rules": int(len(result["findings"]) > 0),
            "lr": int(ml["lr_probability"] >= 0.5),
            "codebert": int(ml["codebert_probability"] >= 0.5),
            "hybrid": int(ml["hybrid_flag"]),
            "lr_p": ml["lr_probability"], "cb_p": ml["codebert_probability"], "hy_p": ml["hybrid_score"],
            "first_line": r.code.splitlines()[0][:60],
        })
        if i % 10 == 0:
            print(f"  {i}/{len(df)}")
        time.sleep(1.5)

    res = pd.DataFrame(rows)
    OUT.mkdir(parents=True, exist_ok=True)
    res.to_csv(OUT / "check_set_rows.csv", index=False)

    lines = ["# Hand-written check set results", "", f"Snippets scored: {len(res)}", "",
             "| Model | Accuracy | Precision | Recall | F1 |", "|---|---|---|---|---|"]
    for col, title in [("rules", "Rules only"), ("lr", "Logistic regression only"),
                       ("codebert", "CodeBERT only"), ("hybrid", "Hybrid (live soft vote)")]:
        acc, prec, rec, f1, *_ = metrics(res["label"].tolist(), res[col].tolist())
        lines.append(f"| {title} | {acc:.3f} | {prec:.3f} | {rec:.3f} | {f1:.3f} |")
    acc, prec, rec, f1, tp, fp, fn, tn = metrics(res["label"].tolist(), res["hybrid"].tolist())
    lines += ["", f"Hybrid counts: TP={tp} FP={fp} FN={fn} TN={tn}", "",
              "## Hybrid accuracy by category", "", "| Category | Accuracy |", "|---|---|"]
    for cat, g in res.groupby("category"):
        lines.append(f"| {cat} | {(g['label'] == g['hybrid']).mean():.3f} |")
    wrong = res[res["label"] != res["hybrid"]]
    lines += ["", f"## Hybrid mistakes ({len(wrong)})", "",
              "| Expected | Category | Rules | LR | CodeBERT | Hybrid | First line |", "|---|---|---|---|---|---|---|"]
    for w in wrong.itertuples():
        exp = "vulnerable" if w.label == 1 else "safe"
        lines.append(f"| {exp} | {w.category} | {w.rules} | {w.lr_p:.2f} | {w.cb_p:.2f} | {w.hy_p:.2f} | `{w.first_line}` |")

    text = "\n".join(lines)
    print("\n" + text)
    (OUT / "check_set_eval.md").write_text(text, encoding="utf-8")
    print(f"\nSaved to {OUT / 'check_set_eval.md'}")


if __name__ == "__main__":
    main()