# RiskLens — Autonomous Repair Playbook

1. **Always check `automation/repair_memory.json` and `automation/error_history.jsonl` before editing.**
2. **Never repeat a failed strategy** (e.g., `objects.labels` on classic `card`, `ColumnY/LineY` on combo charts, `layoutOptimization: 0` integer, DAX calculated columns referencing a `sortByColumn` target).
3. **Never downgrade Desktop-upgraded PBIR/TMDL schemas** (`report/3.3.0`, `visualContainer/2.9.0`, `pagesMetadata/1.1.0`, `page/2.1.0`).
4. **Loop:** Detect → Log → Check Memory → Backup → Minimal Targeted Patch → `run_final_validation.py` → `pytest` → Desktop Open/Verify → Record Evidence.
