# RiskLens — DAX Measures Documentation (66 Enterprise Measures)

All measures reside inside the dedicated `_Measures` table in `RiskLens.SemanticModel/definition/tables/_Measures.tmdl`.

| Folder | Measure | DAX Formula | Description |
|---|---|---|---|
| 01 Portfolio & Volume | `Total Loans` | `COUNTROWS('fact_loans')` | Total booked/originated loans. |
| 01 Portfolio & Volume | `Active Loans` | `CALCULATE(COUNTROWS('fact_loans'), 'fact_loans'[is_paid_off] = 0)` | Loans not yet paid off. |
| 01 Portfolio & Volume | `Total Customers` | `DISTINCTCOUNT('dim_customer'[customer_id])` | Total distinct bank customers. |
| 01 Portfolio & Volume | `Total Portfolio Value` | `SUM('fact_loans'[loan_amount])` | Total originated loan principal. |
| 01 Portfolio & Volume | `Total Outstanding Balance` | `SUM('fact_loans'[outstanding_balance])` | Current remaining principal balance. |
| 01 Portfolio & Volume | `Total Interest Income` | `SUM('fact_loans'[interest_paid])` | Cumulative interest earned on loans. |
| 01 Portfolio & Volume | `Total Servicing Cost` | `SUM('fact_loans'[servicing_cost])` | Cumulative loan servicing cost. |
| 01 Portfolio & Volume | `Total Risk-Adjusted Profit` | `SUM('fact_loans'[risk_adjusted_profit])` | Interest - Servicing - Net Loss - 50% ECL provision. |
| 01 Portfolio & Volume | `Average Loan Size` | `DIVIDE([Total Portfolio Value], [Total Loans], 0)` | Mean originated loan amount. |
| 01 Portfolio & Volume | `Weighted Avg APR` | `DIVIDE(SUMX('fact_loans', 'fact_loans'[loan_amount] * 'fact_loans'[interest_rate]), [Total Portfolio Value], 0)` | Balance-weighted average interest rate. |
| 01 Portfolio & Volume | `RAROC Proxy %` | `DIVIDE([Total Risk-Adjusted Profit], [Total Portfolio Value], 0)` | Risk-adjusted profit over originated volume. |
| 02 Underwriting | `Total Applications` | `COUNTROWS('fact_loan_applications')` | Total submitted loan applications. |
| 02 Underwriting | `Approved Applications` | `CALCULATE(COUNTROWS('fact_loan_applications'), 'fact_loan_applications'[is_approved] = 1)` | Approved loan applications. |
| 02 Underwriting | `Rejected Applications` | `CALCULATE(COUNTROWS('fact_loan_applications'), 'fact_loan_applications'[is_approved] = 0)` | Rejected loan applications. |
| 02 Underwriting | `Approval Rate %` | `DIVIDE([Approved Applications], [Total Applications], 0)` | Share of applications approved. |
| 02 Underwriting | `Rejection Rate %` | `DIVIDE([Rejected Applications], [Total Applications], 0)` | Share of applications rejected. |
| 03 Credit Risk & ECL | `Defaulted Loans` | `CALCULATE(COUNTROWS('fact_loans'), 'fact_loans'[is_default] = 1)` | Count of defaulted loans. |
| 03 Credit Risk & ECL | `Loan Default Rate %` | `DIVIDE([Defaulted Loans], [Total Loans], 0)` | Default count divided by total loans. |
| 03 Credit Risk & ECL | `NPL Balance` | `CALCULATE(SUM('fact_loans'[outstanding_balance]), 'fact_loans'[is_npl] = 1)` | Outstanding balance 90+ DPD or defaulted. |
| 03 Credit Risk & ECL | `NPL Ratio (Balance) %` | `DIVIDE([NPL Balance], [Total Outstanding Balance], 0)` | Regulatory Non-Performing Loan ratio. |
| 03 Credit Risk & ECL | `NPL Ratio (Count) %` | `DIVIDE(CALCULATE(COUNTROWS('fact_loans'), 'fact_loans'[is_npl] = 1), [Total Loans], 0)` | Share of loans classified as NPL. |
| 03 Credit Risk & ECL | `Avg Credit Score` | `AVERAGE('fact_loans'[credit_score_at_orig])` | Mean credit score at loan origination. |
| 03 Credit Risk & ECL | `Avg DTI Ratio %` | `AVERAGE('fact_loans'[dti_ratio])` | Average Debt-to-Income ratio. |
| 03 Credit Risk & ECL | `Avg LTV (Collateralized) %` | `CALCULATE(AVERAGE('fact_loans'[ltv_ratio]), 'fact_loans'[ltv_ratio] > 0)` | Average Loan-to-Value for secured loans. |
| 03 Credit Risk & ECL | `Avg PD %` | `AVERAGE('fact_loans'[pd_estimate])` | Mean Probability of Default. |
| 03 Credit Risk & ECL | `Avg LGD %` | `AVERAGE('fact_loans'[lgd_estimate])` | Mean Loss Given Default. |
| 03 Credit Risk & ECL | `Total EAD` | `SUM('fact_loans'[ead_amount])` | Total Exposure at Default. |
| 03 Credit Risk & ECL | `Expected Credit Loss (ECL)` | `SUM('fact_loans'[expected_credit_loss])` | Baseline IFRS 9 ECL = SUM(PD * LGD * EAD). |
| 03 Credit Risk & ECL | `Gross Charge-Offs` | `SUM('fact_loans'[gross_charge_off])` | Total gross charge-off amount. |
| 03 Credit Risk & ECL | `Total Net Credit Loss` | `SUM('fact_loans'[net_loss])` | Gross charge-offs minus recoveries. |
| 03 Credit Risk & ECL | `ECL Coverage Ratio %` | `DIVIDE([Expected Credit Loss (ECL)], [Total Outstanding Balance], 0)` | Allowance coverage relative to balance. |
| 03 Credit Risk & ECL | `Portfolio Share % (All Selected)` | `DIVIDE([Total Outstanding Balance], CALCULATE([Total Outstanding Balance], ALLSELECTED('fact_loans')), 0)` | Share of visible filtered portfolio (ALLSELECTED). |
| 04 Delinquency & Recovery | `PAR 30+ Balance` | `CALCULATE(SUM('fact_loans'[outstanding_balance]), FILTER('fact_loans', 'fact_loans'[days_past_due] >= 30 && 'fact_loans'[is_paid_off] = 0))` | Portfolio at Risk >= 30 DPD. |
| 04 Delinquency & Recovery | `PAR 30+ Ratio %` | `DIVIDE([PAR 30+ Balance], [Total Outstanding Balance], 0)` | PAR 30+ divided by outstanding balance. |
| 04 Delinquency & Recovery | `Delinquency Rate 30+ (Count) %` | `DIVIDE(CALCULATE(COUNTROWS('fact_loans'), 'fact_loans'[days_past_due] >= 30, 'fact_loans'[is_paid_off] = 0), [Active Loans], 0)` | Active loans 30+ DPD divided by active loans. |
| 04 Delinquency & Recovery | `PAR 90+ Balance` | `CALCULATE(SUM('fact_loans'[outstanding_balance]), 'fact_loans'[days_past_due] >= 90, 'fact_loans'[is_paid_off] = 0)` | Severe delinquency 90+ DPD. |
| 04 Delinquency & Recovery | `Total Recoveries` | `SUM('fact_loans'[recovery_amount])` | Total cash recovered on defaulted loans. |
| 04 Delinquency & Recovery | `Loan Recovery Rate %` | `DIVIDE([Total Recoveries], [Gross Charge-Offs], 0)` | Recoveries divided by gross charge-offs. |
| 04 Delinquency & Recovery | `Total Scheduled Repayments` | `SUM('fact_repayments'[scheduled_amount])` | Total scheduled repayment dollars. |
| 04 Delinquency & Recovery | `Total Collected Repayments` | `SUM('fact_repayments'[amount_paid])` | Total actual collected repayment dollars. |
| 04 Delinquency & Recovery | `Collection Efficiency %` | `DIVIDE([Total Collected Repayments], [Total Scheduled Repayments], 0)` | Actual collected / scheduled. |
| 04 Delinquency & Recovery | `Late Fee Revenue` | `SUM('fact_repayments'[late_fee])` | Late payment penalty fees. |
| 05 Fraud & Transactions | `Total Transactions` | `COUNTROWS('fact_transactions')` | Total monitored banking transactions. |
| 05 Fraud & Transactions | `Transaction Volume` | `SUM('fact_transactions'[amount])` | Total dollar volume processed. |
| 05 Fraud & Transactions | `Fraudulent Transactions` | `CALCULATE(COUNTROWS('fact_transactions'), 'fact_transactions'[is_fraud] = 1)` | Confirmed fraud-flagged transactions. |
| 05 Fraud & Transactions | `Fraud Transaction Rate %` | `DIVIDE([Fraudulent Transactions], [Total Transactions], 0)` | Share of transactions flagged fraudulent. |
| 05 Fraud & Transactions | `Total Fraud Alerts` | `COUNTROWS('fact_fraud_alerts')` | Total rule-engine alert queue volume. |
| 05 Fraud & Transactions | `Confirmed Fraud Losses` | `SUM('fact_fraud_alerts'[confirmed_fraud_loss])` | Gross confirmed fraud losses. |
| 05 Fraud & Transactions | `Recovered Fraud Amount` | `SUM('fact_fraud_alerts'[recovered_fraud_amount])` | Fraud losses recovered. |
| 05 Fraud & Transactions | `Net Fraud Losses` | `SUM('fact_fraud_alerts'[net_fraud_loss])` | Confirmed fraud loss minus recoveries. |
| 05 Fraud & Transactions | `Alert Precision %` | `DIVIDE(CALCULATE(COUNTROWS('fact_fraud_alerts'), 'fact_fraud_alerts'[is_confirmed_fraud] = 1), [Total Fraud Alerts], 0)` | True positive alerts / total alerts. |
| 06 Time Intelligence | `Portfolio PY` | `CALCULATE([Total Portfolio Value], SAMEPERIODLASTYEAR('dim_date'[full_date]))` | Prior year originated portfolio. |
| 06 Time Intelligence | `Portfolio YoY Growth %` | `DIVIDE([Total Portfolio Value] - [Portfolio PY], [Portfolio PY], 0)` | Year-over-year origination growth. |
| 06 Time Intelligence | `Portfolio PM` | `CALCULATE([Total Portfolio Value], PREVIOUSMONTH('dim_date'[full_date]))` | Prior month originated portfolio. |
| 06 Time Intelligence | `Portfolio MoM Growth %` | `DIVIDE([Total Portfolio Value] - [Portfolio PM], [Portfolio PM], 0)` | Month-over-month origination growth. |
| 06 Time Intelligence | `Portfolio YTD` | `TOTALYTD([Total Portfolio Value], 'dim_date'[full_date])` | Year-to-date originated portfolio. |
| 06 Time Intelligence | `ECL Rolling 3M` | `CALCULATE([Expected Credit Loss (ECL)], DATESINPERIOD('dim_date'[full_date], MAX('dim_date'[full_date]), -3, MONTH))` | Trailing 3-month cumulative ECL. |
| 07 Predictive ML | `ML Predicted Avg PD %` | `AVERAGE('fact_risk_predictions'[pred_pd_calibrated])` | Calibrated XGBoost predicted PD. |
| 07 Predictive ML | `ML Predicted ECL` | `SUM('fact_risk_predictions'[expected_loss_ml])` | Expected credit loss using ML calibrated PD. |
| 07 Predictive ML | `High-Risk ML Flagged Loans` | `CALCULATE(COUNTROWS('fact_risk_predictions'), 'fact_risk_predictions'[predicted_default_flag] = 1)` | Loans >= 15% calibrated PD. |
| 07 Predictive ML | `Dynamic Title - Executive` | `"RiskLens Executive Overview \| " & IF(HASONEVALUE('dim_branch'[region]), SELECTEDVALUE('dim_branch'[region]), "All 6 Regions") & " \| Balance: " & FORMAT([Total Outstanding Balance], "$#,0,,M")` | Context-aware page header title. |
| 08 Stress Testing | `Stressed ECL` | `SUMX(FILTER('fact_loans', 'fact_loans'[is_paid_off] = 0), MIN(0.99, 'fact_loans'[pd_estimate] * 'Param_PD_Multiplier'[PD Multiplier Value]) * MIN(0.98, MAX(0.05, 1 - (1 - 'fact_loans'[lgd_estimate]) * 'Param_Recovery_Multiplier'[Recovery Multiplier Value] + 'Param_LGD_Delta'[LGD Delta Value])) * 'fact_loans'[ead_amount])` | What-if ECL applying PD, LGD & recovery shocks. |
| 08 Stress Testing | `Stressed ECL Delta` | `[Stressed ECL] - CALCULATE([Expected Credit Loss (ECL)], 'fact_loans'[is_paid_off] = 0)` | Incremental ECL impact vs baseline. |
| 08 Stress Testing | `Stressed ECL Uplift %` | `DIVIDE([Stressed ECL Delta], CALCULATE([Expected Credit Loss (ECL)], 'fact_loans'[is_paid_off] = 0), 0)` | Percentage ECL increase under stress. |
| 08 Stress Testing | `Rate Shock Interest Delta` | `SUMX(FILTER('fact_loans', 'fact_loans'[is_paid_off] = 0), 'fact_loans'[outstanding_balance] * ('Param_Rate_Shock_bps'[Rate Shock bps Value] / 10000))` | Annualized NII impact of interest rate shock. |
| 08 Stress Testing | `Stressed Risk-Adjusted Profit` | `[Total Risk-Adjusted Profit] + [Rate Shock Interest Delta] - [Stressed ECL Delta]` | Projected profit under combined rate & credit stress. |
