# RiskLens — Free Publishing & Portfolio Sharing Guide

Because **Power BI Service Pro** requires a paid license for public workspace sharing (unless using a free trial or Microsoft 365 E5/school tenant), here are the **100% free** sharing options:

## Option 1: GitHub Portfolio Repository (Recommended Core)
1. Push the full repo (keep `data/processed/*.sqlite` gitignored; note `fact_transactions.csv` is 33.5 MB & `fact_repayments.csv` is 29.1 MB — both under GitHub's 100 MB file limit!).
2. Commit `dashboards/powerbi/RiskLens.pbip` (plus compiled `.pbix` if < 100 MB), `dashboards/excel/RiskLens_Executive_Workbook.xlsx`, `dashboards/tableau/RiskLens_Overview.twb`, and PNG visuals in `screenshots/`.
3. Pin the repository on your GitHub profile and link it in your LinkedIn Featured section.

## Option 2: Power BI Free / Publish to Web (Check Tenant Settings)
- With a **free Power BI school/work account** (`@college.edu`), sign in inside Power BI Desktop → **Publish** to *My Workspace*.
- If your tenant admin allows **Publish to web (public)**, generate an embed link — **only ever do this with synthetic/public data** (never private company data!).

## Option 3: Tableau Public (100% Free Interactive Sharing)
- Open `dashboards/tableau/RiskLens_Overview.twb` in Tableau Public Desktop, build/format visuals, create an **Extract**, and **Save to Tableau Public** for a live shareable recruiter URL.

## Option 4: 90-Second Demo Video (Highest Recruiter Conversion!)
- Record your screen using **Windows Game Bar (`Win + G`)** or **OBS Studio** while clicking through all 8 Power BI pages, toggling the `Metric_Selector` Field Parameter, right-clicking a borrower to Drill-Through to `Borrower 360`, and dragging the Stress-Test What-If sliders!
- Upload unlisted to YouTube/Loom/LinkedIn and embed a thumbnail GIF/link at the top of `README.md`.
