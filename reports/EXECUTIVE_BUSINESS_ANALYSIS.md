# RiskLens — Executive Business Analysis Report (Phase 7)

> **Data Origin & Disclaimer:** All figures are verified directly against `sql/04_business_queries_35.sql`, `reports/metrics/executive_kpi_benchmark.json`, `statistical_results.json`, and `ml_evaluation_results.json` using `SYNTHETIC_BENCHMARK_V1` (`seed=42`). This is an educational portfolio benchmark with **no affiliation to any real bank**. Statistical associations do not establish real-world causality.

## 1. Executive Summary
Across **28,000 customers**, **60 branches**, **55,000 applications**, **47,036 booked loans**, and **220,000 banking transactions** (`2023–2025`):
- **Total Originated Portfolio:** `$3.83B` (`$3,826,188,500`) | **Outstanding Balance:** `$3.18B` (`$3,182,822,512`)
- **Portfolio Growth:** `+20.14% YoY` (`2023 → 2024`: `$1.05B → $1.26B`) and `+19.47% YoY` (`2024 → 2025`: `$1.26B → $1.51B`)
- **Risk-Adjusted Profit (RAP):** `$233.47M` on `$344.50M` interest income
- **Credit Risk:** Default rate **`6.88%`**, NPL Ratio (balance) **`7.11%`**, PAR 30+ **`11.23%`**, Baseline ECL **`$51.86M`**, Recovery Rate **`61.56%`**
- **Fraud Risk:** **`3,809`** fraudulent transactions (**`1.73%`** rate), **`$13.31M`** confirmed gross fraud losses (**`$9.80M`** net after recoveries)

## 2. Verified Key Findings (Answering All 20 Business Questions)
1. **Product Profitability vs Default Trade-Off (`Q06`):** **Mortgages** anchor earnings (`$154.90M` RAP, `4.36%` default, `6.22%` RAROC proxy). **Credit Lines** deliver the highest RAROC proxy (**`7.62%`**) but carry the highest default rate (**`10.14%`**), followed by **Small Business Loans** (`9.75%` default, `$12.17M` ECL).
2. **Underwriting Funnel (`Q02`, `Q03`):** `85.52%` approval rate (`14.48%` rejected). Over **85.99%** of all rejections stem from just two underwriting gates: **High DTI Ratio (`53.05%`)** and **Low Credit Score (`32.94%`)**.
3. **Vintage Credit Cycle & Censoring (`Q05`, `Q08`):** Default rates rose from **`7.28%` (2023)** to **`8.78%` (2024)** under tighter pricing/macro stress, while **2025 stands at `4.99%`** partly reflecting easier rates and **shorter seasoning (right-censoring)**.
4. **Exposure vs Loss Concentration (`Q17`):** Top 5% of borrowers hold **`24.61%`** of exposure (`$783.2M`, largely prime mortgages) but only **`13.88%`** of ECL (`$7.20M`). Conversely, the bottom 80% of borrowers represent **`39.21%`** of exposure yet **`60.02%`** of ECL (`$31.13M`).
5. **Regional Risk Dispersion (`Q10`):** Highest default rates appear in **Southwest (`7.35%`)**, **Midwest (`7.21%`)**, and **Southeast (`7.20%`)** vs lowest in **Northeast (`6.11%`)** and **Mid-Atlantic (`6.57%`)** (ANOVA PD across regions is statistically significant, `p < 0.001`).
6. **Severe Fraud Channel Concentration (`Q23`, `Q25`):** **Wire Transfers** account for only ~5% of volume yet **`12.60%` fraud rate** and **`$13.81M`** in gross fraud volume — vastly outpacing Transfers (`2.43%`) and Cash-Out (`2.29%`).
7. **Alert Queue False-Positive Fatigue (`Q27`):** Critical alerts deliver **`73.80%` precision** (`4.3 hrs` avg resolution), whereas High (`30.98%`) and Medium (`27.65%`) alerts generate **`4,306` false positives** (~`25 hrs` avg resolution).
8. **Macroeconomic Stress Sensitivity (`Q31`):** Relative to **`$51.86M`** baseline active ECL:
   - *Benign Expansion:* **`$27.94M`** (`-$23.92M`, `-46.1%`)
   - *Mild Recession:* **`$101.38M`** (`+$49.52M`, `+95.5%`)
   - *Interest Rate Shock (+250 bps):* **`$106.69M`** (`+$54.82M`, `+105.7%`)
   - *Severe Recession:* **`$227.89M`** (`+$176.03M`, `+339.4%`)
9. **Dual-Risk Borrowers (`Q32`):** The cross-domain join surfaced borrowers exhibiting **both** 60+ DPD delinquency and confirmed fraud (e.g., `CUST-018715`: `$997.9k` delinquent exposure, 252 DPD, confirmed fraud event).
10. **Predictive ML, Calibration & Fairness:**
    - *Credit Default (2025 holdout):* Logistic Regression achieved **ROC-AUC `0.7694`**, XGBoost **`0.7630`** (vs Dummy `0.5075`). **Platt Scaling slashed XGBoost Brier score by 73.5% (`0.1824 → 0.0483`)** — critical for IFRS 9 ECL accuracy!
    - *SHAP Interpretation Caveat:* Top driver `credit_score_at_orig` shows mean SHAP `+0.671` *among defaulted loans* because defaulters have **lower** credit scores pushing log-odds **up** (do not confuse sign among defaulters with positive slope!).
    - *Fraud Detection (2025 holdout):* **XGBoost (Imbalanced)** hit **ROC-AUC `0.9947`**, **PR-AUC `0.8864`**, **Precision `81.92%`**, **Recall `80.08%`** (vs static Medium/High rules at 28–31% precision).
    - *Fairness Audit:* `gender` passes the 0.80 Disparate Impact rule (**`0.951`**), while `age_band` fails (**`0.488`**) due to thinner credit profiles among younger cohorts — flagging a required ECOA/Reg B governance review before any real-world deployment.

## 3. Actionable Recommendations (Illustrative Only — Assumptions Stated)
1. **Replace Static Medium/High Fraud Rules with Calibrated XGBoost Scoring:** Route only high-score alerts (`>= threshold`) to L1 investigators while keeping step-up MFA on Wire Transfers. *Estimated illustrative impact:* reducing false positives from 4,306 to <600 on equivalent volume could save significant analyst review hours (assumes current review time of ~25 hrs SLA lag & 81.9% model precision).
2. **Enforce Step-Up Verification on Wire Transfers >\$2,500 & New Devices:** Directly targets the **`12.60%`** Wire Transfer fraud rate without adding friction to low-risk POS purchases.
3. **Tighten DTI >45% & High-LTV Pricing Guards for Small Business / Credit Lines:** Small Business (`9.75%` default) and Credit Lines (`10.14%` default) dominate loss rates; risk-based pricing + tighter collateral covenants protect RAROC.
4. **Prioritize Capital Buffers for Mild-to-Severe Stress:** Maintain contingency allowance visibility via Page 8 Stress Simulator (Severe Recession lifts ECL `+$176.0M`, ~`+339%`).
5. **Cross-Team Escalation for Dual-Risk Customers (`Q32`):** Automatically freeze credit lines and route to joint Credit + Fraud review whenever a 60+ DPD borrower triggers a confirmed fraud alert.

## 4. Limitations & Future Improvements
- **Synthetic Data:** Patterns are cleaner than messy production core-banking feeds.
- **2025 Vintage Right-Censoring:** Newer loans have <12 months on book; future iterations should apply **survival analysis (Cox / Kaplan-Meier)** or fixed-MOB (12M/24M) cohorts.
- **Forecast Model Simplicity:** OLS trend + Fourier harmonics achieved `R²=0.3167, MAPE=23.53%` because 2024 had a macro shock while 2025 softened — incorporate SARIMAX/Prophet with macro covariates (unemployment, Fed Funds) once longer history accrues.
