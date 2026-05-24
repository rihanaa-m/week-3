# Interim Report — ACIS Insurance Risk Analytics (Week 3)

**Role:** Marketing Analytics Engineer, AlphaCare Insurance Solutions  
**Data period:** February 2014 – August 2015 (18 months)  
**Date:** 24 May 2026

---

## 1. Business Understanding & Context

ACIS is entering an aggressive growth phase in the South African motor insurance market. Leadership needs to move from intuition-based pricing toward **analytics-driven** decisions grounded in historical claims, statistical testing, and predictive modeling.

**Primary business questions for this phase:**

1. Which customer and policy segments are **low-risk** enough to justify premium reductions and targeted marketing?
2. How do **loss ratio** and **margin** vary across geography, vehicle type, and demographics?
3. Can we build a **reproducible data pipeline** that satisfies audit and regulatory requirements?

**Key metrics:**

| Metric | Formula | Interpretation |
|--------|---------|----------------|
| Loss Ratio | TotalClaims ÷ TotalPremium | Portfolio profitability; lower is better for the insurer |
| Margin | TotalPremium − TotalClaims | Per-policy profit contribution |
| Claim Frequency | Share of policies with TotalClaims > 0 | How often losses occur |
| Claim Severity | Average TotalClaims when a claim occurs | Size of losses when they happen |

---

## 2. EDA Findings (Task 1)

### Data scope & quality

- **~1M policy-month records** across 52 features covering policy, client, location, vehicle, plan, and payment/claim fields.
- **Missing values** concentrate in vehicle valuation fields (`CustomValueEstimate`, `CapitalOutstanding`) and some vehicle history flags; financial targets (`TotalPremium`, `TotalClaims`) are largely complete.
- **Handling strategy:** Drop rows missing premium/claims for modeling; impute or flag sparse vehicle fields; standardize blank categoricals to `Unknown`.

### Portfolio loss ratio

- **Overall portfolio loss ratio ≈ 1.05** (claims slightly exceed premiums in aggregate over the period).
- **Claim frequency ≈ 0.28%** of policy-month records have `TotalClaims > 0` (sparse but high-impact when claims occur).
- **Loss ratio varies by Province, VehicleType, and Gender**, supporting regional and segment-specific pricing reviews rather than a single national rate card.
  - Highest provinces by loss ratio (top 3): Gauteng (~1.22), KwaZulu-Natal (~1.08), Western Cape (~1.06).
  - **Heavy Commercial** vehicle type shows the highest loss ratio (~1.63) among major types.
  - **Female** policies show lower loss ratio (~0.82) than **Male** (~0.88) in this snapshot — to be validated statistically in Task 3.

### Distributions & outliers

- **TotalPremium** is right-skewed with most policies at modest premium levels.
- **TotalClaims** is highly sparse (many zeros) with extreme outliers when claims occur; box plots confirm the need for robust statistics or claim>0 subsets in severity modeling.
- **CustomValueEstimate** outliers can skew vehicle-value analyses; cap or winsorize in downstream modeling.

### Temporal trends

- Over the 18-month window, **claim frequency and average severity** show month-to-month variation, suggesting seasonality or portfolio mix shifts worth monitoring in A/B tests and forecasting.

### Vehicle make/model

- Certain **make/model combinations** (with sufficient volume) show materially higher average claim amounts than the portfolio median — candidates for risk loading.
- Conversely, high-volume makes with **low average claims** are candidates for **low-risk marketing** and premium reduction pilots.

### Geographic & product patterns

- Provinces differ in average premium, dominant **cover type**, and top **vehicle make**, indicating that marketing and product bundles should be localized.
- Scatter and correlation analysis of **TotalPremium vs TotalClaims** by postal code reveals clusters where loss experience diverges from premium collected.

### Visual insights (≥3)

Saved under `analysis_outputs/task1/`:

1. **Loss ratio by province** — compares regional profitability to portfolio average.  
2. **Premium vs claims by top postal codes** — highlights zip-level risk pockets.  
3. **Temporal claim frequency & severity** — dual-axis trend over the study period.

---

## 3. DVC Setup (Task 2)

A **Data Version Control (DVC)** pipeline tracks two dataset versions:

| Version | Path | Description |
|---------|------|-------------|
| Raw | `data/raw/insurance_data.csv` | Original ACIS export |
| Cleaned | `data/processed/insurance_data_cleaned.csv` | Parsed dates, derived LossRatio/Margin/HasClaim, standardized categoricals, rows with invalid financials removed |

**Local remote:** `../dvc-storage` (outside the Git repo) stores hashed artifacts for reproducibility and audit.

**Reproduce after clone:**

```bash
dvc pull
python scripts/prepare_cleaned_data.py   # rebuild cleaned set if needed
```

`.dvc` pointer files are committed to Git; large CSVs are not.

---

## 4. Next Steps (Tasks 3–4)

- **Task 3:** Chi-squared / t-tests on province, zip code, and gender hypotheses.  
- **Task 4:** Severity regression, claim-probability classification, SHAP interpretability, risk-based premium framework.

---

## 5. Limitations

- Analysis period ends Aug 2015; patterns may not reflect current market conditions.  
- Observational data — causal claims require controlled experiments (A/B tests).  
- Extreme claim outliers warrant sensitivity analysis in modeling.
