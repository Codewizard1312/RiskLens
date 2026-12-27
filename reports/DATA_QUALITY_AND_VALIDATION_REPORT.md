# RiskLens — Data Quality & Validation Report

**Overall Validation Status:** `PASS`  
**Total Core Tables:** 12 | **Total Rows:** 663,353 | **FK Checks Passed:** 27/27

> **Data Lineage Notice:** All records are generated deterministically (`seed=42`) as `SYNTHETIC_BENCHMARK_V1`. No unrelated public datasets were artificially joined.

## 1. Table Health, Primary Keys, Nulls & Duplicates

| Table | Rows | Cols | Primary Key | PK Nulls | PK Dups | Total Nulls | Full Dups | Status |
|---|---:|---:|---|---:|---:|---:|---:|---|
| `dim_date` | 1,096 | 21 | `date_key` | 0 | 0 | 0 | 0 | **PASS** |
| `dim_geography` | 60 | 11 | `geo_key` | 0 | 0 | 0 | 0 | **PASS** |
| `dim_branch` | 60 | 13 | `branch_id` | 0 | 0 | 0 | 0 | **PASS** |
| `dim_loan_product` | 6 | 12 | `product_id` | 0 | 0 | 0 | 0 | **PASS** |
| `dim_macro_scenario` | 5 | 9 | `scenario_id` | 0 | 0 | 0 | 0 | **PASS** |
| `dim_customer` | 28,000 | 25 | `customer_id` | 0 | 0 | 0 | 0 | **PASS** |
| `fact_credit_score_history` | 84,000 | 11 | `snapshot_id` | 0 | 0 | 0 | 0 | **PASS** |
| `fact_loan_applications` | 55,000 | 19 | `application_id` | 0 | 0 | 0 | 0 | **PASS** |
| `fact_loans` | 47,036 | 38 | `loan_id` | 0 | 0 | 0 | 0 | **PASS** |
| `fact_repayments` | 220,052 | 19 | `repayment_id` | 0 | 0 | 0 | 0 | **PASS** |
| `fact_transactions` | 220,000 | 20 | `transaction_id` | 0 | 0 | 0 | 0 | **PASS** |
| `fact_fraud_alerts` | 8,038 | 15 | `alert_id` | 0 | 0 | 0 | 0 | **PASS** |

## 2. Referential Integrity (Foreign Keys)

| Child Table | FK Column | Parent Table | PK Column | Orphan Rows | Status |
|---|---|---|---|---:|---|
| `dim_branch` | `geo_key` | `dim_geography` | `geo_key` | 0 | **PASS** |
| `dim_customer` | `home_branch_id` | `dim_branch` | `branch_id` | 0 | **PASS** |
| `dim_customer` | `geo_key` | `dim_geography` | `geo_key` | 0 | **PASS** |
| `fact_credit_score_history` | `customer_id` | `dim_customer` | `customer_id` | 0 | **PASS** |
| `fact_credit_score_history` | `date_key` | `dim_date` | `date_key` | 0 | **PASS** |
| `fact_loan_applications` | `customer_id` | `dim_customer` | `customer_id` | 0 | **PASS** |
| `fact_loan_applications` | `branch_id` | `dim_branch` | `branch_id` | 0 | **PASS** |
| `fact_loan_applications` | `geo_key` | `dim_geography` | `geo_key` | 0 | **PASS** |
| `fact_loan_applications` | `product_id` | `dim_loan_product` | `product_id` | 0 | **PASS** |
| `fact_loan_applications` | `application_date_key` | `dim_date` | `date_key` | 0 | **PASS** |
| `fact_loans` | `application_id` | `fact_loan_applications` | `application_id` | 0 | **PASS** |
| `fact_loans` | `customer_id` | `dim_customer` | `customer_id` | 0 | **PASS** |
| `fact_loans` | `branch_id` | `dim_branch` | `branch_id` | 0 | **PASS** |
| `fact_loans` | `geo_key` | `dim_geography` | `geo_key` | 0 | **PASS** |
| `fact_loans` | `product_id` | `dim_loan_product` | `product_id` | 0 | **PASS** |
| `fact_loans` | `origination_date_key` | `dim_date` | `date_key` | 0 | **PASS** |
| `fact_repayments` | `loan_id` | `fact_loans` | `loan_id` | 0 | **PASS** |
| `fact_repayments` | `customer_id` | `dim_customer` | `customer_id` | 0 | **PASS** |
| `fact_repayments` | `branch_id` | `dim_branch` | `branch_id` | 0 | **PASS** |
| `fact_repayments` | `due_date_key` | `dim_date` | `date_key` | 0 | **PASS** |
| `fact_transactions` | `customer_id` | `dim_customer` | `customer_id` | 0 | **PASS** |
| `fact_transactions` | `branch_id` | `dim_branch` | `branch_id` | 0 | **PASS** |
| `fact_transactions` | `date_key` | `dim_date` | `date_key` | 0 | **PASS** |
| `fact_fraud_alerts` | `transaction_id` | `fact_transactions` | `transaction_id` | 0 | **PASS** |
| `fact_fraud_alerts` | `customer_id` | `dim_customer` | `customer_id` | 0 | **PASS** |
| `fact_fraud_alerts` | `branch_id` | `dim_branch` | `branch_id` | 0 | **PASS** |
| `fact_fraud_alerts` | `date_key` | `dim_date` | `date_key` | 0 | **PASS** |

## 3. Business Logic, Accounting & Volume Threshold Checks

| Check | Detail | Status |
|---|---|---|
| Approved apps == loans count | 47,036 vs 47,036 | **PASS** |
| Credit scores in [400, 850] | [430, 850] | **PASS** |
| Outstanding balance <= Loan amount | Checked all loans | **PASS** |
| ECL formula (PD * LGD * EAD) max diff < $0.05 | max_diff=$0.0050 | **PASS** |
| Net loss == Gross charge-off - Recovery | Checked all loans | **PASS** |
| Loan PD strictly in (0, 1) | [0.0040, 0.6484] | **PASS** |
| Transactions amount > 0 | min=$8.00 | **PASS** |
| Alert net fraud loss == confirmed - recovered | Checked all alerts | **PASS** |
| Historical window 2023-2025 covered | Years: 2023, 2024, 2025 | **PASS** |
| Requirement: 25k+ customers | 28,000 | **PASS** |
| Requirement: 50k+ applications | 55,000 | **PASS** |
| Requirement: 100k+ repayments | 220,052 | **PASS** |
| Requirement: 200k+ transactions | 220,000 | **PASS** |
| Requirement: 50+ branches | 60 | **PASS** |
