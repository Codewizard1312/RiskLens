# RiskLens — One-Page Technical Concept Cheat Sheet

| Domain | Concept | One-Line Recall |
|---|---|---|
| **Data Model** | Star Schema | 1 fact center + 1:* single-direction dims → fast VertiPaq, zero ambiguity |
| **SQL** | CTE vs Subquery | Readable named steps inside 1 query |
| **SQL** | `LAG()` / `LEAD()` | Previous/next row value without self-join |
| **SQL** | Partial Index | `WHERE is_fraud = 1` shrinks rare-event index >90% |
| **DAX** | Row vs Filter Context | `SUMX`/`FILTER` = row-by-row; `CALCULATE`/slicers = slice of table |
| **DAX** | `ALL` vs `ALLSELECTED` | `ALL` ignores everything; `ALLSELECTED` respects outer slicers |
| **DAX** | Field Parameter | `NAMEOF()` lets users dynamically switch chart metrics |
| **DAX** | What-If Parameter | `GENERATESERIES()` + `SELECTEDVALUE()` for live scenario math |
| **Stats** | Welch t-test + Cohen's d | Compare means without equal variance + measure *practical* size |
| **Stats** | Wilson 95% CI | Safe proportion interval for rare rates (`1.73%` fraud) |
| **ML** | Chronological Split | Train 2023–24 → Test 2025 (prevents future leakage!) |
| **ML** | PR-AUC | Gold-standard metric for rare fraud (`0.8864` vs `0.0176` baseline) |
| **ML** | Platt Calibration | Fixes weighted-model probability bias (`Brier: 0.1824 → 0.0483`) |
| **ML** | Exact TreeSHAP | `pred_contribs=True` explains *why* each loan got its risk score |
| **Banking** | IFRS 9 ECL | `PD × LGD × EAD` (Probability × Severity × Exposure) |
| **Banking** | NPL vs PAR 30+ | NPL = 90+ DPD or Default; PAR 30+ = 30+ DPD active exposure |
| **Ethics** | Disparate Impact | Lowest/highest flag rate `< 0.80` flags fairness review (ECOA/Reg B) |
