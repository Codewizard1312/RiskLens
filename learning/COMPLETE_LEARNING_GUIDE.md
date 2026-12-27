# RiskLens — Complete Beginner-to-Advanced Reverse-Engineering Learning Guide

Welcome! You just built an **enterprise-grade banking risk & fraud intelligence platform**. This guide teaches every concept *from your actual working files* in plain English.

## Study Roadmap (7 Days — 90 mins/day)
| Day | Module | Files to Read & Run | Core Skill Unlocked |
|---|---|---|---|
| **Day 1** | Data Modeling & Star Schema | `documentation/ERD_DIAGRAM.md`, `scripts/01_generate_risklens_data.py` | PK/FK, grain, star vs snowflake, avoiding circular paths |
| **Day 2** | SQL Warehousing & Optimization | `sql/01_schema_postgresql.sql`, `learning/SQL_EXPLAINED.md` | CTEs, window functions, partial indexes, views, procs |
| **Day 3** | Data Quality & Reconciliation | `scripts/02_validate_data_quality.py`, `reports/KPI_RECONCILIATION_REPORT.md` | Orphan detection, accounting invariants, cross-tool QA |
| **Day 4** | Statistics & Forecasting | `learning/STATISTICS_EXPLAINED.md`, `scripts/04_statistical_analysis.py` | Welch t-test, Chi², Wilson CIs, ANOVA, seasonality |
| **Day 5** | Machine Learning & Explainable AI | `scripts/05_ml_credit_fraud_shap.py`, `reports/ML_MODEL_EVALUATION_AND_FAIRNESS.md` | Chronological split, leakage, calibration, TreeSHAP, fairness |
| **Day 6** | Power BI, DAX & Stress Testing | `learning/FORMULAS_EXPLAINED.md`, `learning/DASHBOARD_BUILD_GUIDE.md` | Row vs filter context, Time Intelligence, Field/What-If params, RLS |
| **Day 7** | Storytelling & Interview Prep | `learning/INTERVIEW_QUESTIONS.md`, `learning/PROJECT_PRESENTATION.md` | 30s/2m/5m pitches, 50 technical Q&As, resume bullets |

## The 8-Step Mastery Template Applied to Every Concept
For any concept in `SQL_EXPLAINED.md`, `FORMULAS_EXPLAINED.md`, and `STATISTICS_EXPLAINED.md`, practice explaining:
1. **Easy English Definition** — Explain it to a friend outside CS.
2. **Why Banks Use It** — Connect to dollars, defaults, fraud, or speed.
3. **Syntax** — Exact code signature.
4. **Tiny Example** — 3-row mental model.
5. **RiskLens Implementation** — Exact file & query/measure where we used it.
6. **Common Mistake** — Classic interview trap.
7. **Interview Question** — Answer out loud in 45 seconds.
8. **Practice Exercise** — Modify RiskLens yourself!
