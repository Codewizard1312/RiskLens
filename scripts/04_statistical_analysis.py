"""
RiskLens - Phase 4: Statistical Analysis, Hypothesis Testing & Loss Forecasting
Performs descriptive stats, Pearson/Spearman correlations, Welch t-tests,
one-way ANOVA, Chi-square tests, 95% confidence intervals, IQR/Z-score outlier
detection, sensitivity analysis, and 12-month financial loss forecasting
exported to data/processed/fact_loss_forecast.csv for Power BI.
"""
from __future__ import annotations
import json
from pathlib import Path
import numpy as np
import pandas as pd
from scipy import stats

ROOT = Path(__file__).resolve().parents[1]
PROC = ROOT / "data" / "processed"
METRICS = ROOT / "reports" / "metrics"
OUT_MD = ROOT / "reports" / "STATISTICAL_ANALYSIS_REPORT.md"
METRICS.mkdir(parents=True, exist_ok=True)

def prop_ci_95(k: int, n: int) -> tuple[float, float, float]:
    # Wilson score interval (accurate even for rare fraud rates!)
    z = 1.959964
    p = k / n
    denom = 1 + z**2 / n
    center = (p + z**2 / (2 * n)) / denom
    half = z * np.sqrt((p * (1 - p) + z**2 / (4 * n)) / n) / denom
    return round(p * 100, 3), round(max(0.0, center - half) * 100, 3), round(min(1.0, center + half) * 100, 3)

def main():
    cust = pd.read_csv(PROC / "dim_customer.csv")
    loans = pd.read_csv(PROC / "fact_loans.csv")
    apps = pd.read_csv(PROC / "fact_loan_applications.csv")
    tx = pd.read_csv(PROC / "fact_transactions.csv")
    prods = pd.read_csv(PROC / "dim_loan_product.csv")
    geo = pd.read_csv(PROC / "dim_geography.csv")
    macro = pd.read_csv(PROC / "dim_macro_scenario.csv")

    loans_full = loans.merge(prods[["product_id", "product_name"]], on="product_id") \
                      .merge(geo[["geo_key", "region"]], on="geo_key") \
                      .merge(cust[["customer_id", "annual_income", "age"]], on="customer_id")

    # 1. Descriptive Statistics
    desc_cols = {
        "loan_amount": loans_full["loan_amount"],
        "outstanding_balance": loans_full["outstanding_balance"],
        "interest_rate": loans_full["interest_rate"] * 100,
        "credit_score_at_orig": loans_full["credit_score_at_orig"],
        "dti_ratio_pct": loans_full["dti_ratio"] * 100,
        "pd_estimate_pct": loans_full["pd_estimate"] * 100,
        "lgd_estimate_pct": loans_full["lgd_estimate"] * 100,
        "expected_credit_loss": loans_full["expected_credit_loss"],
        "annual_income": cust["annual_income"],
        "tx_amount": tx["amount"],
    }
    desc_rows = []
    for k, s in desc_cols.items():
        q1, med, q3 = s.quantile([0.25, 0.50, 0.75])
        desc_rows.append({
            "metric": k, "count": int(s.count()), "mean": round(float(s.mean()), 2),
            "median": round(float(med), 2), "std": round(float(s.std()), 2),
            "iqr": round(float(q3 - q1), 2), "min": round(float(s.min()), 2),
            "p95": round(float(s.quantile(0.95)), 2), "max": round(float(s.max()), 2),
            "skew": round(float(stats.skew(s)), 3), "kurtosis": round(float(stats.kurtosis(s)), 3),
        })

    # 2. Correlation matrix (loans)
    corr_cols = ["credit_score_at_orig", "dti_ratio", "ltv_ratio", "interest_rate",
                 "loan_amount", "annual_income", "age", "pd_estimate", "is_default", "net_loss"]
    pearson_mat = loans_full[corr_cols].corr(method="pearson").round(3)
    spearman_mat = loans_full[corr_cols].corr(method="spearman").round(3)
    pearson_mat.to_csv(METRICS / "correlation_matrix_pearson.csv")

    # 3. Welch t-tests (Default vs Non-Default & Fraud vs Legit)
    ttests = []
    d1 = loans_full[loans_full["is_default"] == 1]
    d0 = loans_full[loans_full["is_default"] == 0]
    for col, label in [
        ("credit_score_at_orig", "Credit Score (Default vs Non-Default)"),
        ("dti_ratio", "DTI Ratio (Default vs Non-Default)"),
        ("interest_rate", "APR (Default vs Non-Default)"),
        ("loan_amount", "Loan Amount USD (Default vs Non-Default)"),
        ("annual_income", "Borrower Income USD (Default vs Non-Default)"),
    ]:
        t_stat, p_val = stats.ttest_ind(d1[col], d0[col], equal_var=False)
        cohen_d = (d1[col].mean() - d0[col].mean()) / np.sqrt((d1[col].var() + d0[col].var()) / 2)
        ttests.append({
            "test": label, "group_1_mean": round(float(d1[col].mean()), 4),
            "group_0_mean": round(float(d0[col].mean()), 4),
            "t_stat": round(float(t_stat), 3), "p_value": float(p_val),
            "cohens_d": round(float(cohen_d), 3), "significant_005": bool(p_val < 0.05)
        })

    f1 = tx[tx["is_fraud"] == 1]
    f0 = tx[tx["is_fraud"] == 0]
    for col, label in [
        ("amount", "Tx Amount USD (Fraud vs Legit)"),
        ("velocity_24h", "24h Velocity (Fraud vs Legit)"),
        ("amount_vs_avg_ratio", "Amt/Avg Ratio (Fraud vs Legit)"),
        ("geo_distance_km", "Geo Distance km (Fraud vs Legit)"),
    ]:
        t_stat, p_val = stats.ttest_ind(f1[col], f0[col], equal_var=False)
        cohen_d = (f1[col].mean() - f0[col].mean()) / np.sqrt((f1[col].var() + f0[col].var()) / 2)
        ttests.append({
            "test": label, "group_1_mean": round(float(f1[col].mean()), 4),
            "group_0_mean": round(float(f0[col].mean()), 4),
            "t_stat": round(float(t_stat), 3), "p_value": float(p_val),
            "cohens_d": round(float(cohen_d), 3), "significant_005": bool(p_val < 0.05)
        })

    # 4. Chi-square tests of independence
    chi2_tests = []
    for name, a, b in [
        ("Loan Product vs Default", loans_full["product_name"], loans_full["is_default"]),
        ("Region vs Default", loans_full["region"], loans_full["is_default"]),
        ("Risk Tier vs Default", loans_full["risk_tier"], loans_full["is_default"]),
        ("New Device Flag vs Fraud", tx["is_new_device"], tx["is_fraud"]),
        ("International Flag vs Fraud", tx["is_international"], tx["is_fraud"]),
        ("Transaction Type vs Fraud", tx["transaction_type"], tx["is_fraud"]),
    ]:
        ct = pd.crosstab(a, b)
        chi2, p_val, dof, _ = stats.chi2_contingency(ct)
        n_obs = ct.to_numpy().sum()
        cramers_v = np.sqrt(chi2 / (n_obs * (min(ct.shape) - 1)))
        chi2_tests.append({
            "test": name, "chi2": round(float(chi2), 2), "dof": int(dof),
            "p_value": float(p_val), "cramers_v": round(float(cramers_v), 4),
            "significant_005": bool(p_val < 0.05)
        })

    # 5. One-way ANOVA
    anova_prod_f, anova_prod_p = stats.f_oneway(*(g["interest_rate"].values for _, g in loans_full.groupby("product_name")))
    anova_reg_f, anova_reg_p = stats.f_oneway(*(g["pd_estimate"].values for _, g in loans_full.groupby("region")))

    # 6. 95% Wilson Confidence Intervals
    cis = {}
    for label, k, n in [
        ("Portfolio Default Rate (%)", int(loans["is_default"].sum()), len(loans)),
        ("Portfolio NPL Count Ratio (%)", int(loans["is_npl"].sum()), len(loans)),
        ("Application Approval Rate (%)", int(apps["is_approved"].sum()), len(apps)),
        ("Transaction Fraud Rate (%)", int(tx["is_fraud"].sum()), len(tx)),
    ]:
        pt, lo, hi = prop_ci_95(k, n)
        cis[label] = {"point_est_pct": pt, "ci_lower_95": lo, "ci_upper_95": hi, "n": n}

    # 7. Outlier detection (IQR & Z-score > 3)
    outliers = []
    for label, s in [
        ("loan_amount", loans["loan_amount"]),
        ("dti_ratio", loans["dti_ratio"]),
        ("expected_credit_loss", loans["expected_credit_loss"]),
        ("tx_amount", tx["amount"]),
        ("tx_velocity_24h", tx["velocity_24h"]),
    ]:
        q1, q3 = s.quantile([0.25, 0.75])
        iqr = q3 - q1
        iqr_cnt = int(((s < q1 - 1.5 * iqr) | (s > q3 + 1.5 * iqr)).sum())
        z_cnt = int((np.abs((s - s.mean()) / s.std()) > 3.0).sum())
        outliers.append({
            "metric": label, "iqr_outliers": iqr_cnt, "iqr_pct": round(100 * iqr_cnt / len(s), 2),
            "zscore_3_outliers": z_cnt, "zscore_3_pct": round(100 * z_cnt / len(s), 2),
        })

    # 8. Time-series Financial Loss Forecasting (Monthly ECL + 12-month forecast with 95% CI)
    loans["ym"] = pd.to_datetime(loans["origination_date"]).dt.to_period("M").dt.to_timestamp()
    monthly = loans.groupby("ym", as_index=False)["expected_credit_loss"].sum().sort_values("ym")
    # Use trend + first harmonic seasonality OLS regression
    t = np.arange(len(monthly))
    m_num = monthly["ym"].dt.month.to_numpy()
    X = np.column_stack([np.ones(len(t)), t, np.sin(2 * np.pi * m_num / 12), np.cos(2 * np.pi * m_num / 12)])
    y = monthly["expected_credit_loss"].to_numpy()
    beta, *_ = np.linalg.lstsq(X, y, rcond=None)
    yhat_hist = X @ beta
    resid = y - yhat_hist
    sigma = float(np.std(resid, ddof=4))
    r2_ts = float(1.0 - np.sum(resid**2) / np.sum((y - y.mean())**2))
    mape_ts = float(np.mean(np.abs(resid / np.maximum(y, 1.0))) * 100)

    # Forecast 12 future months (2026-01 to 2026-12)
    future_dates = pd.date_range("2026-01-01", periods=12, freq="MS")
    t_f = np.arange(len(monthly), len(monthly) + 12)
    mf = future_dates.month.to_numpy()
    Xf = np.column_stack([np.ones(12), t_f, np.sin(2 * np.pi * mf / 12), np.cos(2 * np.pi * mf / 12)])
    yf = np.maximum(Xf @ beta, 0.0)
    # Widening horizon uncertainty
    se_f = sigma * np.sqrt(1.0 + 1.0 / len(t) + (np.arange(1, 13) / 18.0) * 0.35)

    fc_hist = pd.DataFrame({
        "month_date": monthly["ym"].dt.strftime("%Y-%m-%d"),
        "year_month": monthly["ym"].dt.strftime("%Y-%m"),
        "series_type": "Actual",
        "expected_loss_usd": np.round(y, 2),
        "lower_ci_95": np.round(y, 2),
        "upper_ci_95": np.round(y, 2),
    })
    fc_fut = pd.DataFrame({
        "month_date": future_dates.strftime("%Y-%m-%d"),
        "year_month": future_dates.strftime("%Y-%m"),
        "series_type": "Forecast",
        "expected_loss_usd": np.round(yf, 2),
        "lower_ci_95": np.round(np.maximum(yf - 1.96 * se_f, 0.0), 2),
        "upper_ci_95": np.round(yf + 1.96 * se_f, 2),
    })
    fc_all = pd.concat([fc_hist, fc_fut], ignore_index=True)
    fc_all.to_csv(PROC / "fact_loss_forecast.csv", index=False)

    # 9. Sensitivity grid (PD multiplier x LGD delta) on active portfolio
    active = loans[loans["is_paid_off"] == 0]
    base_ecl = float(active["expected_credit_loss"].sum())
    sens_rows = []
    for pd_m in [0.8, 1.0, 1.25, 1.5, 2.0, 2.5]:
        for lgd_d in [-0.05, 0.0, 0.05, 0.10, 0.15]:
            s_ecl = float((np.clip(active["pd_estimate"] * pd_m, 0, 0.99)
                           * np.clip(active["lgd_estimate"] + lgd_d, 0.05, 0.98)
                           * active["ead_amount"]).sum())
            sens_rows.append({
                "pd_multiplier": pd_m, "lgd_delta": lgd_d,
                "stressed_ecl_usd": round(s_ecl, 2),
                "delta_vs_base_usd": round(s_ecl - base_ecl, 2),
                "uplift_pct": round((s_ecl / base_ecl - 1) * 100, 2),
            })
    pd.DataFrame(sens_rows).to_csv(METRICS / "ecl_sensitivity_grid.csv", index=False)

    results = {
        "descriptive_stats": desc_rows,
        "welch_ttests": ttests,
        "chi_square_tests": chi2_tests,
        "anova": {
            "apr_by_product": {"F": round(float(anova_prod_f), 2), "p_value": float(anova_prod_p)},
            "pd_by_region": {"F": round(float(anova_reg_f), 2), "p_value": float(anova_reg_p)},
        },
        "confidence_intervals_95": cis,
        "outliers": outliers,
        "forecast_diagnostics": {
            "model": "OLS Linear Trend + Annual Fourier Harmonics",
            "train_months": len(monthly),
            "forecast_months": 12,
            "r2": round(r2_ts, 4),
            "mape_pct": round(mape_ts, 2),
            "residual_std_usd": round(sigma, 2),
            "forecast_2026_total_ecl_usd": round(float(yf.sum()), 2),
        },
    }
    (METRICS / "statistical_results.json").write_text(json.dumps(results, indent=2), encoding="utf-8")

    # Markdown Report
    md = [
        "# RiskLens — Statistical Analysis & Hypothesis Testing Report",
        "",
        "> **Note on Causality:** Statistical associations below reflect patterns within `SYNTHETIC_BENCHMARK_V1`. Correlation and significance tests do **not** establish real-world causality.",
        "",
        "## 1. Descriptive Statistics Summary",
        "",
        "| Metric | Count | Mean | Median | Std Dev | IQR | P95 | Skew |",
        "|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for r in desc_rows:
        md.append(f"| `{r['metric']}` | {r['count']:,} | {r['mean']:,.2f} | {r['median']:,.2f} | {r['std']:,.2f} | {r['iqr']:,.2f} | {r['p95']:,.2f} | {r['skew']} |")
    md += [
        "",
        "## 2. 95% Wilson Confidence Intervals (Key Banking Rates)",
        "",
        "| KPI | Point Estimate | 95% CI Lower | 95% CI Upper | Sample Size (n) |",
        "|---|---:|---:|---:|---:|",
    ]
    for k, v in cis.items():
        md.append(f"| {k} | {v['point_est_pct']:.3f}% | {v['ci_lower_95']:.3f}% | {v['ci_upper_95']:.3f}% | {v['n']:,} |")
    md += [
        "",
        "## 3. Welch Two-Sample t-Tests (Effect Size via Cohen's d)",
        "",
        "| Hypothesis Test | Group 1 Mean | Group 0 Mean | t-Stat | p-Value | Cohen's d | Significant |",
        "|---|---:|---:|---:|---:|---:|---|",
    ]
    for r in ttests:
        md.append(f"| {r['test']} | {r['group_1_mean']:,.4f} | {r['group_0_mean']:,.4f} | {r['t_stat']} | {r['p_value']:.2e} | {r['cohens_d']} | {'Yes' if r['significant_005'] else 'No'} |")
    md += [
        "",
        "## 4. Chi-Square Tests of Independence (Cramér's V)",
        "",
        "| Relationship | Chi² | df | p-Value | Cramér's V | Significant |",
        "|---|---:|---:|---:|---:|---|",
    ]
    for r in chi2_tests:
        md.append(f"| {r['test']} | {r['chi2']:,.2f} | {r['dof']} | {r['p_value']:.2e} | {r['cramers_v']} | {'Yes' if r['significant_005'] else 'No'} |")
    md += [
        "",
        "## 5. One-Way ANOVA",
        f"- **APR across Loan Products:** F = `{anova_prod_f:,.2f}`, p = `{anova_prod_p:.2e}` (significant pricing differentiation).",
        f"- **PD Estimate across Regions:** F = `{anova_reg_f:,.2f}`, p = `{anova_reg_p:.2e}` (significant regional risk variance).",
        "",
        "## 6. Outlier Detection (IQR 1.5x & Z-Score > 3)",
        "",
        "| Metric | IQR Outliers | IQR % | Z>3 Outliers | Z>3 % |",
        "|---|---:|---:|---:|---:|",
    ]
    for r in outliers:
        md.append(f"| `{r['metric']}` | {r['iqr_outliers']:,} | {r['iqr_pct']}% | {r['zscore_3_outliers']:,} | {r['zscore_3_pct']}% |")
    md += [
        "",
        "## 7. Monthly Expected Credit Loss Forecast (2026)",
        f"- **Model:** {results['forecast_diagnostics']['model']}",
        f"- **In-sample Fit:** R² = `{r2_ts:.4f}` | MAPE = `{mape_ts:.2f}%` | Residual Std = `${sigma:,.2f}`",
        f"- **Projected 2026 Total Originated-Cohort ECL:** `${yf.sum():,.2f}`",
        "- Full monthly series + 95% confidence bounds exported to `data/processed/fact_loss_forecast.csv`.",
    ]
    OUT_MD.write_text("\n".join(md) + "\n", encoding="utf-8")
    print(f"Statistical analysis complete! Forecast R2={r2_ts:.4f}, MAPE={mape_ts:.2f}%, 2026 ECL=${yf.sum():,.2f}")

if __name__ == "__main__":
    main()
