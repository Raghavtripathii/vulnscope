"""CodeBERT second opinion, run on the CPU with the int8 ONNX export.

Needs two things inside the models folder:
    onnx/codebert_int8.onnx
    codebert_tokenizer/tokenizer.json
The model is loaded the first time it is used, then kept in memory.
"""
from functools import lru_cache
from pathlib import Path

import numpy as np
import onnxruntime as ort
from tokenizers import Tokenizer

MAX_LEN = 256  # same limit the model was trained and exported with


@lru_cache(maxsize=1)
def _load(models_dir: str):
    base = Path(models_dir)
    tokenizer = Tokenizer.from_file(str(base / "codebert_tokenizer" / "tokenizer.json"))
    tokenizer.enable_truncation(max_length=MAX_LEN)
    options = ort.SessionOptions()
    options.intra_op_num_threads = 2
    session = ort.InferenceSession(
        str(base / "onnx" / "codebert_int8.onnx"), options, providers=["CPUExecutionProvider"]
    )
    return tokenizer, session


def score(code: str, models_dir: str) -> float:
    """Probability (0 to 1) that the code is vulnerable, according to CodeBERT."""
    tokenizer, session = _load(models_dir)
    encoded = tokenizer.encode(code)
    input_ids = np.array([encoded.ids], dtype=np.int64)
    attention_mask = np.array([encoded.attention_mask], dtype=np.int64)
    logits = session.run(None, {"input_ids": input_ids, "attention_mask": attention_mask})[0]
    shifted = logits - logits.max(axis=1, keepdims=True)
    weights = np.exp(shifted)
    return float((weights / weights.sum(axis=1, keepdims=True))[0, 1])
