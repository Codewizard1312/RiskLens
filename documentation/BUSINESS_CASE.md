# RiskLens — Business Case & Project Charter (Phase 1)

> **Transparency Notice:** RiskLens is an educational portfolio analytics system built on `SYNTHETIC_BENCHMARK_V1` (`seed=42`). It is **not** affiliated with any real financial institution, and all findings reflect verified calculations inside this synthetic benchmark.

## 1. Business Problem Statement
Mid-sized retail and commercial banks face converging pressures across three silos:
1. **Credit Underwriting & Portfolio Risk:** Rising delinquencies and macro rate shifts erode Net Interest Margin (NIM) when risk teams lack unified visibility into Probability of Default (PD), Loss Given Default (LGD), Exposure at Default (EAD), and vintage seasoning.
2. **Digital Payments & Fraud Escalation:** High-value digital channels (Wire Transfers, Cash-Out, Account Takeovers) generate severe fraud losses while static rule engines overwhelm investigators with false positives.
3. **Fragmented Reporting:** Executive, branch, collections, and risk-modeling teams often operate on disconnected spreadsheets, creating inconsistent KPI definitions and slow reaction to macroeconomic stress.

**Objective:** Build an end-to-end, reproducible banking intelligence platform (**RiskLens**) unifying relational SQL warehousing, statistical testing, explainable ML, and interactive native **Power BI** dashboards to monitor loan performance, identify high-risk borrowers, detect suspicious transactions, and simulate stress-test losses.

## 2. Stakeholder Requirements
| Stakeholder | Primary Need | RiskLens Deliverable |
|---|---|---|
| Chief Risk Officer (CRO) | Portfolio PD/LGD/EAD/ECL, concentration, stress testing | Pages 1, 3 & 8 + Stress Test Simulator |
| Head of Lending / Product | Origination growth, approval funnel, product RAROC | Page 2 + Excel Product Scorecard |
| Collections & Recovery Lead | DPD ageing (30/60/90/120+), recovery rate, vintages | Page 4 + SQL Q07/Q08/Q20/Q21 |
| Head of Fraud & AML | Real-time fraud rates, typologies, alert precision | Page 5 + XGBoost/Isolation Forest |
| Regional / Branch Managers | Branch-level profitability, risk & geographic maps (RLS) | Page 6 + 3 Power BI RLS Roles |
| Data Science / Model Risk | Calibrated PD, SHAP explanations, fairness & limitations | Page 7 + ML Fairness Report |

## 3. Twenty Business Questions Answered by RiskLens
1. What is the overall loan portfolio value, outstanding balance, and risk-adjusted profit? (`Q01`)
2. How did originated volume grow year-over-year (2023→2025) and month-over-month? (`Q04`, `Q05`)
3. What are our approval/rejection rates and top underwriting rejection reasons? (`Q02`, `Q03`)
4. Which loan products generate the highest risk-adjusted profit vs default risk (RAROC proxy)? (`Q06`)
5. How is active exposure distributed across 30, 60, 90, and 120+ DPD ageing buckets? (`Q07`)
6. How do loan vintages (2023 Q1 – 2025 Q4) compare on cumulative default and net loss rates? (`Q08`)
7. How concentrated is EAD vs Expected Credit Loss across risk tiers and top 5% borrowers? (`Q09`, `Q17`)
8. Which regions and branches drive the highest default rates and NPL ratios? (`Q10`, `Q11`)
9. Which branches deliver the highest risk-adjusted profit per staff member? (`Q12`)
10. How do credit score bands, DTI, and collateralized LTV relate to defaults and recoveries? (`Q13`, `Q18`, `Q19`)
11. How do customers migrate between credit risk tiers from 2023 to 2025? (`Q15`)
12. Which individual borrowers represent the highest forward Expected Credit Loss? (`Q16`)
13. Which repayment methods achieve the highest on-time and collection efficiency? (`Q20`)
14. What are recovery rates on defaulted loans across secured vs unsecured products? (`Q21`)
15. Which transaction types, channels, device flags, and hours drive the highest fraud rate? (`Q23`–`Q26`)
16. How precise is the current rule-engine alert queue across severity tiers? (`Q27`)
17. Which customers exhibit **both** serious credit delinquency (60+ DPD) **and** confirmed fraud? (`Q32`)
18. How do macroeconomic shocks (Mild/Severe Recession, Rate Shock) impact portfolio ECL? (`Q31`, Page 8)
19. How accurately do ML models predict credit default and fraud on unseen 2025 holdout data? (ML Report, Page 7)
20. Are credit default predictions well-calibrated and fair across demographic segments? (ML Fairness Report)

## 4. Core KPI Definitions & Formulas
- **Approval Rate %** = `Approved Applications / Total Applications`
- **Loan Default Rate %** = `Defaulted Loans / Total Booked Loans`
- **NPL Ratio (Balance) %** = `Balance of (90+ DPD or Default) / Total Outstanding Balance`
- **PAR 30+ Ratio %** = `Active Balance with DPD >= 30 / Total Outstanding Balance`
- **ECL (Expected Credit Loss)** = `SUM(PD × LGD × EAD)` (IFRS 9 / Basel conceptual proxy)
- **Recovery Rate %** = `Total Recoveries / Gross Charge-Offs`
- **Risk-Adjusted Profit (RAP)** = `Interest Paid − Servicing Cost − Net Loss − 0.5 × Active ECL`
- **RAROC Proxy %** = `Risk-Adjusted Profit / Total Originated Loan Volume`
- **Alert Precision %** = `Confirmed Fraud Alerts / Total Fraud Alerts`

## 5. Business Assumptions & Success Criteria
- **Historical Window:** 3 full calendar years (`2023-01-01` to `2025-12-31`), USD (`$`).
- **Statistical Reference Benchmarks:** Home Credit Default Risk, Lending Club, PaySim — referenced for realistic distributions only (**zero rows artificially joined**).
- **Success Criteria:** 100% FK integrity (`27/27`), 15/15 SQL DQ tests passed, 35+ verified business SQL queries, calibrated ML holdout beating baseline on ROC-AUC/PR-AUC/Brier, native Power BI `PBIP` project with 50+ DAX measures & 8 dashboard pages, KPI reconciliation matching SQL.
