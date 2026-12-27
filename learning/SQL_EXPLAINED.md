# RiskLens — SQL Concepts Explained (From Your Actual Queries)

## 1. Common Table Expressions (CTEs — `WITH`)
1. **Easy English:** Named temporary result sets inside a single SQL query — like clean variables.
2. **Why used:** Breaks complex banking KPIs (e.g., monthly volume → moving average → MoM growth) into readable steps.
3. **Syntax:** `WITH step1 AS (SELECT ...), step2 AS (SELECT ... FROM step1) SELECT * FROM step2;`
4. **Simple Example:** `WITH t AS (SELECT 100 AS amt) SELECT amt * 0.05 FROM t;`
5. **RiskLens Code:** `sql/04_business_queries_35.sql` → `Q04`, `Q05`, `Q15`, `Q17`, `Q28`, `Q29`, `Q32`.
6. **Common Mistake:** Forgetting commas between two CTEs or adding a comma before the final `SELECT`.
7. **Interview Q:** *CTE vs subquery vs temp table?* CTEs improve readability and reuse inside one statement; temp tables materialize on disk for reuse across statements and can be indexed.
8. **Practice:** Rewrite `Q05` to add `yoy_ecl_growth_pct`.

## 2. Window Functions (`OVER`, `LAG`, `RANK`, `NTILE`, Running Totals)
1. **Easy English:** Calculations across neighboring rows **without collapsing** rows like `GROUP BY` does.
2. **Why used:** Needed for Month-over-Month growth (`LAG`), moving averages (`ROWS BETWEEN 2 PRECEDING AND CURRENT ROW`), Pareto borrower tiers (`NTILE(20)`), and risk rankings (`DENSE_RANK`).
3. **Syntax:** `FUNC() OVER (PARTITION BY col ORDER BY col2)`
4. **Simple Example:** `SUM(amt) OVER (ORDER BY month)` gives a running total.
5. **RiskLens Code:** `Q04` (running total + 3M MA + `LAG`), `Q06` (`RANK`), `Q11` (`DENSE_RANK`), `Q17` (`NTILE(20)` top 5% borrowers).
6. **Common Mistake:** Putting a window function directly inside `WHERE` (must wrap in a CTE and filter in the outer query!).
7. **Interview Q:** *`RANK()` vs `DENSE_RANK()` vs `ROW_NUMBER()`?* Ties get `1,1,3` (`RANK`), `1,1,2` (`DENSE_RANK`), or arbitrary `1,2,3` (`ROW_NUMBER`).
8. **Practice:** Modify `Q11` to find the Top 3 riskiest branches **within each region** using `PARTITION BY b.region`.

## 3. Partial Indexes (PostgreSQL Performance Tuning)
1. **Easy English:** An index built only on the rare rows you actually care about (e.g., `WHERE is_fraud = 1`).
2. **Why used:** Only **1.73%** of transactions are fraud and **~7.1%** of balances are NPL — indexing 100% wastes RAM!
3. **Syntax:** `CREATE INDEX idx_tx_fraud_partial ON fact_transactions(branch_id, amount) WHERE is_fraud = 1;`
4. **RiskLens Code:** `sql/01_schema_postgresql.sql` & `sql/06_query_optimization.sql`.
5. **Common Mistake:** Expecting PostgreSQL to use a partial index when your query doesn't repeat the matching `WHERE` predicate.
6. **Interview Q:** *When does a partial index beat a standard B-tree?* Low-selectivity boolean/status flags queried frequently (fraud, NPL, open alerts).

## 4. Safe Division (`NULLIF`) & `COALESCE`
1. **Easy English:** `NULLIF(x, 0)` turns zero into `NULL` so division never crashes; `COALESCE(a, 0)` fills missing values with `0`.
2. **RiskLens Code:** `Q01` (`NULLIF(SUM(gross_charge_off), 0)`), `Q29` (`COALESCE(c.credit_net_loss, 0)`).
3. **Common Mistake:** Dividing integers in PostgreSQL (`SUM(is_default)/COUNT(*)` gives `0` unless you multiply by `100.0` or cast to `NUMERIC`!).

## 5. Risk Migration Matrix (Self-Join across Time Snapshots)
1. **Easy English:** Comparing each customer's risk tier in 2023 vs 2025 side-by-side.
2. **RiskLens Code:** `Q15` joins CTE `y23` and CTE `y25` on `customer_id` and uses `SUM(COUNT(*)) OVER (PARTITION BY tier_2023)` for row percentages!
