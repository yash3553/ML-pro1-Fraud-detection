"""Generate a PDF explaining the Fraud-Detection MLOps Platform.

Run: ../.venv/Scripts/python.exe make_report.py
Output: Fraud_Detection_MLOps_Platform.pdf
"""
from __future__ import annotations

from fpdf import FPDF
from fpdf.fonts import FontFace

# ---- palette -------------------------------------------------------------
INK = (33, 37, 41)
ACCENT = (13, 71, 161)      # deep blue
ACCENT2 = (21, 101, 92)     # teal
MUTED = (108, 117, 125)
LIGHT = (236, 240, 245)
STRIPE = (244, 247, 250)
CODEBG = (245, 246, 248)

TOP_MARGIN = 26


class PDF(FPDF):
    def header(self) -> None:
        if self.page_no() == 1:  # cover page
            return
        self.set_y(11)
        self.set_font("Helvetica", "", 8)
        self.set_text_color(*MUTED)
        self.cell(0, 6, "Fraud-Detection MLOps Platform", align="L")
        self.cell(0, 6, "Technical Overview", align="R", new_x="LMARGIN", new_y="NEXT")
        self.set_draw_color(*LIGHT)
        self.set_line_width(0.3)
        self.line(self.l_margin, 19, self.w - self.r_margin, 19)
        self.set_y(TOP_MARGIN)

    def footer(self) -> None:
        if self.page_no() == 1:  # cover page
            return
        self.set_y(-14)
        self.set_font("Helvetica", "", 8)
        self.set_text_color(*MUTED)
        self.cell(0, 8, f"Page {self.page_no() - 1}", align="C")


def clean(text: str) -> str:
    """Make text latin-1 safe (core fonts only)."""
    repl = {
        "→": "->", "←": "<-", "—": "-", "–": "-",
        "‘": "'", "’": "'", "“": '"', "”": '"',
        "•": "-", "≈": "~", "≥": ">=", "≤": "<=",
        "·": "-", "✅": "[done]", " ": " ",
    }
    for k, v in repl.items():
        text = text.replace(k, v)
    return text.encode("latin-1", "replace").decode("latin-1")


def space_for(pdf: PDF, mm: float) -> None:
    """Page-break before a block if there isn't room, so headers never split."""
    if pdf.get_y() + mm > pdf.h - pdf.b_margin:
        pdf.add_page()


def h1(pdf: PDF, text: str) -> None:
    space_for(pdf, 22)
    pdf.ln(3)
    pdf.set_font("Helvetica", "B", 15)
    pdf.set_text_color(*ACCENT)
    pdf.multi_cell(0, 8, clean(text), new_x="LMARGIN", new_y="NEXT")
    pdf.set_draw_color(*ACCENT)
    pdf.set_line_width(0.5)
    y = pdf.get_y() + 1
    pdf.line(pdf.l_margin, y, pdf.w - pdf.r_margin, y)
    pdf.ln(4)


def h2(pdf: PDF, text: str) -> None:
    space_for(pdf, 16)
    pdf.ln(1.5)
    pdf.set_font("Helvetica", "B", 11.5)
    pdf.set_text_color(*ACCENT2)
    pdf.multi_cell(0, 6, clean(text), new_x="LMARGIN", new_y="NEXT")
    pdf.ln(1)


def body(pdf: PDF, text: str) -> None:
    pdf.set_font("Helvetica", "", 10.5)
    pdf.set_text_color(*INK)
    pdf.multi_cell(0, 5.6, clean(text), new_x="LMARGIN", new_y="NEXT")
    pdf.ln(1.8)


def bullet(pdf: PDF, label: str, text: str) -> None:
    pdf.set_font("Helvetica", "", 10.5)
    indent = 5
    pdf.set_x(pdf.l_margin + indent)
    # bold dot + label inline, then wrapped text
    line = f"**{label}**  {text}"
    pdf.set_text_color(*INK)
    pdf.multi_cell(
        pdf.w - pdf.l_margin - pdf.r_margin - indent,
        5.6,
        clean(line),
        markdown=True,
        new_x="LMARGIN",
        new_y="NEXT",
    )
    pdf.ln(1.2)


def code_block(pdf: PDF, lines: list[str]) -> None:
    line_h = 5.0
    pad = 2.6
    height = line_h * len(lines) + 2 * pad
    space_for(pdf, height + 4)
    pdf.ln(1)
    x, y = pdf.get_x(), pdf.get_y()
    pdf.set_fill_color(*CODEBG)
    pdf.set_draw_color(*LIGHT)
    pdf.set_line_width(0.3)
    pdf.rect(x, y, pdf.w - pdf.l_margin - pdf.r_margin, height, style="DF")
    pdf.set_xy(x + pad, y + pad)
    pdf.set_font("Courier", "", 9)
    pdf.set_text_color(*INK)
    for ln in lines:
        pdf.set_x(x + pad)
        pdf.cell(0, line_h, clean(ln), new_x="LMARGIN", new_y="NEXT")
    pdf.set_y(y + height)
    pdf.ln(3)


def kv_table(pdf: PDF, rows: list[tuple[str, str]], k_label: str, v_label: str) -> None:
    """Robust two-column table using fpdf2's native, page-break-safe table API.

    Row fills are set explicitly per-row (not via cell_fill_mode, which filled
    every body row with the accent colour), so stripes render reliably.
    """
    pdf.ln(1)
    pdf.set_font("Helvetica", "", 9.5)
    pdf.set_text_color(*INK)
    pdf.set_draw_color(*LIGHT)
    pdf.set_line_width(0.2)
    white = (255, 255, 255)
    with pdf.table(
        col_widths=(30, 70),
        text_align=("LEFT", "LEFT"),
        line_height=5.6,
        markdown=True,
        borders_layout="HORIZONTAL_LINES",
        padding=(2.2, 2.6, 2.2, 2.6),
        first_row_as_headings=True,
        headings_style=FontFace(emphasis="BOLD", color=white, fill_color=ACCENT),
        gutter_height=0,
    ) as table:
        head = table.row()
        head.cell(clean(k_label))
        head.cell(clean(v_label))
        for i, (k, v) in enumerate(rows):
            fill = STRIPE if i % 2 == 0 else white
            r = table.row(style=FontFace(color=INK, fill_color=fill))
            r.cell(clean(f"**{k}**"))
            r.cell(clean(v))
    pdf.ln(3)


pdf = PDF()
pdf.set_auto_page_break(auto=True, margin=16)
pdf.set_margins(18, TOP_MARGIN, 18)

# ---------------- Cover ----------------
pdf.add_page()
pdf.set_y(34)
pdf.set_fill_color(*ACCENT)
pdf.rect(0, pdf.get_y(), pdf.w, 50, style="F")
pdf.set_y(pdf.get_y() + 11)
pdf.set_font("Helvetica", "B", 25)
pdf.set_text_color(255, 255, 255)
pdf.cell(0, 13, "Fraud-Detection MLOps Platform", align="C", new_x="LMARGIN", new_y="NEXT")
pdf.ln(3)
pdf.set_font("Helvetica", "", 12.5)
pdf.cell(0, 8, "How It Works & The Real-World Problems It Solves", align="C",
         new_x="LMARGIN", new_y="NEXT")
pdf.set_y(108)
pdf.set_font("Helvetica", "", 10.5)
pdf.set_text_color(*MUTED)
pdf.cell(0, 6, "End-to-end MLOps pipeline  |  XGBoost + MLflow  |  GCP Vertex AI target",
         align="C", new_x="LMARGIN", new_y="NEXT")
pdf.ln(2)
pdf.cell(0, 6, "Technical Overview Document", align="C", new_x="LMARGIN", new_y="NEXT")
pdf.ln(16)
pdf.set_x(pdf.l_margin)
pdf.set_font("Helvetica", "", 11)
pdf.set_text_color(*INK)
pdf.multi_cell(0, 6,
    clean("This document explains a credit-card fraud-detection system built as a complete "
          "Machine-Learning Operations (MLOps) pipeline. It covers what the project does, the "
          "real-world problems it is designed to solve, how each component works, and the "
          "engineering decisions that make it production-credible."),
    align="C", new_x="LMARGIN", new_y="NEXT")

# ---------------- Body ----------------
pdf.add_page()

# 1. Problem
h1(pdf, "1. The Real-World Problem")
body(pdf,
     "Credit-card fraud is rare but expensive. Out of millions of legitimate transactions, only a "
     "tiny fraction (often around 0.2%) are fraudulent - yet each missed fraud costs money and "
     "trust, while each false alarm annoys a real customer whose card gets wrongly blocked. A fraud "
     "system therefore faces several hard, practical challenges:")
bullet(pdf, "Extreme class imbalance:",
       "fraud is roughly 1 in 500 transactions, so a model that simply predicts 'never fraud' is "
       "99.8% accurate and completely useless. Accuracy is the wrong target.")
bullet(pdf, "Real-time decisions:",
       "a transaction must be approved or declined in milliseconds, so the model has to be served "
       "behind a low-latency API, not run in a batch overnight.")
bullet(pdf, "Concept drift:",
       "fraud patterns change constantly as criminals adapt. A model trained last quarter quietly "
       "decays - its accuracy erodes without anyone noticing until losses spike.")
bullet(pdf, "Operational trust:",
       "in finance you must reproduce exactly which data and parameters produced a deployed model, "
       "for audits, debugging, and rollback.")
body(pdf,
     "This project addresses all four by wrapping a fraud model in a full MLOps lifecycle: "
     "train -> register -> deploy -> monitor -> auto-retrain on drift - a closed loop that keeps the "
     "model accurate over time instead of letting it silently rot.")

# 2. What it is
h1(pdf, "2. What the Project Is")
body(pdf,
     "It is an end-to-end MLOps platform for a real-time credit-card fraud-detection model, "
     "targeting Google Cloud's Vertex AI. Rather than being just 'a model in a notebook', it is "
     "engineered as a reproducible, configurable, and automatable system. The work is structured "
     "against a 15-day roadmap. The local machine-learning core - data preparation, training, "
     "experiment tracking, and the model registry - is fully working today; the cloud serving and "
     "monitoring layers are scaffolded and planned for later phases.")
h2(pdf, "Current status at a glance")
kv_table(pdf, [
    ("Working now", "Data pipeline, stratified splitting, XGBoost training, MLflow tracking + Model Registry, model export, tests, linting."),
    ("Scaffolded (Day 4+)", "GCP / Vertex AI, DVC data versioning, KFP pipelines, BentoML / Cloud Run serving, Evidently drift detection, GitHub Actions auto-retrain."),
    ("Design principle", "Everything is driven by one central config file; nothing important is hard-coded in the modules."),
], "Status", "What it covers")

# 3. How it works
h1(pdf, "3. How the Pipeline Works")
body(pdf,
     "The running system today is a clean Python package (src/fraud_detection/) with three "
     "responsibilities, all reading from a single config/config.yaml file that acts as the single "
     "source of truth for paths, split parameters, model hyper-parameters, and MLflow settings.")

h2(pdf, "Step 1 - Data preparation (data.py)")
body(pdf,
     "The prepare() function loads the raw data, performs a stratified train/test split, and writes "
     "four Parquet files (X_train, X_test, y_train, y_test) into data/processed/. A 'stratified' "
     "split is essential here: it guarantees the same tiny fraud ratio appears in both the training "
     "and test sets, so evaluation is meaningful despite the imbalance. All paths are resolved "
     "relative to the repo root, so the commands work no matter which folder you run them from.")

h2(pdf, "Real-vs-synthetic data fallback")
body(pdf,
     "A key design point: if the real Kaggle creditcard.csv is present in data/raw/, it is used. If "
     "not, the code generates a synthetic ~0.2%-fraud dataset with the identical 30-feature schema "
     "(V1..V28, Amount, Time, plus the Class label). This means the entire pipeline runs end-to-end "
     "from a clean checkout - no data download required - and switching to real data is just "
     "dropping in the CSV and rerunning, with zero code changes.")

h2(pdf, "Step 2 - Model training (train.py)")
body(pdf,
     "The training script loads the splits (auto-building them first if missing), trains an XGBoost "
     "classifier with the hyper-parameters from config, evaluates it, logs everything to MLflow, "
     "registers the model, and also writes a portable models/model.joblib file. XGBoost is a "
     "gradient-boosted decision-tree model - a strong, industry-standard choice for tabular "
     "fraud data.")

h2(pdf, "Handling imbalance correctly")
body(pdf,
     "Because fraud is the rare class, the project deliberately optimizes for the right metric. The "
     "headline metric is PR-AUC (precision-recall area under curve / average precision), not "
     "accuracy and not ROC-AUC, because PR-AUC is the honest measure when positives are rare. "
     "Imbalance is further handled with scale_pos_weight (telling the model to weight the rare "
     "fraud class more heavily) and XGBoost's aucpr evaluation metric.")

h2(pdf, "Step 3 - Experiment tracking & model registry (MLflow)")
body(pdf,
     "Every training run is recorded in MLflow: its parameters, its metrics (PR-AUC, ROC-AUC, "
     "precision, recall, F1), and the trained model artifact with an inferred input/output "
     "signature. The model is versioned in the MLflow Model Registry under the name "
     "'fraud-detection-xgb'. This is what makes the system reproducible and auditable - you can "
     "always see exactly which run produced which model and compare versions side by side. A local "
     "SQLite backend powers both tracking and the registry.")

h2(pdf, "Running it")
code_block(pdf, [
    "poetry install                 # install core dependencies",
    "poetry run prepare-data        # build train/test splits",
    "poetry run train               # train XGBoost + log to MLflow",
    "mlflow ui --backend-store-uri sqlite:///mlflow.db",
    "poetry run pytest              # run tests",
])
body(pdf,
     "Because train auto-runs data preparation when the splits are missing, a single 'poetry run "
     "train' takes a clean checkout all the way to a registered model.")

# 4. Target architecture
h1(pdf, "4. The Full Target Architecture (Closed MLOps Loop)")
body(pdf,
     "The complete design - the parts being added over the roadmap - turns the trained model into a "
     "self-maintaining production service:")
bullet(pdf, "Data versioning:",
       "DVC with a Google Cloud Storage remote versions datasets and models alongside the code, so "
       "any past result can be reproduced exactly.")
bullet(pdf, "Orchestration:",
       "Vertex AI Pipelines (serverless KFP) run the train/register steps as a managed, repeatable "
       "workflow in the cloud.")
bullet(pdf, "Serving:",
       "BentoML packages the model; it is deployed to Cloud Run (scale-to-zero for cost) and/or a "
       "Vertex AI Endpoint for real-time, low-latency scoring.")
bullet(pdf, "Monitoring & drift:",
       "Prometheus and Grafana track live metrics; Evidently AI watches for data/concept drift - "
       "the signal that the model is going stale.")
bullet(pdf, "Auto-retrain:",
       "when drift is detected, GitHub Actions automatically retrains, registers a new version, and "
       "rolls it out via canary deployment - closing the loop with no human in the critical path.")
body(pdf,
     "This is the core value proposition: model staleness drops from weeks (manual retraining) to "
     "under a day, because the system notices its own decay and fixes it.")

# 5. How it solves the problems
h1(pdf, "5. How It Solves the Real-World Problems")
kv_table(pdf, [
    ("Extreme imbalance", "PR-AUC as the primary metric, plus scale_pos_weight and aucpr - the model is optimized for catching rare fraud, not for trivial accuracy."),
    ("Real-time decisions", "Model exported and served behind a low-latency API (BentoML on Cloud Run / Vertex AI Endpoint) for millisecond scoring."),
    ("Concept drift", "Evidently drift detection plus automated drift-triggered retraining keep the model current as fraud patterns evolve."),
    ("Reproducibility", "MLflow tracking + Model Registry + DVC data versioning record exactly which data and parameters produced each deployed model."),
    ("Cost & scale", "Cloud Run scale-to-zero and serverless Vertex AI Pipelines mean you pay for usage, not idle infrastructure."),
    ("Dev speed", "Synthetic-data fallback + single-config design let anyone run the whole pipeline instantly and change behavior in one place."),
], "Problem", "How the platform solves it")

# 6. Engineering quality
h1(pdf, "6. Engineering Quality & Tech Stack")
body(pdf,
     "The project follows production-minded conventions: Python 3.12 with Poetry for dependency "
     "management, Ruff for linting, and pytest for tests (for example, a test asserts the synthetic "
     "dataset is genuinely imbalanced). Heavy cloud dependencies live in an optional Poetry group so "
     "the core install stays lean. Large or generated artifacts (datasets, models, MLflow runs) are "
     "gitignored and DVC-tracked rather than committed to git.")
kv_table(pdf, [
    ("Modeling", "scikit-learn, XGBoost"),
    ("Tracking / registry", "MLflow (SQLite backend)"),
    ("Data versioning", "DVC + Google Cloud Storage"),
    ("Orchestration", "Vertex AI Pipelines (serverless KFP)"),
    ("Serving", "BentoML, Cloud Run, Vertex AI Endpoint"),
    ("Monitoring / drift", "Prometheus, Grafana, Evidently AI"),
    ("CI/CD", "GitHub Actions"),
    ("Tooling", "Python 3.12, Poetry, Ruff, pytest"),
], "Layer", "Tools")

h2(pdf, "In one sentence")
body(pdf,
     "This project takes a fraud-detection model and surrounds it with the engineering - "
     "reproducible data, tracked experiments, a versioned registry, real-time serving, drift "
     "monitoring, and automatic retraining - that turns a one-off model into a reliable, "
     "self-maintaining production system.")

out = "Fraud_Detection_MLOps_Platform.pdf"
pdf.output(out)
print("Wrote", out)
