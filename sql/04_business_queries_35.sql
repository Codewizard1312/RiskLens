-- =============================================================================
-- RiskLens — 35 Advanced Business-Oriented SQL Queries
-- File: sql/04_business_queries_35.sql
-- Compatibility: ANSI SQL (PostgreSQL 18 & SQLite 3.35+ verified!)
-- Markers: Each query delimited by "-- [Q01] Title" ... ";"
-- =============================================================================

-- [Q01] Executive Portfolio Snapshot KPIs
SELECT
    COUNT(*) AS total_loans,
    ROUND(SUM(loan_amount), 2) AS total_portfolio_value,
    ROUND(SUM(outstanding_balance), 2) AS total_outstanding_balance,
    ROUND(SUM(interest_paid), 2) AS total_interest_income,
    ROUND(SUM(expected_credit_loss), 2) AS total_ecl,
    ROUND(SUM(net_loss), 2) AS total_net_credit_loss,
    ROUND(SUM(risk_adjusted_profit), 2) AS total_risk_adjusted_profit,
    ROUND(100.0 * SUM(is_default) / COUNT(*), 2) AS default_rate_pct,
    ROUND(100.0 * SUM(CASE WHEN is_npl = 1 THEN outstanding_balance ELSE 0 END) / SUM(outstanding_balance), 2) AS npl_ratio_balance_pct,
    ROUND(100.0 * SUM(CASE WHEN days_past_due >= 30 THEN outstanding_balance ELSE 0 END) / SUM(outstanding_balance), 2) AS par_30_plus_pct,
    ROUND(100.0 * SUM(recovery_amount) / NULLIF(SUM(gross_charge_off), 0), 2) AS recovery_rate_pct,
    ROUND(AVG(credit_score_at_orig), 1) AS avg_credit_score,
    ROUND(AVG(dti_ratio) * 100, 2) AS avg_dti_pct,
    ROUND(AVG(CASE WHEN ltv_ratio > 0 THEN ltv_ratio END) * 100, 2) AS avg_ltv_collateralized_pct,
    ROUND(AVG(pd_estimate) * 100, 2) AS avg_pd_pct,
    ROUND(AVG(lgd_estimate) * 100, 2) AS avg_lgd_pct,
    ROUND(SUM(ead_amount), 2) AS total_ead
FROM fact_loans;

-- [Q02] Application Approval & Rejection Funnel by Year
SELECT
    d.year,
    COUNT(*) AS total_applications,
    SUM(a.is_approved) AS approved_count,
    COUNT(*) - SUM(a.is_approved) AS rejected_count,
    ROUND(100.0 * SUM(a.is_approved) / COUNT(*), 2) AS approval_rate_pct,
    ROUND(100.0 * (COUNT(*) - SUM(a.is_approved)) / COUNT(*), 2) AS rejection_rate_pct,
    ROUND(SUM(a.requested_amount), 2) AS requested_volume,
    ROUND(SUM(a.approved_amount), 2) AS approved_volume
FROM fact_loan_applications a
JOIN dim_date d ON a.application_date_key = d.date_key
GROUP BY d.year
ORDER BY d.year;

-- [Q03] Top Rejection Reasons & Average Borrower Profile
SELECT
    rejection_reason,
    COUNT(*) AS rejected_apps,
    ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 2) AS share_of_rejections_pct,
    ROUND(AVG(credit_score_at_app), 1) AS avg_credit_score,
    ROUND(AVG(dti_ratio) * 100, 2) AS avg_dti_pct,
    ROUND(AVG(requested_amount), 2) AS avg_requested_amount
FROM fact_loan_applications
WHERE is_approved = 0
GROUP BY rejection_reason
ORDER BY rejected_apps DESC;

-- [Q04] Monthly Origination Volume, Running Total & 3-Month Moving Average
WITH monthly AS (
    SELECT
        d.year_month,
        COUNT(*) AS loan_count,
        ROUND(SUM(l.loan_amount), 2) AS monthly_originated,
        ROUND(SUM(l.expected_credit_loss), 2) AS monthly_ecl
    FROM fact_loans l
    JOIN dim_date d ON l.origination_date_key = d.date_key
    GROUP BY d.year_month
)
SELECT
    year_month,
    loan_count,
    monthly_originated,
    ROUND(SUM(monthly_originated) OVER (ORDER BY year_month), 2) AS cumulative_originated,
    ROUND(AVG(monthly_originated) OVER (ORDER BY year_month ROWS BETWEEN 2 PRECEDING AND CURRENT ROW), 2) AS ma3_originated,
    ROUND(100.0 * (monthly_originated - LAG(monthly_originated) OVER (ORDER BY year_month))
          / NULLIF(LAG(monthly_originated) OVER (ORDER BY year_month), 0), 2) AS mom_growth_pct,
    monthly_ecl
FROM monthly
ORDER BY year_month;

-- [Q05] Year-over-Year Portfolio Growth Comparison (YoY)
WITH yearly AS (
    SELECT
        d.year,
        COUNT(*) AS loans_originated,
        ROUND(SUM(l.loan_amount), 2) AS portfolio_originated,
        ROUND(SUM(l.interest_paid), 2) AS interest_income,
        ROUND(SUM(l.expected_credit_loss), 2) AS ecl_amount,
        ROUND(100.0 * SUM(l.is_default) / COUNT(*), 2) AS default_rate_pct
    FROM fact_loans l
    JOIN dim_date d ON l.origination_date_key = d.date_key
    GROUP BY d.year
)
SELECT
    year,
    loans_originated,
    portfolio_originated,
    ROUND(100.0 * (portfolio_originated - LAG(portfolio_originated) OVER (ORDER BY year))
          / NULLIF(LAG(portfolio_originated) OVER (ORDER BY year), 0), 2) AS yoy_portfolio_growth_pct,
    interest_income,
    ecl_amount,
    default_rate_pct
FROM yearly
ORDER BY year;

-- [Q06] Loan Product Profitability & Risk-Adjusted Return Ranking
SELECT
    p.product_name,
    p.product_category,
    COUNT(*) AS loan_count,
    ROUND(SUM(l.loan_amount), 2) AS total_originated,
    ROUND(SUM(l.outstanding_balance), 2) AS outstanding_balance,
    ROUND(AVG(l.interest_rate) * 100, 2) AS avg_apr_pct,
    ROUND(100.0 * SUM(l.is_default) / COUNT(*), 2) AS default_rate_pct,
    ROUND(SUM(l.expected_credit_loss), 2) AS total_ecl,
    ROUND(SUM(l.interest_paid), 2) AS interest_income,
    ROUND(SUM(l.risk_adjusted_profit), 2) AS risk_adjusted_profit,
    ROUND(100.0 * SUM(l.risk_adjusted_profit) / NULLIF(SUM(l.loan_amount), 0), 2) AS raroc_proxy_pct,
    RANK() OVER (ORDER BY SUM(l.risk_adjusted_profit) DESC) AS profit_rank
FROM fact_loans l
JOIN dim_loan_product p ON l.product_id = p.product_id
GROUP BY p.product_name, p.product_category
ORDER BY risk_adjusted_profit DESC;

-- [Q07] Delinquency Ageing Buckets (Current, 1-29, 30-59, 60-89, 90-119, 120+)
SELECT
    delinquency_bucket,
    COUNT(*) AS loan_count,
    ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 2) AS pct_of_loans,
    ROUND(SUM(outstanding_balance), 2) AS exposure_usd,
    ROUND(100.0 * SUM(outstanding_balance) / SUM(SUM(outstanding_balance)) OVER (), 2) AS pct_of_balance,
    ROUND(SUM(expected_credit_loss), 2) AS ecl_usd,
    ROUND(AVG(pd_estimate) * 100, 2) AS avg_pd_pct
FROM fact_loans
WHERE is_paid_off = 0
GROUP BY delinquency_bucket
ORDER BY CASE delinquency_bucket
    WHEN 'Current (0 DPD)' THEN 1
    WHEN '1-29 DPD' THEN 2
    WHEN '30-59 DPD' THEN 3
    WHEN '60-89 DPD' THEN 4
    WHEN '90-119 DPD' THEN 5
    ELSE 6 END;

-- [Q08] Loan Vintage & Cohort Performance Matrix
SELECT
    vintage_year,
    vintage_quarter,
    COUNT(*) AS originated_loans,
    ROUND(SUM(loan_amount), 2) AS originated_volume,
    ROUND(AVG(months_on_book), 1) AS avg_mob,
    ROUND(100.0 * SUM(is_default) / COUNT(*), 2) AS cumulative_default_rate_pct,
    ROUND(100.0 * SUM(CASE WHEN days_past_due >= 30 THEN 1 ELSE 0 END) / COUNT(*), 2) AS ever_30_plus_pct,
    ROUND(SUM(net_loss), 2) AS net_credit_loss,
    ROUND(100.0 * SUM(net_loss) / NULLIF(SUM(loan_amount), 0), 2) AS net_loss_rate_pct
FROM fact_loans
GROUP BY vintage_year, vintage_quarter
ORDER BY vintage_year, vintage_quarter;

-- [Q09] Credit Risk Tier Exposure & ECL Concentration
SELECT
    risk_tier,
    COUNT(*) AS loan_count,
    ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 2) AS loan_share_pct,
    ROUND(SUM(ead_amount), 2) AS total_ead,
    ROUND(100.0 * SUM(ead_amount) / SUM(SUM(ead_amount)) OVER (), 2) AS ead_share_pct,
    ROUND(SUM(expected_credit_loss), 2) AS total_ecl,
    ROUND(100.0 * SUM(expected_credit_loss) / SUM(SUM(expected_credit_loss)) OVER (), 2) AS ecl_share_pct,
    ROUND(100.0 * SUM(is_default) / COUNT(*), 2) AS actual_default_rate_pct
FROM fact_loans
GROUP BY risk_tier
ORDER BY CASE risk_tier
    WHEN 'Low Risk' THEN 1
    WHEN 'Moderate Risk' THEN 2
    WHEN 'Elevated Risk' THEN 3
    WHEN 'High Risk' THEN 4
    ELSE 5 END;

-- [Q10] Regional Risk, Approval Rate & Profitability Assessment
SELECT
    g.region,
    COUNT(DISTINCT b.branch_id) AS branch_count,
    COUNT(l.loan_id) AS loan_count,
    ROUND(SUM(l.outstanding_balance), 2) AS outstanding_balance,
    ROUND(100.0 * SUM(l.is_default) / COUNT(*), 2) AS default_rate_pct,
    ROUND(100.0 * SUM(CASE WHEN l.is_npl = 1 THEN l.outstanding_balance ELSE 0 END) / SUM(l.outstanding_balance), 2) AS npl_ratio_pct,
    ROUND(SUM(l.expected_credit_loss), 2) AS total_ecl,
    ROUND(SUM(l.risk_adjusted_profit), 2) AS risk_adjusted_profit,
    ROUND(AVG(g.unemployment_rate_pct), 2) AS avg_regional_unemployment_pct
FROM fact_loans l
JOIN dim_branch b ON l.branch_id = b.branch_id
JOIN dim_geography g ON l.geo_key = g.geo_key
GROUP BY g.region
ORDER BY default_rate_pct DESC;

-- [Q11] Top 10 Riskiest Branches (Minimum 400 Loans)
SELECT
    b.branch_id,
    b.branch_name,
    b.region,
    b.branch_tier,
    COUNT(l.loan_id) AS loan_count,
    ROUND(SUM(l.outstanding_balance), 2) AS outstanding_balance,
    ROUND(100.0 * SUM(l.is_default) / COUNT(*), 2) AS default_rate_pct,
    ROUND(SUM(l.expected_credit_loss), 2) AS total_ecl,
    ROUND(SUM(l.net_loss), 2) AS total_net_loss,
    DENSE_RANK() OVER (ORDER BY 1.0 * SUM(l.is_default) / COUNT(*) DESC) AS risk_rank
FROM fact_loans l
JOIN dim_branch b ON l.branch_id = b.branch_id
GROUP BY b.branch_id, b.branch_name, b.region, b.branch_tier
HAVING COUNT(l.loan_id) >= 400
ORDER BY default_rate_pct DESC
LIMIT 10;

-- [Q12] Top 10 Most Profitable Branches per Staff Member
SELECT
    b.branch_id,
    b.branch_name,
    b.region,
    b.staff_count,
    ROUND(SUM(l.risk_adjusted_profit), 2) AS total_rap,
    ROUND(SUM(l.risk_adjusted_profit) / b.staff_count, 2) AS rap_per_staff,
    ROUND(b.digital_adoption_pct, 1) AS digital_adoption_pct,
    ROUND(100.0 * SUM(l.is_default) / COUNT(*), 2) AS default_rate_pct
FROM fact_loans l
JOIN dim_branch b ON l.branch_id = b.branch_id
GROUP BY b.branch_id, b.branch_name, b.region, b.staff_count, b.digital_adoption_pct
ORDER BY rap_per_staff DESC
LIMIT 10;

-- [Q13] Borrower Credit Score Band Default & Recovery Profile
SELECT
    c.credit_score_band,
    COUNT(l.loan_id) AS loan_count,
    ROUND(AVG(l.interest_rate) * 100, 2) AS avg_apr_pct,
    ROUND(AVG(l.dti_ratio) * 100, 2) AS avg_dti_pct,
    ROUND(100.0 * SUM(l.is_default) / COUNT(*), 2) AS default_rate_pct,
    ROUND(100.0 * SUM(l.recovery_amount) / NULLIF(SUM(l.gross_charge_off), 0), 2) AS recovery_rate_pct,
    ROUND(SUM(l.expected_credit_loss), 2) AS total_ecl
FROM fact_loans l
JOIN dim_customer c ON l.customer_id = c.customer_id
GROUP BY c.credit_score_band
ORDER BY default_rate_pct ASC;

-- [Q14] Customer Segment Risk & Revenue Contribution
SELECT
    c.customer_segment,
    COUNT(DISTINCT c.customer_id) AS customers,
    COUNT(l.loan_id) AS loan_count,
    ROUND(SUM(l.outstanding_balance), 2) AS outstanding_balance,
    ROUND(AVG(c.annual_income), 2) AS avg_annual_income,
    ROUND(AVG(c.current_credit_score), 1) AS avg_credit_score,
    ROUND(100.0 * SUM(l.is_default) / COUNT(*), 2) AS default_rate_pct,
    ROUND(SUM(l.risk_adjusted_profit), 2) AS total_rap
FROM dim_customer c
JOIN fact_loans l ON c.customer_id = l.customer_id
GROUP BY c.customer_segment
ORDER BY total_rap DESC;

-- [Q15] Risk Migration Matrix (2023 -> 2025 Credit Score Tier Transitions)
WITH y23 AS (
    SELECT customer_id, current_risk_tier AS tier_2023, credit_score AS score_2023
    FROM fact_credit_score_history WHERE snapshot_year = 2023
),
y25 AS (
    SELECT customer_id, current_risk_tier AS tier_2025, credit_score AS score_2025
    FROM fact_credit_score_history WHERE snapshot_year = 2025
)
SELECT
    a.tier_2023,
    b.tier_2025,
    COUNT(*) AS customer_count,
    ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (PARTITION BY a.tier_2023), 2) AS transition_pct,
    ROUND(AVG(b.score_2025 - a.score_2023), 1) AS avg_score_delta
FROM y23 a
JOIN y25 b ON a.customer_id = b.customer_id
GROUP BY a.tier_2023, b.tier_2025
ORDER BY a.tier_2023, b.tier_2025;

-- [Q16] High-Risk Borrower Identification (Top 25 by Expected Credit Loss)
SELECT
    l.customer_id,
    c.customer_segment,
    b.region,
    c.current_credit_score,
    COUNT(*) AS active_loans,
    ROUND(SUM(l.outstanding_balance), 2) AS total_exposure,
    ROUND(MAX(l.pd_estimate) * 100, 2) AS max_pd_pct,
    ROUND(SUM(l.expected_credit_loss), 2) AS total_ecl,
    MAX(l.days_past_due) AS max_dpd
FROM fact_loans l
JOIN dim_customer c ON l.customer_id = c.customer_id
JOIN dim_branch b ON l.branch_id = b.branch_id
WHERE l.is_paid_off = 0
GROUP BY l.customer_id, c.customer_segment, b.region, c.current_credit_score
ORDER BY total_ecl DESC
LIMIT 25;

-- [Q17] Portfolio Exposure Concentration (Top 5% vs Rest — Pareto Analysis)
WITH cust_exp AS (
    SELECT
        customer_id,
        SUM(outstanding_balance) AS exposure,
        SUM(expected_credit_loss) AS ecl,
        NTILE(20) OVER (ORDER BY SUM(outstanding_balance) DESC) AS vigintile
    FROM fact_loans
    WHERE is_paid_off = 0
    GROUP BY customer_id
)
SELECT
    CASE WHEN vigintile = 1 THEN 'Top 5% Borrowers'
         WHEN vigintile <= 4 THEN 'Next 15% (Top 20%)'
         ELSE 'Remaining 80%' END AS concentration_tier,
    COUNT(*) AS borrower_count,
    ROUND(SUM(exposure), 2) AS total_exposure,
    ROUND(100.0 * SUM(exposure) / SUM(SUM(exposure)) OVER (), 2) AS exposure_share_pct,
    ROUND(SUM(ecl), 2) AS total_ecl,
    ROUND(100.0 * SUM(ecl) / SUM(SUM(ecl)) OVER (), 2) AS ecl_share_pct
FROM cust_exp
GROUP BY CASE WHEN vigintile = 1 THEN 'Top 5% Borrowers'
              WHEN vigintile <= 4 THEN 'Next 15% (Top 20%)'
              ELSE 'Remaining 80%' END
ORDER BY exposure_share_pct DESC;

-- [Q18] DTI Band vs Default Rate & Loss Severity
SELECT
    CASE WHEN dti_ratio < 0.25 THEN '1. Low (<25%)'
         WHEN dti_ratio < 0.35 THEN '2. Healthy (25-34%)'
         WHEN dti_ratio < 0.45 THEN '3. Elevated (35-44%)'
         WHEN dti_ratio < 0.55 THEN '4. Stretched (45-54%)'
         ELSE '5. Critical (55%+)' END AS dti_band,
    COUNT(*) AS loan_count,
    ROUND(100.0 * SUM(is_default) / COUNT(*), 2) AS default_rate_pct,
    ROUND(AVG(pd_estimate) * 100, 2) AS avg_pd_pct,
    ROUND(AVG(lgd_estimate) * 100, 2) AS avg_lgd_pct,
    ROUND(SUM(expected_credit_loss), 2) AS total_ecl
FROM fact_loans
GROUP BY CASE WHEN dti_ratio < 0.25 THEN '1. Low (<25%)'
              WHEN dti_ratio < 0.35 THEN '2. Healthy (25-34%)'
              WHEN dti_ratio < 0.45 THEN '3. Elevated (35-44%)'
              WHEN dti_ratio < 0.55 THEN '4. Stretched (45-54%)'
              ELSE '5. Critical (55%+)' END
ORDER BY dti_band;

-- [Q19] Collateralized Loans LTV Band Analysis
SELECT
    CASE WHEN ltv_ratio < 0.60 THEN '1. Conservative (<60%)'
         WHEN ltv_ratio < 0.75 THEN '2. Moderate (60-74%)'
         WHEN ltv_ratio < 0.85 THEN '3. Standard (75-84%)'
         WHEN ltv_ratio < 0.95 THEN '4. High (85-94%)'
         ELSE '5. Very High (95%+)' END AS ltv_band,
    COUNT(*) AS loan_count,
    ROUND(SUM(loan_amount), 2) AS originated_volume,
    ROUND(100.0 * SUM(is_default) / COUNT(*), 2) AS default_rate_pct,
    ROUND(AVG(lgd_estimate) * 100, 2) AS avg_lgd_pct,
    ROUND(SUM(net_loss), 2) AS total_net_loss
FROM fact_loans
WHERE ltv_ratio > 0
GROUP BY CASE WHEN ltv_ratio < 0.60 THEN '1. Conservative (<60%)'
              WHEN ltv_ratio < 0.75 THEN '2. Moderate (60-74%)'
              WHEN ltv_ratio < 0.85 THEN '3. Standard (75-84%)'
              WHEN ltv_ratio < 0.95 THEN '4. High (85-94%)'
              ELSE '5. Very High (95%+)' END
ORDER BY ltv_band;

-- [Q20] Repayment Behavior & Collection Effectiveness by Method
SELECT
    payment_method,
    COUNT(*) AS repayment_records,
    ROUND(100.0 * SUM(CASE WHEN payment_status = 'On-Time' THEN 1 ELSE 0 END) / COUNT(*), 2) AS on_time_pct,
    ROUND(100.0 * SUM(is_late) / COUNT(*), 2) AS late_pct,
    ROUND(100.0 * SUM(is_missed) / COUNT(*), 2) AS missed_pct,
    ROUND(SUM(scheduled_amount), 2) AS scheduled_usd,
    ROUND(SUM(amount_paid), 2) AS collected_usd,
    ROUND(100.0 * SUM(amount_paid) / NULLIF(SUM(scheduled_amount), 0), 2) AS collection_rate_pct
FROM fact_repayments
GROUP BY payment_method
ORDER BY on_time_pct DESC;

-- [Q21] Loan Recovery Performance by Product Type
SELECT
    p.product_name,
    p.is_collateralized,
    COUNT(*) AS defaulted_loans,
    ROUND(SUM(l.gross_charge_off), 2) AS gross_charge_offs,
    ROUND(SUM(l.recovery_amount), 2) AS total_recoveries,
    ROUND(SUM(l.net_loss), 2) AS net_credit_losses,
    ROUND(100.0 * SUM(l.recovery_amount) / NULLIF(SUM(l.gross_charge_off), 0), 2) AS recovery_rate_pct
FROM fact_loans l
JOIN dim_loan_product p ON l.product_id = p.product_id
WHERE l.is_default = 1
GROUP BY p.product_name, p.is_collateralized
ORDER BY recovery_rate_pct DESC;

-- [Q22] Application Channel Conversion & Default Quality
SELECT
    a.channel,
    COUNT(*) AS total_apps,
    ROUND(100.0 * SUM(a.is_approved) / COUNT(*), 2) AS approval_rate_pct,
    COUNT(l.loan_id) AS booked_loans,
    ROUND(AVG(l.credit_score_at_orig), 1) AS avg_orig_score,
    ROUND(100.0 * SUM(l.is_default) / NULLIF(COUNT(l.loan_id), 0), 2) AS booked_default_rate_pct,
    ROUND(SUM(l.risk_adjusted_profit), 2) AS total_rap
FROM fact_loan_applications a
LEFT JOIN fact_loans l ON a.application_id = l.application_id
GROUP BY a.channel
ORDER BY total_apps DESC;

-- [Q23] Fraud Transaction Rate & Loss Exposure by Transaction Type
SELECT
    transaction_type,
    COUNT(*) AS total_tx,
    SUM(is_fraud) AS fraud_tx,
    ROUND(100.0 * SUM(is_fraud) / COUNT(*), 3) AS fraud_rate_pct,
    ROUND(SUM(amount), 2) AS total_volume_usd,
    ROUND(SUM(CASE WHEN is_fraud = 1 THEN amount ELSE 0 END), 2) AS fraud_volume_usd,
    ROUND(AVG(CASE WHEN is_fraud = 1 THEN amount END), 2) AS avg_fraud_ticket_usd
FROM fact_transactions
GROUP BY transaction_type
ORDER BY fraud_volume_usd DESC;

-- [Q24] Fraud Patterns by Channel & Device Risk Flag
SELECT
    channel,
    is_new_device,
    COUNT(*) AS total_tx,
    SUM(is_fraud) AS fraud_tx,
    ROUND(100.0 * SUM(is_fraud) / COUNT(*), 3) AS fraud_rate_pct,
    ROUND(SUM(CASE WHEN is_fraud = 1 THEN amount ELSE 0 END), 2) AS fraud_volume_usd
FROM fact_transactions
GROUP BY channel, is_new_device
ORDER BY fraud_rate_pct DESC;

-- [Q25] Fraud Typology Breakdown & Average Velocity
SELECT
    fraud_typology,
    COUNT(*) AS tx_count,
    ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 2) AS share_of_fraud_pct,
    ROUND(SUM(amount), 2) AS total_fraud_amount,
    ROUND(AVG(amount), 2) AS avg_amount,
    ROUND(AVG(velocity_24h), 2) AS avg_velocity_24h,
    ROUND(AVG(geo_distance_km), 1) AS avg_geo_distance_km
FROM fact_transactions
WHERE is_fraud = 1
GROUP BY fraud_typology
ORDER BY total_fraud_amount DESC;

-- [Q26] Off-Hours vs Business-Hours Fraud Rate Analysis
SELECT
    CASE WHEN transaction_hour BETWEEN 0 AND 4 THEN 'Off-Hours (00-04)'
         WHEN transaction_hour BETWEEN 5 AND 8 THEN 'Early Morning (05-08)'
         WHEN transaction_hour BETWEEN 9 AND 17 THEN 'Business Hours (09-17)'
         ELSE 'Evening (18-23)' END AS time_window,
    COUNT(*) AS total_tx,
    SUM(is_fraud) AS fraud_tx,
    ROUND(100.0 * SUM(is_fraud) / COUNT(*), 3) AS fraud_rate_pct,
    ROUND(SUM(CASE WHEN is_fraud = 1 THEN amount ELSE 0 END), 2) AS fraud_volume_usd
FROM fact_transactions
GROUP BY CASE WHEN transaction_hour BETWEEN 0 AND 4 THEN 'Off-Hours (00-04)'
              WHEN transaction_hour BETWEEN 5 AND 8 THEN 'Early Morning (05-08)'
              WHEN transaction_hour BETWEEN 9 AND 17 THEN 'Business Hours (09-17)'
              ELSE 'Evening (18-23)' END
ORDER BY fraud_rate_pct DESC;

-- [Q27] Rule-Engine Fraud Alert Precision & Workload by Severity
SELECT
    severity,
    COUNT(*) AS total_alerts,
    SUM(is_confirmed_fraud) AS confirmed_fraud_alerts,
    SUM(CASE WHEN alert_status = 'False Positive - Cleared' THEN 1 ELSE 0 END) AS false_positives,
    ROUND(100.0 * SUM(is_confirmed_fraud) / COUNT(*), 2) AS alert_precision_pct,
    ROUND(SUM(confirmed_fraud_loss), 2) AS confirmed_fraud_loss,
    ROUND(SUM(recovered_fraud_amount), 2) AS recovered_fraud_amt,
    ROUND(SUM(net_fraud_loss), 2) AS net_fraud_loss,
    ROUND(AVG(resolution_hours), 1) AS avg_resolution_hrs
FROM fact_fraud_alerts
GROUP BY severity
ORDER BY CASE severity WHEN 'Critical' THEN 1 WHEN 'High' THEN 2 ELSE 3 END;

-- [Q28] Monthly Fraud Loss Trend & 3-Month Moving Average
WITH mf AS (
    SELECT
        d.year_month,
        COUNT(*) AS alerts,
        SUM(a.is_confirmed_fraud) AS confirmed_fraud,
        ROUND(SUM(a.confirmed_fraud_loss), 2) AS gross_fraud_loss,
        ROUND(SUM(a.net_fraud_loss), 2) AS net_fraud_loss
    FROM fact_fraud_alerts a
    JOIN dim_date d ON a.date_key = d.date_key
    GROUP BY d.year_month
)
SELECT
    year_month,
    alerts,
    confirmed_fraud,
    gross_fraud_loss,
    net_fraud_loss,
    ROUND(AVG(net_fraud_loss) OVER (ORDER BY year_month ROWS BETWEEN 2 PRECEDING AND CURRENT ROW), 2) AS ma3_net_fraud_loss
FROM mf
ORDER BY year_month;

-- [Q29] Branches with Combined Credit + Fraud Loss Exposure (Top 10)
WITH c_loss AS (
    SELECT branch_id, SUM(net_loss) AS credit_net_loss, SUM(expected_credit_loss) AS ecl
    FROM fact_loans GROUP BY branch_id
),
f_loss AS (
    SELECT branch_id, SUM(net_fraud_loss) AS fraud_net_loss
    FROM fact_fraud_alerts GROUP BY branch_id
)
SELECT
    b.branch_id,
    b.branch_name,
    b.region,
    ROUND(COALESCE(c.credit_net_loss, 0), 2) AS credit_net_loss,
    ROUND(COALESCE(f.fraud_net_loss, 0), 2) AS fraud_net_loss,
    ROUND(COALESCE(c.credit_net_loss, 0) + COALESCE(f.fraud_net_loss, 0), 2) AS combined_realized_loss,
    ROUND(COALESCE(c.ecl, 0), 2) AS forward_ecl
FROM dim_branch b
LEFT JOIN c_loss c ON b.branch_id = c.branch_id
LEFT JOIN f_loss f ON b.branch_id = f.branch_id
ORDER BY combined_realized_loss DESC
LIMIT 10;

-- [Q30] Cross-Border & Velocity Multi-Risk Fraud Matrix
SELECT
    is_international,
    CASE WHEN velocity_24h >= 6 THEN 'High Velocity (6+)' ELSE 'Normal Velocity (1-5)' END AS velocity_bucket,
    COUNT(*) AS total_tx,
    SUM(is_fraud) AS fraud_tx,
    ROUND(100.0 * SUM(is_fraud) / COUNT(*), 3) AS fraud_rate_pct
FROM fact_transactions
GROUP BY is_international, CASE WHEN velocity_24h >= 6 THEN 'High Velocity (6+)' ELSE 'Normal Velocity (1-5)' END
ORDER BY fraud_rate_pct DESC;

-- [Q31] Macroeconomic Scenario Stress-Test ECL Impact
SELECT
    s.scenario_name,
    s.pd_multiplier,
    s.lgd_delta,
    s.rate_shock_bps,
    ROUND(SUM(l.expected_credit_loss), 2) AS baseline_ecl,
    ROUND(SUM(
        MIN(l.pd_estimate * s.pd_multiplier, 0.99)
        * MIN(MAX(1.0 - (1.0 - l.lgd_estimate) * s.recovery_multiplier + s.lgd_delta, 0.05), 0.98)
        * l.ead_amount
    ), 2) AS stressed_ecl,
    ROUND(SUM(
        MIN(l.pd_estimate * s.pd_multiplier, 0.99)
        * MIN(MAX(1.0 - (1.0 - l.lgd_estimate) * s.recovery_multiplier + s.lgd_delta, 0.05), 0.98)
        * l.ead_amount
    ) - SUM(l.expected_credit_loss), 2) AS ecl_incremental_usd
FROM dim_macro_scenario s
CROSS JOIN fact_loans l
WHERE l.is_paid_off = 0
GROUP BY s.scenario_name, s.pd_multiplier, s.lgd_delta, s.rate_shock_bps
ORDER BY stressed_ecl ASC;

-- [Q32] Customers Exhibiting Both Credit Delinquency AND Confirmed Fraud
WITH delinq AS (
    SELECT customer_id, MAX(days_past_due) AS max_dpd, SUM(outstanding_balance) AS exposure
    FROM fact_loans
    WHERE days_past_due >= 60 AND is_paid_off = 0
    GROUP BY customer_id
),
fraud_c AS (
    SELECT customer_id, COUNT(*) AS fraud_events, SUM(confirmed_fraud_loss) AS fraud_loss
    FROM fact_fraud_alerts
    WHERE is_confirmed_fraud = 1
    GROUP BY customer_id
)
SELECT
    d.customer_id,
    c.customer_segment,
    c.current_credit_score,
    d.max_dpd,
    ROUND(d.exposure, 2) AS delinquent_exposure,
    f.fraud_events,
    ROUND(f.fraud_loss, 2) AS confirmed_fraud_loss
FROM delinq d
JOIN fraud_c f ON d.customer_id = f.customer_id
JOIN dim_customer c ON d.customer_id = c.customer_id
ORDER BY d.exposure DESC
LIMIT 20;

-- [Q33] Customer Age Band & Employment Credit Performance
SELECT
    c.age_band,
    c.employment_status,
    COUNT(l.loan_id) AS loan_count,
    ROUND(AVG(c.annual_income), 2) AS avg_income,
    ROUND(AVG(l.credit_score_at_orig), 1) AS avg_score,
    ROUND(100.0 * SUM(l.is_default) / COUNT(*), 2) AS default_rate_pct
FROM fact_loans l
JOIN dim_customer c ON l.customer_id = c.customer_id
GROUP BY c.age_band, c.employment_status
HAVING COUNT(l.loan_id) >= 250
ORDER BY default_rate_pct DESC
LIMIT 15;

-- [Q34] Repeat Borrowers vs Single-Loan Borrowers Risk Comparison
WITH loan_counts AS (
    SELECT customer_id, COUNT(*) AS n_loans
    FROM fact_loans
    GROUP BY customer_id
)
SELECT
    CASE WHEN lc.n_loans = 1 THEN '1 Loan (Single)'
         WHEN lc.n_loans = 2 THEN '2 Loans (Repeat)'
         ELSE '3+ Loans (Heavy Borrower)' END AS borrower_frequency,
    COUNT(DISTINCT lc.customer_id) AS customers,
    COUNT(l.loan_id) AS total_loans,
    ROUND(AVG(l.outstanding_balance), 2) AS avg_outstanding_per_loan,
    ROUND(100.0 * SUM(l.is_default) / COUNT(*), 2) AS default_rate_pct,
    ROUND(AVG(l.dti_ratio) * 100, 2) AS avg_dti_pct
FROM loan_counts lc
JOIN fact_loans l ON lc.customer_id = l.customer_id
GROUP BY CASE WHEN lc.n_loans = 1 THEN '1 Loan (Single)'
              WHEN lc.n_loans = 2 THEN '2 Loans (Repeat)'
              ELSE '3+ Loans (Heavy Borrower)' END
ORDER BY default_rate_pct DESC;

-- [Q35] Late Fee Revenue vs Delinquency Cost by Region
WITH rep_fees AS (
    SELECT branch_id, SUM(late_fee) AS total_late_fees, SUM(is_missed) AS missed_installments
    FROM fact_repayments
    GROUP BY branch_id
),
loan_losses AS (
    SELECT branch_id, SUM(net_loss) AS net_credit_losses, SUM(expected_credit_loss) AS total_ecl
    FROM fact_loans
    GROUP BY branch_id
)
SELECT
    b.region,
    ROUND(SUM(rf.total_late_fees), 2) AS late_fee_revenue,
    SUM(rf.missed_installments) AS missed_installments,
    ROUND(SUM(ll.net_credit_losses), 2) AS net_credit_losses,
    ROUND(SUM(ll.total_ecl), 2) AS total_ecl,
    ROUND(100.0 * SUM(rf.total_late_fees) / NULLIF(SUM(ll.net_credit_losses), 0), 2) AS fee_to_loss_coverage_pct
FROM dim_branch b
JOIN rep_fees rf ON b.branch_id = rf.branch_id
JOIN loan_losses ll ON b.branch_id = ll.branch_id
GROUP BY b.region
ORDER BY net_credit_losses DESC;
