# RiskLens — Enterprise Banking, Credit Risk & Fraud Intelligence

![RiskLens GitHub Banner](assets/thumbnails/RiskLens_GitHub_Banner.png)

[![RiskLens CI Validation](https://github.com/Codewizard1312/RiskLens/actions/workflows/risklens-validation.yml/badge.svg)](https://github.com/Codewizard1312/RiskLens/actions/workflows/risklens-validation.yml)

**RiskLens** is an end-to-end, recruiter-ready banking analytics and decision-support platform built primarily with **Microsoft Power BI Desktop (`PBIP`/`TMDL`/`PBIR`)**, **PostgreSQL 18 / SQL**, **Python (`Pandas`, `NumPy`, `SciPy`, `Scikit-learn`, `XGBoost`, exact `TreeSHAP`)**, **Excel**, and **Tableau**.

> **Transparency & Responsible AI Notice:** All records (`663,353` rows, `2023–2025`) are deterministically generated via `scripts/01_generate_risklens_data.py` (`seed=42`, labeled `SYNTHETIC_BENCHMARK_V1`). Statistical distributions reference **Home Credit Default Risk**, **Lending Club**, and **PaySim** as conceptual benchmarks only — **no unrelated public datasets were artificially joined**. Machine learning outputs are **educational decision-support tools**, not automated lending decisions.

---

## Verified Portfolio Highlights

| Domain | Metric / Deliverable | Verified Result |
|---|---|---:|
| **Scale (8 GB RAM Optimized)** | Total Star-Schema Rows | **`663,353`** (`28K` customers, `55K` apps, `47K` loans, `220K` repayments, `220K` tx, `60` branches) |
| **Data Quality** | FK Integrity / SQL DQ Tests | **`27/27` FKs PASS** · **`15/15` SQL DQ Tests PASS** |
| **Portfolio Snapshot** | Originated / Outstanding / ECL | **`$3.83B`** / **`$3.18B`** / **`$51.86M`** (`6.88%` default · `7.11%` NPL balance) |
| **Fraud Monitoring** | Fraud Tx Rate / Confirmed Loss | **`1.73%`** (`3,809` tx) / **`$13.31M`** (`$9.80M` net) |
| **SQL Analytics** | PostgreSQL 18 DDL + Business Queries | **`35` advanced queries** (CTEs, windows, vintages, Pareto, migration, stress test) |
| **Credit Default ML (2025 Holdout)** | Champion AUC / Platt Brier Gain | **`0.7694` ROC-AUC** (LogReg) · **Brier `0.1824 → 0.0483` (`-73.5%`)** |
| **Fraud Detection ML (2025 Holdout)** | XGBoost (Imbalanced) | **`0.9947` ROC-AUC** · **`0.8864` PR-AUC** · **`81.9%` Precision / `80.1%` Recall** |
| **Native Power BI Project** | `dashboards/powerbi/RiskLens.pbip` | **`33` tables (`23` core + `dim_repayment_date` + `9` auto-date) · `85` DAX measures · `31` rels (`0` ambiguous) · `1600×900` Theme v3 · `10` PBIR pages** |

---

## System Architecture

![RiskLens System Architecture](screenshots/08_system_architecture_and_erd.png)

## Visual Analytics Preview
*(Analytical Python PNG exports generated from verified pipeline outputs; open `dashboards/powerbi/RiskLens.pbip` in Power BI Desktop for live interactive slicing, maps, drill-through, and What-If sliders.)*

| ML ROC, PR & Calibration | Exact TreeSHAP Importance |
|---|---|
| ![ML Curves](screenshots/04_ml_roc_pr_calibration.png) | ![SHAP](screenshots/05_shap_feature_importance.png) |

| Delinquency & Vintage Cohorts | ECL 2026 Forecast (95% CI) |
|---|---|
| ![Delinquency](screenshots/03_delinquency_and_vintage.png) | ![Forecast](screenshots/06_ecl_loss_forecast.png) |

---

## Repository Structure
```text
RiskLens/
├── dashboards/
│   ├── powerbi/        # RiskLens.pbip, TMDL Semantic Model, 10-page PBIR Report, DAX, M, Theme JSON
│   ├── excel/          # RiskLens_Executive_Workbook.xlsx (6 sheets + live Stress Test Simulator)
│   └── tableau/        # RiskLens_Overview.twb (with FIXED / INCLUDE / EXCLUDE LOD expressions)
├── data/
│   ├── raw/            # Lineage notice
│   ├── processed/      # 16 clean star-schema & ML/forecast CSV tables
│   └── reference/      # data_dictionary.csv & dataset_sources_and_lineage.json
├── sql/                # PostgreSQL 18 DDL, COPY loader, Views/MVs/Procs, 35 Business Queries, DQ & Tuning
├── scripts/            # 10 reproducible Python scripts + end-to-end orchestrator
├── notebooks/          # 4 Jupyter notebooks (EDA, Stats, Credit ML+SHAP, Fraud Anomaly)
├── screenshots/        # 8 publication-grade PNG charts & architecture visual
├── reports/            # Executive, DQ, Stats, ML Fairness & KPI Reconciliation reports + metrics/
├── documentation/      # Business Case, Data Dictionary, ERD, Architecture, DAX Docs, Setup & Publishing
├── learning/           # 10-file reverse-engineering course (Guide, 50 Interview Q&As, Exercises, Resume)
└── tests/              # Automated pytest validation suite
```

## Quick Start & Reproduction
```powershell
# 1. Run full end-to-end pipeline (data -> DQ -> SQL -> Stats -> ML/SHAP -> PBI/Excel/Tableau -> Charts)
python scripts/10_run_full_pipeline.py

# 2. Run automated verification test suite
pytest tests/test_risklens_pipeline.py -v

# 3. Open native Power BI Project
#    Double-click dashboards/powerbi/RiskLens.pbip in Power BI Desktop v2.150+ -> Refresh
```
See [`documentation/SETUP_INSTRUCTIONS.md`](documentation/SETUP_INSTRUCTIONS.md) for PostgreSQL 18 loading and [`learning/DASHBOARD_BUILD_GUIDE.md`](learning/DASHBOARD_BUILD_GUIDE.md) for final desktop polish (drill-through binding, tooltip toggle, page navigator, conditional formatting).

## GitHub Push Commands
```powershell
git init
git add .
git commit -m "feat: RiskLens enterprise banking credit risk and fraud intelligence platform"
git branch -M main
git remote add origin https://github.com/Codewizard1312/RiskLens.git
git push -u origin main
```

## License
[MIT License](LICENSE)
