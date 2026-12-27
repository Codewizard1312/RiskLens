-- =============================================================================
-- RiskLens — Analytical Views, Materialized Views & Stored Procedures
-- File: sql/03_views_and_procedures.sql (PostgreSQL 16/18)
-- =============================================================================

SET search_path TO risklens, public;

-- 1. Executive KPI Summary View
CREATE OR REPLACE VIEW vw_executive_kpis AS
SELECT
    COUNT(DISTINCT l.loan_id)                                                  AS total_loans,
    ROUND(SUM(l.loan_amount), 2)                                               AS total_portfolio_value,
    ROUND(SUM(l.outstanding_balance), 2)                                       AS total_outstanding_balance,
    ROUND(SUM(l.interest_paid), 2)                                             AS total_interest_income,
    ROUND(SUM(l.expected_credit_loss), 2)                                      AS total_ecl,
    ROUND(SUM(l.net_loss), 2)                                                  AS total_net_credit_loss,
    ROUND(SUM(l.risk_adjusted_profit), 2)                                      AS total_risk_adjusted_profit,
    ROUND(100.0 * SUM(l.is_default) / NULLIF(COUNT(*), 0), 2)                  AS default_rate_pct,
    ROUND(100.0 * SUM(CASE WHEN l.is_npl = 1 THEN l.outstanding_balance ELSE 0 END)
          / NULLIF(SUM(l.outstanding_balance), 0), 2)                          AS npl_ratio_balance_pct,
    ROUND(100.0 * SUM(CASE WHEN l.days_past_due >= 30 THEN l.outstanding_balance ELSE 0 END)
          / NULLIF(SUM(l.outstanding_balance), 0), 2)                          AS par_30_plus_pct,
    ROUND(100.0 * SUM(l.recovery_amount) / NULLIF(SUM(l.gross_charge_off), 0), 2) AS recovery_rate_pct,
    ROUND(AVG(l.pd_estimate) * 100, 2)                                         AS avg_pd_pct,
    ROUND(AVG(l.lgd_estimate) * 100, 2)                                        AS avg_lgd_pct,
    ROUND(AVG(l.credit_score_at_orig), 1)                                      AS avg_credit_score,
    ROUND(AVG(l.dti_ratio) * 100, 2)                                           AS avg_dti_pct,
    ROUND(AVG(NULLIF(l.ltv_ratio, 0)) * 100, 2)                                AS avg_ltv_collateralized_pct
FROM fact_loans l;

-- 2. Branch Risk & Profitability Scorecard View
CREATE OR REPLACE VIEW vw_branch_scorecard AS
SELECT
    b.branch_id,
    b.branch_name,
    b.region,
    b.state,
    b.city,
    b.branch_tier,
    b.staff_count,
    b.annual_operating_cost,
    COUNT(l.loan_id)                                                           AS loan_count,
    ROUND(SUM(l.loan_amount), 2)                                               AS originated_volume,
    ROUND(SUM(l.outstanding_balance), 2)                                       AS outstanding_balance,
    ROUND(SUM(l.expected_credit_loss), 2)                                      AS total_ecl,
    ROUND(SUM(l.risk_adjusted_profit), 2)                                      AS risk_adjusted_profit,
    ROUND(100.0 * SUM(l.is_default) / NULLIF(COUNT(l.loan_id), 0), 2)          AS default_rate_pct,
    ROUND(100.0 * SUM(CASE WHEN l.is_npl = 1 THEN l.outstanding_balance ELSE 0 END)
          / NULLIF(SUM(l.outstanding_balance), 0), 2)                          AS npl_ratio_pct,
    COALESCE(f.confirmed_fraud_loss, 0)                                        AS confirmed_fraud_loss
FROM dim_branch b
LEFT JOIN fact_loans l ON b.branch_id = l.branch_id
LEFT JOIN (
    SELECT branch_id, ROUND(SUM(confirmed_fraud_loss), 2) AS confirmed_fraud_loss
    FROM fact_fraud_alerts GROUP BY branch_id
) f ON b.branch_id = f.branch_id
GROUP BY b.branch_id, b.branch_name, b.region, b.state, b.city, b.branch_tier,
         b.staff_count, b.annual_operating_cost, f.confirmed_fraud_loss;

-- 3. Loan Vintage Cohort Materialized View (fast BI consumption)
CREATE MATERIALIZED VIEW IF NOT EXISTS mv_vintage_cohorts AS
SELECT
    l.vintage_year,
    l.vintage_quarter,
    p.product_name,
    COUNT(*)                                                                   AS loan_count,
    ROUND(SUM(l.loan_amount), 2)                                               AS originated_amount,
    ROUND(SUM(l.outstanding_balance), 2)                                       AS outstanding_balance,
    ROUND(SUM(l.expected_credit_loss), 2)                                      AS total_ecl,
    ROUND(100.0 * SUM(l.is_default) / NULLIF(COUNT(*), 0), 2)                  AS default_rate_pct,
    ROUND(100.0 * SUM(l.is_npl) / NULLIF(COUNT(*), 0), 2)                      AS npl_rate_pct,
    ROUND(SUM(l.net_loss), 2)                                                  AS total_net_loss,
    ROUND(AVG(l.months_on_book), 1)                                            AS avg_months_on_book
FROM fact_loans l
JOIN dim_loan_product p ON l.product_id = p.product_id
GROUP BY l.vintage_year, l.vintage_quarter, p.product_name;

CREATE INDEX IF NOT EXISTS idx_mv_vintage_q ON mv_vintage_cohorts(vintage_year, vintage_quarter);

-- 4. High-Risk Borrower 360 View
CREATE OR REPLACE VIEW vw_high_risk_borrowers AS
SELECT
    c.customer_id,
    c.customer_segment,
    c.annual_income,
    c.current_credit_score,
    c.credit_score_band,
    b.region,
    b.branch_name,
    COUNT(l.loan_id)                                                           AS active_loan_count,
    ROUND(SUM(l.outstanding_balance), 2)                                       AS total_exposure,
    ROUND(MAX(l.pd_estimate) * 100, 2)                                         AS max_pd_pct,
    ROUND(SUM(l.expected_credit_loss), 2)                                      AS total_ecl,
    MAX(l.days_past_due)                                                       AS max_dpd,
    COALESCE(fa.alert_cnt, 0)                                                  AS fraud_alert_count
FROM dim_customer c
JOIN dim_branch b ON c.home_branch_id = b.branch_id
JOIN fact_loans l ON c.customer_id = l.customer_id
LEFT JOIN (
    SELECT customer_id, COUNT(*) AS alert_cnt
    FROM fact_fraud_alerts GROUP BY customer_id
) fa ON c.customer_id = fa.customer_id
WHERE l.is_paid_off = 0
  AND (l.pd_estimate >= 0.14 OR l.days_past_due >= 60 OR COALESCE(fa.alert_cnt, 0) >= 2)
GROUP BY c.customer_id, c.customer_segment, c.annual_income, c.current_credit_score,
         c.credit_score_band, b.region, b.branch_name, fa.alert_cnt;

-- 5. Stored Function: Parameterized Stress-Test Simulator
CREATE OR REPLACE FUNCTION fn_run_stress_test(
    p_pd_multiplier       NUMERIC DEFAULT 1.0,
    p_lgd_delta           NUMERIC DEFAULT 0.0,
    p_rate_shock_bps      INTEGER DEFAULT 0,
    p_recovery_multiplier NUMERIC DEFAULT 1.0
)
RETURNS TABLE (
    product_name          VARCHAR,
    loan_count            BIGINT,
    baseline_ecl          NUMERIC,
    stressed_ecl          NUMERIC,
    ecl_delta             NUMERIC,
    ecl_uplift_pct        NUMERIC,
    interest_income_delta NUMERIC
)
LANGUAGE plpgsql STABLE AS $$
BEGIN
    RETURN QUERY
    SELECT
        p.product_name,
        COUNT(*)::BIGINT,
        ROUND(SUM(l.expected_credit_loss), 2),
        ROUND(SUM(
            LEAST(l.pd_estimate * p_pd_multiplier, 0.99)
            * LEAST(GREATEST(1.0 - (1.0 - l.lgd_estimate) * p_recovery_multiplier + p_lgd_delta, 0.05), 0.98)
            * l.ead_amount
        ), 2),
        ROUND(SUM(
            (LEAST(l.pd_estimate * p_pd_multiplier, 0.99)
             * LEAST(GREATEST(1.0 - (1.0 - l.lgd_estimate) * p_recovery_multiplier + p_lgd_delta, 0.05), 0.98)
             * l.ead_amount)
            - l.expected_credit_loss
        ), 2),
        ROUND(100.0 * (
            SUM(LEAST(l.pd_estimate * p_pd_multiplier, 0.99)
                * LEAST(GREATEST(1.0 - (1.0 - l.lgd_estimate) * p_recovery_multiplier + p_lgd_delta, 0.05), 0.98)
                * l.ead_amount)
            / NULLIF(SUM(l.expected_credit_loss), 0) - 1.0
        ), 2),
        ROUND(SUM(l.outstanding_balance * (p_rate_shock_bps / 10000.0)), 2)
    FROM fact_loans l
    JOIN dim_loan_product p ON l.product_id = p.product_id
    WHERE l.is_paid_off = 0
    GROUP BY p.product_name
    ORDER BY 3 DESC;
END;
$$;

-- 6. Stored Procedure: Refresh Analytical Materialized Views
CREATE OR REPLACE PROCEDURE sp_refresh_risklens_mvs()
LANGUAGE plpgsql AS $$
BEGIN
    REFRESH MATERIALIZED VIEW mv_vintage_cohorts;
    RAISE NOTICE 'RiskLens materialized views refreshed successfully.';
END;
$$;
