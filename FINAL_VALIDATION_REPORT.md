# RiskLens — Final Validation Report (`FINAL_VALIDATION_REPORT.md`)

## 1. Automated Structural Checks — PASSED
- `python -m pytest tests/test_risklens_pipeline.py -v` → **`12 passed in 2.47s`**
- `python -m py_compile scripts/06_build_powerbi_pbip.py` → **PASS**
- **TMDL Model Integrity:** `33` tables (`23` core + `dim_repayment_date` + `9` Desktop `LocalDateTable_*`), **`85` DAX measures**, `31` relationships (`30` active, `1` inactive), **`0` ambiguous directed paths**, **`0` duplicate `lineageTag`s**, **`0` circular `sortByColumn` DAX dependencies** (all 9 sort columns + `feature_display_name` live in Power Query M!).
- **PBIR Layout & Reference Integrity:** `10` pages (`Pages 1–9 = 1600×900`, `Page 10 Tooltip = 420×252`), **`0` out-of-bounds visuals**, **`0` overlapping visuals**, **`0` invalid Column/Measure/Aggregation/Sort references**, **`49+` KPI cards updated to `categoryLabels.show = false`**.
- **Theme & Resources:** Custom Theme v3 (`#0F172A`, `#2563EB`, `#0D9488`, `#D97706`, `#DC2626`, `#F1F5F9`) restored in `report.json` and physically present in `StaticResources/RegisteredResources/`.
- **What-If Neutral Defaults:** All 4 Page 8 slicers declare `mode: 'Dropdown'`, `strictSingleSelect: true`, and official PascalCase `general.filter` defaults (`1.00x`, `0%`, `1.00x`, `0 bps`).
- **Companion Deliverables:** Excel OOXML `.xlsx` & Tableau `.twb` XML validated cleanly.

## 2. Data Reconciliation Checks — PASSED
- Dataset volumes: `28,000` customers · `60` branches · `55,000` apps · `47,036` loans · `220,052` repayments · `220,000` tx · `8,038` alerts · `84,000` credit score snapshots (`663,353` core rows)
- Referential integrity: `27/27` FK checks PASS · `15/15` SQL DQ tests PASS · `35/35` business SQL queries PASS
- Financial KPIs: Originated `$3,826,188,500.00` · Outstanding `$3,182,822,511.96` · ECL `$51,862,848.94` · Default `6.88%` · NPL (Bal) `7.11%` · Confirmed Fraud `$13,314,277.14` − Recovered `$3,513,315.93` = Net `$9,800,961.21` (exact diff `$0.000000`)
- Collection Efficiency: Total incl. recoveries `105.62%` (`$252.05M / $238.65M`); Regular excl. recoveries `96.97%` (`$228.29M / $235.42M`); Recovery cash `$23.76M`
- Forecast Coverage: `fact_loss_forecast` has `48` rows (`36` Actual `2023-01 → 2025-12`, `12` Forecast `2026-01 → 2026-12` w/ 95% CI)
- Portfolio YoY: `2023 = BLANK()`, `2024 = +20.14%`, `2025 = +19.47%`

## 3. Functionality Independently Tested (Python Engine)
- All 11 single-parameter & combined Stress-Test scenarios verified mathematically (exact table in `FIX_REPORT_V3.md`).
- ML chronological holdout (`2023–24 → 2025`) verified: Credit LogReg `0.7694` AUC, XGB Platt Brier `0.1824 → 0.0483`, Fraud XGB `0.9947` AUC / `0.8864` PR-AUC, Fairness DI `gender=0.951`, `age_band=0.488`.

## 4. Functionality Requiring Manual Power BI Desktop GUI Testing
*(I cannot launch or click inside the Power BI Desktop GUI in this environment.)*
- Live rendering of `categoryLabels.show = false` on all cards & `1600×900` fit-to-page readability.
- Interactive Dropdown selection & dynamic recomputation of the 4 Page 8 What-If slicers (verify `PD 2.00x → ~$103.7M`, `Severe Recession → ~$227.9M`).
- Continuous scalar axis rendering of all 48 months (`2023–2026`) on Page 7 `c_fc`.
- Interactive Drill-Through testing on **3 borrowers** from Page 3 → Page 9 (`Borrower 360`) + **Back** button click.
- Hovering Page 10 Tooltip (`Portfolio Risk Summary`, `420×252`) over charts on Pages 1–6.
- Conditional formatting fx rules (table/matrix cell background colors, data bars) & Page Navigator / Clear All Slicers buttons.
- Azure Maps tenant availability / migration decision on Page 6.

## 5. Remaining Limitations & Portability Notes
- `DataFolderPath` TMDL parameter currently stores the local absolute Windows path `C:/Users/Ayush Bhushan/.../data/processed` (Power BI M `File.Contents` requires an absolute path; change **one parameter** under *Transform Data → Manage Parameters* when moving PCs!).
- Synthetic dataset (`SYNTHETIC_BENCHMARK_V1`); ML predictions & Stress Simulator are strictly **educational decision-support tools**, not automated lending or regulatory CCAR/Basel models.
