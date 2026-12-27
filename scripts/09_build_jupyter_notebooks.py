"""
RiskLens - Generates 4 Clean Reproducible Jupyter Notebooks (nbformat 4.5)
"""
from __future__ import annotations
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NB_DIR = ROOT / "notebooks"
NB_DIR.mkdir(parents=True, exist_ok=True)

def md_cell(text: str) -> dict:
    return {"cell_type": "markdown", "metadata": {}, "source": text.splitlines(keepends=True)}

def code_cell(code: str) -> dict:
    return {"cell_type": "code", "execution_count": None, "metadata": {}, "outputs": [], "source": code.splitlines(keepends=True)}

def save_nb(filename: str, cells: list[dict]) -> None:
    nb = {
        "cells": cells,
        "metadata": {
            "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
            "language_info": {"name": "python", "version": "3.14"},
        },
        "nbformat": 4,
        "nbformat_minor": 5,
    }
    (NB_DIR / filename).write_text(json.dumps(nb, indent=2), encoding="utf-8")
    print(f"  [OK] notebooks/{filename}")

def main():
    save_nb("01_RiskLens_EDA_and_Data_Quality.ipynb", [
        md_cell("# RiskLens — 01: Exploratory Data Analysis & Data Quality\nData Origin: `SYNTHETIC_BENCHMARK_V1` (`seed=42`). Zero unrelated public datasets joined."),
        code_cell("import pandas as pd, numpy as np\nfrom pathlib import Path\nPROC = Path('../data/processed')\nloans = pd.read_csv(PROC/'fact_loans.csv')\napps = pd.read_csv(PROC/'fact_loan_applications.csv')\ncust = pd.read_csv(PROC/'dim_customer.csv')\ntx = pd.read_csv(PROC/'fact_transactions.csv')\nprint(f'Customers: {len(cust):,} | Apps: {len(apps):,} | Loans: {len(loans):,} | Tx: {len(tx):,}')"),
        code_cell("loans[['loan_amount','outstanding_balance','interest_rate','credit_score_at_orig','dti_ratio','pd_estimate','expected_credit_loss']].describe().T.round(3)"),
        code_cell("print('Null counts -> loans:', int(loans.isna().sum().sum()), '| apps:', int(apps.isna().sum().sum()), '| tx:', int(tx.isna().sum().sum()))\nprint('Default rate:', f\"{loans['is_default'].mean():.2%}\", '| NPL (balance):', f\"{loans.loc[loans['is_npl']==1,'outstanding_balance'].sum()/loans['outstanding_balance'].sum():.2%}\")"),
        code_cell("loans.groupby('loan_status')[['loan_id','outstanding_balance','expected_credit_loss']].agg({'loan_id':'count','outstanding_balance':'sum','expected_credit_loss':'sum'})"),
    ])
    save_nb("02_RiskLens_Statistical_Analysis.ipynb", [
        md_cell("# RiskLens — 02: Hypothesis Testing, Correlation, Confidence Intervals & ECL Forecasting"),
        code_cell("import pandas as pd, numpy as np\nfrom scipy import stats\nfrom pathlib import Path\nPROC = Path('../data/processed')\nloans = pd.read_csv(PROC/'fact_loans.csv')\ntx = pd.read_csv(PROC/'fact_transactions.csv')\nprods = pd.read_csv(PROC/'dim_loan_product.csv')\ndf = loans.merge(prods[['product_id','product_name']], on='product_id')"),
        code_cell("d1, d0 = df[df.is_default==1]['credit_score_at_orig'], df[df.is_default==0]['credit_score_at_orig']\nt, p = stats.ttest_ind(d1, d0, equal_var=False)\nprint(f'Welch t-test Credit Score: Default mean={d1.mean():.1f}, Non-Default={d0.mean():.1f}, t={t:.2f}, p={p:.2e}')"),
        code_cell("ct = pd.crosstab(df['product_name'], df['is_default'])\nchi2, pval, dof, _ = stats.chi2_contingency(ct)\nprint(f'Chi-square Product x Default: chi2={chi2:.2f}, dof={dof}, p={pval:.2e}')"),
        code_cell("fc = pd.read_csv(PROC/'fact_loss_forecast.csv')\nfc.tail(12)"),
    ])
    save_nb("03_RiskLens_Credit_Default_ML_and_SHAP.ipynb", [
        md_cell("# RiskLens — 03: Credit Default Prediction, Platt Calibration & Exact TreeSHAP\n**Chronological Split:** Train 2023–2024, Test 2025. Zero post-origination target leakage."),
        code_cell("import pandas as pd\nfrom pathlib import Path\nPROC = Path('../data/processed')\nmetrics = pd.read_csv(PROC/'fact_model_metrics.csv')\nshap_df = pd.read_csv(PROC/'fact_shap_summary.csv')\npreds = pd.read_csv(PROC/'fact_risk_predictions.csv')\nmetrics[metrics.task_type=='Credit Default']"),
        code_cell("print('Top 10 Exact TreeSHAP Drivers (XGBoost pred_contribs=True):')\nshap_df.head(10)"),
        code_cell("preds.groupby('predicted_risk_band')[['loan_id','actual_default','pred_pd_calibrated','expected_loss_ml']].agg({'loan_id':'count','actual_default':'mean','pred_pd_calibrated':'mean','expected_loss_ml':'sum'})"),
        md_cell("## Reproduce Full Training Pipeline\nRun `python ../scripts/05_ml_credit_fraud_shap.py` from the repository root."),
    ])
    save_nb("04_RiskLens_Fraud_Detection_and_Anomaly.ipynb", [
        md_cell("# RiskLens — 04: Imbalanced Fraud Detection & Unsupervised Anomaly Detection\n220,000 PaySim-inspired transactions | ~1.73% fraud rate | Chronological 2025 holdout."),
        code_cell("import pandas as pd\nfrom pathlib import Path\nPROC = Path('../data/processed')\ntx = pd.read_csv(PROC/'fact_transactions.csv')\nmetrics = pd.read_csv(PROC/'fact_model_metrics.csv')\nmetrics[metrics.task_type=='Fraud Detection']"),
        code_cell("tx.groupby('transaction_type').agg(total=('transaction_id','count'), fraud=('is_fraud','sum'), fraud_rate=('is_fraud','mean'), fraud_amt=('amount', lambda s: s[tx.loc[s.index,'is_fraud']==1].sum())).sort_values('fraud_rate', ascending=False)"),
        code_cell("tx[tx.is_fraud==1].groupby('fraud_typology')['amount'].agg(['count','mean','sum']).sort_values('sum', ascending=False)"),
    ])

if __name__ == "__main__":
    main()
