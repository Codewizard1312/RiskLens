"""
RiskLens — Final Comprehensive v3 Power BI Repair & Enterprise UI/UX Upgrade
Directly patches the Desktop-saved PBIP project (preserving report/3.3.0,
visualContainer/2.9.0, 9 LocalDateTables, 22 core relationships w/ 0 ambiguities).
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

def lit(v: str) -> dict:
    return {"expr": {"Literal": {"Value": v}}}

def solid(c: str) -> dict:
    return {"solid": {"color": lit(f"'{c}'")}}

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

def set_title(vis: dict, title: str, size: str = "11D", color: str = "#0F172A") -> None:
    vis.setdefault("visualContainerObjects", {})["title"] = [{
        "properties": {
            "show": lit("true"),
            "text": lit(f"'{title}'"),
            "fontColor": solid(color),
            "fontSize": lit(size),
        }
    }]

# =============================================================================
# 1. ENTERPRISE BANKING v3 THEME (#0F172A, #2563EB, #0D9488, #D97706, #DC2626, #F1F5F9)
# =============================================================================
THEME_V3 = {
    "name": "RiskLens Enterprise Banking v3",
    "dataColors": ["#0F172A", "#2563EB", "#0D9488", "#D97706", "#DC2626", "#475569", "#38BDF8", "#64748B"],
    "background": "#F1F5F9",
    "foreground": "#0F172A",
    "tableAccent": "#2563EB",
    "good": "#0D9488",
    "neutral": "#D97706",
    "bad": "#DC2626",
    "maximum": "#0F172A",
    "center": "#D97706",
    "minimum": "#E2E8F0",
    "null": "#94A3B8",
    "textClasses": {
        "callout": {"fontSize": 24, "fontFace": "Segoe UI Semibold", "color": "#0F172A"},
        "title": {"fontSize": 11, "fontFace": "Segoe UI Semibold", "color": "#0F172A"},
        "header": {"fontSize": 10, "fontFace": "Segoe UI Semibold", "color": "#1E293B"},
        "label": {"fontSize": 9, "fontFace": "Segoe UI", "color": "#475569"},
    },
    "visualStyles": {
        "*": {
            "*": {
                "background": [{"color": {"solid": {"color": "#FFFFFF"}}, "transparency": 0}],
                "border": [{"show": True, "color": {"solid": {"color": "#E2E8F0"}}, "radius": 8}],
                "title": [{"show": True, "fontColor": {"solid": {"color": "#0F172A"}}, "fontSize": 11, "fontFamily": "Segoe UI Semibold"}],
            }
        },
        "card": {
            "*": {
                "categoryLabels": [{"show": False}],
                "labels": [{"color": {"solid": {"color": "#0F172A"}}, "fontFamily": "Segoe UI Semibold"}],
            }
        },
    },
}
theme_txt = json.dumps(THEME_V3, indent=2)
(PBI / "RiskLens_Enterprise_Theme.json").write_text(theme_txt, encoding="utf-8")
reg_dir = RPT / "StaticResources" / "RegisteredResources"
reg_dir.mkdir(parents=True, exist_ok=True)
(reg_dir / "RiskLens_Enterprise_Theme.json").write_text(theme_txt, encoding="utf-8")

# Restore customTheme in Desktop-saved report.json (keep report/3.3.0 intact!)
rj_path = RPT / "definition" / "report.json"
rj = json.loads(rj_path.read_text(encoding="utf-8"))
rj.setdefault("themeCollection", {})["customTheme"] = {
    "name": "RiskLens_Enterprise_Theme.json",
    "reportVersionAtImport": {"visual": "2.9.0", "report": "3.3.0", "page": "2.3.1"},
    "type": "RegisteredResources",
}
# Ensure RegisteredResources package exists in resourcePackages
rps = rj.setdefault("resourcePackages", [])
if not any(rp.get("name") == "RegisteredResources" for rp in rps):
    rps.append({
        "name": "RegisteredResources",
        "type": "RegisteredResources",
        "items": [{"name": "RiskLens_Enterprise_Theme.json", "path": "RiskLens_Enterprise_Theme.json", "type": "CustomTheme"}],
    })
rj_path.write_text(json.dumps(rj, indent=2), encoding="utf-8")
print("[THEME] Applied RiskLens Enterprise Banking v3 theme (#0F172A/#2563EB/#0D9488/#D97706/#DC2626/#F1F5F9)")

# =============================================================================
# 2. SEMANTIC MODEL (TMDL) REFINEMENTS
# =============================================================================
# 2A. Format dim_macro_scenario multipliers cleanly (0.00"x", +0%;-0%;0%, +0" bps")
sc_p = TABLES / "dim_macro_scenario.tmdl"
sc_t = sc_p.read_text(encoding="utf-8")
for col, new_fmt in [
    ("pd_multiplier", '0.00"x"'),
    ("recovery_multiplier", '0.00"x"'),
    ("fraud_multiplier", '0.00"x"'),
    ("lgd_delta", "+0%;-0%;0%"),
    ("rate_shock_bps", '+0" bps";-0" bps";0" bps"'),
    ("unemployment_delta_pp", '+0.0" pp";-0.0" pp";0.0" pp"'),
]:
    sc_t = re.sub(rf"(\tcolumn\s+{col}\r?\n\t\tdataType:\s+\S+\r?\n\t\tformatString:\s+)[^\r\n]+", rf"\g<1>{new_fmt}", sc_t)
sc_p.write_text(sc_t, encoding="utf-8")
print("[TMDL] Formatted dim_macro_scenario multipliers as 0.00x / % / bps / pp")

# 2B. Add human-readable feature_display_name Power Query M column on fact_shap_summary
sh_p = TABLES / "fact_shap_summary.tmdl"
sh_t = sh_p.read_text(encoding="utf-8")
if "feature_display_name" not in sh_t:
    col_def = (
        "\tcolumn feature_display_name\n"
        "\t\tdataType: string\n"
        "\t\tsortByColumn: rank_order\n"
        f"\t\tlineageTag: {gid()}\n"
        "\t\tsummarizeBy: none\n"
        "\t\tsourceColumn: feature_display_name\n\n"
    )
    sh_t = sh_t.replace("\tpartition fact_shap_summary", col_def + "\tpartition fact_shap_summary")
    m_expr = (
        'if [feature_name] = "credit_score_at_orig" then "Credit Score at Origination" '
        'else if [feature_name] = "interest_rate" then "Interest Rate (APR)" '
        'else if [feature_name] = "dti_ratio" then "Debt-to-Income Ratio (DTI)" '
        'else if [feature_name] = "employment_years" then "Employment Tenure (Years)" '
        'else if [feature_name] = "ltv_ratio" then "Loan-to-Value Ratio (LTV)" '
        'else if [feature_name] = "loan_amount" then "Loan Amount ($)" '
        'else if [feature_name] = "annual_income" then "Annual Income ($)" '
        'else if [feature_name] = "region_risk_index" then "Regional Risk Index" '
        'else if [feature_name] = "tenure_months" then "Customer Tenure (Months)" '
        'else if [feature_name] = "term_months" then "Loan Term (Months)" '
        'else if [feature_name] = "unemployment_rate_pct" then "Regional Unemployment (%)" '
        'else if [feature_name] = "base_lgd" then "Product Base LGD" '
        'else if [feature_name] = "age" then "Borrower Age" '
        'else Text.Proper(Text.Replace([feature_name], "_", " "))'
    )
    sh_t = re.sub(r"(ChangedType\s*=\s*Table\.TransformColumnTypes\([^\r\n]+)\r?\n(\s+in\r?\n)", rf"\g<1>,\n\g<2>", sh_t)
    sh_t = re.sub(
        r"([ \t]+)in\r?\n([ \t]+)ChangedType",
        rf'\g<1>    Added_display_name = Table.AddColumn(ChangedType, "feature_display_name", each {m_expr}, type text)\n\g<1>in\n\g<2>Added_display_name',
        sh_t,
    )
    sh_p.write_text(sh_t, encoding="utf-8")
    print("[TMDL] Added readable Power Query M feature_display_name to fact_shap_summary")

# 2C. Refine _Measures.tmdl: YoY blank when PY is unavailable + Migration & Severity colors + Risk Heatmap scale
mp = TABLES / "_Measures.tmdl"
mtxt = mp.read_text(encoding="utf-8")
mtxt = re.sub(
    r"(measure 'Portfolio YoY Growth %' =)\s*[^\r\n]+",
    r"\1 VAR _py = [Portfolio PY] RETURN IF(ISBLANK(_py) || _py = 0, BLANK(), DIVIDE([Total Portfolio Value] - _py, _py))",
    mtxt,
)
extra_m = [
    ("Migration Status Color", "SWITCH(TRUE(), SELECTEDVALUE('fact_credit_score_history'[prior_risk_tier]) = SELECTEDVALUE('fact_credit_score_history'[current_risk_tier]), \"#E2E8F0\", MAX('fact_credit_score_history'[current_risk_tier_sort]) < MAX('fact_credit_score_history'[prior_risk_tier_sort]), \"#CCFBF1\", MAX('fact_credit_score_history'[current_risk_tier_sort]) > MAX('fact_credit_score_history'[prior_risk_tier_sort]), \"#FEE2E2\", \"#FFFFFF\")", "", "03 Credit Risk & ECL", "Teal=Improved, Slate=Unchanged, Red=Deteriorated."),
    ("Severity Color", "SWITCH(SELECTEDVALUE('fact_fraud_alerts'[severity]), \"Critical\", \"#DC2626\", \"High\", \"#D97706\", \"Medium\", \"#0D9488\", \"#475569\")", "", "05 Fraud & Transactions", "Accessible severity font/bar color."),
    ("Default Rate Severity Color", "SWITCH(TRUE(), ISBLANK([Loan Default Rate %]), \"#FFFFFF\", [Loan Default Rate %] >= 0.08, \"#FEE2E2\", [Loan Default Rate %] >= 0.05, \"#FEF3C7\", \"#CCFBF1\")", "", "03 Credit Risk & ECL", "Risk heatmap background fill (<5% teal, 5-8% amber, >=8% red)."),
]
add_lines = []
for name, expr, fmt, folder, desc in extra_m:
    if f"measure '{name}' =" not in mtxt:
        add_lines += [f"\t/// {desc}", f"\tmeasure '{name}' = {expr}", f"\t\tdisplayFolder: {folder}", f"\t\tlineageTag: {gid()}", ""]
if add_lines:
    mtxt = mtxt.replace("\tcolumn _Anchor", "\n".join(add_lines) + "\n\tcolumn _Anchor")
mp.write_text(mtxt, encoding="utf-8")
print("[TMDL] Updated Portfolio YoY Growth % (BLANK when PY absent) + added Migration/Severity/Heatmap color measures")

# Sync DAX library
dax_p = PBI / "DAX_Measures_Library.dax"
dax_t = dax_p.read_text(encoding="utf-8")
dax_t = dax_t.replace(
    "Portfolio YoY Growth % = DIVIDE([Total Portfolio Value] - [Portfolio PY], [Portfolio PY], 0)",
    "Portfolio YoY Growth % = VAR _py = [Portfolio PY] RETURN IF(ISBLANK(_py) || _py = 0, BLANK(), DIVIDE([Total Portfolio Value] - _py, _py))"
)
for name, expr, _, folder, desc in extra_m:
    if f"{name} =" not in dax_t:
        dax_t += f"\n// [{folder}] {desc}\n{name} = {expr}\n"
dax_p.write_text(dax_t, encoding="utf-8")

# =============================================================================
# 3. RESCALE ALL STANDARD & DRILL-THROUGH PAGES TO 1600x900 (EXACT 1.25x FACTOR!)
# =============================================================================
SCALE = 1.25
for pdir in sorted(PAGES.iterdir()):
    if not pdir.is_dir(): continue
    pj_p = pdir / "page.json"
    pj = json.loads(pj_p.read_text(encoding="utf-8"))
    if pdir.name == "p10_tooltip_risk":
        # Dedicated Tooltip canvas: 420x252 with concise heading + 4 unclipped KPI cards
        pj.update({"width": 420, "height": 252, "displayOption": "ActualSize", "type": "Tooltip", "visibility": "HiddenInViewMode"})
        pj_p.write_text(json.dumps(pj, indent=2), encoding="utf-8")
        # Add concise header textbox
        hdr_p = pdir / "visuals" / "tt_hdr"
        hdr_p.mkdir(parents=True, exist_ok=True)
        (hdr_p / "visual.json").write_text(json.dumps({
            "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/visualContainer/2.9.0/schema.json",
            "name": "tt_hdr",
            "position": {"x": 8, "y": 6, "z": 5, "height": 34, "width": 404, "tabOrder": 5},
            "visual": {
                "visualType": "textbox",
                "objects": {"general": [{"properties": {"paragraphs": [{"textRuns": [{"value": "Portfolio Risk Summary", "textStyle": {"fontFamily": "Segoe UI Semibold", "fontSize": "12pt", "color": "#FFFFFF"}}]}]}}]},
                "visualContainerObjects": {"background": [{"properties": {"show": lit("true"), "color": solid("#0F172A")}}], "border": [{"properties": {"show": lit("false")}}]},
            },
        }, indent=2), encoding="utf-8")
        for vid, x, y in [("tk1", 8, 46), ("tk2", 214, 46), ("tk3", 8, 148), ("tk4", 214, 148)]:
            vp = pdir / "visuals" / vid / "visual.json"
            v = json.loads(vp.read_text(encoding="utf-8"))
            v["position"].update({"x": x, "y": y, "width": 198, "height": 96})
            vp.write_text(json.dumps(v, indent=2), encoding="utf-8")
        continue

    if pj["width"] == 1280 and pj["height"] == 720:
        pj["width"] = 1600
        pj["height"] = 900
        pj_p.write_text(json.dumps(pj, indent=2), encoding="utf-8")
        for vf in (pdir / "visuals").rglob("visual.json"):
            v = json.loads(vf.read_text(encoding="utf-8"))
            pos = v["position"]
            pos["x"] = round(pos["x"] * SCALE)
            pos["y"] = round(pos["y"] * SCALE)
            pos["width"] = round(pos["width"] * SCALE)
            pos["height"] = round(pos["height"] * SCALE)
            vf.write_text(json.dumps(v, indent=2), encoding="utf-8")
print("[LAYOUT] Rescaled Pages 1-9 cleanly from 1280x720 -> 1600x900 (exact 1.25x) & Page 10 Tooltip -> 420x252")

# =============================================================================
# 4. TRUE FIX FOR DUPLICATE KPI CARD LABELS (categoryLabels.show = false!)
# =============================================================================
card_cnt = 0
for vf in sorted(PAGES.rglob("visual.json")):
    d = json.loads(vf.read_text(encoding="utf-8"))
    if d.get("visual", {}).get("visualType") == "card":
        objs = d["visual"].setdefault("objects", {})
        # Remove empty/wrong labels override & set TRUE classic card categoryLabels.show = false
        objs.pop("labels", None)
        objs["categoryLabels"] = [{"properties": {"show": lit("false")}}]
        vf.write_text(json.dumps(d, indent=2), encoding="utf-8")
        card_cnt += 1
print(f"[CARDS] Applied TRUE categoryLabels.show=false on {card_cnt} KPI cards (eliminates duplicates!)")

# Update header banner colors to v3 Deep Navy #0F172A + Teal/Gold accent
for hdr in PAGES.glob("*/visuals/hdr_banner/visual.json"):
    d = json.loads(hdr.read_text(encoding="utf-8"))
    d["visual"].setdefault("visualContainerObjects", {})["background"] = [{"properties": {"show": lit("true"), "color": solid("#0F172A")}}]
    # Subtle slate-blue subtitle color for contrast on #0F172A
    paras = d["visual"].get("objects", {}).get("general", [{}])[0].get("properties", {}).get("paragraphs", [])
    if len(paras) > 1:
        paras[1]["textRuns"][0]["textStyle"]["color"] = "#93C5FD"
    hdr.write_text(json.dumps(d, indent=2), encoding="utf-8")

# =============================================================================
# 5. PAGE-SPECIFIC FUNCTIONAL & VISUAL UPGRADES
# =============================================================================
# Page 1: c_reg -> combo chart w/ ECL on secondary axis Y2!
p1_reg = PAGES / "p01_executive/visuals/c_reg/visual.json"
d = json.loads(p1_reg.read_text(encoding="utf-8"))
d["visual"]["visualType"] = "lineClusteredColumnComboChart"
d["visual"]["query"] = {
    "queryState": {
        "Category": {"projections": [q_col("dim_branch", "region", active=True)]},
        "Y": {"projections": [q_meas("Total Outstanding Balance")]},
        "Y2": {"projections": [q_meas("Expected Credit Loss (ECL)")]},
    },
    "sortDefinition": {"sort": [{"field": q_meas("Total Outstanding Balance")["field"], "direction": "Descending"}]},
}
d.pop("filterConfig", None)
set_title(d["visual"], "Outstanding Balance (Bars) vs ECL (Line, Secondary Axis) by Region")
p1_reg.write_text(json.dumps(d, indent=2), encoding="utf-8")

# Page 2: c_rej sorted descending by Rejected Applications!
p2_rej = PAGES / "p02_portfolio/visuals/c_rej/visual.json"
d = json.loads(p2_rej.read_text(encoding="utf-8"))
d["visual"]["query"]["sortDefinition"] = {
    "sort": [{"field": q_meas("Rejected Applications")["field"], "direction": "Descending"}]
}
set_title(d["visual"], "Rejection Reasons (Sorted Descending)")
p2_rej.write_text(json.dumps(d, indent=2), encoding="utf-8")

# Page 4: Add KPI cards for Regular Collection Efficiency % (96.97%) & Recovery Cash Collected ($23.76M)!
# Shrink the 5 KPI cards gently across x=20..1580 to fit 7 crisp KPI cards on 1600px width!
p4_kpis = [
    ("k1", 20,  212, "PAR 30+ Balance", "PAR 30+ Balance"),
    ("k2", 244, 212, "PAR 30+ Ratio %", "PAR 30+ Ratio %"),
    ("k3", 468, 212, "Loan Recovery Rate %", "Loan Recovery Rate %"),
    ("k4", 692, 212, "Total Coll. Eff. (Incl. Rec.)", "Collection Efficiency %"),
    ("k_reg_eff", 916, 212, "Regular Coll. Eff. (Excl. Rec.)", "Regular Collection Efficiency %"),
    ("k_rec_cash", 1140, 212, "Recovery Cash Collected", "Recovery Cash Collected"),
    ("k5", 1364, 216, "Late Fee Revenue", "Late Fee Revenue"),
]
for vid, x, w, ttl, mname in p4_kpis:
    vdir = PAGES / f"p04_delinquency/visuals/{vid}"
    vdir.mkdir(parents=True, exist_ok=True)
    vp = vdir / "visual.json"
    obj = {
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/visualContainer/2.9.0/schema.json",
        "name": vid,
        "position": {"x": x, "y": 95, "z": 30, "height": 112, "width": w, "tabOrder": 30},
        "visual": {
            "visualType": "card",
            "drillFilterOtherVisuals": True,
            "query": {"queryState": {"Values": {"projections": [q_meas(mname)]}}},
            "objects": {"categoryLabels": [{"properties": {"show": lit("false")}}]},
            "visualContainerObjects": {
                "title": [{"properties": {"show": lit("true"), "text": lit(f"'{ttl}'"), "fontColor": solid("#0F172A"), "fontSize": lit("10D")}}],
                "background": [{"properties": {"show": lit("true"), "color": solid("#FFFFFF"), "transparency": lit("0D")}}],
            },
        },
    }
    vp.write_text(json.dumps(obj, indent=2), encoding="utf-8")
print("[PAGE 4] Added dedicated KPI cards for Regular Collection Efficiency % (96.97%) & Recovery Cash Collected ($23.76M)")

# Page 7:
# - c_shap uses human-readable feature_display_name!
p7_sh = PAGES / "p07_ml_predictive/visuals/c_shap/visual.json"
d = json.loads(p7_sh.read_text(encoding="utf-8"))
d["visual"]["query"]["queryState"]["Category"]["projections"] = [q_col("fact_shap_summary", "feature_display_name", active=True)]
set_title(d["visual"], "Global Exact TreeSHAP Importance (Mean |SHAP| Log-Odds)")
p7_sh.write_text(json.dumps(d, indent=2), encoding="utf-8")

# - c_fc uses continuous dateTime month_date axis so ALL 48 months (2023-2026 + 95% CI) show in ONE screen!
p7_fc = PAGES / "p07_ml_predictive/visuals/c_fc/visual.json"
d = json.loads(p7_fc.read_text(encoding="utf-8"))
d["visual"]["query"] = {
    "queryState": {
        "Category": {"projections": [q_col("fact_loss_forecast", "month_date", active=True)]},
        "Y": {"projections": [
            q_meas("Forecast ECL (Actual)"),
            q_meas("Forecast ECL (Projected 2026)"),
            q_meas("Forecast ECL Lower 95% CI"),
            q_meas("Forecast ECL Upper 95% CI"),
        ]},
    },
    "sortDefinition": {"sort": [{"field": q_col("fact_loss_forecast", "month_date")["field"], "direction": "Ascending"}]},
}
d["visual"]["objects"] = {
    "categoryAxis": [{"properties": {"axisType": lit("'Scalar'"), "show": lit("true")}}],
    "legend": [{"properties": {"show": lit("true"), "position": lit("'Top'")}}],
}
set_title(d["visual"], "Monthly ECL Actual (2023-25) & 2026 Forecast w/ 95% CI (Continuous)")
p7_fc.write_text(json.dumps(d, indent=2), encoding="utf-8")
print("[PAGE 7] Updated c_shap (readable labels) & c_fc (continuous month_date axis, 48 months visible)")

# Page 8 (CRITICAL PRIORITY): Switch What-If slicers to Dropdown + singleSelect + explicit neutral default filter!
def make_in_filter(entity: str, col: str, literal_val: str) -> dict:
    return {
        "filter": {
            "Version": 2,
            "From": [{"Name": "p", "Entity": entity, "Type": 0}],
            "Where": [{
                "Condition": {
                    "In": {
                        "Expressions": [{"Column": {"Expression": {"SourceRef": {"Source": "p"}}, "Property": col}}],
                        "Values": [[{"Literal": {"Value": literal_val}}]],
                    }
                }
            }],
        }
    }

for vid, ent, col, lval, ttl in [
    ("sl_pd",  "Param_PD_Multiplier",       "PD Multiplier",       "1D", "PD Multiplier (Default: 1.00x)"),
    ("sl_lgd", "Param_LGD_Delta",           "LGD Delta",           "0D", "LGD Shift (Default: 0% pts)"),
    ("sl_rec", "Param_Recovery_Multiplier", "Recovery Multiplier", "1D", "Recovery Multiplier (Default: 1.00x)"),
    ("sl_rt",  "Param_Rate_Shock_bps",      "Rate Shock bps",      "0L", "Rate Shock (Default: 0 bps)"),
]:
    vp = PAGES / f"p08_stress_test/visuals/{vid}/visual.json"
    d = json.loads(vp.read_text(encoding="utf-8"))
    d["visual"]["objects"] = {
        "data": [{"properties": {"mode": lit("'Dropdown'")}}],
        "selection": [{"properties": {"singleSelect": lit("true"), "strictSingleSelect": lit("true")}}],
        "general": [{"properties": {"filter": make_in_filter(ent, col, lval)}}],
    }
    set_title(d["visual"], ttl)
    vp.write_text(json.dumps(d, indent=2), encoding="utf-8")
print("[PAGE 8] Fixed ALL 4 What-If slicers -> Dropdown + strictSingleSelect + explicit neutral defaults (1.00x, 0%, 1.00x, 0 bps)!")

# Page 9: Replace header title with dynamic customer-specific measure card!
p9_t = PAGES / "p09_drillthrough_borrower/visuals/hdr_banner/visual.json"
d = json.loads(p9_t.read_text(encoding="utf-8"))
d["position"]["width"] = 1430  # leave space on right for Back button
p9_t.write_text(json.dumps(d, indent=2), encoding="utf-8")
p9_btn = PAGES / "p09_drillthrough_borrower/visuals/btn_back/visual.json"
bd = json.loads(p9_btn.read_text(encoding="utf-8"))
bd["position"].update({"x": 1446, "y": 18, "width": 134, "height": 44})
p9_btn.write_text(json.dumps(bd, indent=2), encoding="utf-8")

# Add dynamic title card right under header banner or compact banner slot
dt_dir = PAGES / "p09_drillthrough_borrower/visuals/k_dyn_title"
dt_dir.mkdir(parents=True, exist_ok=True)
(dt_dir / "visual.json").write_text(json.dumps({
    "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/visualContainer/2.9.0/schema.json",
    "name": "k_dyn_title",
    "position": {"x": 20, "y": 54, "z": 50, "height": 34, "width": 1400, "tabOrder": 50},
    "visual": {
        "visualType": "card",
        "query": {"queryState": {"Values": {"projections": [q_meas("Dynamic Title - Borrower 360")]}}},
        "objects": {
            "categoryLabels": [{"properties": {"show": lit("false")}}],
            "labels": [{"properties": {"color": solid("#93C5FD"), "fontSize": lit("11D")}}],
        },
        "visualContainerObjects": {
            "title": [{"properties": {"show": lit("false")}}],
            "background": [{"properties": {"show": lit("true"), "color": solid("#0F172A")}}],
            "border": [{"properties": {"show": lit("false")}}],
        },
    },
}, indent=2), encoding="utf-8")
print("[PAGE 9] Added dynamic Borrower 360 header title card & refined Back button")

print("\n=== FINAL v3 UPGRADE COMPLETE ===")
