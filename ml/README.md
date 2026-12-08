# VulnScope ML

Dataset building, baselines, CodeBERT fine-tuning, ONNX export and evaluation. Nothing here runs in the web request path except the exported models that the backend loads when `ML_ENABLED=true`.

Read the findings first: [`docs/phase2-decisions.md`](../docs/phase2-decisions.md). The short version is that on real before/after-fix code from CVEfixes every method, CodeBERT included, scores close to chance, and the deployed second opinion is trained on a synthetic dataset and is labelled experimental.

## Setup

```bash
cd ml
python -m venv .venv
.venv\Scripts\activate          # Windows; use `source .venv/bin/activate` on Linux or macOS
pip install -r requirements.txt
```

Fine-tuning CodeBERT needs a GPU. It was run on Kaggle; `onnx_vs_torch.py` and `export_onnx.py` need `torch`, `transformers` and `onnx` in addition to the list above.

## Scripts by stage

| Stage | Scripts |
|---|---|
| Real-world dataset (CVEfixes) | `build_dataset.py`, `decompress_sql.py`, `explore_data.py`, `audit_dataset.py`, `quality_filters.py`, `clean_dataset.py` |
| Baselines | `baseline.py`, `baseline_clean.py`, `baseline_predictions.py`, `run_detectors.py`, `rule_config_diff.py` |
| CodeBERT | `codebert_finetune.py`, `codebert_multiseed.py`, `fetch_codebert_tokenizer.py` |
| Comparison and statistics | `three_way_clean.py`, `three_way_table.py`, `clean_compare.py`, `bootstrap_compare.py`, `pair_agreement.py`, `pair_bootstrap.py`, `error_analysis.py`, `hybrid_combiner.py` |
| Synthetic "easy" dataset (deployed models) | `make_easy_dataset.py`, `codebert_easy.py`, `codebert_easy_final.py`, `hybrid_easy.py`, `live_eval_easy.py`, `save_lr_model_easy.py` |
| Hand-written check set | `make_check_set.py`, `eval_check_set.py` |
| Export for the backend | `export_onnx.py`, `onnx_vs_torch.py`, `save_lr_model.py` |

Results are written to `ml/results`. Large data files and model weights are not stored in git.

## Models the backend loads

The backend expects this folder layout (`ML_MODELS_DIR`):

```
lr_model.json                       logistic regression weights (small, in the repo under ml/models)
onnx/codebert_int8.onnx             quantised CodeBERT, about 126 MB, not in git
codebert_tokenizer/tokenizer.json   tokenizer, fetched with fetch_codebert_tokenizer.py
```

## Honest summary of the evidence

- **Real code (CVEfixes, cleaned test set of 3,114 functions):** ROC-AUC 0.559 for CodeBERT, about 0.55 for TF-IDF + logistic regression, 0.50 for a length-only baseline. See `results/three_way_clean.md` and `results/bootstrap_results.md`.
- **Synthetic set:** perfect on its own random split, 0.81 accuracy on a held-out split. See `results/easy/hybrid_easy.md`.
- **64 hand-written snippets:** rules alone reach 84.4% accuracy, the hybrid 82.8%, with higher recall and lower precision. See `results/easy/check_set_eval.md`.
