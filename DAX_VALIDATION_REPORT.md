# RiskLens — DAX Validation Report

- **Measures Count:** `85` measures in `_Measures.tmdl` (mirrored in `dashboards/powerbi/DAX_Measures_Library.dax`).
- **Static Checks Passed:** Zero duplicate `lineageTag`s, zero circular `sortByColumn` dependencies, zero ambiguous active relationship paths (`31` rels: `30` active, `1` inactive), explicit `ABS(_d)<1` zero-drift guard on `Stressed ECL Delta`, `BLANK()` guard on `Portfolio YoY Growth %` when `Portfolio PY` is blank/0.
- **Independent Python Reconciliation Passed:** Portfolio `$3,826,188,500`, Outstanding `$3,182,822,512`, ECL `$51,862,849`, Default `6.88%`, NPL `7.11%`, Recovery `61.56%`, Total Coll. Eff. `105.62%` (Regular `96.97%`, Recovery Cash `$23.76M`), Fraud `$13,314,277.14 − $3,513,315.93 = $9,800,961.21` (diff `$0.000000`), and all 11 independent/combined Stress-Test scenarios.
- **Limitation:** Direct live Analysis Services (`ADOMD`/`msmdsrv`) DAX execution was **BLOCKED** because `PBIDesktop.exe` could not launch inside the sandbox (`0xE0434352`).
