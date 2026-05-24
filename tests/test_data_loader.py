"""Tests for data loading and cleaning utilities."""

from pathlib import Path

import pandas as pd
import pytest

from src.data_loader import (
    add_derived_metrics,
    clean_insurance_data,
    load_insurance_data,
)
from src.eda_utils import loss_ratio_by, portfolio_loss_ratio


@pytest.fixture
def sample_df() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "PolicyID": [1, 1, 2],
            "TransactionMonth": [
                "2015-01-01",
                "2015-02-01",
                "2015-01-01",
            ],
            "Province": ["Gauteng", "Gauteng", "Western Cape"],
            "PostalCode": ["1459", "1459", "8001"],
            "Gender": ["Male", "Male", "Female"],
            "VehicleType": ["Passenger Vehicle"] * 3,
            "make": ["FORD", "FORD", "BMW"],
            "Model": ["A", "A", "B"],
            "CoverType": ["Own damage", "Windscreen", "Third Party"],
            "TotalPremium": [100.0, 50.0, 200.0],
            "TotalClaims": [20.0, 0.0, 150.0],
        }
    )


def test_add_derived_metrics(sample_df: pd.DataFrame) -> None:
    enriched = add_derived_metrics(sample_df)
    assert "LossRatio" in enriched.columns
    assert "Margin" in enriched.columns
    assert enriched.loc[0, "LossRatio"] == pytest.approx(0.2)
    assert bool(enriched.loc[0, "HasClaim"]) is True
    assert bool(enriched.loc[1, "HasClaim"]) is False


def test_clean_insurance_data_drops_null_targets(sample_df: pd.DataFrame) -> None:
    sample_df.loc[2, "TotalPremium"] = None
    cleaned = clean_insurance_data(sample_df)
    assert len(cleaned) == 2


def test_portfolio_loss_ratio(sample_df: pd.DataFrame) -> None:
    enriched = add_derived_metrics(sample_df)
    lr = portfolio_loss_ratio(enriched)
    # (20+0+150)/(100+50+200) = 170/350
    assert lr == pytest.approx(170 / 350)


def test_loss_ratio_by_province(sample_df: pd.DataFrame) -> None:
    enriched = add_derived_metrics(sample_df)
    by_prov = loss_ratio_by(enriched, "Province")
    assert "LossRatio" in by_prov.columns
    assert len(by_prov) >= 1


def test_load_insurance_data_if_present() -> None:
    path = Path(__file__).resolve().parents[1] / "data" / "raw" / "insurance_data.csv"
    if not path.exists():
        pytest.skip("Full dataset not available in CI")
    df = load_insurance_data(path)
    assert len(df) > 0
    assert "TotalPremium" in df.columns
