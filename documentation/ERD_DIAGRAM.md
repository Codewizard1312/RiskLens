# RiskLens — Entity Relationship Diagram (Star Schema)

```mermaid
erDiagram
    DIM_GEOGRAPHY ||--o{ DIM_BRANCH : "geo_key"
    DIM_BRANCH ||--o{ FACT_LOAN_APPLICATIONS : "branch_id"
    DIM_BRANCH ||--o{ FACT_LOANS : "branch_id"
    DIM_BRANCH ||--o{ FACT_TRANSACTIONS : "branch_id"
    DIM_BRANCH ||--o{ FACT_FRAUD_ALERTS : "branch_id"

    DIM_CUSTOMER ||--o{ FACT_LOAN_APPLICATIONS : "customer_id"
    DIM_CUSTOMER ||--o{ FACT_LOANS : "customer_id"
    DIM_CUSTOMER ||--o{ FACT_TRANSACTIONS : "customer_id"
    DIM_CUSTOMER ||--o{ FACT_FRAUD_ALERTS : "customer_id"
    DIM_CUSTOMER ||--o{ FACT_CREDIT_SCORE_HISTORY : "customer_id"
    DIM_CUSTOMER ||--o{ FACT_RISK_PREDICTIONS : "customer_id"

    DIM_LOAN_PRODUCT ||--o{ FACT_LOAN_APPLICATIONS : "product_id"
    DIM_LOAN_PRODUCT ||--o{ FACT_LOANS : "product_id"
    DIM_LOAN_PRODUCT ||--o{ FACT_RISK_PREDICTIONS : "product_id"

    DIM_DATE ||--o{ FACT_LOAN_APPLICATIONS : "application_date_key"
    DIM_DATE ||--o{ FACT_LOANS : "origination_date_key"
    DIM_DATE ||--o{ FACT_REPAYMENTS : "due_date_key"
    DIM_DATE ||--o{ FACT_TRANSACTIONS : "date_key"
    DIM_DATE ||--o{ FACT_FRAUD_ALERTS : "date_key"
    DIM_DATE ||--o{ FACT_CREDIT_SCORE_HISTORY : "date_key"

    FACT_LOANS ||--o{ FACT_REPAYMENTS : "loan_id"
```

## Design Principles (Why Zero Circular Paths!)
- **Single-Direction Star Schema:** Every dimension filters facts downward (`1:*`).
- **Avoids Ambiguity:** `dim_geography` connects **only** to `dim_branch` (snowflake on geography), while `fact_loans` and `fact_loan_applications` connect directly to `dim_branch`, `dim_customer`, `dim_loan_product`, and `dim_date`.
- **Disconnected Parameter Tables:** `dim_macro_scenario`, `Param_PD_Multiplier`, `Param_LGD_Delta`, `Param_Rate_Shock_bps`, `Param_Recovery_Multiplier`, and `Metric_Selector` intentionally have no relationships — they drive DAX What-If / Field Parameter logic dynamically!
- **Analytical Summary Tables:** `fact_model_metrics`, `fact_shap_summary`, and `fact_loss_forecast` stand independently for Page 7 visualizations.
