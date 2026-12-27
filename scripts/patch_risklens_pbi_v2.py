"""
RiskLens - Complete Power BI Repair & Enterprise UX Upgrade (v2)
Patches existing Desktop-saved RiskLens.SemanticModel (preserving LocalDateTables &
zero-ambiguity relationships) and RiskLens.Report (preserving report/3.3.0 &
visualContainer/2.9.0 schemas). Zero dataset regeneration or ML retraining.
"""
from __future__ import annotations
import json
import re
import uuid
from pathlib import Path

ROOT = Path(".")
PBI = ROOT / "dashboards" / "powerbi"
SM = PBI / "RiskLens.SemanticModel" / "definition"
TABLES = SM / "tables"
RPT = PBI / "RiskLens.Report"
PAGES = RPT / "definition" / "pages"

def gid() -> str:
    return str(uuid.uuid4())

def hex20() -> str:
    return uuid.uuid4().hex[:20]

def lit(val: str) -> dict:
    return {"expr": {"Literal": {"Value": val}}}

def solid(hex_color: str) -> dict:
    return {"solid": {"color": lit(f"'{hex_color}'")}}

def q_meas(prop: str, ent: str = "_Measures") -> dict:
    return {
        "field": {"Measure": {"Expression": {"SourceRef": {"Entity": ent}}, "Property": prop}},
        "queryRef": f"{ent}.{prop}",
        "nativeQueryRef": prop,
    }

def q_col(ent: str, prop: str, active: bool = False) -> dict:
    d = {
        "field": {"Column": {"Expression": {"SourceRef": {"Entity": ent}}, "Property": prop}},
        "queryRef": f"{ent}.{prop}",
        "nativeQueryRef": prop,
    }
    if active:
        d["active"] = True
    return d

def q_cnt(ent: str, prop: str) -> dict:
    return {
        "field": {
            "Aggregation": {
                "Expression": {"Column": {"Expression": {"SourceRef": {"Entity": ent}}, "Property": prop}},
                "Function": 5,
            }
        },
        "queryRef": f"CountNonNull({ent}.{prop})",
        "nativeQueryRef": f"Count of {prop}",
    }

def set_title(vis: dict, title: str, size: str = "11D", color: str = "#0B1F3A") -> None:
    vis.setdefault("visualContainerObjects", {})["title"] = [{
        "properties": {
            "show": lit("true"),
            "text": lit(f"'{title}'"),
            "fontColor": solid(color),
            "fontSize": lit(size),
        }
    }]

# =============================================================================
# PART 1: SEMANTIC MODEL (TMDL) UPGRADES
# =============================================================================
def add_calc_sort_col(table_name: str, target_col: str, sort_col_name: str, dax_expr: str) -> None:
    p = TABLES / f"{table_name}.tmdl"
    txt = p.read_text(encoding="utf-8")
    # 1. Add sortByColumn to target_col if not already present
    if f"sortByColumn: {sort_col_name}" not in txt:
        pat = re.compile(rf"(\tcolumn\s+{re.escape(target_col)}\r?\n(?:\t\t[^\r\n]+\r?\n)+)")
        def repl(m):
            block = m.group(1)
            return block + f"\t\tsortByColumn: {sort_col_name}\n"
        txt, n = pat.subn(repl, txt, count=1)
        assert n == 1, f"Could not find column {target_col} in {table_name}.tmdl"
    # 2. Add hidden calculated sort column before partition if not already present
    if f"\tcolumn {sort_col_name}\n" not in txt and f"\tcolumn {sort_col_name}\r\n" not in txt:
        col_block = (
            f"\tcolumn {sort_col_name} = {dax_expr}\n"
            "\t\tdataType: int64\n"
            "\t\tisHidden\n"
            "\t\tformatString: 0\n"
            f"\t\tlineageTag: {gid()}\n"
            "\t\tsummarizeBy: none\n\n"
        )
        idx = txt.find(f"\tpartition {table_name}")
        assert idx != -1, f"Partition not found in {table_name}.tmdl"
        txt = txt[:idx] + col_block + txt[idx:]
    p.write_text(txt, encoding="utf-8")
    print(f"[TMDL] Added sort column {table_name}.{sort_col_name} -> sorts {target_col}")

add_calc_sort_col(
    "dim_customer", "credit_score_band", "credit_score_band_sort",
    'SWITCH(\'dim_customer\'[credit_score_band], "Deep Subprime (<580)", 1, "Subprime (580-639)", 2, "Near-Prime (640-699)", 3, "Prime (700-759)", 4, "Super Prime (760+)", 5, 9)'
)
add_calc_sort_col(
    "fact_loans", "risk_tier", "risk_tier_sort",
    'SWITCH(\'fact_loans\'[risk_tier], "Low Risk", 1, "Moderate Risk", 2, "Elevated Risk", 3, "High Risk", 4, "Critical Risk", 5, 9)'
)
add_calc_sort_col(
    "fact_loans", "delinquency_bucket", "delinquency_bucket_sort",
    'SWITCH(\'fact_loans\'[delinquency_bucket], "Current (0 DPD)", 1, "1-29 DPD", 2, "30-59 DPD", 3, "60-89 DPD", 4, "90-119 DPD", 5, "120+ DPD", 6, 9)'
)
add_calc_sort_col(
    "fact_loans", "vintage_quarter", "vintage_quarter_sort",
    "'fact_loans'[vintage_year] * 10 + VALUE(MID('fact_loans'[vintage_quarter], 2, 1))"
)
add_calc_sort_col(
    "fact_credit_score_history", "prior_risk_tier", "prior_risk_tier_sort",
    'SWITCH(\'fact_credit_score_history\'[prior_risk_tier], "Low Risk", 1, "Moderate Risk", 2, "Elevated Risk", 3, "High Risk", 4, 9)'
)
add_calc_sort_col(
    "fact_credit_score_history", "current_risk_tier", "current_risk_tier_sort",
    'SWITCH(\'fact_credit_score_history\'[current_risk_tier], "Low Risk", 1, "Moderate Risk", 2, "Elevated Risk", 3, "High Risk", 4, 9)'
)
add_calc_sort_col(
    "fact_fraud_alerts", "severity", "severity_sort",
    'SWITCH(\'fact_fraud_alerts\'[severity], "Critical", 1, "High", 2, "Medium", 3, 9)'
)
add_calc_sort_col(
    "fact_risk_predictions", "predicted_risk_band", "predicted_risk_band_sort",
    'SWITCH(\'fact_risk_predictions\'[predicted_risk_band], "Low Risk", 1, "Moderate Risk", 2, "Elevated Risk", 3, "High Risk", 4, "Critical Risk", 5, 9)'
)
add_calc_sort_col(
    "fact_loss_forecast", "year_month", "month_sort",
    "YEAR('fact_loss_forecast'[month_date]) * 100 + MONTH('fact_loss_forecast'[month_date])"
)

# Add sortByColumn: rank_order on fact_shap_summary.feature_name
sp = TABLES / "fact_shap_summary.tmdl"
stxt = sp.read_text(encoding="utf-8")
if "sortByColumn: rank_order" not in stxt:
    stxt = stxt.replace(
        "\tcolumn feature_name\n\t\tdataType: string\n",
        "\tcolumn feature_name\n\t\tdataType: string\n\t\tsortByColumn: rank_order\n"
    )
    if "sortByColumn: rank_order" not in stxt:
        stxt = stxt.replace(
            "\tcolumn feature_name\r\n\t\tdataType: string\r\n",
            "\tcolumn feature_name\r\n\t\tdataType: string\r\n\t\tsortByColumn: rank_order\r\n"
        )
    sp.write_text(stxt, encoding="utf-8")
    print("[TMDL] Added sortByColumn: rank_order on fact_shap_summary.feature_name")

# Fix What-If Param format strings cleanly (no currency on multipliers, crisp units!)
def patch_param_fmt(fname: str, new_fmt: str) -> None:
    p = TABLES / fname
    t = p.read_text(encoding="utf-8")
    t = re.sub(r"(\t+formatString:\s+)[^\r\n]+", rf"\g<1>{new_fmt}", t)
    p.write_text(t, encoding="utf-8")
    print(f"[TMDL] Updated formatString in {fname} -> {new_fmt}")

patch_param_fmt("Param_PD_Multiplier.tmdl", '0.00"x"')
patch_param_fmt("Param_Recovery_Multiplier.tmdl", '0.00"x"')
patch_param_fmt("Param_Rate_Shock_bps.tmdl", '+0" bps";-0" bps";0" bps"')
patch_param_fmt("Param_LGD_Delta.tmdl", "+0%;-0%;0%")

# Update _Measures.tmdl: fix -$0/-0.00% rounding drift + add 12 verified measures
mp = TABLES / "_Measures.tmdl"
mtxt = mp.read_text(encoding="utf-8")

# Replace Stressed ECL Delta & Stressed ECL Uplift % with zero-drift guard (tolerance < $1 / < 0.005%)
mtxt = re.sub(
    r"(\tmeasure 'Stressed ECL Delta' =\r?\n)\t\t\t[^\r\n]+",
    r"\g<1>\t\t\tVAR _d = [Stressed ECL] - [Baseline Active ECL] RETURN IF(ABS(_d) < 1, 0, _d)",
    mtxt
)
mtxt = re.sub(
    r"(\tmeasure 'Stressed ECL Uplift %' =\r?\n)\t\t\t[^\r\n]+",
    r"\g<1>\t\t\tVAR _p = DIVIDE([Stressed ECL Delta], [Baseline Active ECL], 0) RETURN IF(ABS(_p) < 0.00005, 0, _p)",
    mtxt
)

# Add new measures if missing
new_measures = [
    ("Baseline Active ECL", "CALCULATE([Expected Credit Loss (ECL)], 'fact_loans'[is_paid_off] = 0)", "$#,0;($#,0);$0", "08 Stress Testing", "Baseline ECL across active (unpaid) loans."),
    ("Application Share %", "DIVIDE([Total Applications], CALCULATE([Total Applications], ALLSELECTED('fact_loan_applications')), 0)", "0.00%", "02 Underwriting", "Channel share of visible loan applications."),
    ("Regular Collection Efficiency %", "DIVIDE(CALCULATE(SUM('fact_repayments'[amount_paid]), 'fact_repayments'[is_recovery_event] = 0), CALCULATE(SUM('fact_repayments'[scheduled_amount]), 'fact_repayments'[is_recovery_event] = 0), 0)", "0.00%", "04 Delinquency & Recovery", "On-schedule repayment efficiency excluding lump-sum post-default recoveries (96.97% portfolio baseline)."),
    ("Recovery Cash Collected", "CALCULATE(SUM('fact_repayments'[amount_paid]), 'fact_repayments'[is_recovery_event] = 1)", "$#,0;($#,0);$0", "04 Delinquency & Recovery", "Lump-sum post-default recovery cash recorded on final installment rows."),
    ("Max Days Past Due", "MAX('fact_loans'[days_past_due])", "#,0", "04 Delinquency & Recovery", "Maximum Days Past Due across filtered loans."),
    ("SHAP Mean |Impact|", "AVERAGE('fact_shap_summary'[mean_abs_shap])", "0.0000", "07 Predictive ML", "Mean absolute exact TreeSHAP impact on default log-odds (2025 holdout)."),
    ("SHAP Mean Directional (Defaults)", "AVERAGE('fact_shap_summary'[mean_shap_default])", "+0.0000;-0.0000;0.0000", "07 Predictive ML", "Mean signed TreeSHAP value among defaulted loans."),
    ("Forecast ECL (Actual)", "CALCULATE(SUM('fact_loss_forecast'[expected_loss_usd]), 'fact_loss_forecast'[series_type] = \"Actual\")", "$#,0;($#,0);$0", "07 Predictive ML", "Historical monthly originated-cohort ECL (2023-2025)."),
    ("Forecast ECL (Projected 2026)", "CALCULATE(SUM('fact_loss_forecast'[expected_loss_usd]), 'fact_loss_forecast'[series_type] = \"Forecast\")", "$#,0;($#,0);$0", "07 Predictive ML", "Projected 2026 monthly ECL (OLS trend + Fourier seasonality)."),
    ("Forecast ECL Lower 95% CI", "CALCULATE(SUM('fact_loss_forecast'[lower_ci_95]), 'fact_loss_forecast'[series_type] = \"Forecast\")", "$#,0;($#,0);$0", "07 Predictive ML", "Lower 95% prediction interval bound (2026 forecast)."),
    ("Forecast ECL Upper 95% CI", "CALCULATE(SUM('fact_loss_forecast'[upper_ci_95]), 'fact_loss_forecast'[series_type] = \"Forecast\")", "$#,0;($#,0);$0", "07 Predictive ML", "Upper 95% prediction interval bound (2026 forecast)."),
    ("Risk Default Color", "SWITCH(TRUE(), ISBLANK([Loan Default Rate %]), \"#FFFFFF\", [Loan Default Rate %] >= 0.08, \"#FEE2E2\", [Loan Default Rate %] >= 0.05, \"#FEF3C7\", \"#CCFBF1\")", "", "03 Credit Risk & ECL", "Heatmap bg color: <5% Teal, 5-8% Amber, >=8% Red."),
    ("Dynamic Title - Borrower 360", "\"Borrower 360 | \" & IF(HASONEVALUE('dim_customer'[customer_id]), \"Customer: \" & SELECTEDVALUE('dim_customer'[customer_id]), \"Portfolio View — Right-click a Borrower on Page 3 to Drill Through\")", "", "07 Predictive ML", "Clear header preventing unfiltered confusion on Borrower 360."),
]

added_cnt = 0
extra_tmdl = []
extra_dax = []
for name, expr, fmt, folder, desc in new_measures:
    if f"measure '{name}' =" not in mtxt:
        extra_tmdl += [
            f"\t/// {desc}",
            f"\tmeasure '{name}' =",
            f"\t\t\t{expr}",
        ]
        if fmt:
            extra_tmdl.append(f"\t\tformatString: {fmt}")
        extra_tmdl += [
            f"\t\tdisplayFolder: {folder}",
            f"\t\tlineageTag: {gid()}",
            "",
        ]
        extra_dax += [f"// [{folder}] {desc}", f"{name} = {expr}", ""]
        added_cnt += 1

if extra_tmdl:
    anchor = "\tcolumn _Anchor"
    assert anchor in mtxt
    mtxt = mtxt.replace(anchor, "\n".join(extra_tmdl) + "\n" + anchor)
mp.write_text(mtxt, encoding="utf-8")
print(f"[TMDL] _Measures.tmdl updated (+{added_cnt} measures, fixed -$0/-0.00% zero-drift guard)")

# Sync standalone DAX_Measures_Library.dax
dax_p = PBI / "DAX_Measures_Library.dax"
dax_txt = dax_p.read_text(encoding="utf-8")
dax_txt = dax_txt.replace("69 Measures!", f"{69 + added_cnt} Measures!")
dax_txt = dax_txt.replace(
    "Stressed ECL Delta = [Stressed ECL] - CALCULATE([Expected Credit Loss (ECL)], 'fact_loans'[is_paid_off] = 0)",
    "Stressed ECL Delta = VAR _d = [Stressed ECL] - [Baseline Active ECL] RETURN IF(ABS(_d) < 1, 0, _d)"
)
dax_txt = dax_txt.replace(
    "Stressed ECL Uplift % = DIVIDE([Stressed ECL Delta], CALCULATE([Expected Credit Loss (ECL)], 'fact_loans'[is_paid_off] = 0), 0)",
    "Stressed ECL Uplift % = VAR _p = DIVIDE([Stressed ECL Delta], [Baseline Active ECL], 0) RETURN IF(ABS(_p) < 0.00005, 0, _p)"
)
if extra_dax:
    dax_txt += "\n" + "\n".join(extra_dax)
dax_p.write_text(dax_txt, encoding="utf-8")

# =============================================================================
# PART 2: PBIR REPORT VISUAL & PAGE UPGRADES (Preserves report/3.3.0 + vc/2.9.0)
# =============================================================================
# 2A. Hide duplicate category label on ALL card visuals across all 10 pages
card_cnt = 0
for vf in sorted(PAGES.rglob("visual.json")):
    d = json.loads(vf.read_text(encoding="utf-8"))
    if d.get("visual", {}).get("visualType") == "card":
        d["visual"].setdefault("objects", {})["labels"] = [{"properties": {"show": lit("false")}}]
        vf.write_text(json.dumps(d, indent=2), encoding="utf-8")
        card_cnt += 1
print(f"[PBIR] Removed duplicate category labels on {card_cnt} KPI card visuals")

# 2B. Set Dropdown mode on all standard dimension slicers (Pages 1 & 6)
for rel in [
    "p01_executive/visuals/sl_yr/visual.json",
    "p01_executive/visuals/sl_reg/visual.json",
    "p01_executive/visuals/sl_prd/visual.json",
    "p06_customer_branch/visuals/sl_r/visual.json",
    "p06_customer_branch/visuals/sl_t/visual.json",
    "p06_customer_branch/visuals/sl_s/visual.json",
]:
    vp = PAGES / rel
    d = json.loads(vp.read_text(encoding="utf-8"))
    d["visual"].setdefault("objects", {})["data"] = [{"properties": {"mode": lit("'Dropdown'")}}]
    vp.write_text(json.dumps(d, indent=2), encoding="utf-8")
print("[PBIR] Configured Dropdown mode on 6 dimension slicers (Pages 1 & 6)")

# 2C. Set Single-Value slider mode + crisp titles on Page 8 What-If slicers
for vid, ttl in [
    ("sl_pd", "PD Multiplier (0.50x - 2.50x)"),
    ("sl_lgd", "LGD Shift (-15% to +25% pts)"),
    ("sl_rec", "Recovery Multiplier (0.50x - 1.40x)"),
    ("sl_rt", "Rate Shock (-100 to +350 bps)"),
]:
    vp = PAGES / f"p08_stress_test/visuals/{vid}/visual.json"
    d = json.loads(vp.read_text(encoding="utf-8"))
    d["visual"].setdefault("objects", {})["data"] = [{"properties": {"mode": lit("'Single'")}}]
    set_title(d["visual"], ttl)
    vp.write_text(json.dumps(d, indent=2), encoding="utf-8")
print("[PBIR] Configured Single-value slider mode & clear labels on 4 What-If slicers (Page 8)")

# 2D. Page 1: Fix c_trend (Y = Portfolio Value, Y2 = ECL, chronological sort!)
vp = PAGES / "p01_executive/visuals/c_trend/visual.json"
d = json.loads(vp.read_text(encoding="utf-8"))
d["visual"]["visualType"] = "lineClusteredColumnComboChart"
d["visual"]["query"] = {
    "queryState": {
        "Category": {"projections": [q_col("dim_date", "year_month", active=True)]},
        "Y": {"projections": [q_meas("Total Portfolio Value")]},
        "Y2": {"projections": [q_meas("Expected Credit Loss (ECL)")]},
    },
    "sortDefinition": {
        "sort": [{"field": q_col("dim_date", "year_month")["field"], "direction": "Ascending"}]
    },
}
d.pop("filterConfig", None)
set_title(d["visual"], "Monthly Originated Volume (Bars) vs ECL (Line, Secondary Axis)")
vp.write_text(json.dumps(d, indent=2), encoding="utf-8")
print("[PBIR] Fixed p01_executive/c_trend -> Y + Y2 secondary axis, sorted chronologically")

# 2E. Page 2: Fix c_dt (Analyze = Total Portfolio Value), replace c_fun funnel -> horizontal bar, upgrade c_yoy -> combo w/ YoY %
vp = PAGES / "p02_portfolio/visuals/c_dt/visual.json"
d = json.loads(vp.read_text(encoding="utf-8"))
d["visual"]["query"] = {
    "queryState": {
        "Analyze": {"projections": [q_meas("Total Portfolio Value")]},
        "ExplainBy": {"projections": [
            q_col("dim_loan_product", "product_name"),
            q_col("dim_branch", "region"),
            q_col("fact_loans", "risk_tier"),
        ]},
    }
}
d.pop("filterConfig", None)
set_title(d["visual"], "Portfolio Decomposition Tree (Total Portfolio Value)")
vp.write_text(json.dumps(d, indent=2), encoding="utf-8")

vp = PAGES / "p02_portfolio/visuals/c_fun/visual.json"
d = json.loads(vp.read_text(encoding="utf-8"))
d["visual"]["visualType"] = "clusteredBarChart"
d["visual"]["query"] = {
    "queryState": {
        "Category": {"projections": [q_col("fact_loan_applications", "channel", active=True)]},
        "Y": {"projections": [q_meas("Total Applications")]},
        "Tooltips": {"projections": [q_meas("Application Share %"), q_meas("Approval Rate %")]},
    },
    "sortDefinition": {
        "sort": [{"field": q_meas("Total Applications")["field"], "direction": "Descending"}]
    },
}
d.pop("filterConfig", None)
set_title(d["visual"], "Application Volume & Share by Channel")
vp.write_text(json.dumps(d, indent=2), encoding="utf-8")

vp = PAGES / "p02_portfolio/visuals/c_yoy/visual.json"
d = json.loads(vp.read_text(encoding="utf-8"))
d["visual"]["visualType"] = "lineClusteredColumnComboChart"
d["visual"]["query"] = {
    "queryState": {
        "Category": {"projections": [q_col("dim_date", "year", active=True)]},
        "Y": {"projections": [q_meas("Total Portfolio Value"), q_meas("Portfolio PY")]},
        "Y2": {"projections": [q_meas("Portfolio YoY Growth %")]},
    },
    "sortDefinition": {
        "sort": [{"field": q_col("dim_date", "year")["field"], "direction": "Ascending"}]
    },
}
d.pop("filterConfig", None)
set_title(d["visual"], "Yearly Portfolio Value, Prior Year & YoY Growth %")
vp.write_text(json.dumps(d, indent=2), encoding="utf-8")
print("[PBIR] Upgraded Page 2: c_dt (Portfolio Value), c_fun (Bar Chart), c_yoy (Combo + YoY%)")

# 2F. Page 3: c_rt combo (EAD on Y, ECL on Y2 secondary axis!), t_hr sorted desc by ECL w/ Avg PD & Max DPD
vp = PAGES / "p03_credit_risk/visuals/c_rt/visual.json"
d = json.loads(vp.read_text(encoding="utf-8"))
d["visual"]["visualType"] = "lineClusteredColumnComboChart"
d["visual"]["query"] = {
    "queryState": {
        "Category": {"projections": [q_col("fact_loans", "risk_tier", active=True)]},
        "Y": {"projections": [q_meas("Total EAD")]},
        "Y2": {"projections": [q_meas("Expected Credit Loss (ECL)")]},
    },
    "sortDefinition": {
        "sort": [{"field": q_col("fact_loans", "risk_tier")["field"], "direction": "Ascending"}]
    },
}
d.pop("filterConfig", None)
set_title(d["visual"], "EAD (Bars) vs ECL (Line, Secondary Axis) by Risk Tier")
vp.write_text(json.dumps(d, indent=2), encoding="utf-8")

vp = PAGES / "p03_credit_risk/visuals/t_hr/visual.json"
d = json.loads(vp.read_text(encoding="utf-8"))
d["visual"]["query"] = {
    "queryState": {
        "Values": {"projections": [
            q_col("dim_customer", "customer_id"),
            q_col("dim_customer", "customer_segment"),
            q_col("dim_branch", "region"),
            q_meas("Total Outstanding Balance"),
            q_meas("Avg PD %"),
            q_meas("Max Days Past Due"),
            q_meas("Expected Credit Loss (ECL)"),
        ]}
    },
    "sortDefinition": {
        "sort": [{"field": q_meas("Expected Credit Loss (ECL)")["field"], "direction": "Descending"}]
    },
}
d.pop("filterConfig", None)
set_title(d["visual"], "High-Risk Borrowers Ranked by ECL (Right-click -> Borrower 360)")
vp.write_text(json.dumps(d, indent=2), encoding="utf-8")
print("[PBIR] Upgraded Page 3: c_rt (Secondary Axis ECL), t_hr (Ranked desc by ECL + Max DPD)")

# 2G. Page 4: Label Collection Eff clearly (incl. vs excl. recovery) + chronological/logical sorts
vp = PAGES / "p04_delinquency/visuals/k4/visual.json"
d = json.loads(vp.read_text(encoding="utf-8"))
set_title(d["visual"], "Collection Eff. (Incl. Recoveries)")
vp.write_text(json.dumps(d, indent=2), encoding="utf-8")

vp = PAGES / "p04_delinquency/visuals/c_age/visual.json"
d = json.loads(vp.read_text(encoding="utf-8"))
d["visual"]["query"]["sortDefinition"] = {
    "sort": [{"field": q_col("fact_loans", "delinquency_bucket")["field"], "direction": "Ascending"}]
}
vp.write_text(json.dumps(d, indent=2), encoding="utf-8")

vp = PAGES / "p04_delinquency/visuals/hdr_banner/visual.json"
d = json.loads(vp.read_text(encoding="utf-8"))
d["visual"]["objects"]["general"][0]["properties"]["paragraphs"][1]["textRuns"][0]["value"] = (
    "DPD Ageing (0-120+), Vintages & Recovery | Total Cash Eff. 105.62% (incl. $23.8M Recoveries) vs Regular Installments 96.97%"
)
vp.write_text(json.dumps(d, indent=2), encoding="utf-8")
print("[PBIR] Upgraded Page 4: transparent Collection Efficiency label & logical sorts")

# 2H. Page 5: Sort fraud typologies descending by count & monthly trend chronologically
vp = PAGES / "p05_fraud/visuals/c_typ/visual.json"
d = json.loads(vp.read_text(encoding="utf-8"))
d["visual"]["query"]["sortDefinition"] = {
    "sort": [{"field": q_meas("Fraudulent Transactions")["field"], "direction": "Descending"}]
}
set_title(d["visual"], "Fraudulent Transactions by Typology (Sorted)")
vp.write_text(json.dumps(d, indent=2), encoding="utf-8")

vp = PAGES / "p05_fraud/visuals/c_trd/visual.json"
d = json.loads(vp.read_text(encoding="utf-8"))
d["visual"]["query"]["sortDefinition"] = {
    "sort": [{"field": q_col("dim_date", "year_month")["field"], "direction": "Ascending"}]
}
vp.write_text(json.dumps(d, indent=2), encoding="utf-8")
print("[PBIR] Upgraded Page 5: sorted fraud typologies & chronological trend")

# 2I. Page 6: Unclip k_c & k_sc cards (height 62 -> 82), shift c_map/c_seg down cleanly
for vid in ("sl_r", "sl_t", "sl_s", "k_c", "k_sc"):
    vp = PAGES / f"p06_customer_branch/visuals/{vid}/visual.json"
    d = json.loads(vp.read_text(encoding="utf-8"))
    d["position"]["height"] = 82
    vp.write_text(json.dumps(d, indent=2), encoding="utf-8")
for vid in ("c_map", "c_seg"):
    vp = PAGES / f"p06_customer_branch/visuals/{vid}/visual.json"
    d = json.loads(vp.read_text(encoding="utf-8"))
    d["position"]["y"] = 168
    d["position"]["height"] = 270
    vp.write_text(json.dumps(d, indent=2), encoding="utf-8")
print("[PBIR] Upgraded Page 6: unclipped KPI cards & Dropdown slicers (82px height)")

# 2J. Page 7 (HIGH PRIORITY): FIX BOTH BLANK VISUALS (c_shap & c_fc) using real DAX measures!
vp = PAGES / "p07_ml_predictive/visuals/c_shap/visual.json"
d = json.loads(vp.read_text(encoding="utf-8"))
d["visual"]["visualType"] = "clusteredBarChart"
d["visual"]["query"] = {
    "queryState": {
        "Category": {"projections": [q_col("fact_shap_summary", "feature_name", active=True)]},
        "Y": {"projections": [q_meas("SHAP Mean |Impact|")]},
        "Tooltips": {"projections": [q_meas("SHAP Mean Directional (Defaults)")]},
    },
    "sortDefinition": {
        "sort": [{"field": q_meas("SHAP Mean |Impact|")["field"], "direction": "Descending"}]
    },
}
d.pop("filterConfig", None)
set_title(d["visual"], "Global Exact TreeSHAP Importance (Mean |SHAP| Log-Odds)")
vp.write_text(json.dumps(d, indent=2), encoding="utf-8")

vp = PAGES / "p07_ml_predictive/visuals/c_fc/visual.json"
d = json.loads(vp.read_text(encoding="utf-8"))
d["visual"]["visualType"] = "lineChart"
d["visual"]["query"] = {
    "queryState": {
        "Category": {"projections": [q_col("fact_loss_forecast", "year_month", active=True)]},
        "Y": {"projections": [
            q_meas("Forecast ECL (Actual)"),
            q_meas("Forecast ECL (Projected 2026)"),
            q_meas("Forecast ECL Lower 95% CI"),
            q_meas("Forecast ECL Upper 95% CI"),
        ]},
    },
    "sortDefinition": {
        "sort": [{"field": q_col("fact_loss_forecast", "year_month")["field"], "direction": "Ascending"}]
    },
}
d.pop("filterConfig", None)
set_title(d["visual"], "Monthly ECL Actual (2023-25) & 2026 Forecast w/ 95% CI")
vp.write_text(json.dumps(d, indent=2), encoding="utf-8")

vp = PAGES / "p07_ml_predictive/visuals/c_band/visual.json"
d = json.loads(vp.read_text(encoding="utf-8"))
d["visual"]["query"]["sortDefinition"] = {
    "sort": [{"field": q_col("fact_risk_predictions", "predicted_risk_band")["field"], "direction": "Ascending"}]
}
vp.write_text(json.dumps(d, indent=2), encoding="utf-8")

vp = PAGES / "p07_ml_predictive/visuals/hdr_banner/visual.json"
d = json.loads(vp.read_text(encoding="utf-8"))
d["visual"]["objects"]["general"][0]["properties"]["paragraphs"][1]["textRuns"][0]["value"] = (
    "Predictive Estimates (2025 Holdout, Calibrated XGBoost & Exact TreeSHAP) — Educational Decision-Support Only, Not Observed Outcomes"
)
vp.write_text(json.dumps(d, indent=2), encoding="utf-8")
print("[PBIR] FIXED Page 7 blank visuals: c_shap & c_fc bound to real DAX measures!")

# 2K. Page 8: Honest disclaimer subtitle
vp = PAGES / "p08_stress_test/visuals/hdr_banner/visual.json"
d = json.loads(vp.read_text(encoding="utf-8"))
d["visual"]["objects"]["general"][0]["properties"]["paragraphs"][1]["textRuns"][0]["value"] = (
    "Illustrative Sensitivity Simulator (PD / LGD / Recovery / Rate Shock) — Not a Regulatory CCAR or Basel Stress Model"
)
vp.write_text(json.dumps(d, indent=2), encoding="utf-8")

# 2L. Page 9: Configure Drill-Through pageBinding metadata + clean Back button
p9_path = PAGES / "p09_drillthrough_borrower/page.json"
p9 = json.loads(p9_path.read_text(encoding="utf-8"))
p9["type"] = "Drillthrough"
p9["visibility"] = "HiddenInViewMode"
p9["pageBinding"] = {
    "name": "Borrower360Binding",
    "type": "Drillthrough",
    "parameters": [
        {
            "name": hex20(),
            "boundFilter": "dt_cust_id",
            "fieldExpr": q_col("dim_customer", "customer_id")["field"],
        }
    ],
}
p9["filterConfig"] = {
    "filters": [
        {
            "name": "dt_cust_id",
            "field": q_col("dim_customer", "customer_id")["field"],
            "type": "Categorical",
        }
    ]
}
p9_path.write_text(json.dumps(p9, indent=2), encoding="utf-8")

# Add Back button to p09_drillthrough_borrower
btn_dir = PAGES / "p09_drillthrough_borrower/visuals/btn_back"
btn_dir.mkdir(parents=True, exist_ok=True)
btn_json = {
    "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/visualContainer/2.9.0/schema.json",
    "name": "btn_back",
    "position": {"x": 1168, "y": 14, "z": 500, "height": 36, "width": 96, "tabOrder": 500},
    "visual": {
        "visualType": "actionButton",
        "objects": {
            "icon": [{"properties": {"shapeType": lit("'back'")}, "selector": {"id": "default"}}],
            "text": [{"properties": {"show": lit("true"), "text": lit("'Back'")}, "selector": {"id": "default"}}],
        },
        "visualContainerObjects": {
            "visualLink": [{"properties": {"show": lit("true"), "type": lit("'Back'")}}],
            "background": [{"properties": {"show": lit("true"), "color": solid("#008080")}}],
            "border": [{"properties": {"show": lit("false")}}],
        },
    },
}
(btn_dir / "visual.json").write_text(json.dumps(btn_json, indent=2), encoding="utf-8")
print("[PBIR] Configured Page 9 Borrower 360 Drill-Through pageBinding + Back button")

# 2M. Page 10: Enlarge tooltip canvas (320x184 -> 360x216) so zero labels clip!
p10_path = PAGES / "p10_tooltip_risk/page.json"
p10 = json.loads(p10_path.read_text(encoding="utf-8"))
p10["width"] = 360
p10["height"] = 216
p10["type"] = "Tooltip"
p10["visibility"] = "HiddenInViewMode"
p10["displayOption"] = "ActualSize"
p10_path.write_text(json.dumps(p10, indent=2), encoding="utf-8")
for vid, x, y in [("tk1", 8, 8), ("tk2", 184, 8), ("tk3", 8, 112), ("tk4", 184, 112)]:
    vp = PAGES / f"p10_tooltip_risk/visuals/{vid}/visual.json"
    d = json.loads(vp.read_text(encoding="utf-8"))
    d["position"].update({"x": x, "y": y, "width": 168, "height": 96})
    vp.write_text(json.dumps(d, indent=2), encoding="utf-8")
print("[PBIR] Enlarged Page 10 Tooltip canvas to 360x216 w/ spacious 2x2 cards")

print("\n=== ALL V2 REPAIRS APPLIED SUCCESSFULLY ===")
