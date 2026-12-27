# RiskLens — One-Command Local Validation & Test Script
$ErrorActionPreference = "Stop"
Write-Host "=== Running RiskLens Final Structural & Regression Suite ==="
python automation\run_final_validation.py
python -m pytest tests\test_risklens_pipeline.py -v
Write-Host "=== DONE ==="
