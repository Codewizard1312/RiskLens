# RiskLens — Project Presentation, Pitches & Portfolio Copy

## 30-Second Elevator Pitch (Recruiter Screen)
> "I built **RiskLens**, an end-to-end banking credit risk and fraud intelligence platform using **Power BI, PostgreSQL, SQL, Python, XGBoost, and TreeSHAP**. Across **663,000+ modeled rows**, I built a clean star schema with **35 advanced SQL queries**, trained chronologically validated ML models—achieving **0.9947 ROC-AUC / 0.8864 PR-AUC on imbalanced fraud** and cutting **XGBoost PD calibration Brier error by 73.5% via Platt Scaling**—and shipped a **10-page native Power BI PBIP project** with **66 DAX measures**, RLS, drill-through, and a live macro stress-test simulator."

## 2-Minute Technical Walkthrough (Hiring Manager)
> "Banks struggle when credit underwriting, delinquency collections, and fraud ops sit in disconnected silos. I designed **RiskLens** on a deterministic 663k-row synthetic benchmark modeled after Lending Club, Home Credit, and PaySim statistics—explicitly keeping them unjoined to preserve realism.
>
> In **PostgreSQL 18 / SQL**, I engineered a normalized star schema with 27 verified FK constraints, partial indexes for rare NPL/fraud scans, materialized vintage views, a parameterized stress-test stored function, and 35 business queries covering cohort vintages, Pareto concentration, and risk migration.
>
> In **Python**, I prevented target leakage with a strict chronological split (`2023–24 → 2025`), compared Logistic Regression, Random Forest, XGBoost, and Isolation Forest, added **Platt Scaling** to fix weighted-model PD distortion (`Brier 0.1824 → 0.0483`), computed **exact TreeSHAP attributions**, and ran an **EEOC 4/5ths fairness audit** that passed on gender (`0.951`) but flagged age (`0.488`).
>
> Finally, I built a native **Power BI PBIP/TMDL/PBIR** project with **66 DAX measures**, Field & What-If parameters, 3 RLS roles, and 10 report pages reconciled against SQL—plus an interactive Excel Stress Simulator and Tableau starter workbook."

## 5-Minute Deep-Dive Outline (Panel Interview)
1. **Min 0–1:** Problem statement, stakeholder matrix & why synthetic integrity beats mashed datasets.
2. **Min 1–2:** Star schema ERD, PostgreSQL partial indexes & favorite SQL query (`Q15` migration / `Q32` dual-risk).
3. **Min 2–3:** Statistical rigor (Welch t-test + Cohen's d, Wilson CIs, honest `R²=0.3167` forecast caveat).
4. **Min 3–4:** ML breakthrough — why LogReg beat trees on AUC, why Platt Scaling saved ECL, SHAP sign trap & fairness audit.
5. **Min 4–5:** Live walkthrough of `RiskLens.pbip` (Page 1 KPIs → `Metric_Selector` → `Borrower 360` drill → Page 8 Severe Recession slider `$51.9M → $227.9M`).

## LinkedIn Project Description (Ready to Paste)
Excited to share **RiskLens — Enterprise Banking, Credit Risk & Fraud Intelligence**! 🏦📊

Built from scratch using **Microsoft Power BI (PBIP/TMDL/PBIR), PostgreSQL 18, SQL, Python, Scikit-learn, XGBoost, exact TreeSHAP & Excel**, RiskLens integrates credit underwriting, delinquency ageing, fraud monitoring, explainable ML, and macroeconomic stress testing across **663K+ synthetic banking records** (`2023–2025`).

Highlights:
• Star-schema warehouse with **27/27 FK integrity**, **15/15 SQL DQ tests**, partial indexes, views & **35 advanced SQL queries**
• Native **Power BI** project with **66 DAX measures**, **4 What-If stress sliders**, Field Parameter, Drill-Through, Custom Tooltips & **3 RLS roles**
• Imbalanced **Fraud Detection** (`XGBoost`: **0.9947 ROC-AUC | 0.8864 PR-AUC**) vs static rule-engine false-positive fatigue
• **Credit Default ML** with strict chronological validation (`2023–24 → 2025`), **Platt Scaling** (**73.5% Brier reduction: 0.1824 → 0.0483**), **TreeSHAP**, & Fairness Audit
• Fully reproducible pipeline + companion Excel Stress Simulator & reverse-engineering learning guide!

*(Synthetic educational benchmark — no real bank affiliation.)*
#PowerBI #SQL #PostgreSQL #DataAnalytics #CreditRisk #FraudDetection #MachineLearning #DAX #XGBoost #SHAP

## Portfolio Project Description (Short Card Copy)
**RiskLens** is a full-stack banking BI and risk analytics platform uniting PostgreSQL star-schema warehousing, 35 business SQL queries, statistical hypothesis testing, calibrated XGBoost + TreeSHAP models, and a 10-page native Power BI (`PBIP`) dashboard suite with live IFRS 9 stress testing. Built on a 663k-row reproducible synthetic benchmark (`seed=42`).
