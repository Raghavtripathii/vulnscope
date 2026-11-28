"""Recall check on public, intentionally vulnerable apps (OWASP NodeGoat, PyGoat, Vulnerable-Flask-App).

Every labelled vulnerability in recall_ground_truth.json is looked up in the real detector
output for its file. A label counts as detected when an issue of the same class sits on or
within 2 lines of the labelled lines. Files where a detector did not finish are reported
and left out of the rates, not counted as misses.

Issues that match no label are listed for manual review. They are NOT counted as false
positives, because the labels are not exhaustive.

Run inside the backend container:
  docker compose exec -w /app -e PYTHONPATH=/app backend python scripts/recall_eval.py --corpus /tmp/corpus --out /tmp/recall_out
"""

import argparse
import csv
import json
from collections import defaultdict
from pathlib import Path

from app.explanations.grouping import group_findings
from app.recall_eval import DEFAULT_SLACK, label_hit, summarise_rows, unmatched_issues
from app.scanner import scan_with_status

HERE = Path(__file__).resolve().parent
LANGUAGE_BY_SUFFIX = {".py": "python", ".js": "javascript"}


def log(message: str) -> None:
    print(message, flush=True)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--corpus", required=True, help="folder that contains the cloned apps")
    parser.add_argument("--truth", default=str(HERE / "recall_ground_truth.json"))
    parser.add_argument("--out", default="/tmp/recall_out")
    parser.add_argument("--slack", type=int, default=DEFAULT_SLACK)
    args = parser.parse_args()

    truth = json.loads(Path(args.truth).read_text(encoding="utf-8"))
    corpus = Path(args.corpus)
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)

    by_file = defaultdict(list)
    for label in truth["labels"]:
        by_file[label["file"]].append(label)

    rows, skipped, review = [], [], []
    for number, (relative, labels) in enumerate(sorted(by_file.items()), start=1):
        log(f"[{number}/{len(by_file)}] {relative}")
        path = corpus / relative
        language = LANGUAGE_BY_SUFFIX.get(path.suffix)
        if language is None or not path.is_file():
            skipped.append({"file": relative, "reason": "file missing or unsupported type"})
            continue
        scan = scan_with_status(path.read_text(encoding="utf-8", errors="replace"), language)
        if not scan.complete:
            skipped.append({"file": relative, "reason": f"a detector did not finish: {scan.detectors}"})
            continue
        issues = group_findings(scan.findings)
        for label in labels:
            rows.append({**label, "hit": label_hit(issues, label, args.slack)})
        for item in unmatched_issues(issues, labels, args.slack):
            review.append(
                {
                    "file": relative,
                    "line": item.line_number,
                    "class": item.vulnerability_class,
                    "cwe": item.cwe,
                    "snippet": (item.code_snippet or "")[:120],
                }
            )

    lines = ["# Recall on public vulnerable apps", ""]
    lines.append(f"Labels: {len(truth['labels'])}. Scored: {len(rows)}. Files skipped: {len(skipped)}.")
    for item in skipped:
        lines.append(f"- skipped {item['file']}: {item['reason']}")
    lines += ["", *summarise_rows(rows), "", "## Missed labels", ""]
    missed = [row for row in rows if not row["hit"]]
    if not missed:
        lines.append("None.")
    for row in missed:
        lines.append(f"- {row['id']} ({row['class']}, {row['tier']}, source={row['source']}) {row['file']}:{row['lines'][0]}")
    lines += [
        "",
        f"Issues that matched no label (need manual review, not counted as false positives): {len(review)}",
        "",
        "Limits: the labels are hand-made and not exhaustive; 'detected' means the right class "
        f"within {args.slack} lines, not that the explanation or fix is right; 3 apps, one run.",
    ]
    (out / "summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    (out / "results.json").write_text(
        json.dumps({"rows": rows, "skipped": skipped, "unmatched": review, "apps": truth["apps"]}, indent=2),
        encoding="utf-8",
    )
    with (out / "review_unmatched.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=["file", "line", "class", "cwe", "snippet", "verdict"])
        writer.writeheader()
        for item in review:
            writer.writerow({**item, "verdict": ""})
    log("\n".join(lines))


if __name__ == "__main__":
    main()
