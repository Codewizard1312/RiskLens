# RiskLens — Power BI v2 Repair & Upgrade Report (`FIX_REPORT.md`)

**Timestamped Backup:** `dashboards/powerbi/_backup_20261222_211709/`  
**Target Desktop Version:** Microsoft Power BI Desktop `v2.154.1260.0`  
**Schema Preservation:** Preserved Desktop-upgraded `report/3.3.0`, `visualContainer/2.9.0`, and all `9` auto-generated `LocalDateTable_*` tables.  
**Data & ML Integrity:** Zero datasets regenerated, zero ML models retrained, zero fake values created, zero ambiguous active relationship paths (`31` relationships: `30` active, `1` inactive).

---

## 1. Root Causes Identified & Exact Corrections

| Page | Issue Reported | Verified Root Cause | Exact Fix Applied |
|---|---|---|---|
| **Page 1** | Blank *Monthly Originated Volume vs ECL* (`c_trend`) | Earlier edit used `ColumnY`/`LineY` instead of official Power BI `lineClusteredColumnComboChart` roles **`Y` (columns) + `Y2` (line)**. | Rebound `Category` = `dim_date.year_month` (sorted chronologically via `year_month_sort`), **`Y`** = `Total Portfolio Value`, **`Y2`** = `Expected Credit Loss (ECL)`, ascending `sortDefinition`. |
| **Page 1 & All** | Duplicated KPI card labels | `card` visuals had both container `title.show=true` AND built-in `labels` (category label) enabled. | Set `objects.labels.show = false` on all **`49`** KPI card visuals across all 10 pages. |
| **Pages 1 & 6** | Clipped/cramped slicers (`Year`, `Region`, `Loan Product`, `Branch Tier`, `Segment`) | Default vertical list mode truncated choices inside 62px containers. | Configured `objects.data.mode = 'Dropdown'` on all 6 slicers; expanded Page 6 slicers & KPI cards (`k_c`, `k_sc`) from `62px` to **`82px`**. |
| **Page 2** | Blank *Decomposition Tree* (`c_dt`) & misleading *Funnel* (`c_fun`) | `c_dt` analyzed `Total Outstanding Balance` (user requested `Total Portfolio Value`); `c_fun` used a `funnel` visual on independent application channels. | Switched `c_dt` `Analyze` → **`Total Portfolio Value`**; replaced `c_fun` with sorted **`clusteredBarChart`** (`Total Applications` + tooltips `Application Share %`, `Approval Rate %`); upgraded `c_yoy` to combo chart (`Y` = Portfolio & PY, `Y2` = `Portfolio YoY Growth %`). |
| **Page 3** | ECL dwarfed by EAD; alphabetical Risk Tier & Credit Score Bands; unranked High-Risk Borrowers | EAD (`$3.19B`) is ~61× ECL (`$51.9M`); no `sortByColumn` columns existed for text bands. | Converted `c_rt` to combo chart (**`Y`** = EAD, **`Y2`** = ECL secondary axis); ranked `t_hr` descending by `Expected Credit Loss (ECL)` with `Avg PD %` & `Max Days Past Due`; added `[Risk Default Color]` measure; added **9 Power Query M sort columns** (`dim_customer`, `fact_loans`, `fact_credit_score_history`, `fact_fraud_alerts`, `fact_risk_predictions`, `fact_loss_forecast`). |
| **Page 4** | **Collection Efficiency = `105.62%`** | **NOT a DAX bug!** Verified from `fact_repayments.csv`: `Total Scheduled = $238,646,906.26`, `Total Paid = $252,053,215.08` (`105.62%`). Specifically: **regular installments (`is_recovery_event = 0`) = `96.97%`** (`$228.29M / $235.42M`), while **`3,238` lump-sum post-default recovery events (`is_recovery_event = 1`)** collected `$23.76M` against `$3.23M` scheduled for that single installment (`+$20.53M` excess = `735.82%`). | Retained honest `[Collection Efficiency %]` (`105.62%`, zero fake capping!) relabeled **"Collection Eff. (Incl. Recoveries)"**, added **`[Regular Collection Efficiency %]` (`96.97%`)** & **`[Recovery Cash Collected]` (`$23.76M`)**, updated subtitle, and sorted `delinquency_bucket` (`Current → 120+`) + `vintage_quarter` chronologically via Power Query M. |
| **Page 5** | Unsorted fraud typologies & trend verification | Missing explicit `sortDefinition` on `c_typ` / `c_trd` and severity order on alerts. | Verified unrounded fraud reconciliation (`confirmed $13,314,277.14 − recovered $3,513,315.93 = net $9,800,961.21`, exact diff `$0.000000`; `tx=220,000`, `fraud=3,809`, `alerts=8,038`, `precision=35.36%`). Added descending sort on `c_typ`, ascending chronological sort on `c_trd`, and Power Query M `severity_sort`. |
| **Page 6** | Legacy `map` warning; clipped `Total Customers` & `Avg Credit Score` cards | Cards were only `62px` tall; `azureMap` requires tenant enablement on some accounts. | Expanded `k_c` / `k_sc` / slicers to **`82px`**, shifted `c_map`/`c_seg` to `y: 168, h: 270`. Kept `c_map` intact safely (zero broken guessed `azureMap` JSON) with exact manual **Azure Maps** + fallback steps in `POWERBI_MANUAL_STEPS.md`. |
| **Page 7** | **BOTH visuals blank:** *TreeSHAP* (`c_shap`) & *Monthly ECL Forecast* (`c_fc`) | Both bound raw un-aggregated **`Column`** fields (`mean_abs_shap`, `expected_loss_usd`, `lower_ci_95`, `upper_ci_95`) to chart `Y` roles instead of DAX Measures/Aggregations! | Added 6 dedicated measures (`[SHAP Mean |Impact|]`, `[SHAP Mean Directional (Defaults)]`, `[Forecast ECL (Actual)]`, `[Forecast ECL (Projected 2026)]`, `[Forecast ECL Lower 95% CI]`, `[Forecast ECL Upper 95% CI]`), rebound both charts cleanly, added `month_sort` (M column, 2023-01 → 2026-12) and `sortByColumn: rank_order` on `feature_name`, added predictive-vs-observed subtitle. |
| **Page 8** | **`-$0` / `-0.00%`** at baseline; What-If formatting; slider mode | Rounding `expected_credit_loss` to 2 decimals in CSV caused `-$0.43` drift vs unrounded `PD×LGD×EAD` (`$51,862,848.51` vs `$51,862,848.94`). | Added `[Baseline Active ECL]` + zero-drift guard (`IF(ABS(_d) < 1, 0, _d)` and `IF(ABS(_p) < 0.00005, 0, _p)`). Formatted `Param_PD_Multiplier` & `Param_Recovery_Multiplier` as **`0.00"x"`**, `Param_Rate_Shock_bps` as **`+0" bps";-0" bps";0" bps"`**, `Param_LGD_Delta` as **`+0%;-0%;0%`**. Set `mode = 'Single'` slider style + non-regulatory disclaimer subtitle. |
| **Page 9** | Drill-Through not bound & missing Back button | `pageBinding` and `filterConfig` absent on `p09_drillthrough_borrower/page.json`. | Added `pageBinding` (`type: "Drillthrough"` on `dim_customer[customer_id]`), `filterConfig`, `btn_back` (`actionButton`), and `[Dynamic Title - Borrower 360]` measure guarding unfiltered state. |
| **Page 10** | Cramped tooltip canvas (`320×184`) & duplicate labels | Insufficient height for 2×2 cards. | Expanded canvas to **`360×216`** (`168×96` cards) with duplicate category labels hidden. |

### Critical Engineering Bug Prevented During v2 Patching
Initially, 9 text sort columns (`credit_score_band_sort`, `risk_tier_sort`, etc.) were drafted as DAX calculated columns referencing the sorted column itself, which triggers **`"A circular dependency was detected"`** in VertiPaq. All 9 were immediately converted into **Power Query M `Table.AddColumn(...)`** steps inside each table partition (zero circularity, zero CSV changes).

---

## 2. Verified Scenario Math (Page 8 Cross-Check vs Python)

| Scenario | PD Mult | LGD Delta | Recovery Mult | Rate Shock | Stressed Active ECL | Delta vs Base | Uplift % | Rate Shock NII | Stressed RAP |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **Base Case** | `1.00x` | `0%` | `1.00x` | `0 bps` | `$51,862,849` | `$0` (guarded) | `0.00%` | `$0` | `$233,466,890` |
| **Benign Expansion** | `0.80x` | `-4%` | `1.12x` | `-75 bps` | `$27,943,754` | `-$23,919,095` | `-46.12%` | `-$23,871,169` | `$233,514,815` |
| **Mild Recession** | `1.35x` | `+6%` | `0.85x` | `+50 bps` | `$101,382,696` | `+$49,519,847` | `+95.48%` | `+$15,914,113` | `$199,861,155` |
| **Interest Rate Shock** | `1.55x` | `+5%` | `0.90x` | `+250 bps` | `$106,686,556` | `+$54,823,707` | `+105.71%` | `+$79,570,563` | `$258,213,745` |
| **Severe Recession** | `2.15x` | `+14%` | `0.65x` | `+125 bps` | `$227,889,739` | `+$176,026,890` | `+339.41%` | `+$39,785,281` | `$97,225,280` |

---

## 3. Files Modified
- `dashboards/powerbi/RiskLens.SemanticModel/definition/tables/_Measures.tmdl` (`69 → 82` measures, zero-drift guard)
- `dashboards/powerbi/RiskLens.SemanticModel/definition/tables/` (`dim_customer`, `fact_loans`, `fact_credit_score_history`, `fact_fraud_alerts`, `fact_risk_predictions`, `fact_loss_forecast`, `fact_shap_summary`, and all 4 `Param_*.tmdl`)
- `dashboards/powerbi/RiskLens.Report/definition/pages/` (Pages 1–10 visual & page JSONs + `p09_drillthrough_borrower/visuals/btn_back/visual.json`)
- `dashboards/powerbi/DAX_Measures_Library.dax`
- `scripts/06_build_powerbi_pbip.py` & `scripts/patch_risklens_pbi_v2.py`
- `tests/test_risklens_pipeline.py`

---

## 4. Test Results (Structural vs Power BI Desktop GUI)
- **Automated Structural Validation — PASSED:**
  - `python -m py_compile scripts/06_build_powerbi_pbip.py` → **PASS**
  - `python -m pytest tests/test_risklens_pipeline.py -v` → **`11 passed in 2.61s`**
  - `33` TMDL tables (`82` measures), `31` relationships (`30` active, `1` inactive), **`0` ambiguous directed paths**, **`0` duplicate `lineageTag`s**, **`0` circular DAX sort columns**, **`0` bad visual/sort field references**, **`0` out-of-bounds visuals**, **`0` duplicate KPI card labels**.
- **Actual Power BI Desktop GUI Validation — Pending Manual Reopen:**
  - Slicer rendering, interactive cross-filtering, `actionButton` hover state, Azure Maps tenant permissions, conditional-formatting gradients, and final visual appearance **cannot be verified until you reopen in Power BI Desktop**. Do **not** assume live GUI rendering until checked against `POWERBI_MANUAL_STEPS.md`.
