# RiskLens — Complete Setup Instructions

## Prerequisites (Free Tools)
- Python 3.11+ (verified on Python 3.14.6)
- Microsoft Power BI Desktop v2.150+ (verified installed: v2.154.1260.0)
- Optional: PostgreSQL 16/18 (verified installed at `C:\Program Files\PostgreSQL\18\bin\psql.exe`)
- Optional: Microsoft Excel & Tableau Desktop/Public

## Step 1: Reproduce Data, SQL, Stats, ML, BI & Charts
From the repository root:
```powershell
python scripts/10_run_full_pipeline.py
```
Or run individual phases (`01` through `09`). Run automated tests with:
```powershell
pytest tests/test_risklens_pipeline.py -v
```

## Step 2: Open the Native Power BI Project (Primary Deliverable)
1. Double-click `dashboards/powerbi/RiskLens.pbip` (or open via **Power BI Desktop → File → Open report**).
2. Confirm `DataFolderPath` parameter under **Transform Data → Manage Parameters** points to your local `RiskLens/data/processed` path.
3. Click **Refresh** to import all 16 CSV tables into VertiPaq (~15 seconds on 8 GB RAM).
4. Review the 8 dashboard pages + `Borrower 360` Drill-Through + `Tooltip - Risk Snapshot`.
5. Configure final desktop polish (see `learning/DASHBOARD_BUILD_GUIDE.md` for click-by-click steps: drill-through field binding, tooltip page toggle, navigation buttons/bookmarks, conditional formatting).
6. Save a compiled copy as `dashboards/powerbi/RiskLens.pbix` and capture live desktop screenshots into `screenshots/`.

## Step 3: Load into PostgreSQL 18 (Optional Enterprise Warehouse)
```powershell
$env:PATH += ";C:\Program Files\PostgreSQL\18\bin"
createdb -U postgres risklens_db
psql -U postgres -d risklens_db -f sql/01_schema_postgresql.sql
psql -U postgres -d risklens_db -f sql/02_load_data_postgresql.sql
psql -U postgres -d risklens_db -f sql/03_views_and_procedures.sql
psql -U postgres -d risklens_db -f sql/05_data_quality_tests.sql
```
*(Note: In PostgreSQL, replace SQLite's 2-arg `MIN(a,b)` / `MAX(a,b)` in `Q31` with `LEAST(a,b)` / `GREATEST(a,b)` — already used natively in `fn_run_stress_test`!)*
