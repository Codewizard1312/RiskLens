# RiskLens — Power BI Runtime Validation Report

- **Status:** `BLOCKED` inside automated sandbox environment.
- **Evidence:** Invoked `Start-Process PBIDesktop.exe -ArgumentList "dashboards\powerbi\RiskLens.pbip"` (no pre-existing PBIDesktop process running; PID `26572`). Process terminated immediately with exit code **`-532462766` (`0xE0434352`, unhandled .NET CLR exception)** prior to opening `msmdsrv.exe` or creating a trace log.
- **Alternative Attempted:** Checked `WindowStation` (`WinSta0`), `Desktop` (`Default`), and `UIAutomationClient` assembly (available). Verified trace directory timestamps (`12/27/2026 12:51 PM` shows normal user launches outside sandbox succeed).
- **Conclusion:** Structural PBIR/TMDL/DAX/M validation passed `100%` (`12/12 pytest`, `7/7` validator). Live Desktop refresh, conditional formatting rendering, interactive slicer tests, drill-through, tooltip hover, and `.pbix` Save As must be executed in the user's normal Windows desktop session per [`POWERBI_MANUAL_STEPS.md`](POWERBI_MANUAL_STEPS.md).
