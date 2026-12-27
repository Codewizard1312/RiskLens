"""
RiskLens - Publication-Grade Visual Chart & Architecture PNG Renderer
Uses Pillow 13.0 + Windows Segoe UI fonts to render crisp enterprise-banking PNGs
(Navy #0B1F3A, Teal #008080, Muted Gold #C5A059, Slate White #F4F6F9, Red #C0392B).
Zero matplotlib dependency!
"""
from __future__ import annotations
import json
from pathlib import Path
import numpy as np
import pandas as pd
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
PROC = ROOT / "data" / "processed"
METRICS = ROOT / "reports" / "metrics"
OUT = ROOT / "screenshots"
OUT.mkdir(parents=True, exist_ok=True)

NAVY = (11, 31, 58)
NAVY_LIGHT = (30, 58, 95)
TEAL = (0, 128, 128)
TEAL_LIGHT = (75, 163, 163)
GOLD = (197, 160, 89)
RED = (192, 57, 43)
AMBER = (217, 119, 6)
BG = (244, 246, 249)
WHITE = (255, 255, 255)
BORDER = (220, 226, 234)
TEXT = (30, 41, 59)
MUTED = (100, 116, 139)

def get_font(size: int, bold: bool = False):
    candidates = [
        f"C:/Windows/Fonts/{'segoeuib' if bold else 'segoeui'}.ttf",
        f"C:/Windows/Fonts/{'arialbd' if bold else 'arial'}.ttf",
    ]
    for c in candidates:
        if Path(c).exists():
            return ImageFont.truetype(c, size)
    return ImageFont.load_default()

F_H1 = get_font(26, True)
F_H2 = get_font(18, True)
F_SUB = get_font(13, False)
F_LBL = get_font(12, False)
F_BLD = get_font(13, True)
F_KPI = get_font(30, True)
F_SM = get_font(11, False)

def canvas(title: str, subtitle: str, w: int = 1280, h: int = 720) -> tuple[Image.Image, ImageDraw.ImageDraw]:
    img = Image.new("RGB", (w, h), BG)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, w, 74], fill=NAVY)
    d.rectangle([0, 71, w, 74], fill=GOLD)
    d.text((28, 14), title, fill=WHITE, font=F_H1)
    d.text((28, 46), subtitle, fill=GOLD, font=F_SUB)
    d.text((28, h - 22), "RiskLens | SYNTHETIC_BENCHMARK_V1 (seed=42) | Analytical Python Export (Open RiskLens.pbip in Power BI Desktop for live interactive UI)", fill=MUTED, font=F_SM)
    return img, d

def card(d: ImageDraw.ImageDraw, x, y, w, h, title: str = ""):
    d.rounded_rectangle([x, y, x + w, y + h], radius=8, fill=WHITE, outline=BORDER, width=1)
    if title:
        d.text((x + 16, y + 12), title, fill=NAVY, font=F_H2)

def draw_hbars(d, x, y, w, h, labels, values, color=TEAL, fmt="{:.2f}", val_colors=None):
    mx = max(max(values), 1e-9)
    n = len(labels)
    row_h = (h - 20) / max(n, 1)
    lw = min(250, int(w * 0.44))
    bw = w - lw - 95
    for i, (lbl, val) in enumerate(zip(labels, values)):
        ry = y + 10 + i * row_h
        d.text((x, ry + row_h * 0.22), str(lbl)[:38], fill=TEXT, font=F_LBL)
        bar_len = int((max(val, 0) / mx) * bw)
        c = val_colors[i] if val_colors else color
        d.rounded_rectangle([x + lw, ry + 5, x + lw + max(bar_len, 2), ry + row_h - 8], radius=3, fill=c)
        d.text((x + lw + bar_len + 8, ry + row_h * 0.22), fmt.format(val), fill=NAVY, font=F_BLD)

def draw_vbars(d, x, y, w, h, labels, values, color=NAVY, fmt="{:.1f}", colors=None):
    mx = max(max(values), 1e-9) * 1.15
    n = len(labels)
    gap = 12
    chart_h = h - 55
    bw = max(14, (w - gap * (n + 1)) // max(n, 1))
    d.line([x, y + chart_h, x + w, y + chart_h], fill=BORDER, width=2)
    for i, (lbl, val) in enumerate(zip(labels, values)):
        bx = x + gap + i * (bw + gap)
        bh = int((max(val, 0) / mx) * (chart_h - 24))
        by = y + chart_h - bh
        c = colors[i] if colors else color
        d.rounded_rectangle([bx, by, bx + bw, y + chart_h], radius=3, fill=c)
        d.text((bx + 2, by - 17), fmt.format(val), fill=NAVY, font=F_SM)
        d.text((bx, y + chart_h + 6), str(lbl)[:11], fill=MUTED, font=F_SM)

def draw_line_series(d, x, y, w, h, series: list[tuple[str, list, list, tuple]], xlim=(0, 1), ylim=(0, 1), xlabel="", ylabel="", diag=False, legend_pos="tl"):
    pad_l, pad_b, pad_t, pad_r = 56, 40, 16, 18
    px0, py0, px1, py1 = x + pad_l, y + pad_t, x + w - pad_r, y + h - pad_b
    pw, ph = px1 - px0, py1 - py0
    # Grid
    for g in range(5):
        gy = py0 + int(ph * g / 4)
        gx = px0 + int(pw * g / 4)
        d.line([px0, gy, px1, gy], fill=(235, 240, 245), width=1)
        yv = ylim[1] - (ylim[1] - ylim[0]) * g / 4
        d.text((x + 6, gy - 7), f"{yv:.2f}", fill=MUTED, font=F_SM)
        xv = xlim[0] + (xlim[1] - xlim[0]) * g / 4
        d.text((gx - 10, py1 + 6), f"{xv:.2f}", fill=MUTED, font=F_SM)
    d.line([px0, py0, px0, py1, px1, py1], fill=NAVY_LIGHT, width=2)
    if diag:
        d.line([px0, py1, px1, py0], fill=(180, 190, 200), width=1)
    for name, xs, ys, col in series:
        pts = [
            (px0 + (xv - xlim[0]) / max(xlim[1] - xlim[0], 1e-9) * pw,
             py1 - (yv - ylim[0]) / max(ylim[1] - ylim[0], 1e-9) * ph)
            for xv, yv in zip(xs, ys)
        ]
        if len(pts) >= 2:
            d.line(pts, fill=col, width=3)
    # Legend
    lx, ly = (px0 + 10, py1 - 18 * len(series) - 8) if legend_pos == "bl" else (px0 + 10, py0 + 8)
    for name, _, _, col in series:
        d.rectangle([lx, ly + 3, lx + 14, ly + 11], fill=col)
        d.text((lx + 20, ly), name, fill=TEXT, font=F_SM)
        ly += 17
    if xlabel:
        d.text((px0 + pw // 2 - 40, y + h - 18), xlabel, fill=TEXT, font=F_SM)

def make_all():
    bench = json.loads((METRICS / "executive_kpi_benchmark.json").read_text(encoding="utf-8"))
    sql_res = json.loads((METRICS / "sql_query_results.json").read_text(encoding="utf-8"))
    curves = json.loads((METRICS / "ml_curves.json").read_text(encoding="utf-8"))
    shap_df = pd.read_csv(PROC / "fact_shap_summary.csv")
    fc_df = pd.read_csv(PROC / "fact_loss_forecast.csv")
    ml_df = pd.read_csv(PROC / "fact_model_metrics.csv")

    # 1. Executive KPI Summary
    img, d = canvas("RiskLens — Executive Banking KPI Snapshot", "Verified against SQLite/SQL Q01-Q35 | 663,353 Rows | 2023-2025 Portfolio")
    kpis = [
        ("TOTAL PORTFOLIO VALUE", f"${bench['total_portfolio_value']/1e9:.2f}B", f"{int(bench['total_loans']):,} booked loans", NAVY),
        ("OUTSTANDING BALANCE", f"${bench['total_outstanding_balance']/1e9:.2f}B", f"EAD: ${bench['total_ead']/1e9:.2f}B", NAVY_LIGHT),
        ("RISK-ADJUSTED PROFIT", f"${bench['total_risk_adjusted_profit']/1e6:.1f}M", f"Interest: ${bench['total_interest_income']/1e6:.1f}M", TEAL),
        ("LOAN DEFAULT RATE", f"{bench['default_rate_pct']:.2f}%", f"NPL (Bal): {bench['npl_ratio_balance_pct']:.2f}%", RED),
        ("EXPECTED CREDIT LOSS", f"${bench['total_ecl']/1e6:.1f}M", f"Avg PD: {bench['avg_pd_pct']:.2f}% | LGD: {bench['avg_lgd_pct']:.1f}%", AMBER),
        ("CONFIRMED FRAUD LOSS", f"${bench['confirmed_fraud_loss']/1e6:.2f}M", f"Tx Rate: {bench['tx_fraud_rate_pct']:.2f}% ({int(bench['fraud_tx']):,})", RED),
        ("APPROVAL RATE", f"{bench['approval_rate_pct']:.2f}%", f"{int(bench['total_apps']):,} applications", TEAL),
        ("LOAN RECOVERY RATE", f"{bench['recovery_rate_pct']:.2f}%", f"PAR 30+: {bench['par_30_plus_pct']:.2f}%", GOLD),
    ]
    for idx, (lbl, val, sub, acc) in enumerate(kpis):
        col, row = idx % 4, idx // 4
        cx, cy = 28 + col * 310, 96 + row * 138
        card(d, cx, cy, 294, 120)
        d.rectangle([cx, cy, cx + 6, cy + 120], fill=acc)
        d.text((cx + 18, cy + 16), lbl, fill=MUTED, font=F_BLD)
        d.text((cx + 18, cy + 44), val, fill=NAVY, font=F_KPI)
        d.text((cx + 18, cy + 88), sub, fill=TEXT, font=F_LBL)

    # Bottom dual panel: Regional Balance + ML Snapshot
    card(d, 28, 386, 610, 296, "Outstanding Balance by Region ($M)")
    q10 = sql_res["Q10"]["rows"]
    draw_hbars(d, 48, 434, 570, 232, [r["region"] for r in q10], [r["outstanding_balance"] / 1e6 for r in q10], color=NAVY_LIGHT, fmt="${:.1f}M")

    card(d, 654, 386, 598, 296, "2025 Holdout ML Champion ROC-AUC")
    best_credit = ml_df[(ml_df["task_type"] == "Credit Default") & (ml_df["model_name"].isin(["Dummy Baseline", "Logistic Regression", "Random Forest", "XGBoost (Calibrated)"]))]
    best_fraud = ml_df[(ml_df["task_type"] == "Fraud Detection") & (ml_df["model_name"].isin(["XGBoost (Imbalanced)", "Isolation Forest (Unsupervised)"]))]
    ml_sub = pd.concat([best_credit, best_fraud])
    ml_cols = [RED if "Dummy" in m else (GOLD if "Isolation" in m else TEAL) for m in ml_sub["model_name"]]
    draw_hbars(d, 674, 434, 558, 232, [f"{r['task_type'][:6]}: {r['model_name'].replace(' (Unsupervised)','').replace(' (Imbalanced)','').replace(' (Calibrated)',' Cal.')}" for _, r in ml_sub.iterrows()], list(ml_sub["roc_auc"]), val_colors=ml_cols, fmt="{:.4f}")
    img.save(OUT / "01_executive_kpi_summary.png")

    # 2. Product Risk & Profitability
    img, d = canvas("Loan Product Profitability & Default Risk", "Risk-Adjusted Profit ($M) vs Default Rate (%) across 6 Banking Products")
    q6 = sql_res["Q06"]["rows"]
    card(d, 28, 96, 600, 580, "Risk-Adjusted Profit by Product ($M)")
    draw_hbars(d, 48, 150, 560, 480, [r["product_name"] for r in q6], [r["risk_adjusted_profit"] / 1e6 for r in q6], color=TEAL, fmt="${:.1f}M")
    card(d, 650, 96, 602, 580, "Default Rate % by Product")
    q6_s = sorted(q6, key=lambda r: -r["default_rate_pct"])
    dcols = [RED if r["default_rate_pct"] >= 8 else (AMBER if r["default_rate_pct"] >= 5 else TEAL) for r in q6_s]
    draw_hbars(d, 670, 150, 560, 480, [r["product_name"] for r in q6_s], [r["default_rate_pct"] for r in q6_s], val_colors=dcols, fmt="{:.2f}%")
    img.save(OUT / "02_product_risk_and_profit.png")

    # 3. Delinquency & Vintage Cohorts
    img, d = canvas("Delinquency Ageing Buckets & Vintage Cohort Analysis", "Active Portfolio Exposure by DPD Bucket & Quarterly Origination Default Rates")
    q7 = sql_res["Q07"]["rows"]
    card(d, 28, 96, 600, 580, "Active Exposure by Delinquency Bucket ($M)")
    bcols = [TEAL, GOLD, AMBER, AMBER, RED, RED]
    draw_vbars(d, 48, 160, 560, 490, [r["delinquency_bucket"].replace(" (0 DPD)", "") for r in q7], [r["exposure_usd"] / 1e6 for r in q7], colors=bcols[:len(q7)], fmt="${:.0f}M")
    q8 = sql_res["Q08"]["rows"]
    card(d, 650, 96, 602, 580, "Cumulative Default Rate % by Vintage Quarter")
    vcols = [RED if r["cumulative_default_rate_pct"] >= 8 else (AMBER if r["cumulative_default_rate_pct"] >= 6 else NAVY_LIGHT) for r in q8]
    draw_vbars(d, 670, 160, 560, 490, [r["vintage_quarter"].replace(" ", "\n") for r in q8], [r["cumulative_default_rate_pct"] for r in q8], colors=vcols, fmt="{:.1f}%")
    img.save(OUT / "03_delinquency_and_vintage.png")

    # 4. ML ROC / PR / Calibration
    img, d = canvas("ML Evaluation: ROC, Precision-Recall & Calibration Curves", "Strict 2025 Chronological Holdout | Credit Default (18,281 loans) & Fraud Detection (81,567 tx)")
    card(d, 28, 96, 400, 580, "Credit Default ROC Curve")
    draw_line_series(d, 40, 148, 376, 480, [
        ("LogReg (AUC 0.769)", curves["credit_roc"]["Logistic Regression"]["x"], curves["credit_roc"]["Logistic Regression"]["y"], NAVY),
        ("XGBoost (AUC 0.763)", curves["credit_roc"]["XGBoost (Calibrated)"]["x"], curves["credit_roc"]["XGBoost (Calibrated)"]["y"], TEAL),
        ("RF (AUC 0.759)", curves["credit_roc"]["Random Forest"]["x"], curves["credit_roc"]["Random Forest"]["y"], GOLD),
    ], xlabel="False Positive Rate", diag=True)

    card(d, 442, 96, 400, 580, "Fraud Detection PR Curve")
    draw_line_series(d, 454, 148, 376, 480, [
        ("XGBoost (PR-AUC 0.886)", curves["fraud_pr"]["XGBoost (Imbalanced)"]["x"], curves["fraud_pr"]["XGBoost (Imbalanced)"]["y"], TEAL),
        ("RF (PR-AUC 0.835)", curves["fraud_pr"]["Random Forest"]["x"], curves["fraud_pr"]["Random Forest"]["y"], GOLD),
        ("LogReg (PR-AUC 0.829)", curves["fraud_pr"]["Logistic Regression"]["x"], curves["fraud_pr"]["Logistic Regression"]["y"], NAVY),
    ], xlabel="Recall", legend_pos="bl")

    cal = curves["calibration"]
    card(d, 856, 96, 396, 580, "PD Calibration (Platt Scaling)")
    draw_line_series(d, 868, 148, 372, 480, [
        (f"Raw XGB (Brier {cal['brier_raw']})", cal["raw_pred"], cal["raw_true"], RED),
        (f"Calibrated (Brier {cal['brier_cal']})", cal["cal_pred"], cal["cal_true"], TEAL),
    ], xlim=(0, max(max(cal["raw_pred"]), 0.5)), ylim=(0, max(max(cal["raw_pred"]), 0.5)), xlabel="Mean Predicted PD", diag=True)
    img.save(OUT / "04_ml_roc_pr_calibration.png")

    # 5. SHAP Feature Importance
    img, d = canvas("Explainable AI: Exact TreeSHAP Global Feature Importance", "XGBoost native pred_contribs=True | Mean |SHAP| Impact on 2025 Holdout Default Log-Odds")
    card(d, 28, 96, 1224, 580, "Top 15 Features Driving Credit Default Predictions (Exact TreeSHAP)")
    s_cols = [RED if "Increases" in dr else (TEAL if "Decreases" in dr else GOLD) for dr in shap_df["direction_hint"]]
    draw_hbars(d, 56, 148, 1168, 504, list(shap_df["feature_name"]), list(shap_df["mean_abs_shap"]), val_colors=s_cols, fmt="{:.4f}")
    img.save(OUT / "05_shap_feature_importance.png")

    # 6. ECL Forecast
    img, d = canvas("Expected Credit Loss Monthly Trend & 2026 Forecast", "OLS Linear Trend + Annual Fourier Seasonality | Shaded 95% Prediction Interval")
    card(d, 28, 96, 1224, 580, "Monthly Originated-Cohort Expected Credit Loss ($M): 2023-2025 Actual vs 2026 Forecast")
    n_tot = len(fc_df)
    xs = list(range(n_tot))
    act = fc_df[fc_df["series_type"] == "Actual"]
    fut = fc_df[fc_df["series_type"] == "Forecast"]
    ymax = float(fc_df["upper_ci_95"].max() / 1e6) * 1.15
    draw_line_series(d, 48, 148, 1180, 495, [
        ("Actual ECL ($M)", list(range(len(act))), list(act["expected_loss_usd"] / 1e6), NAVY),
        ("2026 Forecast ($M)", list(range(len(act), n_tot)), list(fut["expected_loss_usd"] / 1e6), TEAL),
        ("Upper 95% CI", list(range(len(act), n_tot)), list(fut["upper_ci_95"] / 1e6), RED),
        ("Lower 95% CI", list(range(len(act), n_tot)), list(fut["lower_ci_95"] / 1e6), GOLD),
    ], xlim=(0, n_tot - 1), ylim=(0, ymax), xlabel="Month Index (0 = Jan 2023 | 36 = Jan 2026 | 47 = Dec 2026)")
    img.save(OUT / "06_ecl_loss_forecast.png")

    # 7. Fraud Intelligence
    img, d = canvas("Fraud & Transaction Anomaly Intelligence", "220,000 Monitored Transactions | PaySim-Inspired Fraud Velocity, Device & Geo Patterns")
    q23 = sql_res["Q23"]["rows"]
    card(d, 28, 96, 600, 580, "Fraud Volume ($M) by Transaction Type")
    draw_hbars(d, 48, 150, 560, 480, [r["transaction_type"] for r in q23], [r["fraud_volume_usd"] / 1e6 for r in q23], color=RED, fmt="${:.2f}M")
    q25 = sql_res["Q25"]["rows"]
    card(d, 650, 96, 602, 580, "Fraud Share (%) by Typology")
    draw_hbars(d, 670, 150, 560, 480, [r["fraud_typology"] for r in q25], [r["share_of_fraud_pct"] for r in q25], color=AMBER, fmt="{:.1f}%")
    img.save(OUT / "07_fraud_intelligence.png")

    # 8. System Architecture Diagram
    img, d = canvas("RiskLens — End-to-End Enterprise System Architecture", "Reproducible Open-Source Data Engineering -> SQL -> Python ML/SHAP -> Native Power BI / Excel / Tableau")
    boxes = [
        (40, 170, 200, 390, NAVY, "1. DATA LAYER", ["Synthetic Core v1", "seed=42 (663k rows)", "", "Home Credit*", "Lending Club*", "PaySim*", "(*Statistical ref only)"]),
        (280, 170, 210, 390, NAVY_LIGHT, "2. SQL WAREHOUSE", ["PostgreSQL 18 DDL", "PK / FK / CHECKs", "Partial Indexes", "Views & MVs", "Stored Procedures", "35 Business Queries", "SQLite Verified"]),
        (530, 170, 210, 390, TEAL, "3. PYTHON & ML", ["SciPy Stats & CIs", "Chi2 / t-test / ANOVA", "2026 ECL Forecast", "LogReg / RF / XGB", "Platt Calibration", "Exact TreeSHAP", "Isolation Forest", "Fairness Audit"]),
        (780, 170, 220, 390, GOLD, "4. BI SEMANTIC", ["Power BI PBIP/TMDL", "22 Star-Schema Tables", "66 DAX Measures", "4 What-If Params", "1 Field Parameter", "3 RLS Roles", "Power Query M"]),
        (1040, 170, 200, 390, NAVY, "5. PRESENTATION", ["8 PBI Dashboards", "Borrower 360 Drill", "Custom Tooltip", "Excel Workbook", "  (Live Stress Sim)", "Tableau TWB Starter", "GitHub + Docs"]),
    ]
    for i, (bx, by, bw, bh, col, hdr, items) in enumerate(boxes):
        d.rounded_rectangle([bx, by, bx + bw, by + bh], radius=10, fill=WHITE, outline=col, width=3)
        d.rounded_rectangle([bx, by, bx + bw, by + 48], radius=8, fill=col)
        d.text((bx + 14, by + 15), hdr, fill=WHITE, font=F_BLD)
        iy = by + 72
        for it in items:
            d.text((bx + 16, iy), f"• {it}" if it and not it.startswith(" ") and not it.startswith("(") else it, fill=TEXT, font=F_LBL)
            iy += 32
        if i < len(boxes) - 1:
            ax0, ay = bx + bw + 4, by + bh // 2
            ax1 = ax0 + 30
            d.line([ax0, ay, ax1, ay], fill=GOLD, width=4)
            d.polygon([(ax1, ay), (ax1 - 10, ay - 8), (ax1 - 10, ay + 8)], fill=GOLD)
    d.rounded_rectangle([40, 590, 1200, 656], radius=8, fill=WHITE, outline=BORDER, width=1)
    d.text((62, 612), "QUALITY & GOVERNANCE:   27/27 FK Integrity Checks  |  15/15 SQL DQ Tests  |  Chronological 2025 Holdout  |  No Target Leakage  |  Educational Decision Support Only", fill=NAVY, font=F_BLD)
    img.save(OUT / "08_system_architecture_and_erd.png")

    print(f"Rendered 8 publication-grade PNG visuals to {OUT}")

if __name__ == "__main__":
    make_all()
