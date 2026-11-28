from types import SimpleNamespace

from app.recall_eval import format_rate, label_hit, summarise_rows, unmatched_issues


def issue(cls, line):
    return SimpleNamespace(vulnerability_class=cls, line_number=line)


LABEL = {"class": "sql_injection", "lines": [261, 265]}


def test_hit_inside_the_labelled_lines():
    assert label_hit([issue("sql_injection", 262)], LABEL) is True


def test_hit_within_the_slack_margin():
    assert label_hit([issue("sql_injection", 259)], LABEL) is True
    assert label_hit([issue("sql_injection", 267)], LABEL) is True


def test_miss_outside_the_margin():
    assert label_hit([issue("sql_injection", 258)], LABEL) is False
    assert label_hit([issue("sql_injection", 268)], LABEL) is False


def test_wrong_class_is_a_miss():
    assert label_hit([issue("xss", 262)], LABEL) is False


def test_issue_without_a_line_never_hits():
    assert label_hit([issue("sql_injection", None)], LABEL) is False


def test_unmatched_issues_are_listed_for_review():
    labels = [LABEL]
    issues = [issue("sql_injection", 262), issue("sql_injection", 300), issue("xss", 262)]
    left = unmatched_issues(issues, labels)
    assert [(i.vulnerability_class, i.line_number) for i in left] == [("sql_injection", 300), ("xss", 262)]


def test_format_rate_handles_empty_and_normal():
    assert format_rate(0, 0) == "n/a"
    assert format_rate(5, 10).startswith("5/10 = 50%")


def test_summary_counts_by_group():
    rows = [
        {"class": "hardcoded_secret", "tier": "core", "hit": True},
        {"class": "hardcoded_secret", "tier": "core", "hit": False},
        {"class": "broken_authentication", "tier": "broader", "hit": False},
    ]
    text = "\n".join(summarise_rows(rows))
    assert "| all | 1/3" in text
    assert "| tier=core | 1/2" in text
    assert "| class=broken_authentication | 0/1" in text
