-- =============================================================================
-- RiskLens — Data Quality SQL Test Suite (PostgreSQL & SQLite compatible)
-- File: sql/05_data_quality_tests.sql
-- Expected: Every row returns issue_count = 0 (PASS)
-- =============================================================================
SELECT '01_dup_customers' AS test_name, COUNT(*) - COUNT(DISTINCT customer_id) AS issue_count FROM dim_customer
UNION ALL
SELECT '02_dup_loans', COUNT(*) - COUNT(DISTINCT loan_id) FROM fact_loans
UNION ALL
SELECT '03_dup_transactions', COUNT(*) - COUNT(DISTINCT transaction_id) FROM fact_transactions
UNION ALL
SELECT '04_orphan_loan_customers', COUNT(*) FROM fact_loans l LEFT JOIN dim_customer c ON l.customer_id = c.customer_id WHERE c.customer_id IS NULL
UNION ALL
SELECT '05_orphan_repayment_loans', COUNT(*) FROM fact_repayments r LEFT JOIN fact_loans l ON r.loan_id = l.loan_id WHERE l.loan_id IS NULL
UNION ALL
SELECT '06_orphan_alert_transactions', COUNT(*) FROM fact_fraud_alerts a LEFT JOIN fact_transactions t ON a.transaction_id = t.transaction_id WHERE t.transaction_id IS NULL
UNION ALL
SELECT '07_negative_loan_balance', COUNT(*) FROM fact_loans WHERE outstanding_balance < 0 OR loan_amount <= 0
UNION ALL
SELECT '08_invalid_credit_scores', COUNT(*) FROM dim_customer WHERE current_credit_score NOT BETWEEN 300 AND 850
UNION ALL
SELECT '09_invalid_pd_range', COUNT(*) FROM fact_loans WHERE pd_estimate <= 0 OR pd_estimate >= 1
UNION ALL
SELECT '10_invalid_tx_amount', COUNT(*) FROM fact_transactions WHERE amount <= 0
UNION ALL
SELECT '11_balance_exceeds_principal', COUNT(*) FROM fact_loans WHERE outstanding_balance > loan_amount + 0.01
UNION ALL
SELECT '12_ecl_formula_mismatch', COUNT(*) FROM fact_loans WHERE ABS(expected_credit_loss - ROUND(pd_estimate * lgd_estimate * ead_amount, 2)) > 0.05
UNION ALL
SELECT '13_net_loss_mismatch', COUNT(*) FROM fact_loans WHERE ABS(net_loss - (gross_charge_off - recovery_amount)) > 0.02
UNION ALL
SELECT '14_fraud_loss_mismatch', COUNT(*) FROM fact_fraud_alerts WHERE ABS(net_fraud_loss - (confirmed_fraud_loss - recovered_fraud_amount)) > 0.02
UNION ALL
SELECT '15_app_loan_count_sync', ABS((SELECT COUNT(*) FROM fact_loan_applications WHERE is_approved = 1) - (SELECT COUNT(*) FROM fact_loans));
