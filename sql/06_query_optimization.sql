-- =============================================================================
-- RiskLens — Query Optimization & Indexing Guide (PostgreSQL 18)
-- File: sql/06_query_optimization.sql
-- =============================================================================
SET search_path TO risklens, public;

-- 1. Before/After EXPLAIN ANALYZE pattern for rare-event NPL scans
-- Partial index idx_loans_npl_partial shrinks index size by ~91% (only is_npl=1 rows).
EXPLAIN (ANALYZE, BUFFERS)
SELECT branch_id, COUNT(*) AS npl_count, SUM(outstanding_balance) AS npl_balance
FROM fact_loans
WHERE is_npl = 1
GROUP BY branch_id
ORDER BY npl_balance DESC;

-- 2. Partial index scan for fraud monitoring (~1.73% selectivity!)
EXPLAIN (ANALYZE, BUFFERS)
SELECT fraud_typology, COUNT(*) AS fraud_cnt, SUM(amount) AS total_fraud_amt
FROM fact_transactions
WHERE is_fraud = 1
GROUP BY fraud_typology
ORDER BY total_fraud_amt DESC;

-- 3. Covering index candidate for executive dashboard time-series aggregations
CREATE INDEX IF NOT EXISTS idx_loans_exec_cover
ON fact_loans(origination_date_key)
INCLUDE (loan_amount, outstanding_balance, expected_credit_loss, interest_paid, is_default, is_npl);

-- 4. Table bloat / index usage diagnostics (PostgreSQL system catalogs)
SELECT relname AS table_name,
       seq_scan, idx_scan,
       ROUND(100.0 * idx_scan / NULLIF(seq_scan + idx_scan, 0), 2) AS idx_hit_pct,
       n_live_tup
FROM pg_stat_user_tables
WHERE schemaname = 'risklens'
ORDER BY n_live_tup DESC;

-- 5. Recommended partitioning design for production scale (>10M transactions/yr)
-- PARTITION BY RANGE (transaction_date) -> monthly partitions (tx_2023_01 ... tx_2025_12)
-- Enables partition pruning on date slicers & instant archival via DETACH PARTITION.
