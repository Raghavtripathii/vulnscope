"""Save the CodeBERT tokenizer next to the model files so the backend can load it offline.

Run with the python that has transformers installed (the venv-onnx one):
    python ml/fetch_codebert_tokenizer.py   (use the python from the venv-onnx environment)
"""
import sys

from transformers import AutoTokenizer

out = sys.argv[1] if len(sys.argv) > 1 else "D:/vulnscope-data/models/codebert_tokenizer"
tokenizer = AutoTokenizer.from_pretrained("microsoft/codebert-base")
tokenizer.save_pretrained(out)
print("saved tokenizer to", out)
