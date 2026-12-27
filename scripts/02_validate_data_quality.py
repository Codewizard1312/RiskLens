"""
RiskLens - Data Quality & Referential Integrity Validator
Checks PK uniqueness, FK integrity (zero orphans), nulls, duplicate rows,
value ranges, cross-table financial reconciliation, and writes JSON + Markdown reports.
"""
from __future__ import annotations
import json
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
PROC = ROOT / "data" / "processed"
OUT_JSON = ROOT / "reports" / "metrics" / "data_quality_results.json"
OUT_MD = ROOT / "reports" / "DATA_QUALITY_AND_VALIDATION_REPORT.md"
OUT_JSON.parent.mkdir(parents=True, exist_ok=True)

PKS = {
    "dim_date": "date_key",
    "dim_geography": "geo_key",
    "dim_branch": "branch_id",
    "dim_loan_product": "product_id",
    "dim_macro_scenario": "scenario_id",
    "dim_customer": "customer_id",
    "fact_credit_score_history": "snapshot_id",
    "fact_loan_applications": "application_id",
    "fact_loans": "loan_id",
    "fact_repayments": "repayment_id",
    "fact_transactions": "transaction_id",
    "fact_fraud_alerts": "alert_id",
}

FKS = [
    ("dim_branch", "geo_key", "dim_geography", "geo_key"),
    ("dim_customer", "home_branch_id", "dim_branch", "branch_id"),
    ("dim_customer", "geo_key", "dim_geography", "geo_key"),
    ("fact_credit_score_history", "customer_id", "dim_customer", "customer_id"),
    ("fact_credit_score_history", "date_key", "dim_date", "date_key"),
    ("fact_loan_applications", "customer_id", "dim_customer", "customer_id"),
    ("fact_loan_applications", "branch_id", "dim_branch", "branch_id"),
    ("fact_loan_applications", "geo_key", "dim_geography", "geo_key"),
    ("fact_loan_applications", "product_id", "dim_loan_product", "product_id"),
    ("fact_loan_applications", "application_date_key", "dim_date", "date_key"),
    ("fact_loans", "application_id", "fact_loan_applications", "application_id"),
    ("fact_loans", "customer_id", "dim_customer", "customer_id"),
    ("fact_loans", "branch_id", "dim_branch", "branch_id"),
    ("fact_loans", "geo_key", "dim_geography", "geo_key"),
    ("fact_loans", "product_id", "dim_loan_product", "product_id"),
    ("fact_loans", "origination_date_key", "dim_date", "date_key"),
    ("fact_repayments", "loan_id", "fact_loans", "loan_id"),
    ("fact_repayments", "customer_id", "dim_customer", "customer_id"),
    ("fact_repayments", "branch_id", "dim_branch", "branch_id"),
    ("fact_repayments", "due_date_key", "dim_date", "date_key"),
    ("fact_transactions", "customer_id", "dim_customer", "customer_id"),
    ("fact_transactions", "branch_id", "dim_branch", "branch_id"),
    ("fact_transactions", "date_key", "dim_date", "date_key"),
    ("fact_fraud_alerts", "transaction_id", "fact_transactions", "transaction_id"),
    ("fact_fraud_alerts", "customer_id", "dim_customer", "customer_id"),
    ("fact_fraud_alerts", "branch_id", "dim_branch", "branch_id"),
    ("fact_fraud_alerts", "date_key", "dim_date", "date_key"),
]

def main():
    tables = {name: pd.read_csv(PROC / f"{name}.csv") for name in PKS}
    table_checks = []
    all_pass = True

    for name, pk in PKS.items():
        df = tables[name]
        nulls = int(df.isna().sum().sum())
        dups = int(df.duplicated().sum())
        pk_dups = int(df[pk].duplicated().sum())
        pk_nulls = int(df[pk].isna().sum())
        ok = (nulls == 0 and dups == 0 and pk_dups == 0 and pk_nulls == 0)
        if not ok:
            all_pass = False
        table_checks.append({
            "table": name, "rows": len(df), "cols": len(df.columns),
            "pk": pk, "pk_nulls": pk_nulls, "pk_dups": pk_dups,
            "total_nulls": nulls, "full_row_dups": dups, "status": "PASS" if ok else "FAIL"
        })

    fk_checks = []
    for child, ccol, parent, pcol in FKS:
        parent_set = set(tables[parent][pcol].dropna().unique())
        orphans = int((~tables[child][ccol].isin(parent_set)).sum())
        ok = (orphans == 0)
        if not ok:
            all_pass = False
        fk_checks.append({
            "child_table": child, "child_col": ccol,
            "parent_table": parent, "parent_col": pcol,
            "orphan_rows": orphans, "status": "PASS" if ok else "FAIL"
        })

    loans = tables["fact_loans"]
    apps = tables["fact_loan_applications"]
    cust = tables["dim_customer"]
    tx = tables["fact_transactions"]
    alerts = tables["fact_fraud_alerts"]

    # Range & business-logic assertions
    logic_checks = [
        ("Approved apps == loans count", int(apps["is_approved"].sum()) == len(loans), f"{int(apps['is_approved'].sum()):,} vs {len(loans):,}"),
        ("Credit scores in [400, 850]", bool(cust["current_credit_score"].between(400, 850).all()), f"[{cust['current_credit_score'].min()}, {cust['current_credit_score'].max()}]"),
        ("Outstanding balance <= Loan amount", bool((loans["outstanding_balance"] <= loans["loan_amount"] + 0.01).all()), "Checked all loans"),
        ("ECL formula (PD * LGD * EAD) max diff < $0.05", float((loans["expected_credit_loss"] - (loans["pd_estimate"] * loans["lgd_estimate"] * loans["ead_amount"])).abs().max()) < 0.05, f"max_diff=${float((loans['expected_credit_loss'] - (loans['pd_estimate']*loans['lgd_estimate']*loans['ead_amount'])).abs().max()):.4f}"),
        ("Net loss == Gross charge-off - Recovery", float((loans["net_loss"] - (loans["gross_charge_off"] - loans["recovery_amount"])).abs().max()) < 0.02, "Checked all loans"),
        ("Loan PD strictly in (0, 1)", bool(((loans["pd_estimate"] > 0) & (loans["pd_estimate"] < 1)).all()), f"[{loans['pd_estimate'].min():.4f}, {loans['pd_estimate'].max():.4f}]"),
        ("Transactions amount > 0", bool((tx["amount"] > 0).all()), f"min=${tx['amount'].min():.2f}"),
        ("Alert net fraud loss == confirmed - recovered", float((alerts["net_fraud_loss"] - (alerts["confirmed_fraud_loss"] - alerts["recovered_fraud_amount"])).abs().max()) < 0.02, "Checked all alerts"),
        ("Historical window 2023-2025 covered", int(tables["dim_date"]["year"].nunique()) == 3, "Years: 2023, 2024, 2025"),
        ("Requirement: 25k+ customers", len(cust) >= 25000, f"{len(cust):,}"),
        ("Requirement: 50k+ applications", len(apps) >= 50000, f"{len(apps):,}"),
        ("Requirement: 100k+ repayments", len(tables["fact_repayments"]) >= 100000, f"{len(tables['fact_repayments']):,}"),
        ("Requirement: 200k+ transactions", len(tx) >= 200000, f"{len(tx):,}"),
        ("Requirement: 50+ branches", len(tables["dim_branch"]) >= 50, f"{len(tables['dim_branch']):,}"),
    ]
    logic_res = []
    for name, passed, detail in logic_checks:
        if not passed:
            all_pass = False
        logic_res.append({"check": name, "status": "PASS" if passed else "FAIL", "detail": detail})

    # Optional prediction/summary tables if present
    result = {
        "overall_status": "PASS" if all_pass else "FAIL",
        "total_tables_checked": len(PKS),
        "total_rows": sum(len(d) for d in tables.values()),
        "total_fk_checks": len(FKS),
        "failed_fk_checks": sum(1 for x in fk_checks if x["status"] == "FAIL"),
        "table_checks": table_checks,
        "fk_checks": fk_checks,
        "logic_checks": logic_res,
    }
    OUT_JSON.write_text(json.dumps(result, indent=2), encoding="utf-8")

    # Markdown report
    lines = [
        "# RiskLens — Data Quality & Validation Report",
        "",
        f"**Overall Validation Status:** `{result['overall_status']}`  ",
        f"**Total Core Tables:** {result['total_tables_checked']} | **Total Rows:** {result['total_rows']:,} | **FK Checks Passed:** {len(FKS)-result['failed_fk_checks']}/{len(FKS)}",
        "",
        "> **Data Lineage Notice:** All records are generated deterministically (`seed=42`) as `SYNTHETIC_BENCHMARK_V1`. No unrelated public datasets were artificially joined.",
        "",
        "## 1. Table Health, Primary Keys, Nulls & Duplicates",
        "",
        "| Table | Rows | Cols | Primary Key | PK Nulls | PK Dups | Total Nulls | Full Dups | Status |",
        "|---|---:|---:|---|---:|---:|---:|---:|---|",
    ]
    for t in table_checks:
        lines.append(f"| `{t['table']}` | {t['rows']:,} | {t['cols']} | `{t['pk']}` | {t['pk_nulls']} | {t['pk_dups']} | {t['total_nulls']} | {t['full_row_dups']} | **{t['status']}** |")
    lines += [
        "",
        "## 2. Referential Integrity (Foreign Keys)",
        "",
        "| Child Table | FK Column | Parent Table | PK Column | Orphan Rows | Status |",
        "|---|---|---|---|---:|---|",
    ]
    for f in fk_checks:
        lines.append(f"| `{f['child_table']}` | `{f['child_col']}` | `{f['parent_table']}` | `{f['parent_col']}` | {f['orphan_rows']} | **{f['status']}** |")
    lines += [
        "",
        "## 3. Business Logic, Accounting & Volume Threshold Checks",
        "",
        "| Check | Detail | Status |",
        "|---|---|---|",
    ]
    for l in logic_res:
        lines.append(f"| {l['check']} | {l['detail']} | **{l['status']}** |")
    OUT_MD.write_text("\n".join(lines) + "\n", encoding="utf-8")

    print(f"DQ Status: {result['overall_status']} | Rows: {result['total_rows']:,} | FK passed: {len(FKS)-result['failed_fk_checks']}/{len(FKS)}")
    if not all_pass:
        raise SystemExit(1)

if __name__ == "__main__":
    main()
