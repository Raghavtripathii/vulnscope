# Detector comparison and hybrid on the easy dataset

Template-generated Python/JavaScript snippets (see make_easy_dataset.py). Threshold 0.5. Test split only.

## random split

| Detector | Accuracy | Precision | Recall | F1 | ROC-AUC |
|---|---|---|---|---|---|
| Rules (Semgrep + Bandit/ESLint) | 0.7219 | 0.8297 | 0.5525 | 0.6633 | - |
| TF-IDF + Logistic Regression | 1.0 | 1.0 | 1.0 | 1.0 | 1.0 |
| CodeBERT (seed average) | 1.0 | 1.0 | 1.0 | 1.0 | 1.0 |
| Hybrid: majority vote (2 of 3) | 1.0 | 1.0 | 1.0 | 1.0 | - |
| Hybrid: soft vote (average score) | 1.0 | 1.0 | 1.0 | 1.0 | 1.0 |
| Hybrid: ML only (LR + CodeBERT average) | 1.0 | 1.0 | 1.0 | 1.0 | 1.0 |

## heldout split

| Detector | Accuracy | Precision | Recall | F1 | ROC-AUC |
|---|---|---|---|---|---|
| Rules (Semgrep + Bandit/ESLint) | 0.8125 | 1.0 | 0.625 | 0.7692 | - |
| TF-IDF + Logistic Regression | 0.7025 | 0.8092 | 0.53 | 0.6405 | 0.9223 |
| CodeBERT (seed average) | 0.8067 | 0.8552 | 0.7383 | 0.7925 | 0.9246 |
| Hybrid: majority vote (2 of 3) | 0.8067 | 0.8552 | 0.7383 | 0.7925 | - |
| Hybrid: soft vote (average score) | 0.8092 | 0.856 | 0.7433 | 0.7957 | 0.9598 |
| Hybrid: ML only (LR + CodeBERT average) | 0.8025 | 0.8538 | 0.73 | 0.7871 | 0.9228 |