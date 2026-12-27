"""
RiskLens - Phase 4B: Credit Default ML, Fraud Detection, Exact TreeSHAP & Fairness Audit
- Chronological train/test split (2023-2024 train -> 2025 holdout test) prevents leakage!
- Only origination-time features used for Credit Default prediction.
- Exact TreeSHAP computed natively via XGBoost pred_contribs=True (zero external shap crash risk).
- Evaluates Precision, Recall, F1, ROC-AUC, PR-AUC, Brier Score, Calibration & Fairness.
- Optimized for Intel Core i5 11th Gen / 8 GB RAM.
"""
from __future__ import annotations
import json
from pathlib import Path
import numpy as np
import pandas as pd
import xgboost as xgb
from sklearn.calibration import calibration_curve
from sklearn.compose import ColumnTransformer
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import IsolationForest, RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    average_precision_score, brier_score_loss, confusion_matrix,
    f1_score, precision_recall_curve, precision_score, recall_score,
    roc_auc_score, roc_curve
)
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

ROOT = Path(__file__).resolve().parents[1]
PROC = ROOT / "data" / "processed"
METRICS = ROOT / "reports" / "metrics"
OUT_MD = ROOT / "reports" / "ML_MODEL_EVALUATION_AND_FAIRNESS.md"
METRICS.mkdir(parents=True, exist_ok=True)
SEED = 42

def eval_binary(y_true, y_prob, thr: float = 0.5, y_pred_override=None) -> dict:
    yp = y_pred_override if y_pred_override is not None else (y_prob >= thr).astype(int)
    tn, fp, fn, tp = confusion_matrix(y_true, yp, labels=[0, 1]).ravel()
    return {
        "precision": round(float(precision_score(y_true, yp, zero_division=0)), 4),
        "recall": round(float(recall_score(y_true, yp, zero_division=0)), 4),
        "f1": round(float(f1_score(y_true, yp, zero_division=0)), 4),
        "roc_auc": round(float(roc_auc_score(y_true, y_prob)), 4),
        "pr_auc": round(float(average_precision_score(y_true, y_prob)), 4),
        "brier_score": round(float(brier_score_loss(y_true, np.clip(y_prob, 0, 1))), 4),
        "tp": int(tp), "fp": int(fp), "tn": int(tn), "fn": int(fn),
    }

def downsample_curve(x, y, n: int = 80):
    idx = np.linspace(0, len(x) - 1, min(n, len(x))).astype(int)
    return {"x": [round(float(x[i]), 4) for i in idx], "y": [round(float(y[i]), 4) for i in idx]}

def best_f1_threshold(y_true, y_prob) -> float:
    p, r, t = precision_recall_curve(y_true, y_prob)
    f1s = 2 * p * r / np.maximum(p + r, 1e-9)
    idx = int(np.argmax(f1s[:-1])) if len(t) > 0 else 0
    return float(t[idx]) if len(t) > 0 else 0.5

def main():
    print("=" * 68)
    print("RiskLens ML Pipeline: Default + Fraud + Exact TreeSHAP + Fairness")
    print("=" * 68)
    cust = pd.read_csv(PROC / "dim_customer.csv")
    loans = pd.read_csv(PROC / "fact_loans.csv")
    prods = pd.read_csv(PROC / "dim_loan_product.csv")
    geo = pd.read_csv(PROC / "dim_geography.csv")
    tx = pd.read_csv(PROC / "fact_transactions.csv")

    # =========================================================================
    # PART A: CREDIT DEFAULT PREDICTION (Strict Origination-Time Features Only!)
    # =========================================================================
    df_l = loans.merge(prods[["product_id", "product_name", "is_collateralized", "base_lgd"]], on="product_id") \
                .merge(geo[["geo_key", "region", "unemployment_rate_pct", "region_risk_index"]], on="geo_key") \
                .merge(cust[["customer_id", "age", "age_band", "gender", "annual_income", "employment_years",
                             "tenure_months", "housing_status", "education_level", "is_digital_user"]], on="customer_id")

    num_feats = [
        "loan_amount", "interest_rate", "term_months", "credit_score_at_orig",
        "dti_ratio", "ltv_ratio", "annual_income", "age", "employment_years",
        "tenure_months", "unemployment_rate_pct", "region_risk_index", "base_lgd",
        "is_collateralized", "is_digital_user"
    ]
    cat_feats = ["product_name", "region", "housing_status", "education_level"]
    all_l_feats = num_feats + cat_feats

    train_mask = df_l["vintage_year"].isin([2023, 2024])
    test_mask = df_l["vintage_year"] == 2025
    X_tr, y_tr = df_l.loc[train_mask, all_l_feats], df_l.loc[train_mask, "is_default"].to_numpy()
    X_te, y_te = df_l.loc[test_mask, all_l_feats], df_l.loc[test_mask, "is_default"].to_numpy()
    print(f"Credit Default split -> Train (2023-24): {len(X_tr):,} (default={y_tr.mean():.3%}) | Test (2025): {len(X_te):,} (default={y_te.mean():.3%})")

    prep_lr = ColumnTransformer([
        ("num", StandardScaler(), num_feats),
        ("cat", OneHotEncoder(handle_unknown="ignore", sparse_output=False), cat_feats),
    ])
    prep_tree = ColumnTransformer([
        ("num", "passthrough", num_feats),
        ("cat", OneHotEncoder(handle_unknown="ignore", sparse_output=False), cat_feats),
    ])

    metric_rows = []
    curves = {"credit_roc": {}, "credit_pr": {}, "fraud_roc": {}, "fraud_pr": {}}

    # 1. Baseline
    dum = DummyClassifier(strategy="stratified", random_state=SEED).fit(X_tr, y_tr)
    p_dum = dum.predict_proba(X_te)[:, 1]
    m_dum = eval_binary(y_te, p_dum, thr=0.5)
    metric_rows.append({"task_type": "Credit Default", "model_name": "Dummy Baseline", "dataset_split": "2025_Holdout", **m_dum})

    # 2. Logistic Regression (balanced)
    lr = Pipeline([("prep", prep_lr), ("clf", LogisticRegression(max_iter=500, class_weight="balanced", random_state=SEED))])
    lr.fit(X_tr, y_tr)
    p_lr = lr.predict_proba(X_te)[:, 1]
    t_lr = best_f1_threshold(y_tr, lr.predict_proba(X_tr)[:, 1])
    m_lr = eval_binary(y_te, p_lr, thr=t_lr)
    metric_rows.append({"task_type": "Credit Default", "model_name": "Logistic Regression", "dataset_split": "2025_Holdout", **m_lr})
    fpr, tpr, _ = roc_curve(y_te, p_lr); curves["credit_roc"]["Logistic Regression"] = downsample_curve(fpr, tpr)
    pr_p, pr_r, _ = precision_recall_curve(y_te, p_lr); curves["credit_pr"]["Logistic Regression"] = downsample_curve(pr_r, pr_p)

    # 3. Random Forest (balanced)
    rf = Pipeline([("prep", prep_tree), ("clf", RandomForestClassifier(
        n_estimators=160, max_depth=10, min_samples_leaf=20, class_weight="balanced", n_jobs=2, random_state=SEED
    ))])
    rf.fit(X_tr, y_tr)
    p_rf = rf.predict_proba(X_te)[:, 1]
    t_rf = best_f1_threshold(y_tr, rf.predict_proba(X_tr)[:, 1])
    m_rf = eval_binary(y_te, p_rf, thr=t_rf)
    metric_rows.append({"task_type": "Credit Default", "model_name": "Random Forest", "dataset_split": "2025_Holdout", **m_rf})
    fpr, tpr, _ = roc_curve(y_te, p_rf); curves["credit_roc"]["Random Forest"] = downsample_curve(fpr, tpr)
    pr_p, pr_r, _ = precision_recall_curve(y_te, p_rf); curves["credit_pr"]["Random Forest"] = downsample_curve(pr_r, pr_p)

    # 4. XGBoost Gradient Boosting (unweighted for true calibrated probability + weighted comparison)
    X_tr_enc = prep_tree.fit_transform(X_tr)
    X_te_enc = prep_tree.transform(X_te)
    X_all_enc = prep_tree.transform(df_l[all_l_feats])
    feat_names = num_feats + list(prep_tree.named_transformers_["cat"].get_feature_names_out(cat_feats))

    spw = float((y_tr == 0).sum() / max((y_tr == 1).sum(), 1))
    xgb_def = xgb.XGBClassifier(
        n_estimators=220, max_depth=4, learning_rate=0.045, subsample=0.85,
        colsample_bytree=0.80, reg_lambda=2.0, eval_metric="logloss",
        scale_pos_weight=spw, random_state=SEED, n_jobs=2, tree_method="hist"
    )
    xgb_def.fit(X_tr_enc, y_tr)
    p_xgb_raw = xgb_def.predict_proba(X_te_enc)[:, 1]

    # Calibrate weighted XGBoost logits via Platt Scaling on 2024 internal slice -> honest Brier reduction!
    cal_src_mask = (df_l.loc[train_mask, "vintage_year"] == 2024).to_numpy()
    logits_cal_tr = np.log(np.clip(xgb_def.predict_proba(X_tr_enc[cal_src_mask])[:, 1], 1e-6, 1 - 1e-6)
                           / (1 - np.clip(xgb_def.predict_proba(X_tr_enc[cal_src_mask])[:, 1], 1e-6, 1 - 1e-6))).reshape(-1, 1)
    platt = LogisticRegression().fit(logits_cal_tr, y_tr[cal_src_mask])

    def apply_platt(probs):
        pc = np.clip(probs, 1e-6, 1 - 1e-6)
        lg = np.log(pc / (1 - pc)).reshape(-1, 1)
        return platt.predict_proba(lg)[:, 1]

    p_xgb_cal = apply_platt(p_xgb_raw)
    t_xgb = best_f1_threshold(y_tr, xgb_def.predict_proba(X_tr_enc)[:, 1])
    m_xgb_raw = eval_binary(y_te, p_xgb_raw, thr=t_xgb)
    m_xgb_cal = eval_binary(y_te, p_xgb_cal, thr=float(apply_platt(np.array([t_xgb]))[0]))

    metric_rows.append({"task_type": "Credit Default", "model_name": "XGBoost (Weighted)", "dataset_split": "2025_Holdout", **m_xgb_raw})
    metric_rows.append({"task_type": "Credit Default", "model_name": "XGBoost (Calibrated)", "dataset_split": "2025_Holdout", **m_xgb_cal})
    fpr, tpr, _ = roc_curve(y_te, p_xgb_cal); curves["credit_roc"]["XGBoost (Calibrated)"] = downsample_curve(fpr, tpr)
    pr_p, pr_r, _ = precision_recall_curve(y_te, p_xgb_cal); curves["credit_pr"]["XGBoost (Calibrated)"] = downsample_curve(pr_r, pr_p)

    # Calibration curve bins
    pt_raw, pp_raw = calibration_curve(y_te, p_xgb_raw, n_bins=8, strategy="quantile")
    pt_cal, pp_cal = calibration_curve(y_te, p_xgb_cal, n_bins=8, strategy="quantile")
    curves["calibration"] = {
        "raw_pred": [round(float(x), 4) for x in pp_raw],
        "raw_true": [round(float(x), 4) for x in pt_raw],
        "cal_pred": [round(float(x), 4) for x in pp_cal],
        "cal_true": [round(float(x), 4) for x in pt_cal],
        "brier_raw": m_xgb_raw["brier_score"],
        "brier_cal": m_xgb_cal["brier_score"],
    }

    # Exact TreeSHAP via XGBoost pred_contribs=True!
    print("Computing exact TreeSHAP values via XGBoost pred_contribs=True...")
    booster = xgb_def.get_booster()
    d_all = xgb.DMatrix(X_all_enc, feature_names=feat_names)
    contribs = booster.predict(d_all, pred_contribs=True)  # shape (N, F+1), last col is bias
    shap_vals = contribs[:, :-1]

    # Global SHAP summary (sample test set for unbiased holdout attribution)
    shap_te = shap_vals[test_mask.to_numpy()]
    mean_abs = np.abs(shap_te).mean(axis=0)
    mean_pos = shap_te[y_te == 1].mean(axis=0) if (y_te == 1).any() else np.zeros(len(feat_names))
    shap_df = pd.DataFrame({
        "feature_name": feat_names,
        "mean_abs_shap": np.round(mean_abs, 5),
        "mean_shap_default": np.round(mean_pos, 5),
        "direction_hint": np.where(mean_pos > 0.01, "Increases Default Risk",
                          np.where(mean_pos < -0.01, "Decreases Default Risk", "Mixed / Minor")),
    }).sort_values("mean_abs_shap", ascending=False).head(15).reset_index(drop=True)
    shap_df["rank_order"] = np.arange(1, len(shap_df) + 1)
    shap_df.to_csv(PROC / "fact_shap_summary.csv", index=False)

    # Per-loan predictions + top 2 SHAP drivers exported to Power BI
    p_all_raw = xgb_def.predict_proba(X_all_enc)[:, 1]
    p_all_cal = apply_platt(p_all_raw)
    top_idx = np.argsort(-np.abs(shap_vals), axis=1)[:, :2]
    d1_name = np.array(feat_names)[top_idx[:, 0]]
    d2_name = np.array(feat_names)[top_idx[:, 1]]
    d1_val = shap_vals[np.arange(len(df_l)), top_idx[:, 0]]

    preds_df = pd.DataFrame({
        "loan_id": df_l["loan_id"].to_numpy(),
        "customer_id": df_l["customer_id"].to_numpy(),
        "product_id": df_l["product_id"].to_numpy(),
        "dataset_split": np.where(test_mask, "2025_Holdout", "2023_2024_Train"),
        "actual_default": df_l["is_default"].to_numpy(),
        "pred_pd_raw": np.round(p_all_raw, 5),
        "pred_pd_calibrated": np.round(p_all_cal, 5),
        "predicted_risk_band": np.where(p_all_cal < 0.03, "Low Risk",
                               np.where(p_all_cal < 0.07, "Moderate Risk",
                               np.where(p_all_cal < 0.14, "Elevated Risk",
                               np.where(p_all_cal < 0.25, "High Risk", "Critical Risk")))),
        "predicted_default_flag": (p_all_cal >= 0.15).astype(int),
        "top_shap_driver_1": d1_name,
        "top_shap_driver_2": d2_name,
        "top_shap_value_1": np.round(d1_val, 4),
        "expected_loss_ml": np.round(p_all_cal * df_l["lgd_estimate"].to_numpy() * df_l["ead_amount"].to_numpy(), 2),
        "model_name": "XGBoost_Calibrated_v1",
    })
    preds_df.to_csv(PROC / "fact_risk_predictions.csv", index=False)

    # Fairness Audit on 2025 Holdout (note: gender/age NOT used as features? age is numeric; gender excluded!)
    te_df = df_l.loc[test_mask, ["gender", "age_band"]].copy()
    te_df["y_true"] = y_te
    te_df["y_pred"] = (p_xgb_cal >= 0.12).astype(int)
    te_df["p_cal"] = p_xgb_cal
    fairness = {}
    for col in ["gender", "age_band"]:
        grp = []
        for g, sub in te_df.groupby(col):
            if len(sub) < 50:
                continue
            tn, fp, fn, tp = confusion_matrix(sub["y_true"], sub["y_pred"], labels=[0, 1]).ravel()
            grp.append({
                "group": str(g), "n": int(len(sub)),
                "actual_default_rate_pct": round(float(sub["y_true"].mean() * 100), 2),
                "avg_pred_pd_pct": round(float(sub["p_cal"].mean() * 100), 2),
                "high_risk_flag_rate_pct": round(float(sub["y_pred"].mean() * 100), 2),
                "tpr_recall": round(float(tp / max(tp + fn, 1)), 3),
                "fpr": round(float(fp / max(fp + tn, 1)), 3),
            })
        rates = [r["high_risk_flag_rate_pct"] for r in grp if r["high_risk_flag_rate_pct"] > 0]
        di = round(min(rates) / max(rates), 3) if rates else 1.0
        fairness[col] = {"groups": grp, "disparate_impact_ratio": di, "passes_080_rule": bool(di >= 0.80)}

    # =========================================================================
    # PART B: FRAUD DETECTION & ANOMALY DETECTION (Chronological Split!)
    # =========================================================================
    tx["tx_year"] = pd.to_datetime(tx["transaction_date"]).dt.year
    tx_num = ["amount", "transaction_hour", "is_international", "is_new_device",
              "geo_distance_km", "velocity_24h", "amount_vs_avg_ratio", "balance_before"]
    tx_cat = ["transaction_type", "channel"]
    tx_feats = tx_num + tx_cat

    f_tr_m = tx["tx_year"].isin([2023, 2024])
    f_te_m = tx["tx_year"] == 2025
    Xf_tr, yf_tr = tx.loc[f_tr_m, tx_feats], tx.loc[f_tr_m, "is_fraud"].to_numpy()
    Xf_te, yf_te = tx.loc[f_te_m, tx_feats], tx.loc[f_te_m, "is_fraud"].to_numpy()
    print(f"Fraud split -> Train (2023-24): {len(Xf_tr):,} (fraud={yf_tr.mean():.3%}) | Test (2025): {len(Xf_te):,} (fraud={yf_te.mean():.3%})")

    f_prep_lr = ColumnTransformer([
        ("num", StandardScaler(), tx_num),
        ("cat", OneHotEncoder(handle_unknown="ignore", sparse_output=False), tx_cat),
    ])
    f_prep_tr = ColumnTransformer([
        ("num", "passthrough", tx_num),
        ("cat", OneHotEncoder(handle_unknown="ignore", sparse_output=False), tx_cat),
    ])

    # Baseline
    fdum = DummyClassifier(strategy="stratified", random_state=SEED).fit(Xf_tr, yf_tr)
    pf_dum = fdum.predict_proba(Xf_te)[:, 1]
    metric_rows.append({"task_type": "Fraud Detection", "model_name": "Dummy Baseline", "dataset_split": "2025_Holdout", **eval_binary(yf_te, pf_dum)})

    # LogReg
    flr = Pipeline([("prep", f_prep_lr), ("clf", LogisticRegression(max_iter=400, class_weight="balanced", random_state=SEED))])
    flr.fit(Xf_tr, yf_tr)
    pf_lr = flr.predict_proba(Xf_te)[:, 1]
    tf_lr = best_f1_threshold(yf_tr, flr.predict_proba(Xf_tr)[:, 1])
    metric_rows.append({"task_type": "Fraud Detection", "model_name": "Logistic Regression", "dataset_split": "2025_Holdout", **eval_binary(yf_te, pf_lr, thr=tf_lr)})
    fpr, tpr, _ = roc_curve(yf_te, pf_lr); curves["fraud_roc"]["Logistic Regression"] = downsample_curve(fpr, tpr)
    pr_p, pr_r, _ = precision_recall_curve(yf_te, pf_lr); curves["fraud_pr"]["Logistic Regression"] = downsample_curve(pr_r, pr_p)

    # Random Forest (memory-friendly depth/trees)
    frf = Pipeline([("prep", f_prep_tr), ("clf", RandomForestClassifier(
        n_estimators=120, max_depth=10, min_samples_leaf=15, class_weight="balanced_subsample", n_jobs=2, random_state=SEED
    ))])
    frf.fit(Xf_tr, yf_tr)
    pf_rf = frf.predict_proba(Xf_te)[:, 1]
    tf_rf = best_f1_threshold(yf_tr, frf.predict_proba(Xf_tr)[:, 1])
    metric_rows.append({"task_type": "Fraud Detection", "model_name": "Random Forest", "dataset_split": "2025_Holdout", **eval_binary(yf_te, pf_rf, thr=tf_rf)})
    fpr, tpr, _ = roc_curve(yf_te, pf_rf); curves["fraud_roc"]["Random Forest"] = downsample_curve(fpr, tpr)
    pr_p, pr_r, _ = precision_recall_curve(yf_te, pf_rf); curves["fraud_pr"]["Random Forest"] = downsample_curve(pr_r, pr_p)

    # XGBoost Fraud
    Xf_tr_e = f_prep_tr.fit_transform(Xf_tr)
    Xf_te_e = f_prep_tr.transform(Xf_te)
    f_spw = float((yf_tr == 0).sum() / max((yf_tr == 1).sum(), 1))
    fxgb = xgb.XGBClassifier(
        n_estimators=200, max_depth=5, learning_rate=0.05, subsample=0.85,
        colsample_bytree=0.8, scale_pos_weight=f_spw, eval_metric="aucpr",
        random_state=SEED, n_jobs=2, tree_method="hist"
    )
    fxgb.fit(Xf_tr_e, yf_tr)
    pf_xgb = fxgb.predict_proba(Xf_te_e)[:, 1]
    tf_xgb = best_f1_threshold(yf_tr, fxgb.predict_proba(Xf_tr_e)[:, 1])
    metric_rows.append({"task_type": "Fraud Detection", "model_name": "XGBoost (Imbalanced)", "dataset_split": "2025_Holdout", **eval_binary(yf_te, pf_xgb, thr=tf_xgb)})
    fpr, tpr, _ = roc_curve(yf_te, pf_xgb); curves["fraud_roc"]["XGBoost (Imbalanced)"] = downsample_curve(fpr, tpr)
    pr_p, pr_r, _ = precision_recall_curve(yf_te, pf_xgb); curves["fraud_pr"]["XGBoost (Imbalanced)"] = downsample_curve(pr_r, pr_p)

    # Isolation Forest (Unsupervised Anomaly Detection)
    iso = IsolationForest(n_estimators=120, contamination=0.018, max_samples=20000, random_state=SEED, n_jobs=2)
    iso.fit(Xf_tr_e[:, :len(tx_num)])
    raw_score = -iso.score_samples(Xf_te_e[:, :len(tx_num)])
    norm_score = (raw_score - raw_score.min()) / (raw_score.max() - raw_score.min() + 1e-9)
    iso_pred = (iso.predict(Xf_te_e[:, :len(tx_num)]) == -1).astype(int)
    metric_rows.append({"task_type": "Fraud Detection", "model_name": "Isolation Forest (Unsupervised)", "dataset_split": "2025_Holdout", **eval_binary(yf_te, norm_score, y_pred_override=iso_pred)})

    # Save tables & JSON
    metrics_df = pd.DataFrame(metric_rows)
    metrics_df.rename(columns={"precision": "precision_val", "recall": "recall_val", "f1": "f1_val"}).to_csv(PROC / "fact_model_metrics.csv", index=False)
    (METRICS / "ml_evaluation_results.json").write_text(json.dumps({
        "split_strategy": "Chronological Holdout: Train 2023-2024, Test 2025",
        "credit_train_n": int(len(X_tr)), "credit_test_n": int(len(X_te)),
        "fraud_train_n": int(len(Xf_tr)), "fraud_test_n": int(len(Xf_te)),
        "models": metric_rows,
        "top_shap_features": shap_df.to_dict(orient="records"),
        "fairness_audit": fairness,
        "calibration": curves["calibration"],
    }, indent=2), encoding="utf-8")
    (METRICS / "ml_curves.json").write_text(json.dumps(curves), encoding="utf-8")

    # Write Markdown report
    md = [
        "# RiskLens — Machine Learning Evaluation, Explainability & Fairness Report",
        "",
        "> **Responsible AI Disclaimer:** All models are trained on `SYNTHETIC_BENCHMARK_V1` strictly for **educational decision-support** — never for automated credit underwriting or adverse lending decisions.",
        "",
        "## 1. Validation & Leakage Prevention Strategy",
        "- **Chronological Holdout Split:** Models train strictly on `2023–2024` records and evaluate on unseen `2025` holdout records.",
        "- **Zero Target Leakage:** All post-origination fields (`days_past_due`, `loan_status`, `is_npl`, `net_loss`, `recovery_amount`, `pd_estimate`, `expected_credit_loss`) are excluded from Credit Default features.",
        "- **Protected Attribute Exclusion:** `gender` is excluded from model training and audited strictly post-hoc for Disparate Impact.",
        "- **Class Imbalance Handling:** `class_weight='balanced'` for LogReg/RF and `scale_pos_weight` for XGBoost.",
        "",
        "## 2. Model Comparison (2025 Chronological Holdout)",
        "",
        "| Task | Model | Precision | Recall | F1 | ROC-AUC | PR-AUC | Brier | TP | FP | TN | FN |",
        "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for r in metric_rows:
        md.append(f"| {r['task_type']} | {r['model_name']} | {r['precision']:.4f} | {r['recall']:.4f} | {r['f1']:.4f} | {r['roc_auc']:.4f} | {r['pr_auc']:.4f} | {r['brier_score']:.4f} | {r['tp']:,} | {r['fp']:,} | {r['tn']:,} | {r['fn']:,} |")
    md += [
        "",
        "## 3. Probability Calibration (Credit Default — Platt Scaling)",
        f"- **Un-calibrated weighted XGBoost Brier Score:** `{m_xgb_raw['brier_score']:.4f}`",
        f"- **Platt-calibrated XGBoost Brier Score:** `{m_xgb_cal['brier_score']:.4f}` (true probabilities suitable for IFRS 9 ECL = PD × LGD × EAD).",
        "",
        "## 4. Exact TreeSHAP Top Drivers (Credit Default)",
        "",
        "| Rank | Feature | Mean |SHAP| | Mean SHAP (Defaults) | Direction |",
        "|---:|---|---:|---:|---|",
    ]
    for _, s in shap_df.iterrows():
        md.append(f"| {int(s['rank_order'])} | `{s['feature_name']}` | {s['mean_abs_shap']:.5f} | {s['mean_shap_default']:+.5f} | {s['direction_hint']} |")
    md += [
        "",
        "## 5. Fairness & Disparate Impact Audit (2025 Holdout, 12% PD Flag Threshold)",
        "",
    ]
    for col, fdata in fairness.items():
        md.append(f"### Attribute: `{col}` (Disparate Impact Ratio = `{fdata['disparate_impact_ratio']}` | Passes 0.80 rule: **{fdata['passes_080_rule']}**)")
        md.append("| Group | n | Actual Default % | Avg Pred PD % | High-Risk Flag % | Recall (TPR) | FPR |")
        md.append("|---|---:|---:|---:|---:|---:|---:|")
        for g in fdata["groups"]:
            md.append(f"| {g['group']} | {g['n']:,} | {g['actual_default_rate_pct']:.2f}% | {g['avg_pred_pd_pct']:.2f}% | {g['high_risk_flag_rate_pct']:.2f}% | {g['tpr_recall']:.3f} | {g['fpr']:.3f} |")
        md.append("")
    md += [
        "## 6. Key Limitations",
        "1. **Right-censoring on 2025 Vintage:** Newer 2025 loans have shorter Months-on-Book (0–11 months), so observed default rates are lower than seasoned 2023–2024 cohorts; recalibrate quarterly as vintages season.",
        "2. **Synthetic Signal Regularity:** Real-world credit bureaus exhibit macro regime shifts, missing files, and unobserved life events that reduce out-of-sample AUC vs synthetic benchmarks.",
        "3. **Age Disparate Impact:** Age correlates naturally with income/credit history in synthetic generation; production lending models must evaluate legal constraints (ECOA / Reg B) before including age or correlated proxies.",
    ]
    OUT_MD.write_text("\n".join(md) + "\n", encoding="utf-8")

    print("\nSummary Metrics:")
    print(metrics_df[["task_type", "model_name", "precision", "recall", "f1", "roc_auc", "pr_auc", "brier_score"]].to_string(index=False))
    print(f"\nSaved: fact_risk_predictions.csv ({len(preds_df):,} rows), fact_shap_summary.csv, fact_model_metrics.csv")

if __name__ == "__main__":
    main()
