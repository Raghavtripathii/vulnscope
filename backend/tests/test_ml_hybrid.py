import json

import pytest

from app.config import settings
from app.ml import codebert_model, hybrid, lr_model


@pytest.fixture
def ml_on(tmp_path, monkeypatch):
    # A tiny hand-made logistic regression: the token "execute" pushes the score up
    model = {
        "token_pattern": r"[A-Za-z_][A-Za-z0-9_]*|[^\sA-Za-z0-9_]",
        "vocabulary": {"execute": 0, "safe": 1},
        "idf": [1.0, 1.0],
        "coef": [4.0, -4.0],
        "intercept": 0.0,
    }
    (tmp_path / "lr_model.json").write_text(json.dumps(model), encoding="utf-8")
    lr_model._load.cache_clear()
    monkeypatch.setattr(settings, "ml_enabled", True)
    monkeypatch.setattr(settings, "ml_models_dir", str(tmp_path))
    return tmp_path


def test_returns_none_when_ml_is_off(monkeypatch):
    monkeypatch.setattr(settings, "ml_enabled", False)
    assert hybrid.assess("cur.execute(query)", rule_flag=True) is None


def test_lr_scores_follow_the_saved_weights(ml_on):
    path = str(ml_on / "lr_model.json")
    assert lr_model.score("execute", path) > 0.9
    assert lr_model.score("safe", path) < 0.1
    assert lr_model.score("nothing known here", path) == 0.5


def test_soft_vote_flags_when_all_three_agree(ml_on, monkeypatch):
    monkeypatch.setattr(codebert_model, "score", lambda code, models_dir: 0.6)
    result = hybrid.assess("cur.execute(query)", rule_flag=True)
    assert result["hybrid_flag"] is True
    assert result["experimental"] is True
    assert result["codebert_probability"] == 0.6
    assert result["hybrid_score"] == pytest.approx((1 + result["lr_probability"] + 0.6) / 3, abs=1e-3)


def test_soft_vote_does_not_flag_clean_looking_code(ml_on, monkeypatch):
    monkeypatch.setattr(codebert_model, "score", lambda code, models_dir: 0.1)
    result = hybrid.assess("safe", rule_flag=False)
    assert result["hybrid_flag"] is False


def test_long_code_is_scored_in_pieces_and_the_highest_piece_wins(ml_on, monkeypatch):
    seen = []

    def fake_codebert(code, models_dir):
        seen.append(code)
        return 0.9 if "execute" in code else 0.1

    monkeypatch.setattr(codebert_model, "score", fake_codebert)
    code = "\n".join(["x = 1"] * 100 + ["cur.execute(query)"])
    result = hybrid.assess(code, rule_flag=False)
    assert len(seen) > 1
    assert result["codebert_probability"] == 0.9


def test_a_broken_model_never_breaks_the_scan(tmp_path, monkeypatch):
    monkeypatch.setattr(settings, "ml_enabled", True)
    monkeypatch.setattr(settings, "ml_models_dir", str(tmp_path))  # folder has no model files
    lr_model._load.cache_clear()
    assert hybrid.assess("cur.execute(query)", rule_flag=True) is None


def test_empty_code_gives_no_assessment(ml_on):
    assert hybrid.assess("   \n\n", rule_flag=False) is None
