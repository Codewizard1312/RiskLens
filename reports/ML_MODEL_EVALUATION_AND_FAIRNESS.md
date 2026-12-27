# RiskLens — Machine Learning Evaluation, Explainability & Fairness Report

> **Responsible AI Disclaimer:** All models are trained on `SYNTHETIC_BENCHMARK_V1` strictly for **educational decision-support** — never for automated credit underwriting or adverse lending decisions.

## 1. Validation & Leakage Prevention Strategy
- **Chronological Holdout Split:** Models train strictly on `2023–2024` records and evaluate on unseen `2025` holdout records.
- **Zero Target Leakage:** All post-origination fields (`days_past_due`, `loan_status`, `is_npl`, `net_loss`, `recovery_amount`, `pd_estimate`, `expected_credit_loss`) are excluded from Credit Default features.
- **Protected Attribute Exclusion:** `gender` is excluded from model training and audited strictly post-hoc for Disparate Impact.
- **Class Imbalance Handling:** `class_weight='balanced'` for LogReg/RF and `scale_pos_weight` for XGBoost.

## 2. Model Comparison (2025 Chronological Holdout)

| Task | Model | Precision | Recall | F1 | ROC-AUC | PR-AUC | Brier | TP | FP | TN | FN |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Credit Default | Dummy Baseline | 0.0587 | 0.0943 | 0.0724 | 0.5075 | 0.0507 | 0.1206 | 86 | 1,379 | 15,990 | 826 |
| Credit Default | Logistic Regression | 0.1475 | 0.5077 | 0.2286 | 0.7694 | 0.1586 | 0.2038 | 463 | 2,676 | 14,693 | 449 |
| Credit Default | Random Forest | 0.1773 | 0.3311 | 0.2310 | 0.7591 | 0.1502 | 0.1696 | 302 | 1,401 | 15,968 | 610 |
| Credit Default | XGBoost (Weighted) | 0.1601 | 0.4309 | 0.2335 | 0.7630 | 0.1534 | 0.1824 | 393 | 2,061 | 15,308 | 519 |
| Credit Default | XGBoost (Calibrated) | 0.1601 | 0.4309 | 0.2335 | 0.7630 | 0.1534 | 0.0483 | 393 | 2,061 | 15,308 | 519 |
| Fraud Detection | Dummy Baseline | 0.0214 | 0.0210 | 0.0212 | 0.5020 | 0.0176 | 0.0339 | 30 | 1,372 | 78,769 | 1,396 |
| Fraud Detection | Logistic Regression | 0.8224 | 0.7209 | 0.7683 | 0.9892 | 0.8292 | 0.0342 | 1,028 | 222 | 79,919 | 398 |
| Fraud Detection | Random Forest | 0.7991 | 0.7279 | 0.7618 | 0.9923 | 0.8347 | 0.0243 | 1,038 | 261 | 79,880 | 388 |
| Fraud Detection | XGBoost (Imbalanced) | 0.8192 | 0.8008 | 0.8099 | 0.9947 | 0.8864 | 0.0224 | 1,142 | 252 | 79,889 | 284 |
| Fraud Detection | Isolation Forest (Unsupervised) | 0.4635 | 0.4944 | 0.4785 | 0.9398 | 0.4605 | 0.0293 | 705 | 816 | 79,325 | 721 |

## 3. Probability Calibration (Credit Default — Platt Scaling)
- **Un-calibrated weighted XGBoost Brier Score:** `0.1824`
- **Platt-calibrated XGBoost Brier Score:** `0.0483` (true probabilities suitable for IFRS 9 ECL = PD × LGD × EAD).

## 4. Exact TreeSHAP Top Drivers (Credit Default)

| Rank | Feature | Mean |SHAP| | Mean SHAP (Defaults) | Direction |
|---:|---|---:|---:|---|
| 1 | `credit_score_at_orig` | 0.67100 | +0.31525 | Increases Default Risk |
| 2 | `interest_rate` | 0.39687 | +0.05010 | Increases Default Risk |
| 3 | `dti_ratio` | 0.32315 | +0.02846 | Increases Default Risk |
| 4 | `employment_years` | 0.12487 | -0.00095 | Mixed / Minor |
| 5 | `ltv_ratio` | 0.07110 | -0.02714 | Decreases Default Risk |
| 6 | `annual_income` | 0.05134 | -0.00421 | Mixed / Minor |
| 7 | `unemployment_rate_pct` | 0.04375 | -0.00700 | Mixed / Minor |
| 8 | `tenure_months` | 0.04295 | -0.00903 | Mixed / Minor |
| 9 | `loan_amount` | 0.04122 | -0.02053 | Decreases Default Risk |
| 10 | `region_risk_index` | 0.03774 | -0.00700 | Mixed / Minor |
| 11 | `age` | 0.03673 | -0.01012 | Decreases Default Risk |
| 12 | `term_months` | 0.03157 | +0.00941 | Mixed / Minor |
| 13 | `housing_status_Family/Other` | 0.02771 | -0.00232 | Mixed / Minor |
| 14 | `product_name_Auto Loan` | 0.02355 | +0.00177 | Mixed / Minor |
| 15 | `education_level_Bachelor's` | 0.01318 | -0.00088 | Mixed / Minor |

## 5. Fairness & Disparate Impact Audit (2025 Holdout, 12% PD Flag Threshold)

### Attribute: `gender` (Disparate Impact Ratio = `0.951` | Passes 0.80 rule: **True**)
| Group | n | Actual Default % | Avg Pred PD % | High-Risk Flag % | Recall (TPR) | FPR |
|---|---:|---:|---:|---:|---:|---:|
| Female | 8,783 | 4.91% | 8.08% | 23.66% | 0.580 | 0.219 |
| Male | 9,121 | 5.11% | 8.00% | 22.51% | 0.603 | 0.205 |
| Non-Binary/Other | 377 | 3.98% | 8.15% | 22.81% | 0.733 | 0.207 |

### Attribute: `age_band` (Disparate Impact Ratio = `0.488` | Passes 0.80 rule: **False**)
| Group | n | Actual Default % | Avg Pred PD % | High-Risk Flag % | Recall (TPR) | FPR |
|---|---:|---:|---:|---:|---:|---:|
| 21-29 | 3,149 | 6.38% | 10.07% | 29.53% | 0.677 | 0.269 |
| 30-39 | 5,016 | 4.53% | 8.55% | 24.74% | 0.559 | 0.233 |
| 40-49 | 5,449 | 5.12% | 7.66% | 21.95% | 0.591 | 0.199 |
| 50-59 | 3,301 | 4.45% | 6.98% | 19.78% | 0.592 | 0.179 |
| 60+ | 1,366 | 4.25% | 5.61% | 14.42% | 0.466 | 0.130 |

## 6. Key Limitations
1. **Right-censoring on 2025 Vintage:** Newer 2025 loans have shorter Months-on-Book (0–11 months), so observed default rates are lower than seasoned 2023–2024 cohorts; recalibrate quarterly as vintages season.
2. **Synthetic Signal Regularity:** Real-world credit bureaus exhibit macro regime shifts, missing files, and unobserved life events that reduce out-of-sample AUC vs synthetic benchmarks.
3. **Age Disparate Impact:** Age correlates naturally with income/credit history in synthetic generation; production lending models must evaluate legal constraints (ECOA / Reg B) before including age or correlated proxies.
