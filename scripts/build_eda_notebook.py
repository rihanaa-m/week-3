"""Generate notebooks/01_eda.ipynb for Task 1."""

from pathlib import Path

import nbformat as nb
from nbformat.v4 import new_code_cell, new_markdown_cell, new_notebook

ROOT = Path(__file__).resolve().parents[1]

cells = [
    new_markdown_cell(
        "# Task 1 — Exploratory Data Analysis\n"
        "**ACIS Insurance Risk Analytics** | Feb 2014 – Aug 2015\n\n"
        "This notebook summarizes data quality, univariate/bivariate patterns, "
        "geographic trends, outliers, and answers the guiding EDA questions."
    ),
    new_code_cell(
        "from pathlib import Path\n\n"
        "import matplotlib.pyplot as plt\n"
        "import numpy as np\n"
        "import pandas as pd\n"
        "import seaborn as sns\n\n"
        "from src.data_loader import add_derived_metrics, load_insurance_data\n"
        "from src.eda_utils import (\n"
        "    correlation_matrix,\n"
        "    loss_ratio_by,\n"
        "    missing_value_summary,\n"
        "    plot_loss_ratio_by_province,\n"
        "    plot_premium_claims_scatter_zip,\n"
        "    plot_temporal_claim_trends,\n"
        "    portfolio_loss_ratio,\n"
        ")\n\n"
        "sns.set_theme(style='whitegrid')\n"
        "OUTPUT_DIR = Path('analysis_outputs/task1')\n"
        "OUTPUT_DIR.mkdir(parents=True, exist_ok=True)\n"
        "DATA_PATH = Path('data/raw/insurance_data.csv')\n"
        "df = load_insurance_data(DATA_PATH)\n"
        "df = add_derived_metrics(df)\n"
        "df['TransactionMonth'] = pd.to_datetime(df['TransactionMonth'], errors='coerce')\n"
        "print(f'Loaded {len(df):,} rows × {df.shape[1]} columns')"
    ),
    new_markdown_cell("## 1. Data Summarization & dtypes"),
    new_code_cell(
        "display(df.dtypes.to_frame('dtype'))\n"
        "numeric_cols = [\n"
        "    'TotalPremium', 'TotalClaims', 'SumInsured',\n"
        "    'CalculatedPremiumPerTerm', 'CustomValueEstimate', 'Margin', 'LossRatio'\n"
        "]\n"
        "display(df[numeric_cols].describe().T)"
    ),
    new_markdown_cell("## 2. Data Quality Assessment"),
    new_code_cell(
        "missing = missing_value_summary(df)\n"
        "print('Columns with missing values:', len(missing))\n"
        "display(missing.head(15))\n"
        "print(\n"
        "    '\\nHandling strategy: impute numeric features in modeling; '\n"
        "    'treat blank categoricals as Unknown; drop rows missing TotalPremium/TotalClaims.'\n"
        ")"
    ),
    new_markdown_cell("## 3. Guiding Question — Portfolio Loss Ratio"),
    new_code_cell(
        "overall_lr = portfolio_loss_ratio(df)\n"
        "print(f'Overall portfolio Loss Ratio: {overall_lr:.4f}')\n"
        "for col in ['Province', 'VehicleType', 'Gender']:\n"
        "    summary = loss_ratio_by(df, col).head(5)\n"
        "    print(f'\\nTop loss ratios by {col}:')\n"
        "    display(summary[[col, 'LossRatio', 'Policies']])"
    ),
    new_markdown_cell("## 4. Univariate Analysis"),
    new_code_cell(
        "fig, axes = plt.subplots(1, 2, figsize=(12, 4))\n"
        "df['TotalPremium'].hist(bins=50, ax=axes[0], color='#2E86AB')\n"
        "axes[0].set_title('Distribution of Total Premium')\n"
        "df.loc[df['TotalClaims'] > 0, 'TotalClaims'].hist(bins=50, ax=axes[1], color='#E94F37')\n"
        "axes[1].set_title('Total Claims (policies with claims > 0)')\n"
        "plt.tight_layout()\n"
        "plt.show()\n\n"
        "top_cats = df['Province'].value_counts().head(8).index\n"
        "sns.countplot(data=df[df['Province'].isin(top_cats)], x='Province', order=top_cats)\n"
        "plt.xticks(rotation=45)\n"
        "plt.title('Policy count by Province (top 8)')\n"
        "plt.tight_layout()\n"
        "plt.show()"
    ),
    new_markdown_cell("## 5. Bivariate / Multivariate — Premium vs Claims"),
    new_code_cell(
        "sample = df.sample(min(15000, len(df)), random_state=42)\n"
        "plt.figure(figsize=(8, 6))\n"
        "plt.scatter(sample['TotalPremium'], sample['TotalClaims'], alpha=0.2, s=8)\n"
        "plt.xlabel('Total Premium')\n"
        "plt.ylabel('Total Claims')\n"
        "plt.title('Total Premium vs Total Claims (sample)')\n"
        "plt.tight_layout()\n"
        "plt.show()\n\n"
        "corr = correlation_matrix(df, ['TotalPremium', 'TotalClaims', 'SumInsured', 'CustomValueEstimate'])\n"
        "sns.heatmap(corr, annot=True, cmap='coolwarm', vmin=-1, vmax=1)\n"
        "plt.title('Correlation Matrix — Key Financial Features')\n"
        "plt.tight_layout()\n"
        "plt.show()"
    ),
    new_markdown_cell("## 6. Geographic Trends"),
    new_code_cell(
        "geo = (\n"
        "    df.groupby('Province')\n"
        "    .agg(\n"
        "        avg_premium=('TotalPremium', 'mean'),\n"
        "        top_cover=('CoverType', lambda s: s.mode().iloc[0] if len(s.mode()) else 'N/A'),\n"
        "        top_make=('make', lambda s: s.mode().iloc[0] if len(s.mode()) else 'N/A'),\n"
        "    )\n"
        "    .sort_values('avg_premium', ascending=False)\n"
        "    .head(10)\n"
        ")\n"
        "display(geo)"
    ),
    new_markdown_cell("## 7. Outlier Detection"),
    new_code_cell(
        "fig, ax = plt.subplots(figsize=(10, 5))\n"
        "sns.boxplot(data=df, y='TotalClaims', ax=ax)\n"
        "ax.set_title('Box plot — Total Claims (outlier check)')\n"
        "plt.tight_layout()\n"
        "plt.show()\n\n"
        "fig, ax = plt.subplots(figsize=(10, 5))\n"
        "sns.boxplot(data=df.dropna(subset=['CustomValueEstimate']), y='CustomValueEstimate', ax=ax)\n"
        "ax.set_title('Box plot — Custom Value Estimate')\n"
        "plt.tight_layout()\n"
        "plt.show()"
    ),
    new_markdown_cell("## 8. Additional Guiding Questions"),
    new_code_cell(
        "print('Outliers: TotalClaims and CustomValueEstimate have long right tails;')\n"
        "print('use robust statistics / cap extremes in modeling.')\n\n"
        "monthly = (\n"
        "    df.groupby(pd.Grouper(key='TransactionMonth', freq='ME'))\n"
        "    .agg(freq=('HasClaim', 'mean'), severity=('TotalClaims', lambda s: s[s>0].mean()))\n"
        ")\n"
        "display(monthly.tail(6))\n\n"
        "make_claims = (\n"
        "    df[df['TotalClaims'] > 0]\n"
        "    .groupby(['make', 'Model'])\n"
        "    .agg(avg_claim=('TotalClaims', 'mean'), n=('TotalClaims', 'count'))\n"
        "    .query('n >= 50')\n"
        "    .sort_values('avg_claim', ascending=False)\n"
        ")\n"
        "print('Highest average claim (make/model, n>=50):')\n"
        "display(make_claims.head(5))\n"
        "print('Lowest average claim:')\n"
        "display(make_claims.tail(5))"
    ),
    new_markdown_cell("## 9. Creative Insight Visualizations (≥3)"),
    new_code_cell(
        "p1 = plot_loss_ratio_by_province(df, OUTPUT_DIR)\n"
        "p2 = plot_premium_claims_scatter_zip(df, OUTPUT_DIR)\n"
        "p3 = plot_temporal_claim_trends(df, OUTPUT_DIR)\n"
        "print('Saved:', p1, p2, p3, sep='\\n')"
    ),
    new_markdown_cell(
        "### Key EDA Takeaways\n"
        "- Portfolio loss ratio varies materially by **Province** and **VehicleType**.\n"
        "- **TotalClaims** is highly skewed; severity analysis should focus on claim>0 subset.\n"
        "- Temporal patterns show shifting claim frequency/severity over the 18-month window.\n"
        "- Geographic and vehicle segments inform low-risk marketing targets for premium reductions."
    ),
]

nb_node = new_notebook(cells=cells, metadata={"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"}})
out_path = ROOT / "notebooks" / "01_eda.ipynb"
out_path.parent.mkdir(parents=True, exist_ok=True)
nb.write(nb_node, out_path)
print(f"Wrote {out_path}")
