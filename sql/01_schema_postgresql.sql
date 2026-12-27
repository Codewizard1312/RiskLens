-- =============================================================================
-- RiskLens — Enterprise Banking, Credit Risk & Fraud Intelligence
-- File: sql/01_schema_postgresql.sql
-- Target Engine: PostgreSQL 16/18 (ANSI-clean star schema)
-- Notes: Includes PKs, FKs, CHECK constraints, and B-tree/partial indexes
--        optimized for 8 GB RAM analytical workloads.
-- =============================================================================

CREATE SCHEMA IF NOT EXISTS risklens;
SET search_path TO risklens, public;

-- Drop in dependency-safe order if re-initializing
DROP TABLE IF EXISTS fact_risk_predictions CASCADE;
DROP TABLE IF EXISTS fact_model_metrics CASCADE;
DROP TABLE IF EXISTS fact_shap_summary CASCADE;
DROP TABLE IF EXISTS fact_loss_forecast CASCADE;
DROP TABLE IF EXISTS fact_fraud_alerts CASCADE;
DROP TABLE IF EXISTS fact_transactions CASCADE;
DROP TABLE IF EXISTS fact_repayments CASCADE;
DROP TABLE IF EXISTS fact_loans CASCADE;
DROP TABLE IF EXISTS fact_loan_applications CASCADE;
DROP TABLE IF EXISTS fact_credit_score_history CASCADE;
DROP TABLE IF EXISTS dim_customer CASCADE;
DROP TABLE IF EXISTS dim_branch CASCADE;
DROP TABLE IF EXISTS dim_geography CASCADE;
DROP TABLE IF EXISTS dim_loan_product CASCADE;
DROP TABLE IF EXISTS dim_macro_scenario CASCADE;
DROP TABLE IF EXISTS dim_date CASCADE;

-- =============================================================================
-- DIMENSION TABLES
-- =============================================================================

CREATE TABLE dim_date (
    date_key          INTEGER PRIMARY KEY,
    full_date         DATE NOT NULL UNIQUE,
    year              SMALLINT NOT NULL,
    quarter           SMALLINT NOT NULL CHECK (quarter BETWEEN 1 AND 4),
    quarter_label     VARCHAR(12) NOT NULL,
    year_quarter_sort INTEGER NOT NULL,
    month_num         SMALLINT NOT NULL CHECK (month_num BETWEEN 1 AND 12),
    month_name        VARCHAR(12) NOT NULL,
    month_short       CHAR(3) NOT NULL,
    year_month        CHAR(7) NOT NULL,
    month_year_label  VARCHAR(10) NOT NULL,
    year_month_sort   INTEGER NOT NULL,
    week_of_year      SMALLINT NOT NULL,
    day_of_month      SMALLINT NOT NULL,
    day_of_week_num   SMALLINT NOT NULL CHECK (day_of_week_num BETWEEN 1 AND 7),
    day_of_week_name  VARCHAR(10) NOT NULL,
    is_weekend        SMALLINT NOT NULL CHECK (is_weekend IN (0, 1)),
    is_month_end      SMALLINT NOT NULL CHECK (is_month_end IN (0, 1)),
    is_quarter_end    SMALLINT NOT NULL CHECK (is_quarter_end IN (0, 1)),
    fiscal_year       SMALLINT NOT NULL,
    fiscal_quarter    VARCHAR(12) NOT NULL
);

CREATE TABLE dim_geography (
    geo_key                  INTEGER PRIMARY KEY,
    city                     VARCHAR(60) NOT NULL,
    state                    CHAR(2) NOT NULL,
    country                  VARCHAR(40) NOT NULL,
    region                   VARCHAR(30) NOT NULL,
    latitude                 NUMERIC(9,6) NOT NULL,
    longitude                NUMERIC(9,6) NOT NULL,
    population_tier          VARCHAR(20) NOT NULL,
    median_household_income  NUMERIC(12,2) NOT NULL,
    unemployment_rate_pct    NUMERIC(5,2) NOT NULL,
    region_risk_index        NUMERIC(5,3) NOT NULL
);

CREATE TABLE dim_branch (
    branch_id              VARCHAR(12) PRIMARY KEY,
    branch_name            VARCHAR(80) NOT NULL,
    geo_key                INTEGER NOT NULL REFERENCES dim_geography(geo_key),
    region                 VARCHAR(30) NOT NULL,
    state                  CHAR(2) NOT NULL,
    city                   VARCHAR(60) NOT NULL,
    branch_tier            VARCHAR(20) NOT NULL,
    opening_year           SMALLINT NOT NULL,
    staff_count            SMALLINT NOT NULL CHECK (staff_count > 0),
    digital_adoption_pct   NUMERIC(5,2) NOT NULL CHECK (digital_adoption_pct BETWEEN 0 AND 100),
    annual_operating_cost  NUMERIC(14,2) NOT NULL CHECK (annual_operating_cost > 0),
    branch_manager         VARCHAR(60) NOT NULL,
    branch_status          VARCHAR(15) NOT NULL
);

CREATE TABLE dim_loan_product (
    product_id          VARCHAR(12) PRIMARY KEY,
    product_name        VARCHAR(40) NOT NULL UNIQUE,
    product_category    VARCHAR(20) NOT NULL,
    min_apr             NUMERIC(6,4) NOT NULL,
    max_apr             NUMERIC(6,4) NOT NULL,
    min_amount          NUMERIC(12,2) NOT NULL,
    max_amount          NUMERIC(12,2) NOT NULL,
    max_term_months     SMALLINT NOT NULL,
    is_collateralized   SMALLINT NOT NULL CHECK (is_collateralized IN (0, 1)),
    base_lgd            NUMERIC(5,4) NOT NULL CHECK (base_lgd BETWEEN 0 AND 1),
    servicing_cost_bps  SMALLINT NOT NULL,
    risk_weight_factor  NUMERIC(4,2) NOT NULL
);

CREATE TABLE dim_macro_scenario (
    scenario_id            VARCHAR(12) PRIMARY KEY,
    scenario_name          VARCHAR(40) NOT NULL UNIQUE,
    pd_multiplier          NUMERIC(5,2) NOT NULL,
    lgd_delta              NUMERIC(5,3) NOT NULL,
    rate_shock_bps         INTEGER NOT NULL,
    unemployment_delta_pp  NUMERIC(4,2) NOT NULL,
    recovery_multiplier    NUMERIC(5,2) NOT NULL,
    fraud_multiplier       NUMERIC(5,2) NOT NULL,
    description            TEXT NOT NULL
);

CREATE TABLE dim_customer (
    customer_id            VARCHAR(16) PRIMARY KEY,
    home_branch_id         VARCHAR(12) NOT NULL REFERENCES dim_branch(branch_id),
    geo_key                INTEGER NOT NULL REFERENCES dim_geography(geo_key),
    age                    SMALLINT NOT NULL CHECK (age BETWEEN 18 AND 100),
    age_band               VARCHAR(10) NOT NULL,
    gender                 VARCHAR(20) NOT NULL,
    education_level        VARCHAR(25) NOT NULL,
    employment_status      VARCHAR(25) NOT NULL,
    employment_years       NUMERIC(4,1) NOT NULL CHECK (employment_years >= 0),
    annual_income          NUMERIC(14,2) NOT NULL CHECK (annual_income > 0),
    income_tier            VARCHAR(30) NOT NULL,
    housing_status         VARCHAR(25) NOT NULL,
    marital_status         VARCHAR(15) NOT NULL,
    dependents             SMALLINT NOT NULL CHECK (dependents >= 0),
    customer_segment       VARCHAR(25) NOT NULL,
    acquisition_channel    VARCHAR(25) NOT NULL,
    tenure_months          SMALLINT NOT NULL CHECK (tenure_months >= 0),
    initial_credit_score   SMALLINT NOT NULL CHECK (initial_credit_score BETWEEN 300 AND 850),
    current_credit_score   SMALLINT NOT NULL CHECK (current_credit_score BETWEEN 300 AND 850),
    credit_score_band      VARCHAR(30) NOT NULL,
    existing_monthly_debt  NUMERIC(12,2) NOT NULL CHECK (existing_monthly_debt >= 0),
    account_balance        NUMERIC(14,2) NOT NULL CHECK (account_balance >= 0),
    is_digital_user        SMALLINT NOT NULL CHECK (is_digital_user IN (0, 1)),
    onboarding_date        DATE NOT NULL,
    data_origin            VARCHAR(30) NOT NULL DEFAULT 'SYNTHETIC_BENCHMARK_V1'
);

-- =============================================================================
-- FACT TABLES
-- =============================================================================

CREATE TABLE fact_credit_score_history (
    snapshot_id          VARCHAR(20) PRIMARY KEY,
    customer_id          VARCHAR(16) NOT NULL REFERENCES dim_customer(customer_id),
    date_key             INTEGER NOT NULL REFERENCES dim_date(date_key),
    snapshot_year        SMALLINT NOT NULL,
    credit_score         SMALLINT NOT NULL CHECK (credit_score BETWEEN 300 AND 850),
    prior_credit_score   SMALLINT NOT NULL CHECK (prior_credit_score BETWEEN 300 AND 850),
    score_change         SMALLINT NOT NULL,
    credit_score_band    VARCHAR(30) NOT NULL,
    prior_risk_tier      VARCHAR(20) NOT NULL,
    current_risk_tier    VARCHAR(20) NOT NULL,
    migration_direction  VARCHAR(15) NOT NULL
);

CREATE TABLE fact_loan_applications (
    application_id         VARCHAR(16) PRIMARY KEY,
    customer_id            VARCHAR(16) NOT NULL REFERENCES dim_customer(customer_id),
    branch_id              VARCHAR(12) NOT NULL REFERENCES dim_branch(branch_id),
    geo_key                INTEGER NOT NULL REFERENCES dim_geography(geo_key),
    product_id             VARCHAR(12) NOT NULL REFERENCES dim_loan_product(product_id),
    application_date_key   INTEGER NOT NULL REFERENCES dim_date(date_key),
    application_date       DATE NOT NULL,
    channel                VARCHAR(25) NOT NULL,
    requested_amount       NUMERIC(14,2) NOT NULL CHECK (requested_amount > 0),
    approved_amount        NUMERIC(14,2) NOT NULL CHECK (approved_amount >= 0),
    credit_score_at_app    SMALLINT NOT NULL CHECK (credit_score_at_app BETWEEN 300 AND 850),
    dti_ratio              NUMERIC(6,4) NOT NULL CHECK (dti_ratio >= 0),
    ltv_ratio              NUMERIC(6,4) NOT NULL CHECK (ltv_ratio >= 0),
    interest_rate_offered  NUMERIC(6,4) NOT NULL CHECK (interest_rate_offered > 0),
    term_months            SMALLINT NOT NULL CHECK (term_months > 0),
    underwriting_tier      VARCHAR(30) NOT NULL,
    decision               VARCHAR(15) NOT NULL CHECK (decision IN ('Approved','Rejected')),
    is_approved            SMALLINT NOT NULL CHECK (is_approved IN (0, 1)),
    rejection_reason       VARCHAR(40) NOT NULL
);

CREATE TABLE fact_loans (
    loan_id               VARCHAR(16) PRIMARY KEY,
    application_id        VARCHAR(16) NOT NULL UNIQUE REFERENCES fact_loan_applications(application_id),
    customer_id           VARCHAR(16) NOT NULL REFERENCES dim_customer(customer_id),
    branch_id             VARCHAR(12) NOT NULL REFERENCES dim_branch(branch_id),
    geo_key               INTEGER NOT NULL REFERENCES dim_geography(geo_key),
    product_id            VARCHAR(12) NOT NULL REFERENCES dim_loan_product(product_id),
    origination_date_key  INTEGER NOT NULL REFERENCES dim_date(date_key),
    origination_date      DATE NOT NULL,
    maturity_date         DATE NOT NULL,
    vintage_year          SMALLINT NOT NULL,
    vintage_quarter       VARCHAR(12) NOT NULL,
    months_on_book        SMALLINT NOT NULL CHECK (months_on_book >= 0),
    loan_amount           NUMERIC(14,2) NOT NULL CHECK (loan_amount > 0),
    collateral_value      NUMERIC(14,2) NOT NULL CHECK (collateral_value >= 0),
    interest_rate         NUMERIC(6,4) NOT NULL,
    term_months           SMALLINT NOT NULL,
    credit_score_at_orig  SMALLINT NOT NULL,
    dti_ratio             NUMERIC(6,4) NOT NULL,
    ltv_ratio             NUMERIC(6,4) NOT NULL,
    principal_paid        NUMERIC(14,2) NOT NULL CHECK (principal_paid >= 0),
    outstanding_balance   NUMERIC(14,2) NOT NULL CHECK (outstanding_balance >= 0),
    interest_paid         NUMERIC(14,2) NOT NULL CHECK (interest_paid >= 0),
    servicing_cost        NUMERIC(14,2) NOT NULL CHECK (servicing_cost >= 0),
    days_past_due         SMALLINT NOT NULL CHECK (days_past_due >= 0),
    delinquency_bucket    VARCHAR(20) NOT NULL,
    loan_status           VARCHAR(25) NOT NULL,
    is_npl                SMALLINT NOT NULL CHECK (is_npl IN (0, 1)),
    is_default            SMALLINT NOT NULL CHECK (is_default IN (0, 1)),
    is_paid_off           SMALLINT NOT NULL CHECK (is_paid_off IN (0, 1)),
    pd_estimate           NUMERIC(7,5) NOT NULL CHECK (pd_estimate > 0 AND pd_estimate < 1),
    lgd_estimate          NUMERIC(6,4) NOT NULL CHECK (lgd_estimate BETWEEN 0 AND 1),
    ead_amount            NUMERIC(14,2) NOT NULL CHECK (ead_amount >= 0),
    expected_credit_loss  NUMERIC(14,2) NOT NULL CHECK (expected_credit_loss >= 0),
    gross_charge_off      NUMERIC(14,2) NOT NULL CHECK (gross_charge_off >= 0),
    recovery_amount       NUMERIC(14,2) NOT NULL CHECK (recovery_amount >= 0),
    net_loss              NUMERIC(14,2) NOT NULL CHECK (net_loss >= 0),
    risk_adjusted_profit  NUMERIC(14,2) NOT NULL,
    risk_tier             VARCHAR(20) NOT NULL
);

CREATE TABLE fact_repayments (
    repayment_id         VARCHAR(18) PRIMARY KEY,
    loan_id              VARCHAR(16) NOT NULL REFERENCES fact_loans(loan_id),
    customer_id          VARCHAR(16) NOT NULL REFERENCES dim_customer(customer_id),
    branch_id            VARCHAR(12) NOT NULL REFERENCES dim_branch(branch_id),
    installment_number   SMALLINT NOT NULL,
    due_date_key         INTEGER NOT NULL REFERENCES dim_date(date_key),
    due_date             DATE NOT NULL,
    payment_date         DATE NOT NULL,
    scheduled_amount     NUMERIC(14,2) NOT NULL CHECK (scheduled_amount > 0),
    principal_component  NUMERIC(14,2) NOT NULL CHECK (principal_component >= 0),
    interest_component   NUMERIC(14,2) NOT NULL CHECK (interest_component >= 0),
    amount_paid          NUMERIC(14,2) NOT NULL CHECK (amount_paid >= 0),
    late_fee             NUMERIC(10,2) NOT NULL CHECK (late_fee >= 0),
    days_past_due        SMALLINT NOT NULL CHECK (days_past_due >= 0),
    payment_status       VARCHAR(25) NOT NULL,
    payment_method       VARCHAR(25) NOT NULL,
    is_late              SMALLINT NOT NULL CHECK (is_late IN (0, 1)),
    is_missed            SMALLINT NOT NULL CHECK (is_missed IN (0, 1)),
    is_recovery_event    SMALLINT NOT NULL CHECK (is_recovery_event IN (0, 1))
);

CREATE TABLE fact_transactions (
    transaction_id         VARCHAR(18) PRIMARY KEY,
    customer_id            VARCHAR(16) NOT NULL REFERENCES dim_customer(customer_id),
    branch_id              VARCHAR(12) NOT NULL REFERENCES dim_branch(branch_id),
    date_key               INTEGER NOT NULL REFERENCES dim_date(date_key),
    transaction_date       DATE NOT NULL,
    transaction_timestamp  TIMESTAMP NOT NULL,
    transaction_hour       SMALLINT NOT NULL CHECK (transaction_hour BETWEEN 0 AND 23),
    transaction_type       VARCHAR(25) NOT NULL,
    channel                VARCHAR(20) NOT NULL,
    merchant_category      VARCHAR(30) NOT NULL,
    amount                 NUMERIC(14,2) NOT NULL CHECK (amount > 0),
    balance_before         NUMERIC(14,2) NOT NULL CHECK (balance_before >= 0),
    balance_after          NUMERIC(14,2) NOT NULL CHECK (balance_after >= 0),
    is_international       SMALLINT NOT NULL CHECK (is_international IN (0, 1)),
    is_new_device          SMALLINT NOT NULL CHECK (is_new_device IN (0, 1)),
    geo_distance_km        NUMERIC(10,1) NOT NULL CHECK (geo_distance_km >= 0),
    velocity_24h           SMALLINT NOT NULL CHECK (velocity_24h >= 1),
    amount_vs_avg_ratio    NUMERIC(8,2) NOT NULL CHECK (amount_vs_avg_ratio >= 0),
    is_fraud               SMALLINT NOT NULL CHECK (is_fraud IN (0, 1)),
    fraud_typology         VARCHAR(35) NOT NULL
);

CREATE TABLE fact_fraud_alerts (
    alert_id                VARCHAR(16) PRIMARY KEY,
    transaction_id          VARCHAR(18) NOT NULL REFERENCES fact_transactions(transaction_id),
    customer_id             VARCHAR(16) NOT NULL REFERENCES dim_customer(customer_id),
    branch_id               VARCHAR(12) NOT NULL REFERENCES dim_branch(branch_id),
    date_key                INTEGER NOT NULL REFERENCES dim_date(date_key),
    alert_date              DATE NOT NULL,
    rule_risk_score         NUMERIC(5,1) NOT NULL CHECK (rule_risk_score BETWEEN 0 AND 100),
    severity                VARCHAR(15) NOT NULL,
    alert_reason            VARCHAR(40) NOT NULL,
    alert_status            VARCHAR(30) NOT NULL,
    is_confirmed_fraud      SMALLINT NOT NULL CHECK (is_confirmed_fraud IN (0, 1)),
    confirmed_fraud_loss    NUMERIC(14,2) NOT NULL CHECK (confirmed_fraud_loss >= 0),
    recovered_fraud_amount  NUMERIC(14,2) NOT NULL CHECK (recovered_fraud_amount >= 0),
    net_fraud_loss          NUMERIC(14,2) NOT NULL CHECK (net_fraud_loss >= 0),
    resolution_hours        NUMERIC(6,1) NOT NULL CHECK (resolution_hours >= 0)
);

-- ML & Forecasting Outputs
CREATE TABLE fact_risk_predictions (
    loan_id               VARCHAR(16) PRIMARY KEY REFERENCES fact_loans(loan_id),
    customer_id           VARCHAR(16) NOT NULL REFERENCES dim_customer(customer_id),
    product_id            VARCHAR(12) NOT NULL REFERENCES dim_loan_product(product_id),
    dataset_split         VARCHAR(15) NOT NULL,
    actual_default        SMALLINT NOT NULL,
    pred_pd_raw           NUMERIC(7,5) NOT NULL,
    pred_pd_calibrated    NUMERIC(7,5) NOT NULL,
    predicted_risk_band   VARCHAR(20) NOT NULL,
    predicted_default_flag SMALLINT NOT NULL,
    top_shap_driver_1     VARCHAR(40) NOT NULL,
    top_shap_driver_2     VARCHAR(40) NOT NULL,
    top_shap_value_1      NUMERIC(8,4) NOT NULL,
    expected_loss_ml      NUMERIC(14,2) NOT NULL,
    model_name            VARCHAR(30) NOT NULL
);

CREATE TABLE fact_model_metrics (
    model_id      SERIAL PRIMARY KEY,
    task_type     VARCHAR(25) NOT NULL,
    model_name    VARCHAR(40) NOT NULL,
    dataset_split VARCHAR(15) NOT NULL,
    precision_val NUMERIC(6,4),
    recall_val    NUMERIC(6,4),
    f1_val        NUMERIC(6,4),
    roc_auc       NUMERIC(6,4),
    pr_auc        NUMERIC(6,4),
    brier_score   NUMERIC(6,4),
    tp            INTEGER,
    fp            INTEGER,
    tn            INTEGER,
    fn            INTEGER
);

CREATE TABLE fact_shap_summary (
    feature_name        VARCHAR(40) PRIMARY KEY,
    mean_abs_shap       NUMERIC(8,5) NOT NULL,
    mean_shap_default   NUMERIC(8,5) NOT NULL,
    direction_hint      VARCHAR(35) NOT NULL,
    rank_order          SMALLINT NOT NULL
);

CREATE TABLE fact_loss_forecast (
    forecast_id        SERIAL PRIMARY KEY,
    month_date         DATE NOT NULL,
    year_month         CHAR(7) NOT NULL,
    series_type        VARCHAR(20) NOT NULL,
    expected_loss_usd  NUMERIC(14,2) NOT NULL,
    lower_ci_95        NUMERIC(14,2) NOT NULL,
    upper_ci_95        NUMERIC(14,2) NOT NULL
);

-- =============================================================================
-- PERFORMANCE INDEXES (including partial indexes for rare NPL/Fraud queries!)
-- =============================================================================
CREATE INDEX idx_cust_branch ON dim_customer(home_branch_id);
CREATE INDEX idx_cust_segment ON dim_customer(customer_segment);
CREATE INDEX idx_cust_score_band ON dim_customer(credit_score_band);

CREATE INDEX idx_apps_date ON fact_loan_applications(application_date_key);
CREATE INDEX idx_apps_prod_dec ON fact_loan_applications(product_id, is_approved);
CREATE INDEX idx_apps_branch ON fact_loan_applications(branch_id);

CREATE INDEX idx_loans_date ON fact_loans(origination_date_key);
CREATE INDEX idx_loans_cust ON fact_loans(customer_id);
CREATE INDEX idx_loans_branch_prod ON fact_loans(branch_id, product_id);
CREATE INDEX idx_loans_vintage ON fact_loans(vintage_year, vintage_quarter);
CREATE INDEX idx_loans_npl_partial ON fact_loans(branch_id, outstanding_balance) WHERE is_npl = 1;
CREATE INDEX idx_loans_default_partial ON fact_loans(product_id, net_loss) WHERE is_default = 1;

CREATE INDEX idx_rep_loan ON fact_repayments(loan_id);
CREATE INDEX idx_rep_due_date ON fact_repayments(due_date_key);
CREATE INDEX idx_rep_late_partial ON fact_repayments(loan_id, days_past_due) WHERE is_late = 1;

CREATE INDEX idx_tx_date_type ON fact_transactions(date_key, transaction_type);
CREATE INDEX idx_tx_cust ON fact_transactions(customer_id);
CREATE INDEX idx_tx_fraud_partial ON fact_transactions(branch_id, amount, fraud_typology) WHERE is_fraud = 1;

CREATE INDEX idx_alerts_date_sev ON fact_fraud_alerts(date_key, severity);
CREATE INDEX idx_alerts_tx ON fact_fraud_alerts(transaction_id);

CREATE INDEX idx_cs_hist_cust_yr ON fact_credit_score_history(customer_id, snapshot_year);
