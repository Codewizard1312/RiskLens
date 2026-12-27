# RiskLens — System Architecture Documentation

![RiskLens System Architecture](../screenshots/08_system_architecture_and_erd.png)

```mermaid
flowchart LR
    A["Synthetic Core v1<br/>(seed=42, 663k rows)"] --> B["Data Quality Gate<br/>27/27 FK & Range Checks"]
    B --> C["PostgreSQL 18 Schema<br/>DDL, Views, MVs, Procs"]
    B --> D["SQLite Local Verifier<br/>15 DQ Tests + 35 Queries"]
    D --> E["Verified KPI Benchmark<br/>reports/metrics/*.json"]
    B --> F["Python Stats & Forecast<br/>SciPy, CIs, 2026 ECL"]
    B --> G["ML & Exact TreeSHAP<br/>LogReg, RF, XGB, IsoForest"]
    F --> H["Power BI PBIP / TMDL<br/>22 Tables, 66 DAX, 3 RLS"]
    G --> H
    E --> H
    H --> I["Power BI Report (10 Pages)<br/>Excel Workbook + Tableau TWB"]
```

## Hardware Optimization (Intel Core i5 11th Gen / 8 GB RAM)
- **Dataset Size:** 663,353 rows (~98 MB CSV, ~20–25 MB compressed VertiPaq in Power BI).
- **Memory-Friendly ML:** `XGBoost(tree_method='hist', n_jobs=2)`, `RandomForest(n_jobs=2, max_depth=10)`, `IsolationForest(max_samples=20000)`.
- **Partial Indexes in PostgreSQL:** `WHERE is_npl = 1` and `WHERE is_fraud = 1` shrink index footprints by >90%.
- **Pre-Aggregated Analytical Fact Tables:** `fact_shap_summary`, `fact_model_metrics`, and `fact_loss_forecast` avoid heavy runtime Python visuals inside Power BI.
