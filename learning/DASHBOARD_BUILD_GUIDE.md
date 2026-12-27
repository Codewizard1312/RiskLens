# RiskLens — Click-by-Click Power BI Desktop Build & Polish Guide

`dashboards/powerbi/RiskLens.pbip` already contains the **22-table star-schema TMDL model, 66 DAX measures, 4 What-If parameters, 1 Field Parameter, 3 RLS roles, Enterprise Theme JSON, and 10 PBIR pages**. Follow these exact steps in **Power BI Desktop v2.154+** to verify, polish, and compile your `.pbix`:

## Step 1: Open & Refresh
1. Double-click `dashboards/powerbi/RiskLens.pbip`.
2. If prompted about `DataFolderPath`, verify it points to `...\RiskLens\data\processed`.
3. Click **Home → Refresh**. Confirm ~663k+ rows load in ~15 seconds.

## Step 2: Verify Model View & Mark Date Table
1. Click **Model View** (left rail). Confirm clean star schema with **no circular loops**.
2. Right-click `dim_date` → **Mark as date table** → select `full_date` → **OK**.
3. Check `dim_geography`: `latitude` = Latitude, `longitude` = Longitude, `city` = City, `state` = State or Province.

## Step 3: Validate Page 1 KPIs Against SQL
With no slicers active, verify Page 1 cards match `reports/KPI_RECONCILIATION_REPORT.md`:
- Total Portfolio Value: **`$3.83B`** | Outstanding Balance: **`$3.18B`** | Risk-Adjusted Profit: **`$233.5M`**
- Default Rate %: **`6.88%`** | Expected Credit Loss: **`$51.9M`** | Net Fraud Losses: **`$9.8M`**

## Step 4: Desktop-Only Polish Enhancements (5–10 mins)
1. **Configure Drill-Through:** Open page `Borrower 360 (Drill-Through)` → drag `dim_customer[customer_id]` into **Add drill-through fields here**. Now right-click any customer on Page 3 → **Drill through → Borrower 360**!
2. **Enable Custom Tooltip Page:** Open `Tooltip - Risk Snapshot` → Format Page → **Page Information → Allow use as tooltip = ON**. Select any bar chart on Pages 1–6 → **Properties → Tooltips → Type = Report page → Page = Tooltip - Risk Snapshot**.
3. **Add Page Navigation Buttons:** **Insert → Buttons → Navigator → Page navigator** → dock neatly along top header or bottom bar; style fill `#0B1F3A`, selected tab `#008080`, text `#FFFFFF`.
4. **Conditional Formatting (Risk Red/Amber/Teal):**
   - Select `Loan Default Rate %` in Executive Scorecard & Branch Scorecard tables → **Cell elements → Font color / Icons** → Rules: `< 0.05` Teal `#0F766E`, `0.05–0.08` Amber `#D97706`, `>= 0.08` Red `#C0392B`.
   - Select `Risk Heatmap` & `Vintage Cohort Matrix` → **Cell elements → Background color → Gradient** (Min `#E6F4F1`, Center `#FEF3C7`, Max `#C0392B`).
5. **Convert What-If Slicers on Page 8 to Single-Value Sliders:** Format Slicer → **Slicer settings → Style = Single value** so dragging sliders interactively recomputes `Stressed ECL`!
6. **Test Row-Level Security (RLS):** **Modeling → View as** → check `Regional_Manager_Southeast` → verify all cards & map filter instantly to the 10 Southeast branches!
7. **Save as `.pbix`:** **File → Save as** → `dashboards/powerbi/RiskLens.pbix` and capture crisp screenshots for `screenshots/`!
