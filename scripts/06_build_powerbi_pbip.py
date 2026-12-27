"""
RiskLens - Phase 5A: Native Microsoft Power BI Project (PBIP + TMDL + PBIR) Generator
Produces a complete, standards-compliant Power BI Desktop project targeting v2.154+:
  dashboards/powerbi/RiskLens.pbip
  dashboards/powerbi/RiskLens.SemanticModel/ (TMDL, 58 DAX measures, 4 What-If params,
                                              1 Field Parameter, 3 RLS roles)
  dashboards/powerbi/RiskLens.Report/        (PBIR, Enterprise Theme, 8 pages +
                                              1 Drill-Through + 1 Custom Tooltip)
  dashboards/powerbi/DAX_Measures_Library.dax
  dashboards/powerbi/PowerQuery_M_Scripts.pq
  dashboards/powerbi/RiskLens_Enterprise_Theme.json
"""
from __future__ import annotations
import json
import uuid
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
PROC = ROOT / "data" / "processed"
PBI_DIR = ROOT / "dashboards" / "powerbi"
SM_DIR = PBI_DIR / "RiskLens.SemanticModel"
SM_DEF = SM_DIR / "definition"
SM_TABLES = SM_DEF / "tables"
SM_ROLES = SM_DEF / "roles"
RPT_DIR = PBI_DIR / "RiskLens.Report"
RPT_DEF = RPT_DIR / "definition"
RPT_PAGES = RPT_DEF / "pages"
RPT_RES = RPT_DIR / "StaticResources" / "RegisteredResources"

for d in (PBI_DIR, SM_TABLES, SM_ROLES, RPT_PAGES, RPT_RES):
    d.mkdir(parents=True, exist_ok=True)

DATA_DIR_STR = str(PROC).replace("\\", "/")

def guid() -> str:
    return str(uuid.uuid4())

def map_tmdl_type(dtype_str: str, col: str) -> str:
    if col.endswith("_date") or col == "full_date" or col == "month_date":
        return "dateTime"
    if dtype_str.startswith("int"):
        return "int64"
    if dtype_str.startswith("float"):
        return "double"
    return "string"

def map_m_type(dtype_str: str, col: str) -> str:
    if col.endswith("_date") or col == "full_date" or col == "month_date":
        return "type date"
    if dtype_str.startswith("int"):
        return "Int64.Type"
    if dtype_str.startswith("float"):
        return "type number"
    return "type text"

def col_format(tmdl_type: str, col: str) -> str:
    if tmdl_type == "dateTime":
        return "yyyy-mm-dd"
    if col.startswith("is_") or col in ("date_key", "application_date_key", "origination_date_key", "due_date_key",
               "year", "snapshot_year", "vintage_year", "year_month_sort", "year_quarter_sort",
               "opening_year", "fiscal_year"):
        return "0"
    if col.endswith("_bps"):
        return "+#,0;-#,0;0" if "shock" in col else "#,0"
    if any(k in col for k in ("amount", "balance", "income", "loss", "ecl", "ead", "profit",
                              "cost", "recovery", "charge_off", "interest_paid", "principal_paid",
                              "late_fee", "debt", "collateral", "expected_loss", "lower_ci", "upper_ci")):
        return "$#,0.00;($#,0.00);$0.00"
    if any(k in col for k in ("_pct", "rate", "ratio", "pd_", "lgd_", "apr", "delta")):
        if col.endswith("_pct"):
            return "0.00"
        return "0.00%"
    if tmdl_type == "int64":
        return "#,0"
    return ""

def data_cat(table: str, col: str) -> str:
    if table == "dim_geography":
        return {"latitude": "Latitude", "longitude": "Longitude", "city": "City",
                "state": "StateOrProvince", "country": "Country"}.get(col, "")
    if table == "dim_branch":
        return {"city": "City", "state": "StateOrProvince"}.get(col, "")
    return ""

def sort_col(table: str, col: str) -> str:
    if table in ("dim_date", "dim_repayment_date"):
        return {"month_name": "month_num", "month_short": "month_num",
                "year_month": "year_month_sort", "month_year_label": "year_month_sort",
                "quarter_label": "year_quarter_sort", "day_of_week_name": "day_of_week_num"}.get(col, "")
    return ""

# === Enterprise Banking Theme (Navy #0B1F3A, Teal #008080, Muted Gold #C5A059, White #F4F6F9) ===
THEME = {
    "name": "RiskLens Enterprise Banking",
    "dataColors": ["#0B1F3A", "#008080", "#C5A059", "#2C5E8A", "#4BA3A3", "#8FA3BF", "#D97706", "#C0392B"],
    "background": "#F4F6F9",
    "foreground": "#0B1F3A",
    "tableAccent": "#008080",
    "good": "#0F766E",
    "neutral": "#D97706",
    "bad": "#C0392B",
    "maximum": "#0B1F3A",
    "center": "#C5A059",
    "minimum": "#E2E8F0",
    "null": "#94A3B8",
    "textClasses": {
        "callout": {"fontSize": 24, "fontFace": "Segoe UI Semibold", "color": "#0B1F3A"},
        "title": {"fontSize": 12, "fontFace": "Segoe UI Semibold", "color": "#0B1F3A"},
        "header": {"fontSize": 10, "fontFace": "Segoe UI Semibold", "color": "#1E293B"},
        "label": {"fontSize": 9, "fontFace": "Segoe UI", "color": "#475569"},
    },
    "visualStyles": {
        "*": {
            "*": {
                "background": [{"color": {"solid": {"color": "#FFFFFF"}}, "transparency": 0}],
                "border": [{"show": True, "color": {"solid": {"color": "#E2E8F0"}}, "radius": 6}],
                "dropShadow": [{"show": True, "color": {"solid": {"color": "#CBD5E1"}}, "position": "Outer", "preset": "BottomRight"}],
                "title": [{"show": True, "fontColor": {"solid": {"color": "#0B1F3A"}}, "fontSize": 11, "fontFamily": "Segoe UI Semibold"}],
            }
        }
    },
}

# === 58 Verified DAX Measures ===
MEASURES = [
    # 1. Portfolio & Volume
    ("Total Loans", "COUNTROWS('fact_loans')", "#,0", "01 Portfolio & Volume", "Total booked/originated loans."),
    ("Active Loans", "CALCULATE(COUNTROWS('fact_loans'), 'fact_loans'[is_paid_off] = 0)", "#,0", "01 Portfolio & Volume", "Loans not yet paid off."),
    ("Total Customers", "DISTINCTCOUNT('dim_customer'[customer_id])", "#,0", "01 Portfolio & Volume", "Total distinct bank customers."),
    ("Total Portfolio Value", "SUM('fact_loans'[loan_amount])", "$#,0;($#,0);$0", "01 Portfolio & Volume", "Total originated loan principal."),
    ("Total Outstanding Balance", "SUM('fact_loans'[outstanding_balance])", "$#,0;($#,0);$0", "01 Portfolio & Volume", "Current remaining principal balance."),
    ("Total Interest Income", "SUM('fact_loans'[interest_paid])", "$#,0;($#,0);$0", "01 Portfolio & Volume", "Cumulative interest earned on loans."),
    ("Total Servicing Cost", "SUM('fact_loans'[servicing_cost])", "$#,0;($#,0);$0", "01 Portfolio & Volume", "Cumulative loan servicing cost."),
    ("Total Risk-Adjusted Profit", "SUM('fact_loans'[risk_adjusted_profit])", "$#,0;($#,0);$0", "01 Portfolio & Volume", "Interest - Servicing - Net Loss - 50% ECL provision."),
    ("Average Loan Size", "DIVIDE([Total Portfolio Value], [Total Loans], 0)", "$#,0;($#,0);$0", "01 Portfolio & Volume", "Mean originated loan amount."),
    ("Weighted Avg APR", "DIVIDE(SUMX('fact_loans', 'fact_loans'[loan_amount] * 'fact_loans'[interest_rate]), [Total Portfolio Value], 0)", "0.00%", "01 Portfolio & Volume", "Balance-weighted average interest rate."),
    ("RAROC Proxy %", "DIVIDE([Total Risk-Adjusted Profit], [Total Portfolio Value], 0)", "0.00%", "01 Portfolio & Volume", "Risk-adjusted profit over originated volume."),
    # 2. Underwriting & Applications
    ("Total Applications", "COUNTROWS('fact_loan_applications')", "#,0", "02 Underwriting", "Total submitted loan applications."),
    ("Approved Applications", "CALCULATE(COUNTROWS('fact_loan_applications'), 'fact_loan_applications'[is_approved] = 1)", "#,0", "02 Underwriting", "Approved loan applications."),
    ("Rejected Applications", "CALCULATE(COUNTROWS('fact_loan_applications'), 'fact_loan_applications'[is_approved] = 0)", "#,0", "02 Underwriting", "Rejected loan applications."),
    ("Approval Rate %", "DIVIDE([Approved Applications], [Total Applications], 0)", "0.00%", "02 Underwriting", "Share of applications approved."),
    ("Rejection Rate %", "DIVIDE([Rejected Applications], [Total Applications], 0)", "0.00%", "02 Underwriting", "Share of applications rejected."),
    # 3. Credit Risk & IFRS 9 ECL
    ("Defaulted Loans", "CALCULATE(COUNTROWS('fact_loans'), 'fact_loans'[is_default] = 1)", "#,0", "03 Credit Risk & ECL", "Count of defaulted loans."),
    ("Loan Default Rate %", "DIVIDE([Defaulted Loans], [Total Loans], 0)", "0.00%", "03 Credit Risk & ECL", "Default count divided by total loans."),
    ("NPL Balance", "CALCULATE(SUM('fact_loans'[outstanding_balance]), 'fact_loans'[is_npl] = 1)", "$#,0;($#,0);$0", "03 Credit Risk & ECL", "Outstanding balance 90+ DPD or defaulted."),
    ("NPL Ratio (Balance) %", "DIVIDE([NPL Balance], [Total Outstanding Balance], 0)", "0.00%", "03 Credit Risk & ECL", "Regulatory Non-Performing Loan ratio."),
    ("NPL Ratio (Count) %", "DIVIDE(CALCULATE(COUNTROWS('fact_loans'), 'fact_loans'[is_npl] = 1), [Total Loans], 0)", "0.00%", "03 Credit Risk & ECL", "Share of loans classified as NPL."),
    ("Avg Credit Score", "AVERAGE('fact_loans'[credit_score_at_orig])", "0.0", "03 Credit Risk & ECL", "Mean credit score at loan origination."),
    ("Avg DTI Ratio %", "AVERAGE('fact_loans'[dti_ratio])", "0.00%", "03 Credit Risk & ECL", "Average Debt-to-Income ratio."),
    ("Avg LTV (Collateralized) %", "CALCULATE(AVERAGE('fact_loans'[ltv_ratio]), 'fact_loans'[ltv_ratio] > 0)", "0.00%", "03 Credit Risk & ECL", "Average Loan-to-Value for secured loans."),
    ("Avg PD %", "AVERAGE('fact_loans'[pd_estimate])", "0.00%", "03 Credit Risk & ECL", "Mean Probability of Default."),
    ("Avg LGD %", "AVERAGE('fact_loans'[lgd_estimate])", "0.00%", "03 Credit Risk & ECL", "Mean Loss Given Default."),
    ("Total EAD", "SUM('fact_loans'[ead_amount])", "$#,0;($#,0);$0", "03 Credit Risk & ECL", "Total Exposure at Default."),
    ("Expected Credit Loss (ECL)", "SUM('fact_loans'[expected_credit_loss])", "$#,0;($#,0);$0", "03 Credit Risk & ECL", "Baseline IFRS 9 ECL = SUM(PD * LGD * EAD)."),
    ("Gross Charge-Offs", "SUM('fact_loans'[gross_charge_off])", "$#,0;($#,0);$0", "03 Credit Risk & ECL", "Total gross charge-off amount."),
    ("Total Net Credit Loss", "SUM('fact_loans'[net_loss])", "$#,0;($#,0);$0", "03 Credit Risk & ECL", "Gross charge-offs minus recoveries."),
    ("ECL Coverage Ratio %", "DIVIDE([Expected Credit Loss (ECL)], [Total Outstanding Balance], 0)", "0.00%", "03 Credit Risk & ECL", "Allowance coverage relative to balance."),
    ("Portfolio Share % (All Selected)", "DIVIDE([Total Outstanding Balance], CALCULATE([Total Outstanding Balance], ALLSELECTED('fact_loans')), 0)", "0.00%", "03 Credit Risk & ECL", "Share of visible filtered portfolio (ALLSELECTED)."),
    # 4. Delinquency & Recovery
    ("PAR 30+ Balance", "CALCULATE(SUM('fact_loans'[outstanding_balance]), FILTER('fact_loans', 'fact_loans'[days_past_due] >= 30 && 'fact_loans'[is_paid_off] = 0))", "$#,0;($#,0);$0", "04 Delinquency & Recovery", "Portfolio at Risk >= 30 DPD."),
    ("PAR 30+ Ratio %", "DIVIDE([PAR 30+ Balance], [Total Outstanding Balance], 0)", "0.00%", "04 Delinquency & Recovery", "PAR 30+ divided by outstanding balance."),
    ("Delinquency Rate 30+ (Count) %", "DIVIDE(CALCULATE(COUNTROWS('fact_loans'), 'fact_loans'[days_past_due] >= 30, 'fact_loans'[is_paid_off] = 0), [Active Loans], 0)", "0.00%", "04 Delinquency & Recovery", "Active loans 30+ DPD divided by active loans."),
    ("PAR 90+ Balance", "CALCULATE(SUM('fact_loans'[outstanding_balance]), 'fact_loans'[days_past_due] >= 90, 'fact_loans'[is_paid_off] = 0)", "$#,0;($#,0);$0", "04 Delinquency & Recovery", "Severe delinquency 90+ DPD."),
    ("Total Recoveries", "SUM('fact_loans'[recovery_amount])", "$#,0;($#,0);$0", "04 Delinquency & Recovery", "Total cash recovered on defaulted loans."),
    ("Loan Recovery Rate %", "DIVIDE([Total Recoveries], [Gross Charge-Offs], 0)", "0.00%", "04 Delinquency & Recovery", "Recoveries divided by gross charge-offs."),
    ("Total Scheduled Repayments", "SUM('fact_repayments'[scheduled_amount])", "$#,0;($#,0);$0", "04 Delinquency & Recovery", "Total scheduled repayment dollars."),
    ("Total Collected Repayments", "SUM('fact_repayments'[amount_paid])", "$#,0;($#,0);$0", "04 Delinquency & Recovery", "Total actual collected repayment dollars."),
    ("Collection Efficiency %", "DIVIDE([Total Collected Repayments], [Total Scheduled Repayments], 0)", "0.00%", "04 Delinquency & Recovery", "Actual collected / scheduled."),
    ("Late Fee Revenue", "SUM('fact_repayments'[late_fee])", "$#,0;($#,0);$0", "04 Delinquency & Recovery", "Late payment penalty fees."),
    ("Scheduled Repayments (By Due Date)", "CALCULATE([Total Scheduled Repayments], REMOVEFILTERS('dim_date'))", "$#,0;($#,0);$0", "04 Delinquency & Recovery", "Evaluated purely by role-playing dim_repayment_date."),
    ("Collected Repayments (By Due Date)", "CALCULATE([Total Collected Repayments], REMOVEFILTERS('dim_date'))", "$#,0;($#,0);$0", "04 Delinquency & Recovery", "Evaluated purely by role-playing dim_repayment_date."),
    ("Collection Efficiency % (By Due Date)", "DIVIDE([Collected Repayments (By Due Date)], [Scheduled Repayments (By Due Date)], 0)", "0.00%", "04 Delinquency & Recovery", "Collection efficiency by Repayment Due Date."),
    # 5. Fraud & Transactions
    ("Total Transactions", "COUNTROWS('fact_transactions')", "#,0", "05 Fraud & Transactions", "Total monitored banking transactions."),
    ("Transaction Volume", "SUM('fact_transactions'[amount])", "$#,0;($#,0);$0", "05 Fraud & Transactions", "Total dollar volume processed."),
    ("Fraudulent Transactions", "CALCULATE(COUNTROWS('fact_transactions'), 'fact_transactions'[is_fraud] = 1)", "#,0", "05 Fraud & Transactions", "Confirmed fraud-flagged transactions."),
    ("Fraud Transaction Rate %", "DIVIDE([Fraudulent Transactions], [Total Transactions], 0)", "0.00%", "05 Fraud & Transactions", "Share of transactions flagged fraudulent."),
    ("Total Fraud Alerts", "COUNTROWS('fact_fraud_alerts')", "#,0", "05 Fraud & Transactions", "Total rule-engine alert queue volume."),
    ("Confirmed Fraud Losses", "SUM('fact_fraud_alerts'[confirmed_fraud_loss])", "$#,0;($#,0);$0", "05 Fraud & Transactions", "Gross confirmed fraud losses."),
    ("Recovered Fraud Amount", "SUM('fact_fraud_alerts'[recovered_fraud_amount])", "$#,0;($#,0);$0", "05 Fraud & Transactions", "Fraud losses recovered."),
    ("Net Fraud Losses", "SUM('fact_fraud_alerts'[net_fraud_loss])", "$#,0;($#,0);$0", "05 Fraud & Transactions", "Confirmed fraud loss minus recoveries."),
    ("Alert Precision %", "DIVIDE(CALCULATE(COUNTROWS('fact_fraud_alerts'), 'fact_fraud_alerts'[is_confirmed_fraud] = 1), [Total Fraud Alerts], 0)", "0.00%", "05 Fraud & Transactions", "True positive alerts / total alerts."),
    # 6. Time Intelligence
    ("Portfolio PY", "CALCULATE([Total Portfolio Value], SAMEPERIODLASTYEAR('dim_date'[full_date]))", "$#,0;($#,0);$0", "06 Time Intelligence", "Prior year originated portfolio."),
    ("Portfolio YoY Growth %", "DIVIDE([Total Portfolio Value] - [Portfolio PY], [Portfolio PY], 0)", "+0.00%;-0.00%;0.00%", "06 Time Intelligence", "Year-over-year origination growth."),
    ("Portfolio PM", "CALCULATE([Total Portfolio Value], PREVIOUSMONTH('dim_date'[full_date]))", "$#,0;($#,0);$0", "06 Time Intelligence", "Prior month originated portfolio."),
    ("Portfolio MoM Growth %", "DIVIDE([Total Portfolio Value] - [Portfolio PM], [Portfolio PM], 0)", "+0.00%;-0.00%;0.00%", "06 Time Intelligence", "Month-over-month origination growth."),
    ("Portfolio YTD", "TOTALYTD([Total Portfolio Value], 'dim_date'[full_date])", "$#,0;($#,0);$0", "06 Time Intelligence", "Year-to-date originated portfolio."),
    ("ECL Rolling 3M", "CALCULATE([Expected Credit Loss (ECL)], DATESINPERIOD('dim_date'[full_date], MAX('dim_date'[full_date]), -3, MONTH))", "$#,0;($#,0);$0", "06 Time Intelligence", "Trailing 3-month cumulative ECL."),
    # 7. Predictive ML & Dynamic Titles
    ("ML Predicted Avg PD %", "AVERAGE('fact_risk_predictions'[pred_pd_calibrated])", "0.00%", "07 Predictive ML", "Calibrated XGBoost predicted PD."),
    ("ML Predicted ECL", "SUM('fact_risk_predictions'[expected_loss_ml])", "$#,0;($#,0);$0", "07 Predictive ML", "Expected credit loss using ML calibrated PD."),
    ("High-Risk ML Flagged Loans", "CALCULATE(COUNTROWS('fact_risk_predictions'), 'fact_risk_predictions'[predicted_default_flag] = 1)", "#,0", "07 Predictive ML", "Loans >= 15% calibrated PD."),
    ("Dynamic Title - Executive", "\"RiskLens Executive Overview | \" & IF(HASONEVALUE('dim_branch'[region]), SELECTEDVALUE('dim_branch'[region]), \"All 6 Regions\") & \" | Balance: \" & FORMAT([Total Outstanding Balance], \"$#,0,,M\")", "", "07 Predictive ML", "Context-aware page header title."),
    # 8. Stress Testing What-If Simulator
    ("Stressed ECL", "SUMX(FILTER('fact_loans', 'fact_loans'[is_paid_off] = 0), MIN(0.99, 'fact_loans'[pd_estimate] * 'Param_PD_Multiplier'[PD Multiplier Value]) * MIN(0.98, MAX(0.05, 1 - (1 - 'fact_loans'[lgd_estimate]) * 'Param_Recovery_Multiplier'[Recovery Multiplier Value] + 'Param_LGD_Delta'[LGD Delta Value])) * 'fact_loans'[ead_amount])", "$#,0;($#,0);$0", "08 Stress Testing", "What-if ECL applying PD, LGD & recovery shocks."),
    ("Stressed ECL Delta", "[Stressed ECL] - CALCULATE([Expected Credit Loss (ECL)], 'fact_loans'[is_paid_off] = 0)", "+$#,0;-$#,0;$0", "08 Stress Testing", "Incremental ECL impact vs baseline."),
    ("Stressed ECL Uplift %", "DIVIDE([Stressed ECL Delta], CALCULATE([Expected Credit Loss (ECL)], 'fact_loans'[is_paid_off] = 0), 0)", "+0.00%;-0.00%;0.00%", "08 Stress Testing", "Percentage ECL increase under stress."),
    ("Rate Shock Interest Delta", "SUMX(FILTER('fact_loans', 'fact_loans'[is_paid_off] = 0), 'fact_loans'[outstanding_balance] * ('Param_Rate_Shock_bps'[Rate Shock bps Value] / 10000))", "+$#,0;-$#,0;$0", "08 Stress Testing", "Annualized NII impact of interest rate shock."),
    ("Stressed Risk-Adjusted Profit", "[Total Risk-Adjusted Profit] + [Rate Shock Interest Delta] - [Stressed ECL Delta]", "$#,0;($#,0);$0", "08 Stress Testing", "Projected profit under combined rate & credit stress."),
]

def write_tmdl_table(name: str, df: pd.DataFrame, csv_name: str | None = None) -> None:
    lines = [f"table {name}", f"\tlineageTag: {guid()}", ""]
    if name in ("dim_date", "dim_repayment_date"):
        lines += ["\tdataCategory: Time", ""]
    m_types = []
    for col in df.columns:
        dt = map_tmdl_type(str(df[col].dtype), col)
        mt = map_m_type(str(df[col].dtype), col)
        m_types.append(f'{{"{col}", {mt}}}')
        fmt = col_format(dt, col)
        dcat = data_cat(name, col)
        scol = sort_col(name, col)
        summ = "none" if (dt == "string" or dt == "dateTime" or col.endswith("_key") or col in ("year","quarter","month_num","week_of_year","day_of_month","day_of_week_num","snapshot_year","vintage_year","opening_year","is_weekend","is_month_end","is_quarter_end")) else "sum"
        lines.append(f"\tcolumn {col}")
        lines.append(f"\t\tdataType: {dt}")
        if col == df.columns[0] and name.startswith("dim_") and name != "dim_date":
            lines.append("\t\tisKey")
        if name in ("dim_date", "dim_repayment_date") and col == "full_date":
            lines.append("\t\tisKey")
        if fmt:
            lines.append(f"\t\tformatString: {fmt}")
        if dcat:
            lines.append(f"\t\tdataCategory: {dcat}")
        if scol:
            lines.append(f"\t\tsortByColumn: {scol}")
        lines.append(f"\t\tlineageTag: {guid()}")
        lines.append(f"\t\tsummarizeBy: {summ}")
        lines.append(f"\t\tsourceColumn: {col}")
        lines.append("")
    # M Partition referencing DataFolderPath expression
    lines += [
        f"\tpartition {name} = m",
        "\t\tmode: import",
        "\t\tsource =",
        "\t\t\tlet",
        f'\t\t\t    Source = Csv.Document(File.Contents(DataFolderPath & "/{csv_name or name}.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.None]),',
        "\t\t\t    PromotedHeaders = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),",
        f"\t\t\t    ChangedType = Table.TransformColumnTypes(PromotedHeaders, {{{', '.join(m_types)}}})",
        "\t\t\tin",
        "\t\t\t    ChangedType",
        "",
    ]
    (SM_TABLES / f"{name}.tmdl").write_text("\n".join(lines), encoding="utf-8")

def write_whatif_table(tname: str, col_name: str, m_name: str, start: float, end: float, step: float, default: float, fmt: str) -> None:
    lines = [
        f"table {tname}",
        f"\tlineageTag: {guid()}",
        "",
        f"\tmeasure '{m_name}' = SELECTEDVALUE('{tname}'[{col_name}], {default})",
        f"\t\tformatString: {fmt}",
        f"\t\tlineageTag: {guid()}",
        "",
        f"\tcolumn '{col_name}'",
        "\t\tdataType: double" if isinstance(step, float) and step < 1 else "\t\tdataType: int64",
        f"\t\tformatString: {fmt}",
        f"\t\tlineageTag: {guid()}",
        "\t\tsummarizeBy: none",
        "\t\tsourceColumn: [Value]",
        "",
        f"\tpartition {tname} = calculated",
        "\t\tmode: import",
        f"\t\tsource = GENERATESERIES({start}, {end}, {step})",
        "",
    ]
    (SM_TABLES / f"{tname}.tmdl").write_text("\n".join(lines), encoding="utf-8")

def write_measures_table() -> None:
    lines = ["table _Measures", f"\tlineageTag: {guid()}", ""]
    dax_lib = [
        "// =============================================================================",
        "// RiskLens — Complete Enterprise DAX Measures Library (69 Measures!)",
        "// File: dashboards/powerbi/DAX_Measures_Library.dax",
        "// =============================================================================",
        "",
    ]
    for name, expr, fmt, folder, desc in MEASURES:
        lines += [
            f"\t/// {desc}",
            f"\tmeasure '{name}' =",
            f"\t\t\t{expr}",
        ]
        if fmt:
            lines.append(f"\t\tformatString: {fmt}")
        lines += [
            f"\t\tdisplayFolder: {folder}",
            f"\t\tlineageTag: {guid()}",
            "",
        ]
        dax_lib += [f"// [{folder}] {desc}", f"{name} = {expr}", ""]
    # Dummy hidden column required for pure measure table in some builds
    lines += [
        "\tcolumn _Anchor",
        "\t\tdataType: int64",
        "\t\tisHidden",
        f"\t\tlineageTag: {guid()}",
        "\t\tsummarizeBy: none",
        "\t\tsourceColumn: [Value]",
        "",
        "\tpartition _Measures = calculated",
        "\t\tmode: import",
        "\t\tsource = {1}",
        "",
    ]
    (SM_TABLES / "_Measures.tmdl").write_text("\n".join(lines), encoding="utf-8")
    (PBI_DIR / "DAX_Measures_Library.dax").write_text("\n".join(dax_lib), encoding="utf-8")

def write_field_param_table() -> None:
    lines = [
        "table Metric_Selector",
        f"\tlineageTag: {guid()}",
        "",
        "\tcolumn Metric_Selector",
        "\t\tdataType: string",
        f"\t\tlineageTag: {guid()}",
        "\t\tsummarizeBy: none",
        "\t\tsourceColumn: [Value1]",
        "\t\tsortByColumn: 'Metric_Selector Order'",
        "",
        "\tcolumn 'Metric_Selector Fields'",
        "\t\tdataType: string",
        "\t\tisHidden",
        f"\t\tlineageTag: {guid()}",
        "\t\tsummarizeBy: none",
        "\t\tsourceColumn: [Value2]",
        "\t\textendedProperty ParameterMetadata = {\"version\":3,\"kind\":2}",
        "",
        "\tcolumn 'Metric_Selector Order'",
        "\t\tdataType: int64",
        "\t\tisHidden",
        f"\t\tlineageTag: {guid()}",
        "\t\tsummarizeBy: none",
        "\t\tsourceColumn: [Value3]",
        "",
        "\tpartition Metric_Selector = calculated",
        "\t\tmode: import",
        "\t\tsource =",
        "\t\t\t{",
        "\t\t\t    (\"Outstanding Balance\", NAMEOF('_Measures'[Total Outstanding Balance]), 0),",
        "\t\t\t    (\"Expected Credit Loss\", NAMEOF('_Measures'[Expected Credit Loss (ECL)]), 1),",
        "\t\t\t    (\"Risk-Adjusted Profit\", NAMEOF('_Measures'[Total Risk-Adjusted Profit]), 2),",
        "\t\t\t    (\"Interest Income\", NAMEOF('_Measures'[Total Interest Income]), 3),",
        "\t\t\t    (\"Default Rate %\", NAMEOF('_Measures'[Loan Default Rate %]), 4)",
        "\t\t\t}",
        "",
    ]
    (SM_TABLES / "Metric_Selector.tmdl").write_text("\n".join(lines), encoding="utf-8")

def write_semantic_model() -> None:
    table_names = [
        "dim_date", "dim_geography", "dim_branch", "dim_loan_product", "dim_macro_scenario",
        "dim_customer", "fact_credit_score_history", "fact_loan_applications", "fact_loans",
        "fact_repayments", "fact_transactions", "fact_fraud_alerts",
        "fact_risk_predictions", "fact_model_metrics", "fact_shap_summary", "fact_loss_forecast",
    ]
    pq_all = [
        "// =============================================================================",
        "// RiskLens — Power Query M Scripts (All 16 Tables)",
        "// Set parameter DataFolderPath to your local data/processed directory.",
        "// =============================================================================",
        f'let DataFolderPath = "{DATA_DIR_STR}" meta [IsParameterQuery=true, Type="Text", IsParameterQueryRequired=true] in DataFolderPath',
        "",
    ]
    for tn in table_names:
        p = PROC / f"{tn}.csv"
        if not p.exists():
            continue
        df = pd.read_csv(p, nrows=50)
        write_tmdl_table(tn, df)
        pq_all.append(f"// --- Table: {tn} ---")
        pq_all.append(f'let Source = Csv.Document(File.Contents(DataFolderPath & "/{tn}.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.None]), Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars=true]) in Promoted')
        pq_all.append("")
    write_tmdl_table("dim_repayment_date", pd.read_csv(PROC / "dim_date.csv", nrows=50), csv_name="dim_date")
    pq_all.append("// --- Table: dim_repayment_date (Role-Playing Date Dimension) ---")
    pq_all.append('let Source = Csv.Document(File.Contents(DataFolderPath & "/dim_date.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.None]), Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars=true]) in Promoted')
    pq_all.append("")
    (PBI_DIR / "PowerQuery_M_Scripts.pq").write_text("\n".join(pq_all), encoding="utf-8")

    write_measures_table()
    write_field_param_table()
    write_whatif_table("Param_PD_Multiplier", "PD Multiplier", "PD Multiplier Value", 0.50, 2.50, 0.05, 1.00, "0.00")
    write_whatif_table("Param_LGD_Delta", "LGD Delta", "LGD Delta Value", -0.15, 0.25, 0.01, 0.00, "+0.00%;-0.00%;0.00%")
    write_whatif_table("Param_Rate_Shock_bps", "Rate Shock bps", "Rate Shock bps Value", -100, 350, 25, 0, "+0;-0;0")
    write_whatif_table("Param_Recovery_Multiplier", "Recovery Multiplier", "Recovery Multiplier Value", 0.50, 1.40, 0.05, 1.00, "0.00")

    # Star-schema relationships (ZERO circular paths! Clean single-direction 1:*)
    rels = [
        ("dim_branch", "geo_key", "dim_geography", "geo_key", True),
        ("fact_loan_applications", "application_date_key", "dim_date", "date_key", True),
        ("fact_loan_applications", "customer_id", "dim_customer", "customer_id", True),
        ("fact_loan_applications", "branch_id", "dim_branch", "branch_id", True),
        ("fact_loan_applications", "product_id", "dim_loan_product", "product_id", True),
        ("fact_loans", "origination_date_key", "dim_date", "date_key", True),
        ("fact_loans", "customer_id", "dim_customer", "customer_id", True),
        ("fact_loans", "branch_id", "dim_branch", "branch_id", True),
        ("fact_loans", "product_id", "dim_loan_product", "product_id", True),
        ("fact_repayments", "loan_id", "fact_loans", "loan_id", True),
        ("fact_repayments", "due_date_key", "dim_date", "date_key", False),
        ("fact_repayments", "due_date_key", "dim_repayment_date", "date_key", True),
        ("fact_transactions", "date_key", "dim_date", "date_key", True),
        ("fact_transactions", "customer_id", "dim_customer", "customer_id", True),
        ("fact_transactions", "branch_id", "dim_branch", "branch_id", True),
        ("fact_fraud_alerts", "date_key", "dim_date", "date_key", True),
        ("fact_fraud_alerts", "branch_id", "dim_branch", "branch_id", True),
        ("fact_fraud_alerts", "customer_id", "dim_customer", "customer_id", True),
        ("fact_credit_score_history", "date_key", "dim_date", "date_key", True),
        ("fact_credit_score_history", "customer_id", "dim_customer", "customer_id", True),
        ("fact_risk_predictions", "customer_id", "dim_customer", "customer_id", True),
        ("fact_risk_predictions", "product_id", "dim_loan_product", "product_id", True),
    ]
    r_lines = []
    for fc, ccol, tc, pcol, active in rels:
        r_lines += [
            f"relationship {guid()}",
            "\tcrossFilteringBehavior: oneDirection",
            f"\tfromColumn: {fc}.{ccol}",
            f"\ttoColumn: {tc}.{pcol}",
        ]
        if not active:
            r_lines.append("\tisActive: false")
        r_lines.append("")
    (SM_DEF / "relationships.tmdl").write_text("\n".join(r_lines), encoding="utf-8")

    # 3 RLS Roles
    (SM_ROLES / "Risk_Executive.tmdl").write_text(
        "role Risk_Executive\n\tmodelPermission: read\n\n\tannotation PBI_Id = " + guid() + "\n", encoding="utf-8"
    )
    (SM_ROLES / "Regional_Manager_Southeast.tmdl").write_text(
        "role Regional_Manager_Southeast\n\tmodelPermission: read\n\n\ttablePermission dim_branch = [region] = \"Southeast\"\n\n\tannotation PBI_Id = " + guid() + "\n", encoding="utf-8"
    )
    (SM_ROLES / "Branch_Manager_BR001.tmdl").write_text(
        "role Branch_Manager_BR001\n\tmodelPermission: read\n\n\ttablePermission dim_branch = [branch_id] = \"BR-001\"\n\n\tannotation PBI_Id = " + guid() + "\n", encoding="utf-8"
    )

    # expressions.tmdl (DataFolderPath parameter!)
    (SM_DEF / "expressions.tmdl").write_text(
        f'expression DataFolderPath = "{DATA_DIR_STR}" meta [IsParameterQuery=true, Type="Text", IsParameterQueryRequired=true]\n\tlineageTag: {guid()}\n',
        encoding="utf-8"
    )
    (SM_DEF / "database.tmdl").write_text("database\n\tcompatibilityLevel: 1600\n", encoding="utf-8")

    all_tables = table_names + ["dim_repayment_date", "_Measures", "Metric_Selector", "Param_PD_Multiplier", "Param_LGD_Delta", "Param_Rate_Shock_bps", "Param_Recovery_Multiplier"]
    m_lines = [
        "model Model",
        "\tculture: en-US",
        "\tdefaultPowerBIDataSourceVersion: powerBI_V3",
        "\tsourceQueryCulture: en-US",
        "\tdataAccessOptions",
        "\t\tlegacyRedirects",
        "\t\treturnErrorValuesAsNull",
        "",
    ]
    for tn in all_tables:
        m_lines.append(f"ref table {tn}")
    m_lines += ["", "ref role Risk_Executive", "ref role Regional_Manager_Southeast", "ref role Branch_Manager_BR001", ""]
    (SM_DEF / "model.tmdl").write_text("\n".join(m_lines), encoding="utf-8")
    (SM_DIR / "definition.pbism").write_text(json.dumps({"version": "4.0", "settings": {}}, indent=2), encoding="utf-8")
    print(f"TMDL Semantic Model written: {len(all_tables)} tables, {len(MEASURES)} DAX measures, {len(rels)} star-schema rels, 3 RLS roles")


def make_pbir_visual(vid: str, x: int, y: int, w: int, h: int, vtype: str, title: str, config_extra: dict | None = None, tab_order: int = 0) -> dict:
    visual = {
        "visualType": vtype,
        "drillFilterOtherVisuals": True,
        "visualContainerObjects": {
            "title": [{
                "properties": {
                    "show": {"expr": {"Literal": {"Value": "true"}}},
                    "text": {"expr": {"Literal": {"Value": f"'{title}'"}}},
                    "fontColor": {"solid": {"color": {"expr": {"Literal": {"Value": "'#0B1F3A'"}}}}},
                    "fontSize": {"expr": {"Literal": {"Value": "11D"}}},
                }
            }],
            "background": [{
                "properties": {
                    "show": {"expr": {"Literal": {"Value": "true"}}},
                    "color": {"solid": {"color": {"expr": {"Literal": {"Value": "'#FFFFFF'"}}}}},
                    "transparency": {"expr": {"Literal": {"Value": "0D"}}},
                }
            }],
        },
    }
    if config_extra:
        visual["query"] = config_extra
    return {
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/visualContainer/1.3.0/schema.json",
        "name": vid,
        "position": {"x": x, "y": y, "z": tab_order * 10, "height": h, "width": w, "tabOrder": tab_order * 10},
        "visual": visual,
    }

def q_measure(entity: str, prop: str) -> dict:
    return {"field": {"Measure": {"Expression": {"SourceRef": {"Entity": entity}}, "Property": prop}}, "queryRef": f"{entity}.{prop}", "nativeQueryRef": prop}

def q_column(entity: str, prop: str) -> dict:
    return {"field": {"Column": {"Expression": {"SourceRef": {"Entity": entity}}, "Property": prop}}, "queryRef": f"{entity}.{prop}", "nativeQueryRef": prop}

def q_count(entity: str, prop: str) -> dict:
    return {"field": {"Aggregation": {"Expression": {"Column": {"Expression": {"SourceRef": {"Entity": entity}}, "Property": prop}}, "Function": 5}}, "queryRef": f"CountNonNull({entity}.{prop})", "nativeQueryRef": f"Count of {prop}"}

def card_query(measure_name: str) -> dict:
    return {"queryState": {"Values": {"projections": [q_measure("_Measures", measure_name)]}}}

def chart_query(cat_entity: str, cat_col: str, measures: list[str], cat_role: str = "Category", val_role: str = "Y") -> dict:
    return {"queryState": {
        cat_role: {"projections": [q_column(cat_entity, cat_col)]},
        val_role: {"projections": [q_measure("_Measures", m) for m in measures]},
    }}

def slicer_query(entity: str, col: str) -> dict:
    return {"queryState": {"Values": {"projections": [q_column(entity, col)]}}}

def table_query(cols: list[tuple[str, str]], measures: list[str]) -> dict:
    projs = [q_column(e, c) for e, c in cols] + [q_measure("_Measures", m) for m in measures]
    return {"queryState": {"Values": {"projections": projs}}}

def write_header_textbox(page_dir: Path, title: str, subtitle: str) -> None:
    vdir = page_dir / "visuals" / "hdr_banner"
    vdir.mkdir(parents=True, exist_ok=True)
    obj = {
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/visualContainer/1.3.0/schema.json",
        "name": "hdr_banner",
        "position": {"x": 0, "y": 0, "z": 1, "height": 64, "width": 1280, "tabOrder": 1},
        "visual": {
            "visualType": "textbox",
            "objects": {
                "general": [{
                    "properties": {
                        "paragraphs": [
                            {"textRuns": [{"value": title, "textStyle": {"fontFamily": "Segoe UI Semibold", "fontSize": "18pt", "color": "#FFFFFF"}}]},
                            {"textRuns": [{"value": subtitle, "textStyle": {"fontFamily": "Segoe UI", "fontSize": "9pt", "color": "#C5A059"}}]},
                        ]
                    }
                }]
            },
            "visualContainerObjects": {
                "background": [{"properties": {"show": {"expr": {"Literal": {"Value": "true"}}}, "color": {"solid": {"color": {"expr": {"Literal": {"Value": "'#0B1F3A'"}}}}}}}],
                "border": [{"properties": {"show": {"expr": {"Literal": {"Value": "false"}}}}}],
            },
        },
    }
    (vdir / "visual.json").write_text(json.dumps(obj, indent=2), encoding="utf-8")

def write_page(page_id: str, display_name: str, subtitle: str, visuals: list[tuple], page_type: str = "Standard", w: int = 1280, h: int = 720) -> None:
    pdir = RPT_PAGES / page_id
    pdir.mkdir(parents=True, exist_ok=True)
    pjson = {
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/page/1.3.0/schema.json",
        "name": page_id,
        "displayName": display_name,
        "displayOption": "FitToPage" if page_type != "Tooltip" else "ActualSize",
        "height": h,
        "width": w,
    }
    if page_type == "Tooltip":
        pjson["visibility"] = "HiddenInViewMode"
        pjson["type"] = "Tooltip"
    elif page_type == "Drillthrough":
        pjson["visibility"] = "HiddenInViewMode"
    (pdir / "page.json").write_text(json.dumps(pjson, indent=2), encoding="utf-8")
    if page_type != "Tooltip":
        write_header_textbox(pdir, display_name, subtitle)
    for i, (vid, x, y, vw, vh, vtype, title, q) in enumerate(visuals, start=2):
        vdir = pdir / "visuals" / vid
        vdir.mkdir(parents=True, exist_ok=True)
        (vdir / "visual.json").write_text(json.dumps(make_pbir_visual(vid, x, y, vw, vh, vtype, title, q, tab_order=i), indent=2), encoding="utf-8")

def build_report() -> None:
    # Write theme JSON in both root powerbi/ and RegisteredResources/
    theme_txt = json.dumps(THEME, indent=2)
    (PBI_DIR / "RiskLens_Enterprise_Theme.json").write_text(theme_txt, encoding="utf-8")
    (RPT_RES / "RiskLens_Enterprise_Theme.json").write_text(theme_txt, encoding="utf-8")

    pages_spec = [
        ("p01_executive", "1. Executive Banking Overview", "RiskLens Enterprise Banking | Portfolio Health, Profitability & Risk Snapshot (2023-2025 Synthetic Benchmark)", [
            ("k1", 16, 76, 198, 92, "card", "Total Portfolio Value", card_query("Total Portfolio Value")),
            ("k2", 224, 76, 198, 92, "card", "Outstanding Balance", card_query("Total Outstanding Balance")),
            ("k3", 432, 76, 198, 92, "card", "Risk-Adjusted Profit", card_query("Total Risk-Adjusted Profit")),
            ("k4", 640, 76, 198, 92, "card", "Loan Default Rate %", card_query("Loan Default Rate %")),
            ("k5", 848, 76, 198, 92, "card", "Expected Credit Loss", card_query("Expected Credit Loss (ECL)")),
            ("k6", 1056, 76, 208, 92, "card", "Net Fraud Losses", card_query("Net Fraud Losses")),
            ("sl_yr", 16, 178, 220, 62, "slicer", "Year", slicer_query("dim_date", "year")),
            ("sl_reg", 246, 178, 260, 62, "slicer", "Region", slicer_query("dim_branch", "region")),
            ("sl_prd", 516, 178, 280, 62, "slicer", "Loan Product", slicer_query("dim_loan_product", "product_name")),
            ("sl_met", 806, 178, 458, 62, "slicer", "Dynamic Metric (Field Parameter)", slicer_query("Metric_Selector", "Metric_Selector")),
            ("c_trend", 16, 250, 760, 228, "lineClusteredColumnComboChart", "Monthly Originated Volume vs ECL", {"queryState": {"Category": {"projections": [q_column("dim_date", "year_month")]}, "Y": {"projections": [q_measure("_Measures", "Total Portfolio Value")]}, "Y2": {"projections": [q_measure("_Measures", "Expected Credit Loss (ECL)")]}}}),
            ("c_prod", 788, 250, 476, 228, "clusteredBarChart", "Risk-Adjusted Profit by Product", chart_query("dim_loan_product", "product_name", ["Total Risk-Adjusted Profit"])),
            ("c_reg", 16, 488, 610, 218, "clusteredColumnChart", "Outstanding Balance & ECL by Region", chart_query("dim_branch", "region", ["Total Outstanding Balance", "Expected Credit Loss (ECL)"])),
            ("t_sum", 638, 488, 626, 218, "tableEx", "Executive Product Scorecard", table_query([("dim_loan_product", "product_name")], ["Total Loans", "Total Outstanding Balance", "Loan Default Rate %", "NPL Ratio (Balance) %", "RAROC Proxy %"])),
        ], "Standard", 1280, 720),

        ("p02_portfolio", "2. Loan Portfolio Intelligence", "Originations, Underwriting Funnel, Approval/Rejection Rates & Product Distribution", [
            ("k1", 16, 76, 240, 90, "card", "Total Applications", card_query("Total Applications")),
            ("k2", 268, 76, 240, 90, "card", "Approval Rate %", card_query("Approval Rate %")),
            ("k3", 520, 76, 240, 90, "card", "Rejection Rate %", card_query("Rejection Rate %")),
            ("k4", 772, 76, 240, 90, "card", "Weighted Avg APR", card_query("Weighted Avg APR")),
            ("k5", 1024, 76, 240, 90, "card", "Average Loan Size", card_query("Average Loan Size")),
            ("c_fun", 16, 178, 400, 260, "clusteredBarChart", "Application Volume & Share by Channel", chart_query("fact_loan_applications", "channel", ["Total Applications"])),
            ("c_rej", 428, 178, 410, 260, "clusteredBarChart", "Rejection Reasons Breakdown", chart_query("fact_loan_applications", "rejection_reason", ["Rejected Applications"])),
            ("c_yoy", 850, 178, 414, 260, "clusteredColumnChart", "Yearly Portfolio Value & YoY Growth", chart_query("dim_date", "year", ["Total Portfolio Value", "Portfolio PY"])),
            ("c_dnt", 16, 448, 390, 256, "donutChart", "Portfolio Mix by Product Category", chart_query("dim_loan_product", "product_category", ["Total Outstanding Balance"])),
            ("c_dt", 418, 448, 846, 256, "decompositionTreeVisual", "Portfolio Decomposition Tree (Total Portfolio Value)", {"queryState": {"Analyze": {"projections": [q_measure("_Measures", "Total Portfolio Value")]}, "ExplainBy": {"projections": [q_column("dim_loan_product", "product_name"), q_column("dim_branch", "region"), q_column("fact_loans", "risk_tier")]}}}),
        ], "Standard", 1280, 720),

        ("p03_credit_risk", "3. Credit Risk Analytics", "Basel / IFRS 9 Metrics: PD, LGD, EAD, Expected Credit Loss & Risk Tier Concentration", [
            ("k1", 16, 76, 200, 90, "card", "Avg PD %", card_query("Avg PD %")),
            ("k2", 226, 76, 200, 90, "card", "Avg LGD %", card_query("Avg LGD %")),
            ("k3", 436, 76, 200, 90, "card", "Total EAD", card_query("Total EAD")),
            ("k4", 646, 76, 200, 90, "card", "NPL Ratio (Balance) %", card_query("NPL Ratio (Balance) %")),
            ("k5", 856, 76, 200, 90, "card", "Avg DTI Ratio %", card_query("Avg DTI Ratio %")),
            ("k6", 1066, 76, 198, 90, "card", "Avg LTV (Secured) %", card_query("Avg LTV (Collateralized) %")),
            ("c_rt", 16, 178, 620, 252, "clusteredColumnChart", "EAD vs Expected Credit Loss by Risk Tier", chart_query("fact_loans", "risk_tier", ["Total EAD", "Expected Credit Loss (ECL)"])),
            ("c_hm", 648, 178, 616, 252, "pivotTable", "Risk Heatmap: Product x Credit Score Band (Default %)", {"queryState": {"Rows": {"projections": [q_column("dim_loan_product", "product_name")]}, "Columns": {"projections": [q_column("dim_customer", "credit_score_band")]}, "Values": {"projections": [q_measure("_Measures", "Loan Default Rate %")]}}}),
            ("c_mig", 16, 440, 540, 264, "pivotTable", "Risk Migration Matrix (Prior Tier -> Current Tier)", {"queryState": {"Rows": {"projections": [q_column("fact_credit_score_history", "prior_risk_tier")]}, "Columns": {"projections": [q_column("fact_credit_score_history", "current_risk_tier")]}, "Values": {"projections": [q_count("fact_credit_score_history", "snapshot_id")]}}}),
            ("t_hr", 568, 440, 696, 264, "tableEx", "Top High-Risk Borrowers (Right-click for Borrower 360)", table_query([("dim_customer", "customer_id"), ("dim_customer", "customer_segment"), ("dim_branch", "region")], ["Total Outstanding Balance", "Avg PD %", "Expected Credit Loss (ECL)"])),
        ], "Standard", 1280, 720),

        ("p04_delinquency", "4. Repayment & Delinquency Analytics", "Overdue Ageing Buckets (30/60/90/120+), Recovery Performance & Vintage Cohorts", [
            ("k1", 16, 76, 240, 90, "card", "PAR 30+ Balance", card_query("PAR 30+ Balance")),
            ("k2", 268, 76, 240, 90, "card", "PAR 30+ Ratio %", card_query("PAR 30+ Ratio %")),
            ("k3", 520, 76, 240, 90, "card", "Loan Recovery Rate %", card_query("Loan Recovery Rate %")),
            ("k4", 772, 76, 240, 90, "card", "Collection Efficiency %", card_query("Collection Efficiency %")),
            ("k5", 1024, 76, 240, 90, "card", "Late Fee Revenue", card_query("Late Fee Revenue")),
            ("c_age", 16, 178, 620, 252, "clusteredColumnChart", "Delinquency Ageing Buckets (Balance USD)", chart_query("fact_loans", "delinquency_bucket", ["Total Outstanding Balance"])),
            ("c_rec", 648, 178, 616, 252, "clusteredBarChart", "Recovery Rate % by Loan Product", chart_query("dim_loan_product", "product_name", ["Loan Recovery Rate %"])),
            ("c_vin", 16, 440, 740, 264, "pivotTable", "Loan Vintage Cohort Matrix (Quarter x Product Default %)", {"queryState": {"Rows": {"projections": [q_column("fact_loans", "vintage_quarter")]}, "Columns": {"projections": [q_column("dim_loan_product", "product_name")]}, "Values": {"projections": [q_measure("_Measures", "Loan Default Rate %")]}}}),
            ("c_pm", 768, 440, 496, 264, "clusteredColumnChart", "Collection Efficiency by Payment Method", chart_query("fact_repayments", "payment_method", ["Collection Efficiency %"])),
        ], "Standard", 1280, 720),

        ("p05_fraud", "5. Fraud & Transaction Intelligence", "Suspicious Transaction Monitoring, Anomaly Patterns, Alert Precision & Fraud Losses", [
            ("k1", 16, 76, 200, 90, "card", "Total Transactions", card_query("Total Transactions")),
            ("k2", 226, 76, 200, 90, "card", "Fraud Rate %", card_query("Fraud Transaction Rate %")),
            ("k3", 436, 76, 200, 90, "card", "Total Fraud Alerts", card_query("Total Fraud Alerts")),
            ("k4", 646, 76, 200, 90, "card", "Alert Precision %", card_query("Alert Precision %")),
            ("k5", 856, 76, 200, 90, "card", "Confirmed Fraud Losses", card_query("Confirmed Fraud Losses")),
            ("k6", 1066, 76, 198, 90, "card", "Recovered Fraud Amt", card_query("Recovered Fraud Amount")),
            ("c_typ", 16, 178, 620, 252, "clusteredBarChart", "Fraud Volume by Typology", chart_query("fact_transactions", "fraud_typology", ["Fraudulent Transactions"])),
            ("c_ch", 648, 178, 616, 252, "clusteredColumnChart", "Fraud Rate % by Channel", chart_query("fact_transactions", "channel", ["Fraud Transaction Rate %"])),
            ("c_trd", 16, 440, 720, 264, "lineChart", "Monthly Confirmed & Net Fraud Losses", chart_query("dim_date", "year_month", ["Confirmed Fraud Losses", "Net Fraud Losses"])),
            ("t_sev", 748, 440, 516, 264, "tableEx", "Alert Queue Performance by Severity", table_query([("fact_fraud_alerts", "severity")], ["Total Fraud Alerts", "Alert Precision %", "Confirmed Fraud Losses", "Net Fraud Losses"])),
        ], "Standard", 1280, 720),

        ("p06_customer_branch", "6. Customer & Branch Intelligence", "Customer Segments, Geographic Risk Map & 60-Branch Scorecard", [
            ("sl_r", 16, 76, 280, 62, "slicer", "Region", slicer_query("dim_branch", "region")),
            ("sl_t", 306, 76, 280, 62, "slicer", "Branch Tier", slicer_query("dim_branch", "branch_tier")),
            ("sl_s", 596, 76, 300, 62, "slicer", "Customer Segment", slicer_query("dim_customer", "customer_segment")),
            ("k_c", 906, 76, 174, 62, "card", "Total Customers", card_query("Total Customers")),
            ("k_sc", 1090, 76, 174, 62, "card", "Avg Credit Score", card_query("Avg Credit Score")),
            ("c_map", 16, 148, 660, 290, "map", "US Geographic Credit Risk Map (Bubble = ECL, Color = Region)", {"queryState": {"Y": {"projections": [q_column("dim_geography", "latitude")]}, "X": {"projections": [q_column("dim_geography", "longitude")]}, "Series": {"projections": [q_column("dim_geography", "region")]}, "Size": {"projections": [q_measure("_Measures", "Expected Credit Loss (ECL)")]}}}),
            ("c_seg", 688, 148, 576, 290, "clusteredBarChart", "Risk-Adjusted Profit by Customer Segment", chart_query("dim_customer", "customer_segment", ["Total Risk-Adjusted Profit", "Expected Credit Loss (ECL)"])),
            ("t_br", 16, 448, 1248, 256, "tableEx", "Branch Risk & Profitability Scorecard (All 60 Branches)", table_query([("dim_branch", "branch_id"), ("dim_branch", "branch_name"), ("dim_branch", "region"), ("dim_branch", "branch_tier")], ["Total Loans", "Total Outstanding Balance", "Loan Default Rate %", "NPL Ratio (Balance) %", "Expected Credit Loss (ECL)", "Net Fraud Losses", "Total Risk-Adjusted Profit"])),
        ], "Standard", 1280, 720),

        ("p07_ml_predictive", "7. Predictive Risk Intelligence", "XGBoost Calibrated Default Predictions, Exact TreeSHAP Drivers & 2026 ECL Forecast (Educational Support Only)", [
            ("k1", 16, 76, 240, 90, "card", "ML Predicted Avg PD %", card_query("ML Predicted Avg PD %")),
            ("k2", 268, 76, 240, 90, "card", "ML Predicted ECL", card_query("ML Predicted ECL")),
            ("k3", 520, 76, 240, 90, "card", "High-Risk ML Flagged", card_query("High-Risk ML Flagged Loans")),
            ("k4", 772, 76, 240, 90, "card", "Baseline ECL", card_query("Expected Credit Loss (ECL)")),
            ("k5", 1024, 76, 240, 90, "card", "Rolling 3M ECL", card_query("ECL Rolling 3M")),
            ("c_shap", 16, 178, 580, 252, "clusteredBarChart", "Global Exact TreeSHAP Feature Importance", {"queryState": {"Category": {"projections": [q_column("fact_shap_summary", "feature_name")]}, "Y": {"projections": [q_column("fact_shap_summary", "mean_abs_shap")]}}}),
            ("c_fc", 608, 178, 656, 252, "lineChart", "Monthly Expected Credit Loss Forecast (2023-2026 w/ 95% CI)", {"queryState": {"Category": {"projections": [q_column("fact_loss_forecast", "year_month")]}, "Y": {"projections": [q_column("fact_loss_forecast", "expected_loss_usd"), q_column("fact_loss_forecast", "lower_ci_95"), q_column("fact_loss_forecast", "upper_ci_95")]}}}),
            ("t_ml", 16, 440, 720, 264, "tableEx", "Model Evaluation Comparison (2025 Chronological Holdout)", {"queryState": {"Values": {"projections": [q_column("fact_model_metrics", "task_type"), q_column("fact_model_metrics", "model_name"), q_column("fact_model_metrics", "precision_val"), q_column("fact_model_metrics", "recall_val"), q_column("fact_model_metrics", "f1_val"), q_column("fact_model_metrics", "roc_auc"), q_column("fact_model_metrics", "pr_auc"), q_column("fact_model_metrics", "brier_score")]}}}),
            ("c_band", 748, 440, 516, 264, "clusteredColumnChart", "Predicted Risk Band Distribution", {"queryState": {"Category": {"projections": [q_column("fact_risk_predictions", "predicted_risk_band")]}, "Y": {"projections": [q_count("fact_risk_predictions", "loan_id")]}}}),
        ], "Standard", 1280, 720),

        ("p08_stress_test", "8. Financial Stress Testing & Scenario Simulator", "Interactive What-If Parameters for PD Shock, LGD Shift, Recovery Rate & Interest Rate Shock", [
            ("sl_pd", 16, 76, 300, 82, "slicer", "PD Multiplier (0.5x - 2.5x)", slicer_query("Param_PD_Multiplier", "PD Multiplier")),
            ("sl_lgd", 328, 76, 300, 82, "slicer", "LGD Delta (-15% to +25%)", slicer_query("Param_LGD_Delta", "LGD Delta")),
            ("sl_rec", 640, 76, 300, 82, "slicer", "Recovery Multiplier (0.5x - 1.4x)", slicer_query("Param_Recovery_Multiplier", "Recovery Multiplier")),
            ("sl_rt", 952, 76, 312, 82, "slicer", "Rate Shock (bps: -100 to +350)", slicer_query("Param_Rate_Shock_bps", "Rate Shock bps")),
            ("k1", 16, 170, 240, 96, "card", "Stressed ECL", card_query("Stressed ECL")),
            ("k2", 268, 170, 240, 96, "card", "ECL Delta vs Base", card_query("Stressed ECL Delta")),
            ("k3", 520, 170, 240, 96, "card", "ECL Uplift %", card_query("Stressed ECL Uplift %")),
            ("k4", 772, 170, 240, 96, "card", "Rate Shock NII Delta", card_query("Rate Shock Interest Delta")),
            ("k5", 1024, 170, 240, 96, "card", "Stressed Risk-Adj Profit", card_query("Stressed Risk-Adjusted Profit")),
            ("c_cmp", 16, 278, 630, 424, "clusteredColumnChart", "Baseline vs Stressed ECL by Loan Product", chart_query("dim_loan_product", "product_name", ["Expected Credit Loss (ECL)", "Stressed ECL"])),
            ("t_scn", 658, 278, 606, 424, "tableEx", "Reference Macroeconomic Stress Scenarios", {"queryState": {"Values": {"projections": [q_column("dim_macro_scenario", "scenario_name"), q_column("dim_macro_scenario", "pd_multiplier"), q_column("dim_macro_scenario", "lgd_delta"), q_column("dim_macro_scenario", "rate_shock_bps"), q_column("dim_macro_scenario", "recovery_multiplier"), q_column("dim_macro_scenario", "description")]}}}),
        ], "Standard", 1280, 720),

        ("p09_drillthrough_borrower", "Borrower 360 (Drill-Through)", "Interactive Borrower-Level Risk Profile — Configure Drill-Through field: dim_customer[customer_id]", [
            ("k1", 16, 76, 240, 90, "card", "Total Outstanding", card_query("Total Outstanding Balance")),
            ("k2", 268, 76, 240, 90, "card", "Avg Credit Score", card_query("Avg Credit Score")),
            ("k3", 520, 76, 240, 90, "card", "Avg PD %", card_query("Avg PD %")),
            ("k4", 772, 76, 240, 90, "card", "Expected Credit Loss", card_query("Expected Credit Loss (ECL)")),
            ("k5", 1024, 76, 240, 90, "card", "Fraud Alerts", card_query("Total Fraud Alerts")),
            ("t_ln", 16, 178, 1248, 260, "tableEx", "Borrower Loans & Risk Attributes", table_query([("fact_loans", "loan_id"), ("dim_loan_product", "product_name"), ("fact_loans", "loan_status"), ("fact_loans", "delinquency_bucket")], ["Total Outstanding Balance", "Avg PD %", "Expected Credit Loss (ECL)", "Total Net Credit Loss"])),
            ("t_sh", 16, 448, 1248, 256, "tableEx", "Borrower ML Predictions & Top SHAP Drivers", {"queryState": {"Values": {"projections": [q_column("fact_risk_predictions", "loan_id"), q_column("fact_risk_predictions", "pred_pd_calibrated"), q_column("fact_risk_predictions", "predicted_risk_band"), q_column("fact_risk_predictions", "top_shap_driver_1"), q_column("fact_risk_predictions", "top_shap_driver_2"), q_column("fact_risk_predictions", "expected_loss_ml")]}}}),
        ], "Drillthrough", 1280, 720),

        ("p10_tooltip_risk", "Tooltip - Risk Snapshot", "", [
            ("tk1", 8, 8, 150, 80, "card", "Outstanding", card_query("Total Outstanding Balance")),
            ("tk2", 166, 8, 146, 80, "card", "Default %", card_query("Loan Default Rate %")),
            ("tk3", 8, 96, 150, 80, "card", "ECL", card_query("Expected Credit Loss (ECL)")),
            ("tk4", 166, 96, 146, 80, "card", "Recovery %", card_query("Loan Recovery Rate %")),
        ], "Tooltip", 320, 184),
    ]

    for pid, pname, psub, vis, ptype, pw, ph in pages_spec:
        write_page(pid, pname, psub, vis, page_type=ptype, w=pw, h=ph)

    (RPT_PAGES / "pages.json").write_text(json.dumps({
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/pagesMetadata/1.0.0/schema.json",
        "pageOrder": [p[0] for p in pages_spec],
        "activePageName": "p01_executive",
    }, indent=2), encoding="utf-8")

    (RPT_DEF / "version.json").write_text(json.dumps({
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/versionMetadata/1.0.0/schema.json",
        "version": "2.0.0",
    }, indent=2), encoding="utf-8")

    (RPT_DEF / "report.json").write_text(json.dumps({
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/report/1.2.0/schema.json",
        "themeCollection": {
            "baseTheme": {"name": "CY24SU10", "reportVersionAtImport": "5.58", "type": "SharedResources"},
            "customTheme": {"name": "RiskLens_Enterprise_Theme.json", "reportVersionAtImport": "5.58", "type": "RegisteredResources"},
        },
        "layoutOptimization": "None",
        "resourcePackages": [
            {"name": "SharedResources", "type": "SharedResources", "items": [{"name": "CY24SU10", "path": "BaseThemes/CY24SU10.json", "type": "BaseTheme"}]},
            {"name": "RegisteredResources", "type": "RegisteredResources", "items": [{"name": "RiskLens_Enterprise_Theme.json", "path": "RiskLens_Enterprise_Theme.json", "type": "CustomTheme"}]},
        ],
        "settings": {"useStylableVisualContainerHeader": True, "exportDataMode": "AllowSummarized", "defaultDrillFilterOtherVisuals": True},
    }, indent=2), encoding="utf-8")

    (RPT_DIR / "definition.pbir").write_text(json.dumps({
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definitionProperties/2.0.0/schema.json",
        "version": "4.0",
        "datasetReference": {"byPath": {"path": "../RiskLens.SemanticModel"}},
    }, indent=2), encoding="utf-8")

    (PBI_DIR / "RiskLens.pbip").write_text(json.dumps({
        "version": "1.0",
        "artifacts": [{"report": {"path": "RiskLens.Report"}}],
        "settings": {"enableAutoRecovery": True},
    }, indent=2), encoding="utf-8")
    print(f"PBIR Report written: {len(pages_spec)} pages + Enterprise Theme + RiskLens.pbip")

def main():
    write_semantic_model()
    build_report()
    print("=" * 68)
    print("Native Power BI Project complete: dashboards/powerbi/RiskLens.pbip (Run scripts/patch_risklens_pbi_v2.py and patch_risklens_pbi_v3.py to apply M sort columns, 1600x900 enterprise layout, theme v3, categoryLabels fix, neutral What-If filters & Borrower 360 dynamic header.)")
    print("=" * 68)

if __name__ == "__main__":
    main()
