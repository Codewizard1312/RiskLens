"""
RiskLens - SQL Analytics Runner & KPI Reconciliation Engine
Loads all processed CSVs into local SQLite (for zero-config verification on 8 GB RAM),
executes all 15 SQL data quality tests + all 35 business queries from sql/,
and writes verified KPI benchmarks to reports/metrics/ for Power BI/DAX reconciliation.
"""
from __future__ import annotations
import json
import re
import sqlite3
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
PROC = ROOT / "data" / "processed"
SQL_DIR = ROOT / "sql"
METRICS = ROOT / "reports" / "metrics"
METRICS.mkdir(parents=True, exist_ok=True)
DB_PATH = PROC / "risklens.sqlite"

CORE_TABLES = [
    "dim_date", "dim_geography", "dim_branch", "dim_loan_product", "dim_macro_scenario",
    "dim_customer", "fact_credit_score_history", "fact_loan_applications",
    "fact_loans", "fact_repayments", "fact_transactions", "fact_fraud_alerts",
]

def load_sqlite(conn: sqlite3.Connection) -> None:
    for t in CORE_TABLES:
        df = pd.read_csv(PROC / f"{t}.csv")
        df.to_sql(t, conn, if_exists="replace", index=False)
    # Helpful SQLite indexes for fast CTEs & joins
    for idx_sql in [
        "CREATE INDEX IF NOT EXISTS ix_l_cust ON fact_loans(customer_id)",
        "CREATE INDEX IF NOT EXISTS ix_l_date ON fact_loans(origination_date_key)",
        "CREATE INDEX IF NOT EXISTS ix_l_prod ON fact_loans(product_id)",
        "CREATE INDEX IF NOT EXISTS ix_l_br ON fact_loans(branch_id)",
        "CREATE INDEX IF NOT EXISTS ix_a_date ON fact_loan_applications(application_date_key)",
        "CREATE INDEX IF NOT EXISTS ix_cs_cust ON fact_credit_score_history(customer_id, snapshot_year)",
        "CREATE INDEX IF NOT EXISTS ix_tx_date ON fact_transactions(date_key)",
        "CREATE INDEX IF NOT EXISTS ix_al_date ON fact_fraud_alerts(date_key)",
        "CREATE INDEX IF NOT EXISTS ix_al_cust ON fact_fraud_alerts(customer_id)",
        "CREATE INDEX IF NOT EXISTS ix_rep_br ON fact_repayments(branch_id)",
    ]:
        conn.execute(idx_sql)
    conn.commit()

def parse_queries(path: Path) -> list[tuple[str, str, str]]:
    text = path.read_text(encoding="utf-8")
    pattern = re.compile(r"^--\s*\[(Q\d+)\]\s*(.+?)\r?\n(.*?);", re.DOTALL | re.MULTILINE)
    out = []
    for m in pattern.finditer(text):
        qid, title, sql = m.group(1).strip(), m.group(2).strip(), m.group(3).strip()
        out.append((qid, title, sql))
    return out

def main():
    if DB_PATH.exists():
        DB_PATH.unlink()
    conn = sqlite3.connect(DB_PATH)
    print("Loading 12 star-schema tables into SQLite verification engine...")
    load_sqlite(conn)

    # 1. Run SQL Data Quality Tests
    dq_sql = (SQL_DIR / "05_data_quality_tests.sql").read_text(encoding="utf-8")
    # Remove comment lines for clean execution
    dq_sql_clean = "\n".join(line for line in dq_sql.splitlines() if not line.strip().startswith("--"))
    dq_df = pd.read_sql_query(dq_sql_clean, conn)
    dq_failed = int((dq_df["issue_count"] != 0).sum())
    print(f"SQL Data Quality Tests: {len(dq_df)-dq_failed}/{len(dq_df)} PASSED")
    if dq_failed > 0:
        print(dq_df[dq_df["issue_count"] != 0])
        raise SystemExit(1)

    # 2. Run all 35 business queries
    queries = parse_queries(SQL_DIR / "04_business_queries_35.sql")
    print(f"Executing {len(queries)} business SQL queries...")
    all_results = {}
    for qid, title, sql in queries:
        df = pd.read_sql_query(sql, conn)
        all_results[qid] = {
            "title": title,
            "row_count": len(df),
            "columns": list(df.columns),
            "rows": df.head(50).to_dict(orient="records"),
        }
        print(f"  [PASS] {qid}: {title:<56s} ({len(df):>3} rows)")

    # Save JSON results & SQL DQ output
    (METRICS / "sql_query_results.json").write_text(json.dumps(all_results, indent=2), encoding="utf-8")
    dq_df.to_csv(METRICS / "sql_dq_test_results.csv", index=False)

    # Independent Executive KPI benchmark (reconciles Power BI DAX & Excel!)
    q1 = all_results["Q01"]["rows"][0]
    q2_tot = pd.read_sql_query(
        "SELECT COUNT(*) AS total_apps, SUM(is_approved) AS approved_apps, "
        "ROUND(100.0*SUM(is_approved)/COUNT(*), 2) AS approval_rate_pct, "
        "ROUND(100.0*(COUNT(*)-SUM(is_approved))/COUNT(*), 2) AS rejection_rate_pct "
        "FROM fact_loan_applications", conn
    ).iloc[0].to_dict()
    fraud_tot = pd.read_sql_query(
        "SELECT COUNT(*) AS total_tx, SUM(is_fraud) AS fraud_tx, "
        "ROUND(100.0*SUM(is_fraud)/COUNT(*), 4) AS tx_fraud_rate_pct, "
        "(SELECT COUNT(*) FROM fact_fraud_alerts) AS total_alerts, "
        "(SELECT ROUND(SUM(confirmed_fraud_loss), 2) FROM fact_fraud_alerts) AS confirmed_fraud_loss, "
        "(SELECT ROUND(SUM(net_fraud_loss), 2) FROM fact_fraud_alerts) AS net_fraud_loss "
        "FROM fact_transactions", conn
    ).iloc[0].to_dict()
    delinq_tot = pd.read_sql_query(
        "SELECT ROUND(100.0*SUM(CASE WHEN days_past_due >= 30 THEN 1 ELSE 0 END)/COUNT(*), 2) AS delinq_rate_30_count_pct "
        "FROM fact_loans WHERE is_paid_off = 0", conn
    ).iloc[0].to_dict()

    benchmark = {**q1, **q2_tot, **fraud_tot, **delinq_tot}
    (METRICS / "executive_kpi_benchmark.json").write_text(json.dumps(benchmark, indent=2), encoding="utf-8")
    print("\nVerified Executive KPI Benchmark:")
    for k, v in benchmark.items():
        print(f"  {k:<32s}: {v}")
    conn.close()

if __name__ == "__main__":
    main()
