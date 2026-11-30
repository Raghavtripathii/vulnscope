"""Combine the rule tools, logistic regression and CodeBERT into one experimental verdict.

The rule tools still produce all the findings. This only adds a "second opinion" score,
so a wrong ML guess can never create a fake finding or a made-up explanation.
"""
import logging
from pathlib import Path

from app.config import settings
from app.ml import codebert_model, lr_model

log = logging.getLogger(__name__)

CHUNK_LINES = 40  # the models were trained on single functions, so long files are scored in pieces
MAX_CHUNKS = 10
THRESHOLD = 0.5


def split_chunks(code: str) -> list[str]:
    lines = code.splitlines()
    chunks = []
    for start in range(0, len(lines), CHUNK_LINES):
        piece = "\n".join(lines[start : start + CHUNK_LINES])
        if piece.strip():
            chunks.append(piece)
    return chunks[:MAX_CHUNKS]


def assess(code: str, rule_flag: bool) -> dict | None:
    """Return the ML second opinion, or None if ML is switched off or anything goes wrong."""
    if not settings.ml_enabled:
        return None
    try:
        models_dir = Path(settings.ml_models_dir)
        lr_path = str(models_dir / "lr_model.json")
        chunks = split_chunks(code)
        if not chunks:
            return None
        lr_probability = max(lr_model.score(chunk, lr_path) for chunk in chunks)
        codebert_probability = max(codebert_model.score(chunk, str(models_dir)) for chunk in chunks)
        # Equal-weight soft vote: rules (0 or 1), logistic regression and CodeBERT
        hybrid_score = (float(rule_flag) + lr_probability + codebert_probability) / 3.0
        return {
            "lr_probability": round(lr_probability, 4),
            "codebert_probability": round(codebert_probability, 4),
            "hybrid_score": round(hybrid_score, 4),
            "hybrid_flag": hybrid_score >= THRESHOLD,
            "experimental": True,
        }
    except Exception:
        # The ML part is optional. A failure here must never break a normal scan.
        log.exception("ML second opinion failed, continuing without it")
        return None
