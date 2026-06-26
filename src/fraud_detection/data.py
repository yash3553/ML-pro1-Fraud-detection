"""Data loading and preparation for the fraud-detection pipeline.

Supports the real Kaggle "Credit Card Fraud Detection" dataset
(data/raw/creditcard.csv) and falls back to a synthetic, highly imbalanced
dataset so the whole pipeline runs end-to-end before Kaggle is wired up.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
import yaml
from sklearn.datasets import make_classification
from sklearn.model_selection import train_test_split

# repo root = two levels up from src/fraud_detection/data.py
ROOT = Path(__file__).resolve().parents[2]


def load_config(path: str = "config/config.yaml") -> dict:
    with open(ROOT / path, encoding="utf-8") as f:
        return yaml.safe_load(f)


def _synthetic(n_rows: int, random_state: int) -> pd.DataFrame:
    """Generate a credit-card-like, ~0.2% fraud imbalanced dataset."""
    X, y = make_classification(
        n_samples=n_rows,
        n_features=30,
        n_informative=12,
        n_redundant=6,
        weights=[0.998, 0.002],
        flip_y=0.001,
        class_sep=1.2,
        random_state=random_state,
    )
    cols = [f"V{i}" for i in range(1, 29)] + ["Amount", "Time"]
    df = pd.DataFrame(X, columns=cols)
    df["Amount"] = np.abs(df["Amount"]) * 250.0
    df["Time"] = np.abs(df["Time"]) * 10000.0
    df["Class"] = y
    return df


def load_raw(cfg: dict) -> pd.DataFrame:
    raw = ROOT / cfg["data"]["raw_path"]
    if raw.exists():
        print(f"[data] Loading real dataset: {raw}")
        return pd.read_csv(raw)
    print("[data] Real dataset not found -> generating synthetic imbalanced data.")
    return _synthetic(cfg["data"]["synthetic_rows"], cfg["data"]["random_state"])


def prepare(cfg: dict | None = None) -> Path:
    """Load raw data, stratified train/test split, write parquet splits."""
    cfg = cfg or load_config()
    df = load_raw(cfg)

    X = df.drop(columns=["Class"])
    y = df["Class"]
    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=cfg["data"]["test_size"],
        random_state=cfg["data"]["random_state"],
        stratify=y,
    )

    out = ROOT / cfg["data"]["processed_path"]
    out.mkdir(parents=True, exist_ok=True)
    splits = {"X_train": X_train, "X_test": X_test, "y_train": y_train, "y_test": y_test}
    for name, obj in splits.items():
        frame = obj.to_frame() if isinstance(obj, pd.Series) else obj
        frame.to_parquet(out / f"{name}.parquet")

    print(
        f"[data] Wrote splits to {out} | train={len(X_train)} test={len(X_test)} "
        f"fraud_rate={y.mean():.4f}"
    )
    return out


def main() -> None:
    prepare()


if __name__ == "__main__":
    main()
