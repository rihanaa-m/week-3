"""Load and prepare ACIS insurance claim data."""

from __future__ import annotations

from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_RAW_PATH = PROJECT_ROOT / "data" / "raw" / "insurance_data.csv"
DEFAULT_CLEAN_PATH = PROJECT_ROOT / "data" / "processed" / "insurance_data_cleaned.csv"

NUMERIC_COLUMNS = [
    "RegistrationYear",
    "Cylinders",
    "cubiccapacity",
    "kilowatts",
    "NumberOfDoors",
    "CustomValueEstimate",
    "CapitalOutstanding",
    "NumberOfVehiclesInFleet",
    "SumInsured",
    "CalculatedPremiumPerTerm",
    "TotalPremium",
    "TotalClaims",
]


def load_insurance_data(path: Path | str | None = None) -> pd.DataFrame:
    """Load the insurance dataset from CSV."""
    csv_path = Path(path) if path else DEFAULT_RAW_PATH
    if not csv_path.exists():
        raise FileNotFoundError(f"Dataset not found: {csv_path}")
    df = pd.read_csv(csv_path, low_memory=False)
    return df


def add_derived_metrics(df: pd.DataFrame) -> pd.DataFrame:
    """Add LossRatio and Margin columns used across the challenge."""
    out = df.copy()
    premium = pd.to_numeric(out["TotalPremium"], errors="coerce").fillna(0)
    claims = pd.to_numeric(out["TotalClaims"], errors="coerce").fillna(0)
    out["LossRatio"] = claims.div(premium.replace(0, pd.NA))
    out["Margin"] = premium - claims
    out["HasClaim"] = claims > 0
    return out


def clean_insurance_data(df: pd.DataFrame) -> pd.DataFrame:
    """Basic cleaning for modeling and EDA (Task 2 processed version)."""
    out = add_derived_metrics(df)

    out["TransactionMonth"] = pd.to_datetime(
        out["TransactionMonth"], errors="coerce"
    )

    for col in NUMERIC_COLUMNS:
        if col in out.columns:
            out[col] = pd.to_numeric(out[col], errors="coerce")

    # Drop rows with missing target financial fields
    out = out.dropna(subset=["TotalPremium", "TotalClaims"])

    # Standardize common categorical blanks
    cat_cols = [
        "Province",
        "PostalCode",
        "Gender",
        "VehicleType",
        "make",
        "Model",
        "CoverType",
    ]
    for col in cat_cols:
        if col in out.columns:
            out[col] = (
                out[col]
                .astype(str)
                .str.strip()
                .replace({"nan": "Unknown", "": "Unknown"})
            )

    return out


def save_cleaned_data(
    df: pd.DataFrame, path: Path | str | None = None
) -> Path:
    """Persist cleaned dataset for DVC tracking."""
    out_path = Path(path) if path else DEFAULT_CLEAN_PATH
    out_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(out_path, index=False)
    return out_path
