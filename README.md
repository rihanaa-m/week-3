# Week 3 — Insurance Risk Analytics & Predictive Modeling

**AlphaCare Insurance Solutions (ACIS)** — exploratory analysis, data versioning, hypothesis testing, and risk-based pricing models on South African motor insurance data (Feb 2014 – Aug 2015).

## Repository layout

| Path | Role |
|------|------|
| `notebooks/01_eda.ipynb` | **Task 1**: EDA, guiding questions, ≥3 insight plots |
| `src/data_loader.py` | Load raw/cleaned data, derived metrics |
| `src/eda_utils.py` | Reusable EDA plots and summaries |
| `data/raw/` | Raw CSV (**DVC-tracked**, not in Git) |
| `data/processed/` | Cleaned CSV (**DVC-tracked**) |
| `analysis_outputs/task1/` | Saved EDA figures |
| `reports/interim_report.md` | Interim submission write-up |
| `tests/` | Pytest suite (CI) |
| `.github/workflows/ci.yml` | Lint + tests on push/PR |

## Environment

```bash
python -m venv .venv
.venv\Scripts\activate          # Windows
pip install -r requirements.txt
```

## Run Task 1 EDA locally

```bash
# Generate plots used in the notebook
python -c "from pathlib import Path; import pandas as pd; from src.data_loader import add_derived_metrics, load_insurance_data; from src.eda_utils import plot_loss_ratio_by_province, plot_premium_claims_scatter_zip, plot_temporal_claim_trends; df=add_derived_metrics(load_insurance_data()); df['TransactionMonth']=pd.to_datetime(df['TransactionMonth'], errors='coerce'); out=Path('analysis_outputs/task1'); plot_loss_ratio_by_province(df,out); plot_premium_claims_scatter_zip(df,out); plot_temporal_claim_trends(df,out)"

jupyter notebook notebooks/01_eda.ipynb
```

## Data pipeline (Task 2 — DVC)

Data files are **not** stored in Git. Reproduce the pipeline:

```bash
# 1. Install DVC (included in requirements.txt)
pip install dvc

# 2. Pull tracked data from local remote (after clone)
dvc pull

# 3. Rebuild cleaned version from raw
python scripts/prepare_cleaned_data.py
dvc add data/processed/insurance_data_cleaned.csv
dvc push
```

**Local remote** (configured in `.dvc/config`):

- Storage path: `../dvc-storage` (sibling folder to this repo)

**Tracked artifacts:**

| Stage | File | Description |
|-------|------|-------------|
| Raw | `data/raw/insurance_data.csv` | Original ACIS export |
| Cleaned | `data/processed/insurance_data_cleaned.csv` | Typed dates, derived metrics, dropped invalid rows |

Initialize from scratch:

```bash
dvc init
dvc remote add -d localstorage ../dvc-storage
dvc add data/raw/insurance_data.csv
python scripts/prepare_cleaned_data.py
dvc add data/processed/insurance_data_cleaned.csv
dvc push
git add data/*.dvc .dvc/config dvc.yaml dvc.lock
```

## CI

GitHub Actions runs **ruff** linting and **pytest** on pushes/PRs to `main`, `task-1`, `task-2`, etc.

```bash
pytest tests/ -v
ruff check src tests
```

## Git workflow (challenge)

1. **`task-1`** — EDA notebook, `src/`, CI, README  
2. Merge **`task-1` → `main`** via PR  
3. **`task-2`** — DVC raw + cleaned versions, README pipeline section  
4. Merge **`task-2` → `main`** for interim submission  

## Interim submission checklist

- [ ] `main` includes merged Task 1 + Task 2  
- [ ] `reports/interim_report.md` (business context, EDA findings, DVC setup)  
- [ ] GitHub repo link shared with tutors  

## Data source

Place `insurance_data.csv` in `data/raw/` (converted from the challenge `MachineLearningRating_v3.txt` pipe-delimited file). The raw file is tracked with DVC after `dvc add`.
