# RiskLens — Final Test Report

- `python automation/run_final_validation.py` → **`7/7 PASSED`** (file sizes < 50 MB, zero secrets, `33` tables, `85` measures, `0` ambiguous rels, `0` bad JSONs, `0` missing resources, Python syntax clean, `DataFolderPath` parameterized).
- `python -m pytest tests/test_risklens_pipeline.py -v` → **`12/12 PASSED`**.
- **Runtime Desktop Tests:** `BLOCKED` inside sandbox (`PBIDesktop.exe` exit `-532462766`).
