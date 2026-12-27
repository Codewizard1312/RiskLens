# RiskLens — Performance Report

- **Core Dataset Footprint:** `663,353` rows, `~98.4 MB` uncompressed CSV (`fact_transactions.csv` `33.5 MB`, `fact_repayments.csv` `29.1 MB`, `fact_loans.csv` `11.9 MB`).
- **8 GB RAM Optimization:** `XGBoost(tree_method='hist', n_jobs=2)`, `RandomForest(n_jobs=2, max_depth=10)`, `IsolationForest(max_samples=20000)`, PostgreSQL partial indexes (`WHERE is_npl = 1`, `WHERE is_fraud = 1`), pre-aggregated `fact_shap_summary` / `fact_model_metrics` / `fact_loss_forecast`.
- **Automated Test Suite Runtime:** `pytest` (`12` tests) completes in **`~2.5–3.4s`**.
- **Not Measured (Blocked):** Live Power BI Desktop VertiPaq refresh duration, RAM peak, and visual render ms require running Desktop outside the sandbox.
