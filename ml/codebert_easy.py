"""Fine-tune CodeBERT on the easy Python/JavaScript dataset (Kaggle GPU notebook).

This is the "easy setting" experiment. The data comes from make_easy_dataset.py (snippets
generated from templates, not scraped from repos). It runs two split types:
  random   - templates are shared between train and test (easy, like SARD-style papers)
  heldout  - some template variants only appear in test (harder, more honest)

How to run on Kaggle:
  1. Upload the six CSV files in ml/data/easy/ as a Kaggle dataset.
  2. New notebook, add that dataset, turn on GPU (Settings -> Accelerator).
  3. Paste this file into one cell, run it. Results land in /kaggle/working/ (a results md/json plus
     codebert_easy_test_probs.csv, which the hybrid script needs).
"""
import os
import json
import time
import random
from pathlib import Path

import numpy as np
import pandas as pd
import torch
from torch.utils.data import Dataset, DataLoader
from transformers import AutoTokenizer, AutoModelForSequenceClassification, get_linear_schedule_with_warmup
from sklearn.metrics import (
    accuracy_score,
    confusion_matrix,
    precision_recall_fscore_support,
    roc_auc_score,
)

os.environ["TOKENIZERS_PARALLELISM"] = "false"

SEEDS = [42, 43, 44]
SPLITS = ["random", "heldout"]
MODEL_NAME = "microsoft/codebert-base"
MAX_LEN = 128  # snippets are short, so 128 tokens is plenty and keeps training fast
BATCH_SIZE = 32
EPOCHS = 3
LEARNING_RATE = 2e-5
WARMUP_RATIO = 0.1
OUT_DIR = Path("/kaggle/working")


def set_seed(value):
    random.seed(value)
    np.random.seed(value)
    torch.manual_seed(value)
    torch.cuda.manual_seed_all(value)


def find_file(name):
    for root, _, files in os.walk("/kaggle/input"):
        if name in files:
            return Path(root) / name
    raise FileNotFoundError(f"{name} not found under /kaggle/input")


class CodeDataset(Dataset):
    def __init__(self, frame):
        self.codes = frame["code"].astype(str).tolist()
        self.labels = frame["label"].astype(int).tolist()

    def __len__(self):
        return len(self.codes)

    def __getitem__(self, index):
        return self.codes[index], self.labels[index]


def make_collate(tokenizer):
    def collate(batch):
        texts, labels = zip(*batch)
        encoded = tokenizer(list(texts), truncation=True, max_length=MAX_LEN, padding=True, return_tensors="pt")
        out = dict(encoded)
        out["labels"] = torch.tensor(labels, dtype=torch.long)
        return out

    return collate


@torch.no_grad()
def predict_proba(model, loader, device):
    model.eval()
    chunks = []
    for batch in loader:
        inputs = {k: v.to(device) for k, v in batch.items() if k != "labels"}
        with torch.cuda.amp.autocast():
            logits = model(**inputs).logits
        chunks.append(torch.softmax(logits.float(), dim=-1)[:, 1].cpu().numpy())
    return np.concatenate(chunks)


def score(y_true, probs):
    pred = (probs >= 0.5).astype(int)
    precision, recall, f1, _ = precision_recall_fscore_support(y_true, pred, average="binary", pos_label=1, zero_division=0)
    tn, fp, fn, tp = confusion_matrix(y_true, pred, labels=[0, 1]).ravel()
    return {
        "accuracy": round(float(accuracy_score(y_true, pred)), 4),
        "precision": round(float(precision), 4),
        "recall": round(float(recall), 4),
        "f1": round(float(f1), 4),
        "roc_auc": round(float(roc_auc_score(y_true, probs)), 4),
        "confusion_tn_fp_fn_tp": [int(tn), int(fp), int(fn), int(tp)],
    }


def run_one(split_name, seed, tokenizer, collate, device):
    train_df = pd.read_csv(find_file(f"{split_name}_train.csv"))
    val_df = pd.read_csv(find_file(f"{split_name}_val.csv"))
    test_df = pd.read_csv(find_file(f"{split_name}_test.csv"))

    set_seed(seed)
    generator = torch.Generator()
    generator.manual_seed(seed)
    train_loader = DataLoader(CodeDataset(train_df), batch_size=BATCH_SIZE, shuffle=True, collate_fn=collate, generator=generator)
    val_loader = DataLoader(CodeDataset(val_df), batch_size=BATCH_SIZE * 2, shuffle=False, collate_fn=collate)
    test_loader = DataLoader(CodeDataset(test_df), batch_size=BATCH_SIZE * 2, shuffle=False, collate_fn=collate)

    model = AutoModelForSequenceClassification.from_pretrained(MODEL_NAME, num_labels=2).to(device)
    optimizer = torch.optim.AdamW(model.parameters(), lr=LEARNING_RATE, weight_decay=0.01)
    total_steps = len(train_loader) * EPOCHS
    scheduler = get_linear_schedule_with_warmup(optimizer, int(WARMUP_RATIO * total_steps), total_steps)
    scaler = torch.cuda.amp.GradScaler()

    best_val_acc, best_epoch, best_state = -1.0, 0, None
    started = time.time()
    for epoch in range(1, EPOCHS + 1):
        model.train()
        losses = []
        for batch in train_loader:
            batch = {k: v.to(device) for k, v in batch.items()}
            optimizer.zero_grad(set_to_none=True)
            with torch.cuda.amp.autocast():
                loss = model(**batch).loss
            scaler.scale(loss).backward()
            scaler.unscale_(optimizer)
            torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
            scaler.step(optimizer)
            scaler.update()
            scheduler.step()
            losses.append(loss.item())

        # Pick the best epoch on validation data only, never on the test set
        val_probs = predict_proba(model, val_loader, device)
        val_acc = float(accuracy_score(val_df["label"].values, (val_probs >= 0.5).astype(int)))
        print(f"{split_name} seed {seed} epoch {epoch} | train loss {np.mean(losses):.4f} | val accuracy {val_acc:.4f}")
        if val_acc > best_val_acc:
            best_val_acc, best_epoch = val_acc, epoch
            best_state = {k: v.detach().cpu().clone() for k, v in model.state_dict().items()}

    model.load_state_dict(best_state)
    test_probs = predict_proba(model, test_loader, device)
    result = {"split": split_name, "seed": seed, "best_epoch": best_epoch, "train_seconds": round(time.time() - started, 1)}
    result.update(score(test_df["label"].values, test_probs))

    # Per-class accuracy, so we can see which vulnerability type the model finds hard
    pred = (test_probs >= 0.5).astype(int)
    per_class = {}
    for category, group in test_df.assign(pred=pred).groupby("category"):
        per_class[category] = round(float((group["pred"] == group["label"]).mean()), 4)
    result["per_class_accuracy"] = per_class
    return result, test_probs


def main():
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print("device:", device)
    tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)
    collate = make_collate(tokenizer)

    results = []
    prob_rows = []
    for split_name in SPLITS:
        for seed in SEEDS:
            result, test_probs = run_one(split_name, seed, tokenizer, collate, device)
            results.append(result)
            # Keep every test probability so the hybrid script can combine them later
            prob_rows.append(pd.DataFrame({"split": split_name, "seed": seed, "row_id": range(len(test_probs)), "prob": test_probs}))

    (OUT_DIR / "codebert_easy_results.json").write_text(json.dumps(results, indent=2))
    pd.concat(prob_rows).to_csv(OUT_DIR / "codebert_easy_test_probs.csv", index=False)

    lines = [
        "# CodeBERT on the easy dataset (template-generated Python/JavaScript snippets)",
        "",
        "Threshold 0.5. Best epoch chosen on validation data. Test set never used for choices.",
        "",
        "| Split | Seed | Accuracy | Precision | Recall | F1 | ROC-AUC |",
        "|---|---|---|---|---|---|---|",
    ]
    for r in results:
        lines.append(f"| {r['split']} | {r['seed']} | {r['accuracy']} | {r['precision']} | {r['recall']} | {r['f1']} | {r['roc_auc']} |")
    lines += ["", "| Split | Metric | Mean over seeds |", "|---|---|---|"]
    for split_name in SPLITS:
        subset = [r for r in results if r["split"] == split_name]
        for metric in ["accuracy", "precision", "recall", "f1", "roc_auc"]:
            lines.append(f"| {split_name} | {metric} | {np.mean([r[metric] for r in subset]):.4f} |")
    (OUT_DIR / "codebert_easy_results.md").write_text("\n".join(lines))
    print("\n".join(lines))


if __name__ == "__main__":
    main()
