"""Reusable EDA helpers for insurance risk analytics."""

from __future__ import annotations

from pathlib import Path
from typing import Iterable

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns

sns.set_theme(style="whitegrid", palette="deep")


def portfolio_loss_ratio(df: pd.DataFrame) -> float:
    """Overall portfolio loss ratio = sum(claims) / sum(premium)."""
    premium = df["TotalPremium"].sum()
    claims = df["TotalClaims"].sum()
    if premium == 0:
        return float("nan")
    return float(claims / premium)


def loss_ratio_by(
    df: pd.DataFrame, group_col: str
) -> pd.DataFrame:
    """Aggregate loss ratio by a categorical column."""
    grouped = (
        df.groupby(group_col, dropna=False)
        .agg(
            TotalPremium=("TotalPremium", "sum"),
            TotalClaims=("TotalClaims", "sum"),
            Policies=("PolicyID", "nunique"),
        )
        .reset_index()
    )
    grouped["LossRatio"] = grouped["TotalClaims"] / grouped["TotalPremium"].replace(
        0, np.nan
    )
    return grouped.sort_values("LossRatio", ascending=False)


def missing_value_summary(df: pd.DataFrame) -> pd.DataFrame:
    """Return missing counts and percentages per column."""
    missing = df.isna().sum()
    pct = (missing / len(df) * 100).round(2)
    return (
        pd.DataFrame({"missing_count": missing, "missing_pct": pct})
        .query("missing_count > 0")
        .sort_values("missing_count", ascending=False)
    )


def correlation_matrix(
    df: pd.DataFrame, columns: Iterable[str]
) -> pd.DataFrame:
    """Pearson correlation for selected numeric columns."""
    numeric = df[list(columns)].apply(pd.to_numeric, errors="coerce")
    return numeric.corr(method="pearson")


def save_figure(fig: plt.Figure, path: Path, dpi: int = 120) -> Path:
    """Save matplotlib figure and close it."""
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=dpi, bbox_inches="tight")
    plt.close(fig)
    return path


def plot_loss_ratio_by_province(
    df: pd.DataFrame, output_dir: Path
) -> Path:
    """Creative plot 1: loss ratio by province (horizontal bar)."""
    summary = loss_ratio_by(df, "Province").head(12)
    fig, ax = plt.subplots(figsize=(10, 6))
    colors = sns.color_palette("RdYlGn_r", n_colors=len(summary))
    ax.barh(summary["Province"], summary["LossRatio"], color=colors)
    ax.axvline(
        portfolio_loss_ratio(df),
        color="navy",
        linestyle="--",
        label="Portfolio average",
    )
    ax.set_xlabel("Loss Ratio (Claims / Premium)")
    ax.set_title("Loss Ratio by Province — ACIS Portfolio")
    ax.legend()
    fig.tight_layout()
    return save_figure(fig, output_dir / "loss_ratio_by_province.png")


def plot_premium_claims_scatter_zip(
    df: pd.DataFrame, output_dir: Path, top_n_zips: int = 8
) -> Path:
    """Creative plot 2: premium vs claims colored by top zip codes."""
    zip_totals = (
        df.groupby("PostalCode")["TotalClaims"]
        .sum()
        .sort_values(ascending=False)
        .head(top_n_zips)
        .index
    )
    subset = df[df["PostalCode"].isin(zip_totals)].copy()
    fig, ax = plt.subplots(figsize=(10, 7))
    sns.scatterplot(
        data=subset.sample(min(8000, len(subset)), random_state=42),
        x="TotalPremium",
        y="TotalClaims",
        hue="PostalCode",
        alpha=0.35,
        ax=ax,
    )
    ax.set_title("Total Premium vs Total Claims (Top Postal Codes)")
    ax.set_xlabel("Total Premium")
    ax.set_ylabel("Total Claims")
    fig.tight_layout()
    return save_figure(fig, output_dir / "premium_vs_claims_by_zip.png")


def plot_temporal_claim_trends(
    df: pd.DataFrame, output_dir: Path
) -> Path:
    """Creative plot 3: monthly claim frequency and severity trends."""
    monthly = (
        df.dropna(subset=["TransactionMonth"])
        .groupby(pd.Grouper(key="TransactionMonth", freq="ME"))
        .agg(
            claim_frequency=("HasClaim", "mean"),
            claim_severity=("TotalClaims", lambda s: s[s > 0].mean()),
            total_premium=("TotalPremium", "sum"),
        )
        .reset_index()
    )
    fig, ax1 = plt.subplots(figsize=(11, 5))
    ax2 = ax1.twinx()
    ax1.plot(
        monthly["TransactionMonth"],
        monthly["claim_frequency"] * 100,
        color="#2E86AB",
        marker="o",
        label="Claim frequency (%)",
    )
    ax2.plot(
        monthly["TransactionMonth"],
        monthly["claim_severity"],
        color="#E94F37",
        marker="s",
        label="Avg severity (given claim)",
    )
    ax1.set_ylabel("Claim frequency (%)")
    ax2.set_ylabel("Average claim amount (ZAR)")
    ax1.set_title("Temporal Trends: Claim Frequency & Severity")
    ax1.set_xlabel("Month")
    lines1, labels1 = ax1.get_legend_handles_labels()
    lines2, labels2 = ax2.get_legend_handles_labels()
    ax1.legend(lines1 + lines2, labels1 + labels2, loc="upper left")
    fig.tight_layout()
    return save_figure(fig, output_dir / "temporal_claim_trends.png")
