# Fraud-Detection MLOps Platform

> End-to-end MLOps pipeline on **GCP Vertex AI** for a real-time fraud-detection model that **automatically retrains when data drifts** — train → register → deploy → monitor → auto-retrain.

## Architecture

```
Kaggle/synthetic data ──> DVC (GCS remote) ──> Vertex AI Pipeline (KFP)
                                                      │
                              XGBoost train ──> MLflow tracking + Model Registry
                                                      │
                                          Vertex AI Model Registry
                                                      │
                            ┌─────────────────────────┴───────────────────┐
                       Cloud Run (BentoML, scale-to-zero)        Vertex AI Endpoint
                                                      │
                  Prometheus/Grafana metrics  +  Evidently drift detection
                                                      │
                  GitHub Actions: drift detected → retrain → register → canary
```

## Tech Stack

| Layer | Tools |
|-------|-------|
| Modeling | scikit-learn, XGBoost |
| Experiment tracking / registry | MLflow |
| Data versioning | DVC + GCS |
| Orchestration | Vertex AI Pipelines (serverless KFP) |
| Feature store | Feast (lightweight) |
| Serving | BentoML, Cloud Run, Vertex AI Endpoint |
| Monitoring / drift | Prometheus, Grafana, Evidently AI |
| CI/CD | GitHub Actions |

## What This Demonstrates
- MLOps lifecycle: experiment tracking, model registry, data versioning, serving, monitoring
- GCP-native ML: Vertex AI Pipelines, Model Registry, Endpoints
- Imbalanced-classification rigor (PR-AUC, `scale_pos_weight`)
- Automated, drift-triggered retraining (closed MLOps loop)

## Quantified Results
- ✅ Pipeline proven end-to-end on synthetic imbalanced data (fraud rate 0.24%): XGBoost trained, tracked in MLflow, registered as `fraud-detection-xgb` with model signature.
- _PR-AUC / recall: synthetic placeholder — drop the real Kaggle `creditcard.csv` into `data/raw/` and rerun for headline numbers (real data typically yields recall ~0.8+)._
- _p99 inference latency: TBD (Cloud Run / Vertex AI Endpoint)._
- _Model staleness reduced from weeks to <24h via drift-triggered retrain (Day 13)._

## Run Locally
```bash
poetry install
poetry run prepare-data        # build train/test splits (real or synthetic)
poetry run train               # train XGBoost + log to MLflow
mlflow ui --backend-store-uri sqlite:///mlflow.db   # view experiments
```

### Local "cloud" data versioning with Floci (no GCP account, ~$0)
The architecture's `DVC (GCS remote)` box is emulated locally with
[Floci](https://floci.io) — a free local GCS emulator — so the whole
data-versioning flow runs offline with no real bucket or billing:

```bash
poetry install --with gcp      # dvc[gs] + google-cloud-storage
bash scripts/floci_dvc_setup.sh
# starts floci gcp, creates gs://fraudguard-dvc, dvc init + remote -> Floci,
# tracks data/models/mlflow.db/mlruns, and pushes them to the emulated bucket.
```
`STORAGE_EMULATOR_HOST` (from `floci gcp env`) makes gcsfs / google-cloud-storage
talk to the emulator with anonymous credentials, so DVC's `gs://` remote works
unchanged. **Limitation:** the Floci community edition silently drops large
(`>~5MB`) resumable uploads, so pushes are single-threaded (`-j 1`) and the
synthetic dataset is sized to stay under that limit. Real (large) data would
target a real GCS bucket.

## Lessons Learned
- _TBD as the build progresses._
