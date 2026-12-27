# RiskLens — Statistical Analysis & Hypothesis Testing Report

> **Note on Causality:** Statistical associations below reflect patterns within `SYNTHETIC_BENCHMARK_V1`. Correlation and significance tests do **not** establish real-world causality.

## 1. Descriptive Statistics Summary

| Metric | Count | Mean | Median | Std Dev | IQR | P95 | Skew |
|---|---:|---:|---:|---:|---:|---:|---:|
| `loan_amount` | 47,036 | 81,345.96 | 32,800.00 | 112,567.37 | 73,125.00 | 328,800.00 | 2.484 |
| `outstanding_balance` | 47,036 | 67,667.80 | 20,676.54 | 109,262.90 | 61,018.45 | 308,281.33 | 2.52 |
| `interest_rate` | 47,036 | 11.39 | 9.86 | 4.35 | 7.10 | 19.61 | 0.746 |
| `credit_score_at_orig` | 47,036 | 697.68 | 695.00 | 56.93 | 79.00 | 796.00 | 0.175 |
| `dti_ratio_pct` | 47,036 | 37.25 | 36.36 | 12.37 | 17.01 | 59.41 | 0.271 |
| `pd_estimate_pct` | 47,036 | 6.85 | 4.35 | 7.15 | 7.29 | 21.97 | 2.041 |
| `lgd_estimate_pct` | 47,036 | 49.84 | 49.24 | 18.71 | 32.98 | 76.53 | -0.094 |
| `expected_credit_loss` | 47,036 | 1,102.62 | 430.12 | 1,956.59 | 1,139.39 | 4,461.94 | 5.055 |
| `annual_income` | 28,000 | 86,586.38 | 77,400.00 | 45,253.95 | 53,400.00 | 171,105.00 | 1.554 |
| `tx_amount` | 220,000 | 582.92 | 195.65 | 1,554.34 | 442.64 | 2,187.28 | 14.092 |

## 2. 95% Wilson Confidence Intervals (Key Banking Rates)

| KPI | Point Estimate | 95% CI Lower | 95% CI Upper | Sample Size (n) |
|---|---:|---:|---:|---:|
| Portfolio Default Rate (%) | 6.884% | 6.659% | 7.116% | 47,036 |
| Portfolio NPL Count Ratio (%) | 8.774% | 8.522% | 9.033% | 47,036 |
| Application Approval Rate (%) | 85.520% | 85.223% | 85.812% | 55,000 |
| Transaction Fraud Rate (%) | 1.731% | 1.678% | 1.787% | 220,000 |

## 3. Welch Two-Sample t-Tests (Effect Size via Cohen's d)

| Hypothesis Test | Group 1 Mean | Group 0 Mean | t-Stat | p-Value | Cohen's d | Significant |
|---|---:|---:|---:|---:|---:|---|
| Credit Score (Default vs Non-Default) | 655.9707 | 700.7649 | -49.805 | 0.00e+00 | -0.85 | Yes |
| DTI Ratio (Default vs Non-Default) | 0.4097 | 0.3697 | 18.416 | 1.35e-72 | 0.33 | Yes |
| APR (Default vs Non-Default) | 0.1374 | 0.1121 | 28.829 | 1.10e-164 | 0.553 | Yes |
| Loan Amount USD (Default vs Non-Default) | 58,886.0408 | 83,006.4272 | -14.9 | 6.10e-49 | -0.238 | Yes |
| Borrower Income USD (Default vs Non-Default) | 79,636.0099 | 90,134.7893 | -14.258 | 5.37e-45 | -0.245 | Yes |
| Tx Amount USD (Fraud vs Legit) | 5,251.5991 | 500.6625 | 37.806 | 6.92e-266 | 0.859 | Yes |
| 24h Velocity (Fraud vs Legit) | 7.5820 | 2.7942 | 129.452 | 0.00e+00 | 2.564 | Yes |
| Amt/Avg Ratio (Fraud vs Legit) | 15.7548 | 1.5477 | 52.359 | 0.00e+00 | 1.185 | Yes |
| Geo Distance km (Fraud vs Legit) | 1,938.1899 | 280.4788 | 34.497 | 2.52e-227 | 0.738 | Yes |

## 4. Chi-Square Tests of Independence (Cramér's V)

| Relationship | Chi² | df | p-Value | Cramér's V | Significant |
|---|---:|---:|---:|---:|---|
| Loan Product vs Default | 350.36 | 5 | 1.46e-73 | 0.0863 | Yes |
| Region vs Default | 12.93 | 5 | 2.40e-02 | 0.0166 | Yes |
| Risk Tier vs Default | 3,541.53 | 4 | 0.00e+00 | 0.2744 | Yes |
| New Device Flag vs Fraud | 798.11 | 1 | 1.39e-175 | 0.0602 | Yes |
| International Flag vs Fraud | 7,138.39 | 1 | 0.00e+00 | 0.1801 | Yes |
| Transaction Type vs Fraud | 8,853.11 | 6 | 0.00e+00 | 0.2006 | Yes |

## 5. One-Way ANOVA
- **APR across Loan Products:** F = `59,339.54`, p = `0.00e+00` (significant pricing differentiation).
- **PD Estimate across Regions:** F = `40.31`, p = `1.64e-41` (significant regional risk variance).

## 6. Outlier Detection (IQR 1.5x & Z-Score > 3)

| Metric | IQR Outliers | IQR % | Z>3 Outliers | Z>3 % |
|---|---:|---:|---:|---:|
| `loan_amount` | 6,071 | 12.91% | 1,130 | 2.4% |
| `dti_ratio` | 88 | 0.19% | 0 | 0.0% |
| `expected_credit_loss` | 4,519 | 9.61% | 989 | 2.1% |
| `tx_amount` | 24,372 | 11.08% | 2,769 | 1.26% |
| `tx_velocity_24h` | 2,447 | 1.11% | 2,447 | 1.11% |

## 7. Monthly Expected Credit Loss Forecast (2026)
- **Model:** OLS Linear Trend + Annual Fourier Harmonics
- **In-sample Fit:** R² = `0.3167` | MAPE = `23.53%` | Residual Std = `$380,374.70`
- **Projected 2026 Total Originated-Cohort ECL:** `$22,811,468.91`
- Full monthly series + 95% confidence bounds exported to `data/processed/fact_loss_forecast.csv`.
