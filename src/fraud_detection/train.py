"""Train an XGBoost fraud classifier and log everything to MLflow.

Run:  poetry run train
"""
from __future__ import annotations

from pathlib import Path

import joblib
import mlflow
import mlflow.sklearn
import pandas as pd
from mlflow.models import infer_signature
from sklearn.metrics import (
    average_precision_score,
    classification_report,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)
from xgboost import XGBClassifier

from fraud_detection.data import ROOT, load_config, prepare


def _load_splits(cfg: dict):
    out = ROOT / cfg["data"]["processed_path"]
    if not (out / "X_train.parquet").exists():
        prepare(cfg)
    X_train = pd.read_parquet(out / "X_train.parquet")
    X_test = pd.read_parquet(out / "X_test.parquet")
    y_train = pd.read_parquet(out / "y_train.parquet").squeeze("columns")
    y_test = pd.read_parquet(out / "y_test.parquet").squeeze("columns")
    return X_train, X_test, y_train, y_test


def main() -> None:
    cfg = load_config()
    mlflow.set_tracking_uri(cfg["mlflow"]["tracking_uri"])
    mlflow.set_experiment(cfg["mlflow"]["experiment_name"])

    X_train, X_test, y_train, y_test = _load_splits(cfg)
    params = cfg["model"]["params"]

    with mlflow.start_run() as run:
        mlflow.log_params(params)
        model = XGBClassifier(
            **params,
            n_jobs=-1,
            random_state=cfg["data"]["random_state"],
        )
        model.fit(X_train, y_train)

        proba = model.predict_proba(X_test)[:, 1]
        preds = (proba >= 0.5).astype(int)
        metrics = {
            "roc_auc": roc_auc_score(y_test, proba),
            "pr_auc": average_precision_score(y_test, proba),  # key metric for imbalance
            "precision": precision_score(y_test, preds, zero_division=0),
            "recall": recall_score(y_test, preds, zero_division=0),
            "f1": f1_score(y_test, preds, zero_division=0),
        }
        mlflow.log_metrics(metrics)
        signature = infer_signature(X_test, preds)
        mlflow.sklearn.log_model(
            model,
            artifact_path="model",
            registered_model_name=cfg["mlflow"]["registered_model_name"],
            signature=signature,
            input_example=X_test.head(5),
        )

        models_dir = ROOT / "models"
        models_dir.mkdir(exist_ok=True)
        joblib.dump(model, models_dir / "model.joblib")

        print("[train] metrics:", {k: round(v, 4) for k, v in metrics.items()})
        print(classification_report(y_test, preds, digits=4))
        print(f"[train] MLflow run_id: {run.info.run_id}")


if __name__ == "__main__":
    main()
