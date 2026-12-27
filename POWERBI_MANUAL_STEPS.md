# RiskLens — v3 Power BI Manual Desktop Steps & Final Checklist

Open **`dashboards/powerbi/RiskLens.pbip`** in Power BI Desktop `v2.154.1260.0` and click **Home → Refresh** FIRST (loads the new `feature_display_name` Power Query M column + confirms all 9 sort columns!).

## Quick UI-Only Steps (Conditional Formatting & Navigation)
1. **Verify Theme v3 Loaded:** **View → Themes** → confirm `RiskLens Enterprise Banking v3` is active (`#0F172A` navy, `#2563EB` blue, `#0D9488` teal, `#D97706` amber, `#DC2626` red, `#F1F5F9` canvas).
2. **Page 1 (`c_reg` & Field Parameter):** Confirm `sl_met` (`Metric_Selector`) filters your chosen dynamic visual (drag `Metric_Selector[Metric_Selector]` into Y-axis of any chart you want dynamic). Add **Insert → Buttons → Clear all slicers** at top-right if desired.
3. **Page 3 (Heatmap & Migration Matrix Conditional Formatting):**
   - `c_hm` (*Risk Heatmap*) → **Cell elements → Background color → ON → fx → Field value → `_Measures[Default Rate Severity Color]`**.
   - `c_mig` (*Risk Migration Matrix*) → **Cell elements → Background color → ON → fx → Field value → `_Measures[Migration Status Color]`**. *(Teal = Upgraded, Slate = Unchanged, Red = Downgraded!)*
4. **Page 4 (Vintage Cohort Gradient):**
   - `c_vin` → **Cell elements → Background color → Gradient** (Min `#CCFBF1`, Center `#FEF3C7`, Max `#FEE2E2`).
   - Confirm **`Regular Coll. Eff. (Excl. Rec.)` = `96.97%`**, **`Total Coll. Eff. (Incl. Rec.)` = `105.62%`**, and **`Recovery Cash Collected` = `$23.76M`**.
5. **Page 5 (Severity Colors):**
   - `t_sev` → `severity` **Font color → Field value → `_Measures[Severity Color]`**; `Alert Precision %` → **Data bars ON**.
6. **Page 6 (Map Migration or Native Fallback):**
   - If Azure Maps is enabled (*Options → Security / Preview features*), switch `c_map` to **Azure Maps** (`Latitude`, `Longitude`, `region`, `ECL`).
   - *Fallback if tenant-disabled:* switch `c_map` to **Clustered Bar Chart** (`dim_geography[state]` vs `[Expected Credit Loss (ECL)]`, sorted descending).
7. **Page 7 (Model Comparison Highlights):**
   - `t_ml` → **Cell elements → Background color → Gradient** on `roc_auc` & `pr_auc` (Min `#FEF3C7`, Max `#CCFBF1`).
   - Verify `c_fc` displays **all 48 months (`2023–2026`)** with Actual, Projected 2026, Lower 95% CI, and Upper 95% CI! *(If still clipped to discrete, verify X-axis Type = **Continuous**.)*
8. **Page 8 (Stress-Test Live Verification):**
   - Confirm all 4 Dropdown slicers start on **`1.00x`, `0%`, `1.00x`, `0 bps`** → Baseline Delta **`$0` (`0.00%`)**.
   - Change **PD Multiplier → `2.00x`** → verify Stressed ECL jumps to **`~$103.71M` (`+99.97%`)**!
   - Change **LGD Shift → `+10%`** (reset PD to `1.00x`) → verify Stressed ECL jumps to **`~$66.63M` (`+28.48%`)**!
   - Change **Recovery Multiplier → `0.50x`** (reset LGD to `0%`) → verify Stressed ECL jumps to **`~$99.78M` (`+92.39%`)**!
   - Change **Rate Shock → `+250 bps`** → verify NII Delta = **`+$79.57M`**!
   - Test **Severe Recession** (`2.15x, +14%, 0.65x, +125 bps`) → **`~$227.89M` ECL (`+339.41%`)**!
   - Add **Insert → Buttons → Clear all slicers** styled as **"Reset to Baseline"**.
9. **Page 9 & Page 10:**
   - Test Drill-Through on **3 different borrowers** from Page 3 (`t_hr`) → right-click → **Drill through → Borrower 360** → verify title updates to customer ID and loans/fraud/SHAP filter → click **Back**.
   - Bind Tooltip: select charts on Pages 1–6 → **Format → General → Tooltips → Type = Report page → Page = Tooltip - Risk Snapshot**.
   - Add **Insert → Buttons → Navigator → Page navigator** (auto-hides Pages 9 & 10!).
10. **Save Compiled Copy:** **File → Save as → `dashboards/powerbi/RiskLens.pbix`**.

## 10-Page Final Verification Checklist
- [ ] **P1 Executive:** `1600×900`, no duplicate card titles, `c_trend` & `c_reg` secondary axis `Y2`, Dropdown slicers working.
- [ ] **P2 Portfolio:** Decomposition Tree expandable (`Total Portfolio Value`), `c_rej` descending, `2023` YoY blank (`2024: +20.14%`, `2025: +19.47%`).
- [ ] **P3 Credit Risk:** `EAD vs ECL` secondary axis, heatmap + migration colors, High-Risk table ranked desc by ECL.
- [ ] **P4 Repayments:** `105.62%` (incl. rec.) & `96.97%` (regular) & `$23.76M` recovery cash cards all visible; logical DPD & vintage sorts.
- [ ] **P5 Fraud:** Reconciled KPIs, sorted typologies, chronological trend, severity colors.
- [ ] **P6 Customer/Branch:** Unclipped KPI cards, 3 Dropdown slicers, 60 branches, Azure Maps or native bar fallback.
- [ ] **P7 Predictive ML:** Readable SHAP feature names, **all 48 months (2023–2026) + 95% CI visible** on continuous axis, model table formatted.
- [ ] **P8 Stress Testing:** Neutral `1.00x / 0% / 1.00x / 0 bps` selected, `$0 / 0.00%` baseline, ALL 4 independent levers move results dynamically, `0.00x` scenario table format.
- [ ] **P9 Borrower 360:** Hidden tab, dynamic title, 3 borrowers tested, Back button works.
- [ ] **P10 Tooltip:** Hidden tab, `420×252`, `"Portfolio Risk Summary"` heading, zero duplicate labels, hover updates values.
