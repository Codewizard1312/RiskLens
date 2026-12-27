"""
RiskLens - End-to-End One-Command Pipeline Orchestrator
"""
import subprocess, sys
from pathlib import Path

SCRIPTS = [
    "01_generate_risklens_data.py",
    "02_validate_data_quality.py",
    "03_sql_runner_and_reconcile.py",
    "04_statistical_analysis.py",
    "05_ml_credit_fraud_shap.py",
    "06_build_powerbi_pbip.py",
    "07_build_excel_and_tableau.py",
    "08_generate_diagrams_and_charts.py",
    "09_build_jupyter_notebooks.py",
]

ROOT = Path(__file__).resolve().parent
for s in SCRIPTS:
    print(f"\n>>> Running {s} ...")
    subprocess.run([sys.executable, str(ROOT / s)], check=True)
print("\n[SUCCESS] Full RiskLens pipeline completed end-to-end!")
