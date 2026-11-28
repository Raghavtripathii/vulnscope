
from collections import defaultdict

from app.ablation_stats import wilson_interval

DEFAULT_SLACK = 2


def label_hit(issues, label: dict, slack: int = DEFAULT_SLACK) -> bool:
    start, end = label["lines"]
    for issue in issues:
        if issue.vulnerability_class != label["class"] or issue.line_number is None:
            continue
        if start - slack <= issue.line_number <= end + slack:
            return True
    return False


def unmatched_issues(issues, labels: list[dict], slack: int = DEFAULT_SLACK) -> list:
   
    leftovers = []
    for issue in issues:
        near = False
        for label in labels:
            start, end = label["lines"]
            if (
                issue.vulnerability_class == label["class"]
                and issue.line_number is not None
                and start - slack <= issue.line_number <= end + slack
            ):
                near = True
                break
        if not near:
            leftovers.append(issue)
    return leftovers


def format_rate(hits: int, total: int) -> str:
    if total == 0:
        return "n/a"
    low, high = wilson_interval(hits, total)
    return f"{hits}/{total} = {100 * hits / total:.0f}% (95% CI {100 * low:.0f}-{100 * high:.0f}%)"


def summarise_rows(rows: list[dict]) -> list[str]:
    lines = ["| Group | Detected |", "|---|---|"]
    groups = defaultdict(lambda: [0, 0])
    for row in rows:
        for key in ("all", f"tier={row['tier']}", f"class={row['class']}", f"{row['tier']}/{row['class']}"):
            groups[key][1] += 1
            groups[key][0] += 1 if row["hit"] else 0
    for key in sorted(groups):
        hits, total = groups[key]
        lines.append(f"| {key} | {format_rate(hits, total)} |")
    return lines
