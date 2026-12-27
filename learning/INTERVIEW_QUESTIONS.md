# RiskLens — 50 Project-Specific Technical Interview Questions & Answers

## Section A: Project Architecture & Banking Domain (1–10)
1. **Walk me through RiskLens in one sentence.** An end-to-end banking risk & fraud intelligence platform unifying a 663k-row synthetic star schema, PostgreSQL 18 DDL + 35 SQL queries, statistical testing, calibrated XGBoost + TreeSHAP, and a 10-page native Power BI PBIP report.
2. **Why didn't you join Home Credit, Lending Club, and PaySim together?** They represent unrelated borrowers, timeframes, and countries; artificially joining them creates meaningless correlations. Instead, they served strictly as statistical reference benchmarks for one cohesive `SYNTHETIC_BENCHMARK_V1` dataset (`seed=42`).
3. **Explain ECL = PD × LGD × EAD.** Probability of Default (likelihood of default), Loss Given Default (fraction lost after recovery), Exposure at Default (dollars owed at default). In RiskLens, baseline portfolio ECL is `$51.86M` across `$3.19B` EAD.
4. **Difference between Default Rate, NPL Ratio, and PAR 30+?** Default Rate = defaulted loans / total loans (`6.88%`). NPL Ratio (balance) = 90+ DPD & defaulted balance / total balance (`7.11%`). PAR 30+ = active 30+ DPD balance / total balance (`11.23%`).
5. **Why measure Risk-Adjusted Profit (RAP) instead of raw interest income?** Raw interest ignores credit losses and servicing costs. Credit Lines earn high APRs but default at `10.14%`; Mortgages earn lower APRs but anchor `$154.9M` of RAP at `4.36%` default.
6. **What did your stress testing reveal?** Mild Recession jumps ECL `+95.5%` (`$101.4M`), Rate Shock +250 bps jumps `+105.7%` (`$106.7M`), and Severe Recession jumps `+339.4%` (`$227.9M`).
7. **Why did you use `PBIP/TMDL/PBIR` instead of only a binary `.pbix`?** PBIP stores the semantic model and report as plain-text Git-trackable files, enabling code review, diffs, CI validation, and clean version control.
8. **How did you optimize for 8 GB RAM?** ~663k total rows (<100 MB CSV, ~20–25 MB VertiPaq), `XGBoost(tree_method='hist', n_jobs=2)`, bounded RF depth (`max_depth=10`), and pre-aggregated forecast/SHAP summary tables.
9. **What is right-censoring in your 2025 loan vintage?** 2025 loans have 0–11 months on book, so fewer defaults have had time to occur (`4.99%` vs `8.78%` in 2024). Comparing raw rates unfairly favors newer cohorts.
10. **Who are the dual-risk borrowers (`Q32`)?** Customers with **both** 60+ DPD delinquency and confirmed fraud (e.g., `CUST-018715`: `$997.9k` delinquent exposure + confirmed fraud). They require joint Credit + Fraud escalation.

## Section B: SQL & Data Engineering (11–20)
11. **Why use a strict star schema with `dim_geography` only on `dim_branch`?** Prevents ambiguous circular filter paths inside Power BI while keeping fact tables compact and fast.
12. **How do partial indexes help in PostgreSQL?** `WHERE is_fraud = 1` indexes only `1.73%` of rows, cutting index footprint and speeding up rare-event fraud scans.
13. **Difference between `RANK()`, `DENSE_RANK()`, and `ROW_NUMBER()`?** Ties produce `1,1,3`, `1,1,2`, and `1,2,3`. Used `DENSE_RANK()` in `Q11` for branch risk tiers.
14. **How did you compute 3-month moving averages in `Q04`?** `AVG(monthly_originated) OVER (ORDER BY year_month ROWS BETWEEN 2 PRECEDING AND CURRENT ROW)`.
15. **How did you identify the top 5% borrower concentration in `Q17`?** `NTILE(20) OVER (ORDER BY SUM(outstanding_balance) DESC)` assigns vigintile `1` to the top 5%.
16. **How did you construct the 2023→2025 risk migration matrix (`Q15`)?** Two CTEs (`y23`, `y25`) joined on `customer_id`, using `SUM(COUNT(*)) OVER (PARTITION BY a.tier_2023)` for transition probabilities.
17. **Why use `NULLIF(x, 0)` and `100.0 *`?** Prevents division-by-zero errors and integer truncation (PostgreSQL truncates `int / int` to `0`).
18. **How do you validate referential integrity in SQL?** `LEFT JOIN parent ... WHERE parent.pk IS NULL` (see `sql/05_data_quality_tests.sql`, 15/15 PASS).
19. **Difference between a View and a Materialized View?** Views run dynamically on read; Materialized Views (`mv_vintage_cohorts`) store precomputed results on disk and refresh via `REFRESH MATERIALIZED VIEW`.
20. **How would you scale `fact_transactions` to 50M rows/year?** Monthly declarative range partitioning (`PARTITION BY RANGE (transaction_date)`) + BRIN index on timestamp.

## Section C: Power BI & DAX (21–30)
21. **Explain Row Context vs Filter Context.** Row context iterates row-by-row (`SUMX`, `FILTER`, calculated cols); Filter context filters tables via slicers/axes/`CALCULATE`.
22. **Why did you use `SUMX` for `Weighted Avg APR`?** Multiplying `loan_amount * interest_rate` must happen per loan before summing; simple `AVERAGE(interest_rate)` ignores loan size!
23. **Difference between `ALL` and `ALLSELECTED`?** `ALL` clears *all* filters; `ALLSELECTED` clears visual-level grouping while keeping outer slicers intact (used in `Portfolio Share %`).
24. **Why create a dedicated `dim_date` table?** Time intelligence (`SAMEPERIODLASTYEAR`, `PREVIOUSMONTH`, `TOTALYTD`) requires a contiguous, gap-free calendar marked as a Date Table.
25. **How do your 4 What-If Stress sliders work?** Disconnected `GENERATESERIES` tables feed `SELECTEDVALUE(...)` into `[Stressed ECL]`, recomputing `PD * LGD * EAD` dynamically per active loan.
26. **What is a Field Parameter?** `Metric_Selector` uses `NAMEOF()` so users swap chart KPIs interactively without duplicating visuals.
27. **How does your RLS cascade across fact tables?** Filtering `dim_branch[region] = "Southeast"` propagates downward via 1:* single-direction relationships to all linked fact tables.
28. **Why prefer measures over calculated columns?** Measures consume zero RAM at rest and respond dynamically to slicers; calculated columns bloat VertiPaq dictionary memory.
29. **How do you avoid circular dependency errors in Power BI?** Single-direction relationships from dimensions to facts, never linking `dim_geography` to both `dim_branch` and `fact_loans`.
30. **How did you reconcile Power BI KPIs?** Cross-checked every headline DAX formula against independent SQLite/SQL `Q01`/`Q02` outputs (`reports/KPI_RECONCILIATION_REPORT.md`).

## Section D: Statistics & Experimentation (31–40)
31. **Why Welch's t-test instead of Student's t-test?** Does not assume equal variances or sample sizes between defaulted and non-defaulted loans.
32. **Why report Cohen's d alongside p-values?** Large datasets (`N=47k`) make trivial differences statistically significant; Cohen's d quantifies *practical magnitude*.
33. **When do you use Chi-square + Cramér's V?** Testing independence between two categorical variables (`Product × Default`, `New Device × Fraud`) plus effect strength (`0`–`1`).
34. **Why Wilson score CIs over Wald CIs?** Wald intervals behave poorly and can go negative on rare proportions like `1.73%` fraud.
35. **Correlation vs causation in your report?** Elevated default rates in Southwest (`7.35%`) correlate with higher regional unemployment/risk index; observational data cannot prove single-factor causation.
36. **How did you detect outliers?** Both IQR (`1.5×IQR`, robust to skew) and Z-score (`|z| > 3`, parametric baseline) on loan amounts, DTI, ECL, and transaction velocity.
37. **Why was your ECL forecast `R² = 0.3167`?** 2024 had an explicit macro stress jump while 2025 eased and had shorter seasoning — a simple linear+harmonic model honestly refuses to overfit that regime shift.
38. **How would you improve the forecast?** SARIMAX / Prophet incorporating macroeconomic covariates (unemployment, policy rates) and vintage-seasoned cohorts.
39. **What is the difference between IQR and standard deviation?** IQR (`Q3 - Q1`) ignores extreme outliers; SD squares deviations, making it sensitive to heavy-tailed banking amounts.
40. **How do you design an A/B test for a new Wire Transfer MFA step?** Randomize high-risk accounts/transfers into control vs treatment; track primary metric (confirmed fraud loss $) and guardrail metric (checkout abandonment / friction rate).

## Section E: Machine Learning, SHAP & Responsible AI (41–50)
41. **How did you prevent target leakage in Credit Default ML?** Excluded all post-origination columns (`dpd`, `loan_status`, `is_npl`, `net_loss`, `pd_estimate`, `ecl`) and split chronologically (`2023–24 → 2025`).
42. **Why did Logistic Regression slightly edge XGBoost on ROC-AUC (`0.7694` vs `0.7630`)?** Synthetic credit default log-odds are largely monotonic and additive — linear models excel here with lower variance!
43. **Why did Platt Scaling cut XGBoost Brier score by 73.5% (`0.1824 → 0.0483`)?** `scale_pos_weight` shifts class priors up, inflating raw predicted probabilities; Platt scaling recalibrates logits back to true event probabilities.
44. **Why is PR-AUC (`0.8864`) preferred over accuracy for fraud?** Predicting zero fraud yields `98.27%` accuracy while missing 100% of fraud! PR-AUC tracks minority-class precision & recall.
45. **How did Isolation Forest perform without labels?** Achieved `0.9398` ROC-AUC / `0.4605` PR-AUC — great for zero-day fraud patterns where labels don't exist yet!
46. **How did you compute exact TreeSHAP without the `shap` package?** Native XGBoost `booster.predict(dmat, pred_contribs=True)` implements exact Lundberg & Lee TreeSHAP mathematically.
47. **Explain the sign trap on `credit_score_at_orig` SHAP (`+0.671`).** That mean was computed across *defaulted loans*, where scores are **lower**, pushing log-odds **up** (`+0.671`). Higher scores decrease default risk.
48. **What did your fairness audit find?** `gender` passed the 0.80 Disparate Impact rule (`0.951`), while `age_band` failed (`0.488`) due to younger cohorts having thinner credit profiles.
49. **What is the legal implication of deploying an age-biased credit model?** Violates fair-lending laws (e.g., ECOA / Regulation B in the US) unless legally justified/remediated — hence educational decision-support only!
50. **If deployed in production, how would you monitor model drift?** Track monthly PSI (Population Stability Index) on features, rolling PR-AUC/Brier as labels mature, and calibration slope quarterly.
