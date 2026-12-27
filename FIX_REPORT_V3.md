# RiskLens — Final v3 Repair & Enterprise Upgrade Report (`FIX_REPORT_V3.md`)

**Timestamped Backup:** `dashboards/powerbi/_backup_v3_20261222_230851/`  
**Target Desktop Build:** Microsoft Power BI Desktop `v2.154.1260.0`  
**Preserved Architecture:** Kept Desktop-upgraded `report/3.3.0`, `visualContainer/2.9.0`, all `9` `LocalDateTable_*` tables, all `31` relationships (`30` active, `1` inactive, **`0` ambiguous**), all datasets, SQL scripts, and ML models intact.

---

## 1. Root Causes Diagnosed from Actual Desktop-Saved Files

1. **Duplicate KPI Category Labels (Global — 49+ cards):**
   - Inspecting Desktop-saved `p01_executive/visuals/k1/visual.json` revealed Desktop had **stripped** our v2 `objects.labels.show = false` down to `"labels": [{"properties": {}}]`, because classic `card` uses **`objects.categoryLabels.show = false`** (`labels` controls the callout value!).
   - **Fix:** Removed empty `labels` override and applied **`objects.categoryLabels.show = false`** on every `card` visual across all 10 pages + added `categoryLabels: [{show: false}]` in Theme v3.

2. **Page 8 Stress-Test Sliders Showing `0.50x / -15% / 0.50x / -100 bps` While Results Stayed at Baseline (Critical Priority):**
   - Inspecting Desktop-saved `p08_stress_test/visuals/sl_pd/visual.json` confirmed there was **NO `objects.general.filter`** and **NO `objects.selection.strictSingleSelect`**! In Power BI's `Single` numeric slider mode, an *unselected* slider visually parks its thumb at the **minimum value** while `SELECTEDVALUE(..., default)` falls back to the neutral default (`1.0 / 0.0 / 1.0 / 0`).
   - **Fix:** Converted all 4 What-If slicers to **`Dropdown` + `singleSelect: true` + `strictSingleSelect: true` + explicit PascalCase `QueryFilter` (`In`) neutral defaults** (`1D` → `1.00x`, `0D` → `0%`, `1D` → `1.00x`, `0L` → `0 bps`) matching Microsoft's official `semanticQuery/1.2.0` schema. Displayed value and DAX `SELECTEDVALUE(...)` now match identically!
   - **Scenario Table Formatting:** Formatted `dim_macro_scenario` `pd_multiplier`, `recovery_multiplier`, `fraud_multiplier` as **`0.00"x"`**, `lgd_delta` as **`+0%;-0%;0%`**, `rate_shock_bps` as **`+0" bps";-0" bps";0" bps"`**, and `unemployment_delta_pp` as **`+0.0" pp";-0.0" pp";0.0" pp"`**.

3. **Page 7 Monthly ECL Forecast (`c_fc`) Missing 2026 Lines:**
   - Bound to categorical text `year_month` (`48` discrete labels), which can force horizontal scrolling or clip 2026 on a 1280px screen.
   - **Fix:** Rebound `Category` to real `dateTime` column **`fact_loss_forecast[month_date]`** with **`axisType: 'Scalar'`** (continuous axis, top legend) so ALL 48 months (`2023-01 → 2026-12`: Actual, 2026 Forecast, Lower/Upper 95% CI) fit on one screen without scrolling! Added readable Power Query M **`feature_display_name`** column to `fact_shap_summary` (`sortByColumn: rank_order`) and bound `c_shap` to it.

4. **Desktop Theme Overwrite & `1600×900` Enterprise Upgrade:**
   - Desktop had replaced `customTheme` with built-in `"Frontier"` inside `report.json`. Restored **`RiskLens_Enterprise_Theme.json`** (Deep Navy `#0F172A`, Primary Blue `#2563EB`, Teal `#0D9488`, Warning Amber `#D97706`, Risk Red `#DC2626`, Canvas `#F1F5F9`, Segoe UI, `radius: 8`).
   - Rescaled **Pages 1–9** proportionally from `1280×720` → **`1600×900`** (exact `1.25×` factor, **`0` overlaps, `0` out-of-bounds**!) and **Page 10 Tooltip** → **`420×252`** with a dedicated `"Portfolio Risk Summary"` navy header textbox.

5. **Targeted Page Upgrades:**
   - **Page 1:** Converted `c_reg` (Outstanding Balance vs ECL by Region) to combo chart with **`Y2` secondary axis** for ECL.
   - **Page 2:** Sorted `c_rej` descending by `Rejected Applications`; fixed **`Portfolio YoY Growth %`** to return **`BLANK()`** when `Portfolio PY` is blank/0 (2023 no longer shows `0.00%`!).
   - **Page 3:** Added **`[Migration Status Color]`** (teal=improved, slate=unchanged, red=deteriorated) and **`[Default Rate Severity Color]`** (`<5%` teal, `5–8%` amber, `>=8%` red).
   - **Page 4:** Retained honest **`105.62%`** total collection efficiency (incl. recoveries) AND added **2 visible KPI cards** on the page for **`[Regular Collection Efficiency %]` (`96.97%`)** and **`[Recovery Cash Collected]` (`$23.76M`)**!
   - **Page 5:** Added **`[Severity Color]`** measure (`Critical` `#DC2626`, `High` `#D97706`, `Medium` `#0D9488`).
   - **Page 9:** Full-width `#0F172A` header bar, floating teal **Back** button, and **`k_dyn_title`** card showing `[Dynamic Title - Borrower 360]` (clear instructions when unfiltered).

---

## 2. Independent Single-Parameter Stress-Test Verification (Python Cross-Check)

| Test Case | Active ECL | Delta vs Base | Uplift % | Rate Shock NII | Stressed RAP |
|---|---:|---:|---:|---:|---:|
| **Neutral Base** (`1.00x, 0%, 1.00x, 0 bps`) | `$51,862,849` | **`$0`** (guarded) | **`0.00%`** | `$0` | `$233,466,889` |
| **PD Only `2.00x`** | `$103,710,189` | `+$51,847,340` | **`+99.97%`** | `$0` | `$181,619,550` |
| **PD Only `0.50x`** | `$25,931,424` | `-$25,931,425` | `-50.00%` | `$0` | `$259,398,314` |
| **LGD Only `+10% pts`** | `$66,631,541` | `+$14,768,692` | **`+28.48%`** | `$0` | `$218,698,197` |
| **LGD Only `-10% pts`** | `$37,178,268` | `-$14,684,581` | `-28.31%` | `$0` | `$248,151,471` |
| **Recovery Only `0.50x`** | `$99,776,481` | `+$47,913,632` | **`+92.39%`** | `$0` | `$185,553,257` |
| **Recovery Only `1.40x`** | `$23,957,996` | `-$27,904,853` | `-53.81%` | `$0` | `$261,371,742` |
| **Rate Shock Only `+250 bps`** | `$51,862,849` | `$0` | `0.00%` | **`+$79,570,563`** | `$313,037,452` |
| **Rate Shock Only `-100 bps`** | `$51,862,849` | `$0` | `0.00%` | `-$31,828,225` | `$201,638,664` |
| **Mild Recession** (`1.35x, +6%, 0.85x, +50 bps`) | `$101,382,696` | `+$49,519,847` | `+95.48%` | `+$15,914,113` | `$199,861,155` |
| **Severe Recession** (`2.15x, +14%, 0.65x, +125 bps`) | `$227,889,739` | `+$176,026,890` | `+339.41%` | `+$39,785,281` | `$97,225,280` |
