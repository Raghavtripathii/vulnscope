"""Train the final CodeBERT for the live scan on the easy dataset, then export it for the CPU.

Kaggle GPU notebook, two cells:
  cell 1:  !pip install -q onnx onnxruntime
  cell 2:  paste this whole file and run it

It trains on random_train.csv (every template variant), picks the best epoch on
random_val.csv, exports to ONNX, shrinks it to int8, and checks the int8 file gives the
same answers as the trained model. Download /kaggle/working/codebert_int8.onnx afterwards.
"""
import os
import random
from pathlib import Path

import numpy as np
import pandas as pd
import torch
from onnxruntime import InferenceSession
from onnxruntime.quantization import QuantType, quantize_dynamic
from sklearn.metrics import accuracy_score
from torch.utils.data import DataLoader
from transformers import AutoModelForSequenceClassification, AutoTokenizer, get_linear_schedule_with_warmup

os.environ["TOKENIZERS_PARALLELISM"] = "false"

SEED = 42
MODEL_NAME = "microsoft/codebert-base"
MAX_LEN = 256  # same limit the backend uses
BATCH_SIZE = 32
EPOCHS = 2
LEARNING_RATE = 2e-5
OUT_DIR = Path("/kaggle/working")


def find_file(name):
    for root, _, files in os.walk("/kaggle/input"):
        if name in files:
            return Path(root) / name
    raise FileNotFoundError(f"{name} not found under /kaggle/input")


def make_loader(frame, tokenizer, shuffle):
    rows = list(zip(frame["code"].astype(str), frame["label"].astype(int)))

    def collate(batch):
        texts, labels = zip(*batch)
        encoded = tokenizer(list(texts), truncation=True, max_length=MAX_LEN, padding=True, return_tensors="pt")
        out = dict(encoded)
        out["labels"] = torch.tensor(labels, dtype=torch.long)
        return out

    return DataLoader(rows, batch_size=BATCH_SIZE, shuffle=shuffle, collate_fn=collate)


@torch.no_grad()
def predict(model, loader, device):
    model.eval()
    chunks = []
    for batch in loader:
        inputs = {k: v.to(device) for k, v in batch.items() if k != "labels"}
        chunks.append(torch.softmax(model(**inputs).logits.float(), dim=-1)[:, 1].cpu().numpy())
    return np.concatenate(chunks)


def main():
    random.seed(SEED)
    np.random.seed(SEED)
    torch.manual_seed(SEED)
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print("device:", device)

    train = pd.read_csv(find_file("random_train.csv"))
    val = pd.read_csv(find_file("random_val.csv"))
    test = pd.read_csv(find_file("random_test.csv"))

    tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)
    model = AutoModelForSequenceClassification.from_pretrained(MODEL_NAME, num_labels=2).to(device)
    train_loader = make_loader(train, tokenizer, shuffle=True)
    val_loader = make_loader(val, tokenizer, shuffle=False)

    optimizer = torch.optim.AdamW(model.parameters(), lr=LEARNING_RATE, weight_decay=0.01)
    total_steps = len(train_loader) * EPOCHS
    scheduler = get_linear_schedule_with_warmup(optimizer, int(0.1 * total_steps), total_steps)

    best_acc, best_state = -1.0, None
    for epoch in range(1, EPOCHS + 1):
        model.train()
        for batch in train_loader:
            batch = {k: v.to(device) for k, v in batch.items()}
            optimizer.zero_grad(set_to_none=True)
            loss = model(**batch).loss
            loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
            optimizer.step()
            scheduler.step()
        val_acc = accuracy_score(val["label"].values, (predict(model, val_loader, device) >= 0.5).astype(int))
        print(f"epoch {epoch} | val accuracy {val_acc:.4f}")
        if val_acc > best_acc:
            best_acc = val_acc
            best_state = {k: v.detach().cpu().clone() for k, v in model.state_dict().items()}
    model.load_state_dict(best_state)

    # ---- export to ONNX (CPU), same settings as ml/export_onnx.py
    model = model.to("cpu").eval()
    model.config.return_dict = False
    sample = tokenizer("def example(value):\n    return value", return_tensors="pt",
                       padding="max_length", truncation=True, max_length=MAX_LEN)
    fp32_path = OUT_DIR / "codebert_fp32.onnx"
    int8_path = OUT_DIR / "codebert_int8.onnx"
    with torch.no_grad():
        torch.onnx.export(
            model,
            (sample["input_ids"], sample["attention_mask"]),
            str(fp32_path),
            input_names=["input_ids", "attention_mask"],
            output_names=["logits"],
            dynamic_axes={
                "input_ids": {0: "batch", 1: "sequence"},
                "attention_mask": {0: "batch", 1: "sequence"},
                "logits": {0: "batch"},
            },
            opset_version=14,
            do_constant_folding=True,
            dynamo=False,
        )
    quantize_dynamic(str(fp32_path), str(int8_path), weight_type=QuantType.QInt8)
    fp32_path.unlink()  # keep the download small

    # ---- check: the int8 file must agree with the trained model
    check = test.sample(200, random_state=SEED)
    texts = check["code"].astype(str).tolist()
    with torch.no_grad():
        encoded = tokenizer(texts, truncation=True, max_length=MAX_LEN, padding=True, return_tensors="pt")
        reference = torch.softmax(model(encoded["input_ids"], encoded["attention_mask"])[0], dim=-1)[:, 1].numpy()
    session = InferenceSession(str(int8_path), providers=["CPUExecutionProvider"])
    got = []
    for text in texts:
        enc = tokenizer(text, truncation=True, max_length=MAX_LEN, return_tensors="np")
        logits = session.run(None, {"input_ids": enc["input_ids"].astype(np.int64),
                                    "attention_mask": enc["attention_mask"].astype(np.int64)})[0]
        shifted = logits - logits.max(axis=1, keepdims=True)
        got.append((np.exp(shifted) / np.exp(shifted).sum(axis=1, keepdims=True))[0, 1])
    got = np.array(got)
    print("int8 file size (MB):", round(int8_path.stat().st_size / 1e6))
    print("largest probability difference int8 vs trained model:", round(float(np.abs(got - reference).max()), 4))
    print("same yes/no answer as trained model:", round(float(np.mean((got >= 0.5) == (reference >= 0.5))), 4))
    print("accuracy of int8 file on 200 random_test snippets (easy, not a real-world number):",
          round(float(np.mean((got >= 0.5) == check["label"].values.astype(bool))), 4))


if __name__ == "__main__":
    main()
