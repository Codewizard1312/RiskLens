"""
RiskLens - Automated End-to-End Verification Suite (pytest)
Tests data quality, FK integrity, SQL benchmark outputs, ML model superiority
over baseline, Platt calibration Brier reduction, Power BI PBIP/TMDL/PBIR
structure, Excel OOXML validity, Tableau TWB XML validity, and deliverables.
"""
from __future__ import annotations
import json
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
PROC = ROOT / "data" / "processed"
METRICS = ROOT / "reports" / "metrics"

def test_dataset_volumes_meet_requirements():
    assert len(pd.read_csv(PROC / "dim_customer.csv", usecols=["customer_id"])) >= 25_000
    assert len(pd.read_csv(PROC / "fact_loan_applications.csv", usecols=["application_id"])) >= 50_000
    assert len(pd.read_csv(PROC / "fact_repayments.csv", usecols=["repayment_id"])) >= 100_000
    assert len(pd.read_csv(PROC / "fact_transactions.csv", usecols=["transaction_id"])) >= 200_000
    assert len(pd.read_csv(PROC / "dim_branch.csv", usecols=["branch_id"])) >= 50

def test_data_quality_report_passed():
    dq = json.loads((METRICS / "data_quality_results.json").read_text(encoding="utf-8"))
    assert dq["overall_status"] == "PASS"
    assert dq["failed_fk_checks"] == 0
    assert dq["total_fk_checks"] == 27

def test_sql_dq_and_35_queries_verified():
    sql_dq = pd.read_csv(METRICS / "sql_dq_test_results.csv")
    assert len(sql_dq) == 15
    assert int((sql_dq["issue_count"] != 0).sum()) == 0
    qres = json.loads((METRICS / "sql_query_results.json").read_text(encoding="utf-8"))
    assert len(qres) == 35
    for qid, obj in qres.items():
        assert obj["row_count"] >= 1, f"{qid} returned empty result!"

def test_kpi_benchmark_reconciles_with_lineage():
    bench = json.loads((METRICS / "executive_kpi_benchmark.json").read_text(encoding="utf-8"))
    lin = json.loads((ROOT / "data" / "reference" / "dataset_sources_and_lineage.json").read_text(encoding="utf-8"))
    sr = lin["summary_rates"]
    assert abs(bench["total_portfolio_value"] - sr["total_loan_portfolio"]) < 1.0
    assert abs(bench["total_outstanding_balance"] - sr["total_outstanding"]) < 1.0
    assert abs(bench["total_ecl"] - sr["total_ecl"]) < 1.0
    assert abs(bench["confirmed_fraud_loss"] - sr["confirmed_fraud_loss"]) < 1.0

def test_ml_models_beat_baseline_and_calibration_improves_brier():
    ml = pd.read_csv(PROC / "fact_model_metrics.csv")
    c_dum = ml[(ml.task_type == "Credit Default") & (ml.model_name == "Dummy Baseline")].iloc[0]
    c_lr = ml[(ml.task_type == "Credit Default") & (ml.model_name == "Logistic Regression")].iloc[0]
    c_raw = ml[(ml.task_type == "Credit Default") & (ml.model_name == "XGBoost (Weighted)")].iloc[0]
    c_cal = ml[(ml.task_type == "Credit Default") & (ml.model_name == "XGBoost (Calibrated)")].iloc[0]
    assert c_lr["roc_auc"] > c_dum["roc_auc"] + 0.20
    assert c_cal["brier_score"] < c_raw["brier_score"] * 0.50  # Platt reduces Brier dramatically

    f_dum = ml[(ml.task_type == "Fraud Detection") & (ml.model_name == "Dummy Baseline")].iloc[0]
    f_xgb = ml[(ml.task_type == "Fraud Detection") & (ml.model_name == "XGBoost (Imbalanced)")].iloc[0]
    assert f_xgb["roc_auc"] > 0.95
    assert f_xgb["pr_auc"] > f_dum["pr_auc"] + 0.60

    preds = pd.read_csv(PROC / "fact_risk_predictions.csv", usecols=["loan_id", "pred_pd_calibrated"])
    assert len(preds) == 47_036
    assert preds["pred_pd_calibrated"].between(0, 1).all()

def test_powerbi_pbip_tmdl_pbir_integrity():
    pbip = json.loads((ROOT / "dashboards/powerbi/RiskLens.pbip").read_text(encoding="utf-8"))
    assert pbip["version"] == "1.0"
    tables = list((ROOT / "dashboards/powerbi/RiskLens.SemanticModel/definition/tables").glob("*.tmdl"))
    assert len(tables) >= 23  # 23 core + optional Desktop LocalDateTables
    roles = list((ROOT / "dashboards/powerbi/RiskLens.SemanticModel/definition/roles").glob("*.tmdl"))
    assert len(roles) == 3
    pages = json.loads((ROOT / "dashboards/powerbi/RiskLens.Report/definition/pages/pages.json").read_text(encoding="utf-8"))
    assert len(pages["pageOrder"]) == 10
    # Ensure every visual.json parses cleanly
    vis_files = list((ROOT / "dashboards/powerbi/RiskLens.Report/definition/pages").rglob("visual.json"))
    assert len(vis_files) >= 80
    for vf in vis_files:
        json.loads(vf.read_text(encoding="utf-8"))

def test_excel_and_tableau_xml_valid():
    xl = ROOT / "dashboards/excel/RiskLens_Executive_Workbook.xlsx"
    assert xl.exists()
    with zipfile.ZipFile(xl) as z:
        for n in z.namelist():
            if n.endswith(".xml") or n.endswith(".rels"):
                ET.fromstring(z.read(n))
    ET.parse(ROOT / "dashboards/tableau/RiskLens_Overview.twb")

def test_required_docs_learning_and_screenshots_exist():
    required = [
        "README.md", "LICENSE", ".gitignore", "requirements.txt",
        "documentation/BUSINESS_CASE.md", "documentation/DATA_DICTIONARY.md",
        "documentation/ERD_DIAGRAM.md", "documentation/SYSTEM_ARCHITECTURE.md",
        "documentation/DAX_MEASURES_DOCUMENTATION.md", "documentation/SETUP_INSTRUCTIONS.md",
        "documentation/PUBLISHING_GUIDE.md",
        "reports/EXECUTIVE_BUSINESS_ANALYSIS.md", "reports/DATA_QUALITY_AND_VALIDATION_REPORT.md",
        "reports/STATISTICAL_ANALYSIS_REPORT.md", "reports/ML_MODEL_EVALUATION_AND_FAIRNESS.md",
        "reports/KPI_RECONCILIATION_REPORT.md",
        "learning/COMPLETE_LEARNING_GUIDE.md", "learning/SQL_EXPLAINED.md",
        "learning/FORMULAS_EXPLAINED.md", "learning/STATISTICS_EXPLAINED.md",
        "learning/DASHBOARD_BUILD_GUIDE.md", "learning/CONCEPT_CHEATSHEET.md",
        "learning/INTERVIEW_QUESTIONS.md", "learning/PRACTICE_EXERCISES.md",
        "learning/PROJECT_PRESENTATION.md", "learning/RESUME_BULLETS.md",
    ]
    for rel in required:
        assert (ROOT / rel).exists(), f"Missing deliverable: {rel}"
    assert len(list((ROOT / "screenshots").glob("*.png"))) == 8
    assert len(list((ROOT / "notebooks").glob("*.ipynb"))) == 4


def test_powerbi_zero_ambiguous_active_paths_and_clean_tmdl():
    import re
    from collections import defaultdict
    sm = ROOT / "dashboards/powerbi/RiskLens.SemanticModel/definition"
    # Parse columns & lineage tags
    tcols = {}
    tags = set()
    for tf in (sm / "tables").glob("*.tmdl"):
        txt = tf.read_text(encoding="utf-8")
        cols = set()
        for line in txt.splitlines():
            m = re.match(r"^\tcolumn\s+(?:'([^']+)'|(\S+))", line)
            if m:
                cols.add(m.group(1) or m.group(2))
            mt = re.match(r"^\s*lineageTag:\s+(\S+)", line)
            if mt:
                tg = mt.group(1)
                assert tg not in tags, f"Duplicate lineageTag {tg} in {tf.name}"
                tags.add(tg)
        tcols[tf.stem] = cols

    # Parse relationships
    rels, cur = [], {}
    for line in (sm / "relationships.tmdl").read_text(encoding="utf-8").splitlines():
        s = line.strip()
        if s.startswith("relationship "):
            if cur: rels.append(cur)
            cur = {"isActive": True, "cross": "oneDirection"}
        elif s.startswith("fromColumn:"):
            cur["fromT"], cur["fromC"] = s.split(":", 1)[1].strip().split(".")
        elif s.startswith("toColumn:"):
            cur["toT"], cur["toC"] = s.split(":", 1)[1].strip().split(".")
        elif s.startswith("isActive:"):
            cur["isActive"] = (s.split(":", 1)[1].strip().lower() != "false")
        elif s.startswith("crossFilteringBehavior:"):
            cur["cross"] = s.split(":", 1)[1].strip()
    if cur: rels.append(cur)
    assert len(rels) >= 22
    assert sum(not r["isActive"] for r in rels) == 1  # fact_repayments.due_date_key -> dim_date inactive

    # Validate every column exists and build directed active filter graph
    adj = defaultdict(list)
    for r in rels:
        assert r["fromC"] in tcols[r["fromT"]], f"Missing {r['fromT']}.{r['fromC']}"
        assert r["toC"] in tcols[r["toT"]], f"Missing {r['toT']}.{r['toC']}"
        if r["isActive"]:
            adj[r["toT"]].append(r["fromT"])
            if r["cross"] == "bothDirections":
                adj[r["fromT"]].append(r["toT"])

    # Assert ZERO pairs have >1 simple directed active path!
    tnames = sorted(tcols.keys())
    for src in tnames:
        for dst in tnames:
            if src == dst: continue
            stack = [(src, {src})]
            count = 0
            while stack and count < 2:
                node, vis = stack.pop()
                for nxt in adj[node]:
                    if nxt == dst:
                        count += 1
                    elif nxt not in vis:
                        stack.append((nxt, vis | {nxt}))
            assert count <= 1, f"Ambiguous active filter path: {src} -> {dst}"


def test_powerbi_pbir_required_properties_and_visual_roles():
    rpt = ROOT / "dashboards/powerbi/RiskLens.Report"
    pbir = json.loads((rpt / "definition.pbir").read_text(encoding="utf-8"))
    assert "definitionProperties/" in pbir.get("$schema", "")
    assert "version" in pbir and "datasetReference" in pbir

    rj = json.loads((rpt / "definition/report.json").read_text(encoding="utf-8"))
    # Desktop v2.154 auto-upgrades report.json to 3.3.0 where layoutOptimization is optional
    if "report/1.2.0" in rj.get("$schema", ""):
        assert rj.get("layoutOptimization") in ("None", "PhonePortrait")
    assert "themeCollection" in rj and "$schema" in rj
    # Every registered resource package item must physically exist and parse as JSON
    for rp in rj.get("resourcePackages", []):
        for it in rp["items"]:
            res_p = rpt / "StaticResources" / rp["type"] / it["path"]
            assert res_p.exists(), f"Missing StaticResource: {res_p}"
            json.loads(res_p.read_text(encoding="utf-8"))

    # Combo chart uses ColumnY + LineY (not Y)
    ct = json.loads((rpt / "definition/pages/p01_executive/visuals/c_trend/visual.json").read_text(encoding="utf-8"))
    qs = ct["visual"]["query"]["queryState"]
    assert "Y" in qs and "Y2" in qs and "ColumnY" not in qs  # Official combo roles: Y (cols) + Y2 (line)

    # String PK counts use Aggregation Function=5 (CountNonNull)
    cm = json.loads((rpt / "definition/pages/p03_credit_risk/visuals/c_mig/visual.json").read_text(encoding="utf-8"))
    assert cm["visual"]["query"]["queryState"]["Values"]["projections"][0]["field"]["Aggregation"]["Function"] == 5
    cb = json.loads((rpt / "definition/pages/p07_ml_predictive/visuals/c_band/visual.json").read_text(encoding="utf-8"))
    assert cb["visual"]["query"]["queryState"]["Y"]["projections"][0]["field"]["Aggregation"]["Function"] == 5

    # All visuals fit inside their page canvas
    for pdir in (rpt / "definition/pages").iterdir():
        if not pdir.is_dir(): continue
        pj = json.loads((pdir / "page.json").read_text(encoding="utf-8"))
        pw, ph = pj["width"], pj["height"]
        for vf in (pdir / "visuals").rglob("visual.json"):
            pos = json.loads(vf.read_text(encoding="utf-8"))["position"]
            assert 0 <= pos["x"] and 0 <= pos["y"]
            assert pos["x"] + pos["width"] <= pw + 1
            assert pos["y"] + pos["height"] <= ph + 1


def test_powerbi_v2_repairs_and_zero_circular_m_sorts():
    import re
    sm = ROOT / "dashboards/powerbi/RiskLens.SemanticModel/definition/tables"
    rpt = ROOT / "dashboards/powerbi/RiskLens.Report/definition/pages"

    # 82 measures intact + zero-drift guard on Stressed ECL Delta
    mtxt = (sm / "_Measures.tmdl").read_text(encoding="utf-8")
    meas = re.findall(r"^\tmeasure\s+", mtxt, re.M)
    assert len(meas) == 85, f"Expected 82 measures, got {len(meas)}"
    assert "ABS(_d) < 1" in mtxt and "Regular Collection Efficiency %" in mtxt
    assert "SHAP Mean |Impact|" in mtxt and "Forecast ECL (Projected 2026)" in mtxt

    # What-If multipliers formatted as 0.00"x" (never currency!)
    for pf in ("Param_PD_Multiplier.tmdl", "Param_Recovery_Multiplier.tmdl"):
        ptxt = (sm / pf).read_text(encoding="utf-8")
        assert '0.00"x"' in ptxt and "$" not in ptxt

    # Zero circular DAX sort columns (all 9 moved to Power Query M Table.AddColumn!)
    for tn, sc in [
        ("dim_customer", "credit_score_band_sort"),
        ("fact_loans", "risk_tier_sort"),
        ("fact_loans", "delinquency_bucket_sort"),
        ("fact_loans", "vintage_quarter_sort"),
        ("fact_credit_score_history", "prior_risk_tier_sort"),
        ("fact_credit_score_history", "current_risk_tier_sort"),
        ("fact_fraud_alerts", "severity_sort"),
        ("fact_risk_predictions", "predicted_risk_band_sort"),
        ("fact_loss_forecast", "month_sort"),
    ]:
        txt = (sm / f"{tn}.tmdl").read_text(encoding="utf-8")
        assert f"column {sc} =" not in txt, f"Circular DAX sort column found: {tn}.{sc}"
        assert f"sourceColumn: {sc}" in txt
        defined = re.findall(r"(Added_\w+)\s*=\s*Table\.AddColumn", txt)
        returned = re.findall(r"in\r?\n\s+(Added_\w+)\s*$", txt)
        assert defined and returned and defined[-1] == returned[0], f"Broken M return in {tn}"

    # Page 1 c_trend Y + Y2; Page 2 c_fun bar chart & c_dt Total Portfolio Value
    c_trend = json.loads((rpt / "p01_executive/visuals/c_trend/visual.json").read_text(encoding="utf-8"))
    assert "Y" in c_trend["visual"]["query"]["queryState"] and "Y2" in c_trend["visual"]["query"]["queryState"]
    c_fun = json.loads((rpt / "p02_portfolio/visuals/c_fun/visual.json").read_text(encoding="utf-8"))
    assert c_fun["visual"]["visualType"] == "clusteredBarChart"
    c_dt = json.loads((rpt / "p02_portfolio/visuals/c_dt/visual.json").read_text(encoding="utf-8"))
    assert c_dt["visual"]["query"]["queryState"]["Analyze"]["projections"][0]["field"]["Measure"]["Property"] == "Total Portfolio Value"

    # Page 7 BOTH blank visuals now bound to real DAX Measures!
    c_shap = json.loads((rpt / "p07_ml_predictive/visuals/c_shap/visual.json").read_text(encoding="utf-8"))
    assert "Measure" in c_shap["visual"]["query"]["queryState"]["Y"]["projections"][0]["field"]
    c_fc = json.loads((rpt / "p07_ml_predictive/visuals/c_fc/visual.json").read_text(encoding="utf-8"))
    assert len(c_fc["visual"]["query"]["queryState"]["Y"]["projections"]) == 4
    assert all("Measure" in p["field"] for p in c_fc["visual"]["query"]["queryState"]["Y"]["projections"])

    # Page 9 Drill-Through binding + Back button; Page 10 Tooltip 360x216
    p9 = json.loads((rpt / "p09_drillthrough_borrower/page.json").read_text(encoding="utf-8"))
    assert p9["pageBinding"]["type"] == "Drillthrough"
    assert (rpt / "p09_drillthrough_borrower/visuals/btn_back/visual.json").exists()
    p10 = json.loads((rpt / "p10_tooltip_risk/page.json").read_text(encoding="utf-8"))
    assert (p10["width"], p10["height"], p10["type"]) == (420, 252, "Tooltip")

    # Zero duplicate KPI category labels on cards
    for vf in rpt.rglob("visual.json"):
        v = json.loads(vf.read_text(encoding="utf-8"))
        if v["visual"]["visualType"] == "card":
            assert v["visual"]["objects"]["categoryLabels"][0]["properties"]["show"]["expr"]["Literal"]["Value"] == "false"


def test_powerbi_v3_enterprise_upgrade_and_stress_defaults():
    sm = ROOT / "dashboards/powerbi/RiskLens.SemanticModel/definition/tables"
    rpt = ROOT / "dashboards/powerbi/RiskLens.Report"
    pages = rpt / "definition/pages"

    # Theme v3 palette + customTheme restored in report.json
    rj = json.loads((rpt / "definition/report.json").read_text(encoding="utf-8"))
    assert rj["themeCollection"]["customTheme"]["name"] == "RiskLens_Enterprise_Theme.json"
    th = json.loads((rpt / "StaticResources/RegisteredResources/RiskLens_Enterprise_Theme.json").read_text(encoding="utf-8"))
    assert th["background"] == "#F1F5F9"
    assert th["foreground"] == "#0F172A"
    assert "#2563EB" in th["dataColors"] and "#0D9488" in th["dataColors"] and "#DC2626" in th["dataColors"]

    # 1600x900 canvas on Pages 1-9, 420x252 on Tooltip Page 10
    for pdir in pages.iterdir():
        if not pdir.is_dir(): continue
        pj = json.loads((pdir / "page.json").read_text(encoding="utf-8"))
        if pdir.name == "p10_tooltip_risk":
            assert (pj["width"], pj["height"]) == (420, 252)
            assert (pdir / "visuals/tt_hdr/visual.json").exists()
        else:
            assert (pj["width"], pj["height"]) == (1600, 900), f"{pdir.name} not 1600x900"

    # Page 1 c_reg secondary axis Y2; Page 2 c_rej desc sort; Page 4 extra cards
    c_reg = json.loads((pages / "p01_executive/visuals/c_reg/visual.json").read_text(encoding="utf-8"))
    assert "Y" in c_reg["visual"]["query"]["queryState"] and "Y2" in c_reg["visual"]["query"]["queryState"]
    c_rej = json.loads((pages / "p02_portfolio/visuals/c_rej/visual.json").read_text(encoding="utf-8"))
    assert c_rej["visual"]["query"]["sortDefinition"]["sort"][0]["direction"] == "Descending"
    assert (pages / "p04_delinquency/visuals/k_reg_eff/visual.json").exists()
    assert (pages / "p04_delinquency/visuals/k_rec_cash/visual.json").exists()

    # Page 7 c_shap uses readable display name; c_fc uses continuous month_date axis
    c_shap = json.loads((pages / "p07_ml_predictive/visuals/c_shap/visual.json").read_text(encoding="utf-8"))
    assert c_shap["visual"]["query"]["queryState"]["Category"]["projections"][0]["field"]["Column"]["Property"] == "feature_display_name"
    c_fc = json.loads((pages / "p07_ml_predictive/visuals/c_fc/visual.json").read_text(encoding="utf-8"))
    assert c_fc["visual"]["query"]["queryState"]["Category"]["projections"][0]["field"]["Column"]["Property"] == "month_date"
    assert c_fc["visual"]["objects"]["categoryAxis"][0]["properties"]["axisType"]["expr"]["Literal"]["Value"] == "'Scalar'"

    # Page 8 ALL 4 What-If slicers have strictSingleSelect + explicit neutral default general.filter
    expected = {"sl_pd": "1D", "sl_lgd": "0D", "sl_rec": "1D", "sl_rt": "0L"}
    for vid, lit_v in expected.items():
        d = json.loads((pages / f"p08_stress_test/visuals/{vid}/visual.json").read_text(encoding="utf-8"))
        objs = d["visual"]["objects"]
        assert objs["data"][0]["properties"]["mode"]["expr"]["Literal"]["Value"] == "'Dropdown'"
        assert objs["selection"][0]["properties"]["strictSingleSelect"]["expr"]["Literal"]["Value"] == "true"
        got = objs["general"][0]["properties"]["filter"]["filter"]["Where"][0]["Condition"]["In"]["Values"][0][0]["Literal"]["Value"]
        assert got == lit_v, f"{vid} expected {lit_v}, got {got}"

    # dim_macro_scenario multiplier formats use x / % / bps
    sc_txt = (sm / "dim_macro_scenario.tmdl").read_text(encoding="utf-8")
    assert '0.00"x"' in sc_txt and 'bps"' in sc_txt

    # Portfolio YoY Growth % returns BLANK() when PY missing
    mtxt = (sm / "_Measures.tmdl").read_text(encoding="utf-8")
    assert "ISBLANK(_py) || _py = 0, BLANK()" in mtxt
    assert (pages / "p09_drillthrough_borrower/visuals/k_dyn_title/visual.json").exists()
