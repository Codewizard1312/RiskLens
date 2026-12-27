# RiskLens — DAX, Power Query M & Excel Formulas Explained

## 1. Row Context vs Filter Context (The #1 Power BI Interview Topic!)
- **Row Context:** Evaluating one row at a time — happens inside calculated columns and iterator functions like `SUMX` / `FILTER`.
- **Filter Context:** The active set of filters coming from slicers, chart axes, cross-filters, and `CALCULATE(...)`.
- **RiskLens Example:**
  - `Total Portfolio Value = SUM('fact_loans'[loan_amount])` → pure **filter context**.
  - `Weighted Avg APR = DIVIDE(SUMX('fact_loans', 'fact_loans'[loan_amount] * 'fact_loans'[interest_rate]), [Total Portfolio Value], 0)` → `SUMX` creates a **row context** to multiply principal × APR for every loan *before* summing!

## 2. `CALCULATE`, `FILTER`, `ALL`, and `ALLSELECTED`
- **`CALCULATE(expr, filter1, ...)`:** Modifies filter context before evaluating `expr` — the single most important DAX function.
- **`PAR 30+ Balance`** uses `FILTER('fact_loans', 'fact_loans'[days_past_due] >= 30 && 'fact_loans'[is_paid_off] = 0)` to evaluate a compound condition row-by-row.
- **`ALLSELECTED` (`Portfolio Share %`):** Removes the visual axis filter (e.g., individual product row) *while keeping* external slicers (e.g., Region = "West"), so shares always sum to 100% of what the executive selected!

## 3. Time Intelligence (`SAMEPERIODLASTYEAR`, `PREVIOUSMONTH`, `TOTALYTD`, `DATESINPERIOD`)
- Requires a **contiguous `dim_date` table** marked as a Date Table (`dataCategory: Time`, `isKey` on `full_date`).
- **RiskLens Code:** Folder `06 Time Intelligence` in `DAX_Measures_Library.dax` (`Portfolio YoY Growth %`, `Portfolio MoM Growth %`, `Portfolio YTD`, `ECL Rolling 3M`).
- **Common Mistake:** Using `fact_loans[origination_date]` directly instead of `dim_date[full_date]` — gaps break `SAMEPERIODLASTYEAR`!

## 4. What-If Parameters & Stress Testing
- Four disconnected `GENERATESERIES` tables (`Param_PD_Multiplier`, `Param_LGD_Delta`, `Param_Rate_Shock_bps`, `Param_Recovery_Multiplier`) capture user slider selections via `SELECTEDVALUE(...)`.
- `Stressed ECL` iterates over active loans using `SUMX(FILTER(...))`, applying **IFRS 9 ECL = PD × LGD × EAD** dynamically on the fly!

## 5. Field Parameters (`NAMEOF`)
- `Metric_Selector` lets executives switch charts between *Outstanding Balance*, *ECL*, *Risk-Adjusted Profit*, *Interest Income*, and *Default Rate %* with one click!

## 6. Power Query M Language
- All 16 tables read dynamically from one parameter (`DataFolderPath`) using `Csv.Document(File.Contents(DataFolderPath & "/table.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.None])`, promoting headers and enforcing strict column types before hitting VertiPaq.

## 7. Row-Level Security (RLS)
- `Regional_Manager_Southeast`: `dim_branch[region] = "Southeast"` — automatically cascades down our 1:* star schema to filter **every** loan, application, repayment, transaction, and fraud alert!
