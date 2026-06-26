# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this is

End-to-end MLOps pipeline for a real-time credit-card fraud-detection model, targeting GCP Vertex AI. The closed loop is: train → register → deploy → monitor → auto-retrain on drift. The repo is being built incrementally against a 15-day roadmap (see `../roadmap.txt` / `../DevOps_MLOps_AI_Roadmap_2026.pdf`); the local Python pipeline (data + training + MLflow) is complete, while GCP/serving/monitoring layers are scaffolded but not yet wired up (the `gcp` config block and the `gcp` Poetry group are placeholders for "Day 4+").

## Commands

```bash
poetry install                  # core deps only
poetry install --with gcp       # add DVC/GCS, Vertex AI, KFP, Evidently, BentoML (optional group)
poetry install --with dev       # add pytest + ruff

poetry run prepare-data         # data.py:main — build stratified train/test parquet splits
poetry run train                # train.py:main — train XGBoost, log to MLflow, register model, dump model.joblib
mlflow ui --backend-store-uri sqlite:///mlflow.db   # browse experiments + Model Registry

poetry run pytest               # run tests
poetry run pytest tests/test_data.py::test_synthetic_is_imbalanced   # single test
poetry run ruff check .         # lint
```

`poetry run train` auto-runs `prepare()` if the parquet splits are missing, so `train` alone is enough from a clean checkout.

## Architecture

Three source files under `src/fraud_detection/`, all driven by one central config:

- **`config/config.yaml`** — single source of truth for data paths, split params, XGBoost hyperparameters, and MLflow URIs. Code reads from it rather than hardcoding; change behavior here, not in the modules.
- **`data.py`** — `prepare()` loads raw data, does a **stratified** train/test split, and writes four parquet files (`X_train`, `X_test`, `y_train`, `y_test`) to `data/processed/`. `ROOT` is resolved as two levels up from this file and **all paths in the codebase are relative to `ROOT`**, so commands work regardless of CWD.
- **`train.py`** — loads splits, trains `XGBClassifier`, logs params/metrics/model to MLflow, registers under `fraud-detection-xgb`, and also dumps `models/model.joblib`.

### Two design points that matter

1. **Real-vs-synthetic data fallback.** `load_raw()` uses the real Kaggle `creditcard.csv` if present at `data/raw/`, otherwise generates a synthetic ~0.2% fraud dataset via `make_classification` so the *entire* pipeline runs end-to-end before Kaggle is wired up. Both paths produce the same 30-feature + `Class` schema (`V1..V28`, `Amount`, `Time`). To get real headline metrics, drop `creditcard.csv` into `data/raw/` and rerun — no code change needed.

2. **Imbalanced-classification rigor.** Fraud is the rare positive class (~0.2%). The primary metric is **PR-AUC (`pr_auc` / `average_precision_score`)**, not ROC-AUC, and imbalance is handled via `scale_pos_weight` and `eval_metric: aucpr` in config. When changing the model or thresholds, optimize for PR-AUC/recall, not accuracy.

### MLflow

Tracking + Model Registry both use the local SQLite backend (`sqlite:///mlflow.db`) — SQLite is required for the registry to work. Run artifacts land in `mlruns/`. Both `mlflow.db` and `mlruns/` are gitignored (intended to be DVC-tracked alongside `data/` and `models/`).

## Conventions

- Python 3.12, Poetry for deps, Ruff for lint.
- GCP/serving deps live in the **optional** `gcp` Poetry group — don't add them to the core dependency list.
- Generated/large artifacts (`data/`, `models/`, `mlruns/`, `mlflow.db`, `*.parquet`, `*.joblib`) are gitignored and DVC-tracked, not committed to git.
