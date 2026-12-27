# RiskLens — Complete Data Dictionary

**Total Documented Columns:** 213 across 12 core tables.

## `dim_date` (1,096 rows)
Calendar date dimension (2023-2025) for Time Intelligence.

| Column | Type | Role | Nulls | Distinct | Sample |
|---|---|---|---:|---:|---|
| `full_date` | `str` | Attribute/Metric | 0 | 1,096 | `2023-01-01` |
| `date_key` | `int64` | FK | 0 | 1,096 | `20230101` |
| `year` | `int32` | Attribute/Metric | 0 | 3 | `2023` |
| `quarter` | `int32` | Attribute/Metric | 0 | 4 | `1` |
| `quarter_label` | `str` | Attribute/Metric | 0 | 12 | `Q1 2023` |
| `year_quarter_sort` | `int32` | Attribute/Metric | 0 | 12 | `20231` |
| `month_num` | `int32` | Attribute/Metric | 0 | 12 | `1` |
| `month_name` | `str` | Attribute/Metric | 0 | 12 | `January` |
| `month_short` | `str` | Attribute/Metric | 0 | 12 | `Jan` |
| `year_month` | `str` | Attribute/Metric | 0 | 36 | `2023-01` |
| `month_year_label` | `str` | Attribute/Metric | 0 | 36 | `Jan 2023` |
| `year_month_sort` | `int32` | Attribute/Metric | 0 | 36 | `202301` |
| `week_of_year` | `int64` | Attribute/Metric | 0 | 52 | `52` |
| `day_of_month` | `int32` | Attribute/Metric | 0 | 31 | `1` |
| `day_of_week_num` | `int32` | Attribute/Metric | 0 | 7 | `7` |
| `day_of_week_name` | `str` | Attribute/Metric | 0 | 7 | `Sunday` |
| `is_weekend` | `int64` | Attribute/Metric | 0 | 2 | `1` |
| `is_month_end` | `int64` | Attribute/Metric | 0 | 2 | `0` |
| `is_quarter_end` | `int64` | Attribute/Metric | 0 | 2 | `0` |
| `fiscal_year` | `int32` | Attribute/Metric | 0 | 3 | `2023` |
| `fiscal_quarter` | `str` | Attribute/Metric | 0 | 12 | `FY2023-Q1` |

## `dim_geography` (60 rows)
60 US metro markets across 6 regions with lat/lon & macro risk index.

| Column | Type | Role | Nulls | Distinct | Sample |
|---|---|---|---:|---:|---|
| `geo_key` | `int64` | PK | 0 | 60 | `1` |
| `city` | `str` | Attribute/Metric | 0 | 59 | `New York` |
| `state` | `str` | Attribute/Metric | 0 | 36 | `NY` |
| `country` | `str` | Attribute/Metric | 0 | 1 | `United States` |
| `region` | `str` | Attribute/Metric | 0 | 6 | `Northeast` |
| `latitude` | `float64` | Attribute/Metric | 0 | 60 | `40.7128` |
| `longitude` | `float64` | Attribute/Metric | 0 | 60 | `-74.006` |
| `population_tier` | `str` | Attribute/Metric | 0 | 3 | `Metro-Tier 1` |
| `median_household_income` | `int64` | Attribute/Metric | 0 | 36 | `92000` |
| `unemployment_rate_pct` | `float64` | Attribute/Metric | 0 | 26 | `4.1` |
| `region_risk_index` | `float64` | Attribute/Metric | 0 | 32 | `0.96` |

## `dim_branch` (60 rows)
60 bank branches with tier, staff, digital adoption & operating cost.

| Column | Type | Role | Nulls | Distinct | Sample |
|---|---|---|---:|---:|---|
| `branch_id` | `str` | PK | 0 | 60 | `BR-001` |
| `branch_name` | `str` | Attribute/Metric | 0 | 60 | `New York Regional Hub Branch` |
| `geo_key` | `int64` | FK | 0 | 60 | `1` |
| `region` | `str` | Attribute/Metric | 0 | 6 | `Northeast` |
| `state` | `str` | Attribute/Metric | 0 | 36 | `NY` |
| `city` | `str` | Attribute/Metric | 0 | 59 | `New York` |
| `branch_tier` | `str` | Attribute/Metric | 0 | 5 | `Regional Hub` |
| `opening_year` | `int64` | Attribute/Metric | 0 | 21 | `2000` |
| `staff_count` | `int64` | Attribute/Metric | 0 | 33 | `51` |
| `digital_adoption_pct` | `float64` | Attribute/Metric | 0 | 57 | `88.3` |
| `annual_operating_cost` | `int64` | Attribute/Metric | 0 | 60 | `2589981` |
| `branch_manager` | `str` | Attribute/Metric | 0 | 20 | `Elena Vance` |
| `branch_status` | `str` | Attribute/Metric | 0 | 1 | `Active` |

## `dim_loan_product` (6 rows)
6 banking loan products with APR bands, collateral flag & base LGD.

| Column | Type | Role | Nulls | Distinct | Sample |
|---|---|---|---:|---:|---|
| `product_id` | `str` | PK | 0 | 6 | `PRD-MTG` |
| `product_name` | `str` | Attribute/Metric | 0 | 6 | `Mortgage` |
| `product_category` | `str` | Attribute/Metric | 0 | 4 | `Secured` |
| `min_apr` | `float64` | Attribute/Metric | 0 | 6 | `0.056` |
| `max_apr` | `float64` | Attribute/Metric | 0 | 6 | `0.078` |
| `min_amount` | `int64` | Attribute/Metric | 0 | 6 | `120000` |
| `max_amount` | `int64` | Attribute/Metric | 0 | 6 | `750000` |
| `max_term_months` | `int64` | Attribute/Metric | 0 | 5 | `360` |
| `is_collateralized` | `int64` | Attribute/Metric | 0 | 2 | `1` |
| `base_lgd` | `float64` | Attribute/Metric | 0 | 6 | `0.24` |
| `servicing_cost_bps` | `int64` | Attribute/Metric | 0 | 6 | `55` |
| `risk_weight_factor` | `float64` | Attribute/Metric | 0 | 3 | `0.5` |

## `dim_macro_scenario` (5 rows)
5 macroeconomic stress-testing scenarios.

| Column | Type | Role | Nulls | Distinct | Sample |
|---|---|---|---:|---:|---|
| `scenario_id` | `str` | PK | 0 | 5 | `SCN-BASE` |
| `scenario_name` | `str` | Attribute/Metric | 0 | 5 | `Base Case` |
| `pd_multiplier` | `float64` | Attribute/Metric | 0 | 5 | `1.0` |
| `lgd_delta` | `float64` | Attribute/Metric | 0 | 5 | `0.0` |
| `rate_shock_bps` | `int64` | Attribute/Metric | 0 | 5 | `0` |
| `unemployment_delta_pp` | `float64` | Attribute/Metric | 0 | 5 | `0.0` |
| `recovery_multiplier` | `float64` | Attribute/Metric | 0 | 5 | `1.0` |
| `fraud_multiplier` | `float64` | Attribute/Metric | 0 | 5 | `1.0` |
| `description` | `str` | Attribute/Metric | 0 | 5 | `Stable baseline macro trajectory.` |

## `dim_customer` (28,000 rows)
28,000 synthetic banking customers (SYNTHETIC_BENCHMARK_V1).

| Column | Type | Role | Nulls | Distinct | Sample |
|---|---|---|---:|---:|---|
| `customer_id` | `str` | PK | 0 | 28,000 | `CUST-000001` |
| `home_branch_id` | `str` | FK | 0 | 60 | `BR-043` |
| `geo_key` | `int64` | FK | 0 | 60 | `43` |
| `age` | `int64` | Attribute/Metric | 0 | 56 | `49` |
| `age_band` | `str` | Attribute/Metric | 0 | 5 | `40-49` |
| `gender` | `str` | Attribute/Metric | 0 | 3 | `Male` |
| `education_level` | `str` | Attribute/Metric | 0 | 5 | `Associate` |
| `employment_status` | `str` | Attribute/Metric | 0 | 6 | `Salaried` |
| `employment_years` | `float64` | Attribute/Metric | 0 | 353 | `10.3` |
| `annual_income` | `float64` | Attribute/Metric | 0 | 2,267 | `57300.0` |
| `income_tier` | `str` | Attribute/Metric | 0 | 4 | `Middle ($55k-$94k)` |
| `housing_status` | `str` | Attribute/Metric | 0 | 4 | `Own Free & Clear` |
| `marital_status` | `str` | Attribute/Metric | 0 | 4 | `Married` |
| `dependents` | `int64` | Attribute/Metric | 0 | 6 | `1` |
| `customer_segment` | `str` | Attribute/Metric | 0 | 5 | `Core Retail` |
| `acquisition_channel` | `str` | Attribute/Metric | 0 | 5 | `Web Portal` |
| `tenure_months` | `int64` | Attribute/Metric | 0 | 95 | `77` |
| `initial_credit_score` | `int64` | Attribute/Metric | 0 | 371 | `714` |
| `current_credit_score` | `int64` | Attribute/Metric | 0 | 386 | `727` |
| `credit_score_band` | `str` | Attribute/Metric | 0 | 5 | `Prime (700-759)` |
| `existing_monthly_debt` | `float64` | Attribute/Metric | 0 | 26,551 | `1435.97` |
| `account_balance` | `float64` | Attribute/Metric | 0 | 27,924 | `23660.72` |
| `is_digital_user` | `int64` | Attribute/Metric | 0 | 2 | `1` |
| `onboarding_date` | `str` | Attribute/Metric | 0 | 2,835 | `2019-08-12` |
| `data_origin` | `str` | Attribute/Metric | 0 | 1 | `SYNTHETIC_BENCHMARK_V1` |

## `fact_credit_score_history` (84,000 rows)
84,000 annual credit score snapshots (2023-2025) for risk migration.

| Column | Type | Role | Nulls | Distinct | Sample |
|---|---|---|---:|---:|---|
| `snapshot_id` | `str` | PK | 0 | 84,000 | `CS-2023-000001` |
| `customer_id` | `str` | FK | 0 | 28,000 | `CUST-000001` |
| `date_key` | `int64` | FK | 0 | 3 | `20231231` |
| `snapshot_year` | `int64` | Attribute/Metric | 0 | 3 | `2023` |
| `credit_score` | `int64` | Attribute/Metric | 0 | 404 | `714` |
| `prior_credit_score` | `int64` | Attribute/Metric | 0 | 396 | `714` |
| `score_change` | `int64` | Attribute/Metric | 0 | 251 | `0` |
| `credit_score_band` | `str` | Attribute/Metric | 0 | 5 | `Prime (700-759)` |
| `prior_risk_tier` | `str` | Attribute/Metric | 0 | 4 | `Moderate Risk` |
| `current_risk_tier` | `str` | Attribute/Metric | 0 | 4 | `Moderate Risk` |
| `migration_direction` | `str` | Attribute/Metric | 0 | 3 | `Stable` |

## `fact_loan_applications` (55,000 rows)
55,000 loan applications (2023-2025) with underwriting outcomes.

| Column | Type | Role | Nulls | Distinct | Sample |
|---|---|---|---:|---:|---|
| `application_id` | `str` | PK | 0 | 55,000 | `APP-000001` |
| `customer_id` | `str` | FK | 0 | 24,097 | `CUST-015986` |
| `branch_id` | `str` | FK | 0 | 60 | `BR-036` |
| `geo_key` | `int64` | FK | 0 | 60 | `36` |
| `product_id` | `str` | FK | 0 | 6 | `PRD-SMB` |
| `application_date_key` | `int64` | FK | 0 | 1,096 | `20230216` |
| `application_date` | `str` | Attribute/Metric | 0 | 1,096 | `2023-02-16` |
| `channel` | `str` | Attribute/Metric | 0 | 4 | `Online Web` |
| `requested_amount` | `float64` | Attribute/Metric | 0 | 5,105 | `128000.0` |
| `approved_amount` | `float64` | Attribute/Metric | 0 | 4,696 | `110600.0` |
| `credit_score_at_app` | `int64` | Attribute/Metric | 0 | 406 | `667` |
| `dti_ratio` | `float64` | Attribute/Metric | 0 | 7,388 | `0.589` |
| `ltv_ratio` | `float64` | Attribute/Metric | 0 | 6,718 | `0.5701` |
| `interest_rate_offered` | `float64` | Attribute/Metric | 0 | 1,986 | `0.1256` |
| `term_months` | `int64` | Attribute/Metric | 0 | 11 | `60` |
| `underwriting_tier` | `str` | Attribute/Metric | 0 | 4 | `Tier 3 - Manual Review` |
| `decision` | `str` | Attribute/Metric | 0 | 2 | `Approved` |
| `is_approved` | `int64` | Attribute/Metric | 0 | 2 | `1` |
| `rejection_reason` | `str` | Attribute/Metric | 0 | 6 | `Not Applicable` |

## `fact_loans` (47,036 rows)
Approved loans with PD, LGD, EAD, ECL, DPD, recovery & risk-adjusted profit.

| Column | Type | Role | Nulls | Distinct | Sample |
|---|---|---|---:|---:|---|
| `loan_id` | `str` | PK | 0 | 47,036 | `LN-000001` |
| `application_id` | `str` | FK | 0 | 47,036 | `APP-000001` |
| `customer_id` | `str` | FK | 0 | 21,947 | `CUST-015986` |
| `branch_id` | `str` | FK | 0 | 60 | `BR-036` |
| `geo_key` | `int64` | FK | 0 | 60 | `36` |
| `product_id` | `str` | FK | 0 | 6 | `PRD-SMB` |
| `origination_date_key` | `int64` | FK | 0 | 1,094 | `20230226` |
| `origination_date` | `str` | Attribute/Metric | 0 | 1,094 | `2023-02-26` |
| `maturity_date` | `str` | Attribute/Metric | 0 | 6,862 | `2028-02-26` |
| `vintage_year` | `int32` | Attribute/Metric | 0 | 3 | `2023` |
| `vintage_quarter` | `str` | Attribute/Metric | 0 | 12 | `Q1 2023` |
| `months_on_book` | `int64` | Attribute/Metric | 0 | 36 | `34` |
| `loan_amount` | `float64` | Attribute/Metric | 0 | 4,695 | `110600.0` |
| `collateral_value` | `float64` | Attribute/Metric | 0 | 23,719 | `224522.01` |
| `interest_rate` | `float64` | Attribute/Metric | 0 | 1,854 | `0.1256` |
| `term_months` | `int64` | Attribute/Metric | 0 | 11 | `60` |
| `credit_score_at_orig` | `int64` | Attribute/Metric | 0 | 324 | `667` |
| `dti_ratio` | `float64` | Attribute/Metric | 0 | 5,931 | `0.589` |
| `ltv_ratio` | `float64` | Attribute/Metric | 0 | 6,326 | `0.5701` |
| `principal_paid` | `float64` | Attribute/Metric | 0 | 40,041 | `53712.52` |
| `outstanding_balance` | `float64` | Attribute/Metric | 0 | 39,206 | `56887.48` |
| `interest_paid` | `float64` | Attribute/Metric | 0 | 45,867 | `28609.54` |
| `servicing_cost` | `float64` | Attribute/Metric | 0 | 35,532 | `2254.1` |
| `days_past_due` | `int64` | Attribute/Metric | 0 | 270 | `0` |
| `delinquency_bucket` | `str` | Attribute/Metric | 0 | 6 | `Current (0 DPD)` |
| `loan_status` | `str` | Attribute/Metric | 0 | 6 | `Current` |
| `is_npl` | `int64` | Attribute/Metric | 0 | 2 | `0` |
| `is_default` | `int64` | Attribute/Metric | 0 | 2 | `0` |
| `is_paid_off` | `int64` | Attribute/Metric | 0 | 2 | `0` |
| `pd_estimate` | `float64` | Attribute/Metric | 0 | 16,766 | `0.22477` |
| `lgd_estimate` | `float64` | Attribute/Metric | 0 | 7,130 | `0.4185` |
| `ead_amount` | `float64` | Attribute/Metric | 0 | 39,201 | `56887.48` |
| `expected_credit_loss` | `float64` | Attribute/Metric | 0 | 35,561 | `5351.19` |
| `gross_charge_off` | `float64` | Attribute/Metric | 0 | 3,239 | `0.0` |
| `recovery_amount` | `float64` | Attribute/Metric | 0 | 3,237 | `0.0` |
| `net_loss` | `float64` | Attribute/Metric | 0 | 3,233 | `0.0` |
| `risk_adjusted_profit` | `float64` | Attribute/Metric | 0 | 45,891 | `23679.84` |
| `risk_tier` | `str` | Attribute/Metric | 0 | 5 | `High Risk` |

## `fact_repayments` (220,052 rows)
Scheduled/actual loan repayments linked to loans & customers.

| Column | Type | Role | Nulls | Distinct | Sample |
|---|---|---|---:|---:|---|
| `repayment_id` | `str` | PK | 0 | 220,052 | `REP-0000001` |
| `loan_id` | `str` | FK | 0 | 47,036 | `LN-000001` |
| `customer_id` | `str` | FK | 0 | 21,947 | `CUST-015986` |
| `branch_id` | `str` | FK | 0 | 60 | `BR-036` |
| `installment_number` | `int64` | Attribute/Metric | 0 | 5 | `1` |
| `due_date_key` | `int64` | FK | 0 | 884 | `20230924` |
| `due_date` | `str` | Attribute/Metric | 0 | 884 | `2023-09-24` |
| `payment_date` | `str` | Attribute/Metric | 0 | 1,034 | `2023-09-24` |
| `scheduled_amount` | `float64` | Attribute/Metric | 0 | 41,566 | `2491.65` |
| `principal_component` | `float64` | Attribute/Metric | 0 | 108,654 | `1245.83` |
| `interest_component` | `float64` | Attribute/Metric | 0 | 86,934 | `1245.82` |
| `amount_paid` | `float64` | Attribute/Metric | 0 | 55,576 | `2491.65` |
| `late_fee` | `float64` | Attribute/Metric | 0 | 5,752 | `0.0` |
| `days_past_due` | `int64` | Attribute/Metric | 0 | 270 | `0` |
| `payment_status` | `str` | Attribute/Metric | 0 | 5 | `On-Time` |
| `payment_method` | `str` | Attribute/Metric | 0 | 5 | `Auto-Debit ACH` |
| `is_late` | `int64` | Attribute/Metric | 0 | 2 | `0` |
| `is_missed` | `int64` | Attribute/Metric | 0 | 2 | `0` |
| `is_recovery_event` | `int64` | Attribute/Metric | 0 | 2 | `0` |

## `fact_transactions` (220,000 rows)
220,000 banking transactions with PaySim-inspired fraud anomalies.

| Column | Type | Role | Nulls | Distinct | Sample |
|---|---|---|---:|---:|---|
| `transaction_id` | `str` | PK | 0 | 220,000 | `TX-0000001` |
| `customer_id` | `str` | FK | 0 | 27,990 | `CUST-009622` |
| `branch_id` | `str` | FK | 0 | 60 | `BR-014` |
| `date_key` | `int64` | FK | 0 | 1,096 | `20240905` |
| `transaction_date` | `str` | Attribute/Metric | 0 | 1,096 | `2024-09-05` |
| `transaction_timestamp` | `str` | Attribute/Metric | 0 | 219,636 | `2024-09-05 13:53:39` |
| `transaction_hour` | `int64` | Attribute/Metric | 0 | 24 | `13` |
| `transaction_type` | `str` | Attribute/Metric | 0 | 7 | `Transfer` |
| `channel` | `str` | Attribute/Metric | 0 | 6 | `Branch` |
| `merchant_category` | `str` | Attribute/Metric | 0 | 9 | `Banking/Internal` |
| `amount` | `float64` | Attribute/Metric | 0 | 91,407 | `146.25` |
| `balance_before` | `float64` | Attribute/Metric | 0 | 214,401 | `32080.46` |
| `balance_after` | `float64` | Attribute/Metric | 0 | 213,854 | `31934.21` |
| `is_international` | `int64` | Attribute/Metric | 0 | 2 | `0` |
| `is_new_device` | `int64` | Attribute/Metric | 0 | 2 | `0` |
| `geo_distance_km` | `float64` | Attribute/Metric | 0 | 19,224 | `1050.1` |
| `velocity_24h` | `int64` | Attribute/Metric | 0 | 17 | `1` |
| `amount_vs_avg_ratio` | `float64` | Attribute/Metric | 0 | 3,109 | `0.9` |
| `is_fraud` | `int64` | Attribute/Metric | 0 | 2 | `0` |
| `fraud_typology` | `str` | Attribute/Metric | 0 | 6 | `Legitimate` |

## `fact_fraud_alerts` (8,038 rows)
Rule-engine fraud alerts with TP/FP outcomes, losses & recoveries.

| Column | Type | Role | Nulls | Distinct | Sample |
|---|---|---|---:|---:|---|
| `alert_id` | `str` | PK | 0 | 8,038 | `ALT-000001` |
| `transaction_id` | `str` | FK | 0 | 8,038 | `TX-0000050` |
| `customer_id` | `str` | FK | 0 | 7,005 | `CUST-021443` |
| `branch_id` | `str` | FK | 0 | 60 | `BR-011` |
| `date_key` | `int64` | FK | 0 | 1,095 | `20230225` |
| `alert_date` | `str` | Attribute/Metric | 0 | 1,095 | `2023-02-25` |
| `rule_risk_score` | `float64` | Attribute/Metric | 0 | 835 | `69.0` |
| `severity` | `str` | Attribute/Metric | 0 | 3 | `High` |
| `alert_reason` | `str` | Attribute/Metric | 0 | 4 | `Cross-Border / Geo Jump` |
| `alert_status` | `str` | Attribute/Metric | 0 | 3 | `Confirmed Fraud` |
| `is_confirmed_fraud` | `int64` | Attribute/Metric | 0 | 2 | `1` |
| `confirmed_fraud_loss` | `float64` | Attribute/Metric | 0 | 2,837 | `6064.12` |
| `recovered_fraud_amount` | `float64` | Attribute/Metric | 0 | 2,813 | `1232.37` |
| `net_fraud_loss` | `float64` | Attribute/Metric | 0 | 2,835 | `4831.75` |
| `resolution_hours` | `float64` | Attribute/Metric | 0 | 476 | `24.6` |
