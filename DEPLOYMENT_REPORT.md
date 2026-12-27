# RiskLens — Deployment Report

| Target | Status | Details |
|---|---|---|
| **GitHub Repository** | **PASS (LIVE)** | https://github.com/Codewizard1312/RiskLens |
| **GitHub Actions CI** | **PASS (GREEN)** | Runs `52075289442` & `52075340544` succeeded (`ubuntu-latest`) |
| **GitHub Pages Portfolio Showcase (Free Fallback B)** | **PASS (DEPLOYED)** | https://codewizard1312.github.io/RiskLens/ (HTTPS enforced; explicitly labeled non-interactive static showcase, not Power BI Service) |
| **Native Power BI Service Publishing** | **BLOCKED** | Requires user Power BI account login/licensing + normal Windows desktop session (`PBIDesktop.exe` fails inside sandbox with `0xE0434352`) |
| **Native `RiskLens_Final.pbix` Export** | **BLOCKED** | Depends on interactive Power BI Desktop Save As |
| **PostgreSQL 18 Live Cloud/Local Load** | **BLOCKED (Auth Required)** | Local PG 18 running on `127.0.0.1:5432`; requires `PGPASSWORD` env var (never guessed) |
