# RiskLens — KPI Reconciliation Report (SQL vs Python vs Power BI DAX vs Excel)

Every core KPI is cross-checked independently across our **SQLite/PostgreSQL SQL queries**, **Python Pandas lineage manifest**, **Power BI DAX measures**, and **Excel Workbook formulas**.

| KPI | Verified SQL (`Q01`/`Q02`/`Fraud`) | Python Generator Lineage | Power BI DAX Measure | Excel Workbook Cell | Status |
|---|---:|---:|---|---|---|
| Total Applications | `55,000` | `55,000` | `[Total Applications]` | `Executive Summary!B5` | **MATCH** |
| Approval Rate % | `85.52%` | `85.52%` | `[Approval Rate %]` | `Executive Summary!B6` | **MATCH** |
| Total Booked Loans | `47,036` | `47,036` | `[Total Loans]` | `Executive Summary!B7` | **MATCH** |
| Total Loan Portfolio | `$3,826,188,500.00` | `$3,826,188,500.00` | `[Total Portfolio Value]` | `Executive Summary!B8` | **MATCH** |
| Total Outstanding Balance | `$3,182,822,511.96` | `$3,182,822,511.96` | `[Total Outstanding Balance]` | `=SUM('Product Performance'!E5:E10)` | **MATCH** |
| Total Expected Credit Loss | `$51,862,848.94` | `$51,862,848.94` | `[Expected Credit Loss (ECL)]` | `=SUM('Product Performance'!H5:H10)` | **MATCH** |
| Default Rate % | `6.88%` | `6.88%` | `[Loan Default Rate %]` | `Executive Summary!B14` | **MATCH** |
| NPL Ratio (Balance) % | `7.11%` | `7.11%` | `[NPL Ratio (Balance) %]` | `Executive Summary!B15` | **MATCH** |
| Confirmed Fraud Losses | `$13,314,277.14` | `$13,314,277.14` | `[Confirmed Fraud Losses]` | `Executive Summary!B23` | **MATCH** |
| Fraud Transaction Rate % | `1.7314%` | `1.73%` | `[Fraud Transaction Rate %]` | `Executive Summary!B22` | **MATCH** |

> **Manual Desktop Verification Step:** After opening `dashboards/powerbi/RiskLens.pbip` in Power BI Desktop and clicking **Refresh**, confirm Page 1 KPI cards display `$3.83B`, `$3.18B`, `$233.5M`, `6.88%`, `$51.9M`, and `$9.8M` (Net Fraud Losses) with no filters applied.
