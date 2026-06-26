#!/usr/bin/env bash
# Stand up a LOCAL stand-in for the architecture's "DVC (GCS remote)" box using
# the Floci GCP emulator's Cloud Storage — no real GCP project, no billing, $0.
#
# Floci emulates GCS (and Pub/Sub, Firestore, ...) on a single endpoint; the
# google-cloud-storage / gcsfs clients (and therefore DVC's gs:// remote) honour
# STORAGE_EMULATOR_HOST and switch to the emulator with anonymous credentials.
#
# Prereqs: floci installed, Docker running, `.venv` with `dvc[gs]` installed
#   (pip install "dvc[gs]"  /  poetry install --with gcp).
#
# Usage:  bash scripts/floci_dvc_setup.sh
set -euo pipefail
cd "$(dirname "$0")/.."

BUCKET="${FLOCI_DVC_BUCKET:-fraudguard-dvc}"
# Resolve the venv python (Windows vs *nix layout).
if [ -x .venv/Scripts/python.exe ]; then PY=.venv/Scripts/python.exe
elif [ -x .venv/bin/python ]; then PY=.venv/bin/python
else PY=python; fi

echo "==> 1/5 ensure Floci GCP emulator is running"
floci gcp start >/dev/null 2>&1 || true
eval "$(floci gcp env)"            # exports STORAGE_EMULATOR_HOST=http://localhost:4588
echo "    STORAGE_EMULATOR_HOST=${STORAGE_EMULATOR_HOST:-unset}"

echo "==> 2/5 create bucket gs://$BUCKET on the emulator"
"$PY" - "$BUCKET" <<'PY'
import sys
from google.cloud import storage
from google.auth.credentials import AnonymousCredentials
name = sys.argv[1]
c = storage.Client(project="floci-local", credentials=AnonymousCredentials())
existing = [b.name for b in c.list_buckets()]
if name not in existing:
    c.create_bucket(name); print("    created", name)
else:
    print("    exists", name)
PY

echo "==> 3/5 dvc init + point a gs:// remote at Floci"
# --subdir: this project lives inside the parent devops-pro1 git repo, not its
# own. Track whole directories so the .dvc pointer files land at the parent
# level (the .gitignore here ignores models/ and data/processed/ wholesale,
# which would otherwise also ignore a pointer placed *inside* them).
[ -d .dvc ] || "$PY" -m dvc init --subdir
"$PY" -m dvc remote add -d -f flocigcs "gs://$BUCKET/dvc"
"$PY" -m dvc remote modify flocigcs projectname floci-local

echo "==> 4/5 track the local artifacts (data, model, mlflow db, runs)"
"$PY" -m dvc add data/processed models mlflow.db mlruns

echo "==> 5/5 push to the emulated cloud (single-threaded — see note)"
# -j 1: the Floci community GCS emulator silently drops objects under gcsfs's
# parallel/resumable uploads. Single-threaded uploads are reliable, and the
# synthetic dataset is sized (config: synthetic_rows) to keep every object
# under ~5MB. For real (large) data you would push to a real GCS bucket.
rm -rf .dvc/tmp                      # drop any stale remote index from a failed run
"$PY" -m dvc push -j 1

echo
echo "Done. The artifacts now live in the Floci GCS bucket gs://$BUCKET/dvc."
echo "Prove a clean round-trip:"
echo "  rm -rf .dvc/cache data/processed models mlflow.db && eval \"\$(floci gcp env)\" && $PY -m dvc pull -j 1"
