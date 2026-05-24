# Data directory (DVC-tracked)

Large CSV files are **not** committed to Git. Use DVC to reproduce:

```bash
dvc pull
```

| File | DVC path | Description |
|------|----------|-------------|
| Raw | `raw/insurance_data.csv` | Original ACIS export (~1M rows) |
| Cleaned | `processed/insurance_data_cleaned.csv` | Derived metrics, typed dates, invalid rows removed |

Rebuild cleaned data:

```bash
python scripts/prepare_cleaned_data.py
dvc add data/processed/insurance_data_cleaned.csv
dvc push
```
