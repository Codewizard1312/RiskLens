"""
RiskLens - Phase 5B: Native Excel (.xlsx) & Tableau (.twb) Deliverable Generator
Uses stdlib zipfile + OOXML XML (zero openpyxl dependency!) to build:
  1. dashboards/excel/RiskLens_Executive_Workbook.xlsx (6 sheets, real formulas,
     live Stress-Test What-If Simulator, navy/teal/gold enterprise styling)
  2. dashboards/tableau/RiskLens_Overview.twb (valid XML workbook with FIXED/INCLUDE/EXCLUDE LODs)
"""
from __future__ import annotations
import json
import zipfile
from pathlib import Path
from xml.sax.saxutils import escape
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
PROC = ROOT / "data" / "processed"
REF = ROOT / "data" / "reference"
METRICS = ROOT / "reports" / "metrics"
XL_OUT = ROOT / "dashboards" / "excel" / "RiskLens_Executive_Workbook.xlsx"
TWB_OUT = ROOT / "dashboards" / "tableau" / "RiskLens_Overview.twb"
XL_OUT.parent.mkdir(parents=True, exist_ok=True)
TWB_OUT.parent.mkdir(parents=True, exist_ok=True)

def col_letter(idx: int) -> str:
    s = ""
    while idx > 0:
        idx, rem = divmod(idx - 1, 26)
        s = chr(65 + rem) + s
    return s

def make_sheet_xml(rows: list[list[tuple]], col_widths: list[int], freeze_row: int = 0) -> str:
    # Tuple format: (val, style_idx, is_formula)
    parts = [
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>',
        '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">',
    ]
    if freeze_row > 0:
        parts.append(f'<sheetViews><sheetView workbookViewId="0"><pane ySplit="{freeze_row}" topLeftCell="A{freeze_row+1}" activePane="bottomLeft" state="frozen"/></sheetView></sheetViews>')
    if col_widths:
        parts.append('<cols>' + ''.join(f'<col min="{i+1}" max="{i+1}" width="{w}" customWidth="1"/>' for i, w in enumerate(col_widths)) + '</cols>')
    parts.append('<sheetData>')
    for r_idx, row in enumerate(rows, start=1):
        parts.append(f'<row r="{r_idx}">')
        for c_idx, cell in enumerate(row, start=1):
            val, sty = cell[0], cell[1]
            is_f = cell[2] if len(cell) > 2 else False
            ref = f"{col_letter(c_idx)}{r_idx}"
            if val is None or val == "":
                parts.append(f'<c r="{ref}" s="{sty}"/>')
            elif is_f:
                f_str = str(val).lstrip("=")
                parts.append(f'<c r="{ref}" s="{sty}"><f>{escape(f_str)}</f></c>')
            elif isinstance(val, (int, float)) and not isinstance(val, bool):
                parts.append(f'<c r="{ref}" s="{sty}"><v>{val}</v></c>')
            else:
                parts.append(f'<c r="{ref}" s="{sty}" t="inlineStr"><is><t>{escape(str(val))}</t></is></c>')
        parts.append('</row>')
    parts.append('</sheetData></worksheet>')
    return "\n".join(parts)

STYLES_XML = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<styleSheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">
  <numFmts count="4">
    <numFmt numFmtId="164" formatCode="$#,##0;($#,##0);$0"/>
    <numFmt numFmtId="165" formatCode="0.00%"/>
    <numFmt numFmtId="166" formatCode="#,##0"/>
    <numFmt numFmtId="167" formatCode="0.0000"/>
  </numFmts>
  <fonts count="5">
    <font><sz val="10"/><name val="Segoe UI"/><color rgb="FF1E293B"/></font>
    <font><b/><sz val="10"/><name val="Segoe UI"/><color rgb="FFFFFFFF"/></font>
    <font><b/><sz val="15"/><name val="Segoe UI"/><color rgb="FFFFFFFF"/></font>
    <font><b/><sz val="10"/><name val="Segoe UI"/><color rgb="FF0B1F3A"/></font>
    <font><b/><sz val="10"/><name val="Segoe UI"/><color rgb="FF0F766E"/></font>
  </fonts>
  <fills count="6">
    <fill><patternFill patternType="none"/></fill>
    <fill><patternFill patternType="gray125"/></fill>
    <fill><patternFill patternType="solid"><fgColor rgb="FF0B1F3A"/></patternFill></fill>
    <fill><patternFill patternType="solid"><fgColor rgb="FF008080"/></patternFill></fill>
    <fill><patternFill patternType="solid"><fgColor rgb="FFF1F5F9"/></patternFill></fill>
    <fill><patternFill patternType="solid"><fgColor rgb="FFFEF3C7"/></patternFill></fill>
  </fills>
  <borders count="2">
    <border><left/><right/><top/><bottom/><diagonal/></border>
    <border><left style="thin"><color rgb="FFCBD5E1"/></left><right style="thin"><color rgb="FFCBD5E1"/></right><top style="thin"><color rgb="FFCBD5E1"/></top><bottom style="thin"><color rgb="FFCBD5E1"/></bottom></border>
  </borders>
  <cellStyleXfs count="1"><xf numFmtId="0" fontId="0" fillId="0" borderId="0"/></cellStyleXfs>
  <cellXfs count="12">
    <xf numFmtId="0" fontId="0" fillId="0" borderId="0"/>
    <xf numFmtId="0" fontId="2" fillId="2" borderId="0" applyFont="1" applyFill="1"/>
    <xf numFmtId="0" fontId="1" fillId="3" borderId="1" applyFont="1" applyFill="1" applyBorder="1"/>
    <xf numFmtId="0" fontId="0" fillId="0" borderId="1" applyBorder="1"/>
    <xf numFmtId="164" fontId="0" fillId="0" borderId="1" applyNumberFormat="1" applyBorder="1"/>
    <xf numFmtId="165" fontId="0" fillId="0" borderId="1" applyNumberFormat="1" applyBorder="1"/>
    <xf numFmtId="166" fontId="0" fillId="0" borderId="1" applyNumberFormat="1" applyBorder="1"/>
    <xf numFmtId="167" fontId="0" fillId="0" borderId="1" applyNumberFormat="1" applyBorder="1"/>
    <xf numFmtId="0" fontId="3" fillId="4" borderId="1" applyFont="1" applyFill="1" applyBorder="1"/>
    <xf numFmtId="164" fontId="3" fillId="4" borderId="1" applyNumberFormat="1" applyFont="1" applyFill="1" applyBorder="1"/>
    <xf numFmtId="165" fontId="4" fillId="4" borderId="1" applyNumberFormat="1" applyFont="1" applyFill="1" applyBorder="1"/>
    <xf numFmtId="0" fontId="3" fillId="5" borderId="1" applyFont="1" applyFill="1" applyBorder="1"/>
  </cellXfs>
</styleSheet>"""

def build_excel() -> None:
    bench = json.loads((METRICS / "executive_kpi_benchmark.json").read_text(encoding="utf-8"))
    sql_res = json.loads((METRICS / "sql_query_results.json").read_text(encoding="utf-8"))
    ml_df = pd.read_csv(PROC / "fact_model_metrics.csv")
    dd_df = pd.read_csv(REF / "data_dictionary.csv")

    # Sheet 1: Executive Summary
    s1 = [
        [("RiskLens — Executive Banking, Credit Risk & Fraud Intelligence", 1), ("", 1), ("", 1), ("", 1)],
        [("Data Origin: SYNTHETIC_BENCHMARK_V1 (seed=42) | Window: 2023-2025 | Verified vs SQLite", 8), ("", 8), ("", 8), ("", 8)],
        [],
        [("KPI Metric", 2), ("Verified Value", 2), ("Unit / Basis", 2), ("Source / Formula", 2)],
        [("Total Loan Applications", bench["total_apps"], 6), ("Count", 3), ("SQL Q02 / fact_loan_applications", 3)],
        [("Approval Rate", bench["approval_rate_pct"] / 100.0, 5), ("Percent", 3), ("=Approved/Total Applications", 3)],
        [("Total Booked Loans", bench["total_loans"], 6), ("Count", 3), ("SQL Q01 / fact_loans", 3)],
        [("Total Loan Portfolio Value", bench["total_portfolio_value"], 4), ("USD", 3), ("SUM('Product Performance'!D5:D10)", 3)],
        [("Total Outstanding Balance", "=SUM('Product Performance'!E5:E10)", 4, True), ("USD", 3), ("Excel Formula: SUM Product Balance", 3)],
        [("Total Interest Income", bench["total_interest_income"], 4), ("USD", 3), ("SQL Q01 / fact_loans", 3)],
        [("Expected Credit Loss (ECL)", "=SUM('Product Performance'!H5:H10)", 4, True), ("USD", 3), ("Excel Formula: SUM(PD*LGD*EAD)", 3)],
        [("Total Net Credit Loss", bench["total_net_credit_loss"], 4), ("USD", 3), ("Gross Charge-Off - Recoveries", 3)],
        [("Total Risk-Adjusted Profit", "=SUM('Product Performance'!I5:I10)", 4, True), ("USD", 3), ("Excel Formula: SUM Product RAP", 3)],
        [("Loan Default Rate", bench["default_rate_pct"] / 100.0, 5), ("Percent", 3), ("Defaulted / Total Loans", 3)],
        [("NPL Ratio (Balance)", bench["npl_ratio_balance_pct"] / 100.0, 5), ("Percent", 3), ("90+ DPD & Default Balance / Total", 3)],
        [("PAR 30+ Ratio", bench["par_30_plus_pct"] / 100.0, 5), ("Percent", 3), ("30+ DPD Balance / Total", 3)],
        [("Loan Recovery Rate", bench["recovery_rate_pct"] / 100.0, 5), ("Percent", 3), ("Recoveries / Gross Charge-Offs", 3)],
        [("Average Credit Score", bench["avg_credit_score"], 3), ("FICO-like", 3), ("Origination Avg", 3)],
        [("Average DTI Ratio", bench["avg_dti_pct"] / 100.0, 5), ("Percent", 3), ("Debt-to-Income", 3)],
        [("Avg LTV (Collateralized)", bench["avg_ltv_collateralized_pct"] / 100.0, 5), ("Percent", 3), ("Secured Loans Only", 3)],
        [("Total Monitored Transactions", bench["total_tx"], 6), ("Count", 3), ("SQL / fact_transactions", 3)],
        [("Transaction Fraud Rate", bench["tx_fraud_rate_pct"] / 100.0, 5), ("Percent", 3), ("Fraud Tx / Total Tx", 3)],
        [("Confirmed Fraud Losses", bench["confirmed_fraud_loss"], 4), ("USD", 3), ("SQL / fact_fraud_alerts", 3)],
        [("Net Fraud Losses", bench["net_fraud_loss"], 4), ("USD", 3), ("Confirmed - Recovered Fraud", 3)],
    ]

    # Sheet 2: Product Performance
    q6_rows = sql_res["Q06"]["rows"]
    s2 = [
        [("Loan Product Profitability & Risk Scorecard", 1)] + [("", 1)] * 9,
        [("All totals dynamically linked via Excel SUM/DIVIDE formulas", 8)] + [("", 8)] * 9,
        [],
        [("Product Name", 2), ("Category", 2), ("Loans", 2), ("Originated USD", 2), ("Outstanding USD", 2),
         ("Avg APR", 2), ("Default Rate", 2), ("Total ECL USD", 2), ("Risk-Adj Profit", 2), ("RAROC Proxy %", 2)],
    ]
    for i, r in enumerate(q6_rows, start=5):
        s2.append([
            (r["product_name"], 3), (r["product_category"], 3), (r["loan_count"], 6),
            (r["total_originated"], 4), (r["outstanding_balance"], 4),
            (r["avg_apr_pct"] / 100.0, 5), (r["default_rate_pct"] / 100.0, 5),
            (r["total_ecl"], 4), (r["risk_adjusted_profit"], 4),
            (f"=IF(D{i}>0,I{i}/D{i},0)", 5, True),
        ])
    tr = 5 + len(q6_rows)
    s2.append([
        ("TOTAL / WEIGHTED", 8), ("All Products", 8), (f"=SUM(C5:C{tr-1})", 8, True),
        (f"=SUM(D5:D{tr-1})", 9, True), (f"=SUM(E5:E{tr-1})", 9, True),
        ("", 8), ("", 8), (f"=SUM(H5:H{tr-1})", 9, True),
        (f"=SUM(I5:I{tr-1})", 9, True), (f"=IF(D{tr}>0,I{tr}/D{tr},0)", 10, True),
    ])

    # Sheet 3: Vintage Cohorts
    q8 = sql_res["Q08"]["rows"]
    s3 = [
        [("Loan Vintage & Cohort Default Analysis (2023 Q1 - 2025 Q4)", 1)] + [("", 1)] * 7,
        [],
        [("Year", 2), ("Quarter", 2), ("Loans", 2), ("Originated USD", 2), ("Avg MOB", 2),
         ("Cum Default %", 2), ("Ever 30+ %", 2), ("Net Loss USD", 2)],
    ]
    for r in q8:
        s3.append([
            (r["vintage_year"], 6), (r["vintage_quarter"], 3), (r["originated_loans"], 6),
            (r["originated_volume"], 4), (r["avg_mob"], 3),
            (r["cumulative_default_rate_pct"] / 100.0, 5), (r["ever_30_plus_pct"] / 100.0, 5),
            (r["net_credit_loss"], 4),
        ])

    # Sheet 4: Stress Test Simulator (LIVE interactive yellow cells!)
    s4 = [
        [("Interactive Macroeconomic Stress-Test Simulator", 1), ("", 1), ("", 1), ("", 1)],
        [("Edit YELLOW input cells below to stress-test portfolio ECL & Profit dynamically!", 8), ("", 8), ("", 8), ("", 8)],
        [],
        [("Stress Parameter (Editable Input)", 2), ("Input Value", 2), ("Guidance", 2), ("Notes", 2)],
        [("PD Multiplier (e.g. 2.15 = Severe)", 1.35, 11), ("0.50 to 2.50", 3), ("Mild Recession default: 1.35x", 3)],
        [("LGD Additive Delta (decimal)", 0.06, 11), ("-0.15 to +0.25", 3), ("0.06 = +6 percentage points", 3)],
        [("Recovery Multiplier", 0.85, 11), ("0.50 to 1.40", 3), ("0.85 = 15% weaker recovery", 3)],
        [("Interest Rate Shock (bps)", 50, 11), ("-100 to +350", 3), ("+50 bps = +0.50%", 3)],
        [],
        [("Portfolio Baseline & Stressed Output", 2), ("Value (Formula)", 2), ("Unit", 2), ("Formula Logic", 2)],
        [("Active Exposure at Default (EAD)", bench["total_ead"], 4), ("USD", 3), ("Baseline active book", 3)],
        [("Average Baseline PD", bench["avg_pd_pct"] / 100.0, 5), ("Percent", 3), ("SQL Q01 mean PD", 3)],
        [("Average Baseline LGD", bench["avg_lgd_pct"] / 100.0, 5), ("Percent", 3), ("SQL Q01 mean LGD", 3)],
        [("Baseline Expected Credit Loss (ECL)", bench["total_ecl"], 4), ("USD", 3), ("Baseline portfolio ECL", 3)],
        [("Stressed PD (capped 99%)", "=MIN(0.99,B12*B5)", 5, True), ("Percent", 3), ("MIN(0.99, BasePD * Mult)", 3)],
        [("Stressed LGD (clamped 5-98%)", "=MIN(0.98,MAX(0.05,1-(1-B13)*B7+B6))", 5, True), ("Percent", 3), ("1-(1-BaseLGD)*RecMult+Delta", 3)],
        [("Stressed Portfolio ECL", "=B15*B16*B11", 9, True), ("USD", 3), ("StressedPD * StressedLGD * EAD", 3)],
        [("Incremental ECL Impact (vs Base)", "=B17-B14", 9, True), ("USD", 3), ("Stressed - Baseline ECL", 3)],
        [("ECL Uplift %", "=IF(B14>0,B18/B14,0)", 10, True), ("Percent", 3), ("Delta / Baseline ECL", 3)],
        [("Annualized Rate Shock NII Delta", "=B11*(B8/10000)", 9, True), ("USD", 3), ("EAD * (bps / 10000)", 3)],
        [("Stressed Risk-Adjusted Profit", f"={bench['total_risk_adjusted_profit']}+B20-B18", 9, True), ("USD", 3), ("Base RAP + NII - ECL Delta", 3)],
    ]

    # Sheet 5: ML Model Evaluation Summary
    s5 = [
        [("Machine Learning Model Evaluation (2025 Chronological Holdout)", 1)] + [("", 1)] * 10,
        [],
        [("Task", 2), ("Model", 2), ("Precision", 2), ("Recall", 2), ("F1", 2), ("ROC-AUC", 2),
         ("PR-AUC", 2), ("Brier", 2), ("TP", 2), ("FP", 2), ("FN", 2)],
    ]
    for _, r in ml_df.iterrows():
        s5.append([
            (r["task_type"], 3), (r["model_name"], 3),
            (float(r["precision_val"]), 7), (float(r["recall_val"]), 7), (float(r["f1_val"]), 7),
            (float(r["roc_auc"]), 7), (float(r["pr_auc"]), 7), (float(r["brier_score"]), 7),
            (int(r["tp"]), 6), (int(r["fp"]), 6), (int(r["fn"]), 6),
        ])

    # Sheet 6: Data Dictionary
    s6 = [
        [("RiskLens Data Dictionary", 1)] + [("", 1)] * 6,
        [],
        [("Table", 2), ("Column", 2), ("Type", 2), ("Role", 2), ("Nulls", 2), ("Distinct", 2), ("Sample", 2)],
    ]
    for _, r in dd_df.iterrows():
        s6.append([
            (r["table_name"], 3), (r["column_name"], 3), (r["data_type"], 3),
            (r["column_role"], 3), (int(r["null_count"]), 6), (int(r["distinct_count"]), 6),
            (str(r["sample_value"])[:40], 3),
        ])

    sheets = [
        ("Executive Summary", s1, [34, 20, 14, 38], 4),
        ("Product Performance", s2, [22, 13, 10, 16, 16, 10, 12, 15, 16, 14], 4),
        ("Vintage Cohorts", s3, [8, 12, 10, 16, 10, 14, 14, 16], 3),
        ("Stress Test Simulator", s4, [36, 20, 18, 34], 4),
        ("ML Model Summary", s5, [16, 28, 11, 11, 10, 11, 11, 10, 10, 10, 10], 3),
        ("Data Dictionary", s6, [26, 24, 12, 16, 8, 10, 30], 3),
    ]

    with zipfile.ZipFile(XL_OUT, "w", zipfile.ZIP_DEFLATED) as zf:
        ct_overrides = "".join(
            f'<Override PartName="/xl/worksheets/sheet{i}.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>'
            for i in range(1, len(sheets) + 1)
        )
        zf.writestr("[Content_Types].xml",
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
            '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
            '<Default Extension="xml" ContentType="application/xml"/>'
            '<Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>'
            '<Override PartName="/xl/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.styles+xml"/>'
            f'{ct_overrides}</Types>'
        )
        zf.writestr("_rels/.rels",
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
            '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/>'
            '</Relationships>'
        )
        wb_sheets = "".join(f'<sheet name="{escape(n)}" sheetId="{i}" r:id="rId{i}"/>' for i, (n, _, _, _) in enumerate(sheets, 1))
        zf.writestr("xl/workbook.xml",
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">'
            f'<sheets>{wb_sheets}</sheets></workbook>'
        )
        wb_rels = "".join(
            f'<Relationship Id="rId{i}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet{i}.xml"/>'
            for i in range(1, len(sheets) + 1)
        ) + f'<Relationship Id="rId{len(sheets)+1}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>'
        zf.writestr("xl/_rels/workbook.xml.rels",
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            f'<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">{wb_rels}</Relationships>'
        )
        zf.writestr("xl/styles.xml", STYLES_XML)
        for i, (_, rows, widths, frz) in enumerate(sheets, 1):
            zf.writestr(f"xl/worksheets/sheet{i}.xml", make_sheet_xml(rows, widths, frz))
    print(f"Native Excel workbook written: {XL_OUT} ({XL_OUT.stat().st_size/1024:.1f} KB, 6 sheets)")

def build_tableau() -> None:
    pdir = str(PROC).replace("\\", "/")
    twb = f"""<?xml version='1.0' encoding='utf-8' ?>
<workbook original-version='18.1' source-build='2026.2.0' source-platform='win' version='18.1' xmlns:user='http://www.tableausoftware.com/xml/user'>
  <preferences><preference name='ui.encoding.shelf.height' value='24'/></preferences>
  <datasources>
    <datasource caption='RiskLens_Fact_Loans' inline='true' name='federated.risklens_loans' version='18.1'>
      <connection class='federated'>
        <named-connections>
          <named-connection caption='data_processed' name='textscan.risklens'>
            <connection class='textscan' directory='{escape(pdir)}' filename='fact_loans.csv' password='' server=''/>
          </named-connection>
        </named-connections>
        <relation connection='textscan.risklens' name='fact_loans.csv' table='[fact_loans#csv]' type='table'/>
      </connection>
      <column caption='Default Rate %' datatype='real' name='[Calc_Default_Rate]' role='measure' type='quantitative'>
        <calculation class='tableau' formula='SUM([is_default]) / COUNT([loan_id])'/>
      </column>
      <column caption='NPL Ratio (Balance)' datatype='real' name='[Calc_NPL_Ratio]' role='measure' type='quantitative'>
        <calculation class='tableau' formula='SUM(IF [is_npl]=1 THEN [outstanding_balance] ELSE 0 END) / SUM([outstanding_balance])'/>
      </column>
      <column caption='FIXED Product Total ECL' datatype='real' name='[LOD_FIXED_Product_ECL]' role='measure' type='quantitative'>
        <calculation class='tableau' formula='{{FIXED [product_id] : SUM([expected_credit_loss])}}'/>
      </column>
      <column caption='INCLUDE Customer Avg PD' datatype='real' name='[LOD_INCLUDE_Cust_PD]' role='measure' type='quantitative'>
        <calculation class='tableau' formula='{{INCLUDE [customer_id] : AVG([pd_estimate])}}'/>
      </column>
      <column caption='EXCLUDE Branch Exposure Share' datatype='real' name='[LOD_EXCLUDE_Branch_Share]' role='measure' type='quantitative'>
        <calculation class='tableau' formula='SUM([outstanding_balance]) / SUM({{EXCLUDE [branch_id] : SUM([outstanding_balance])}})'/>
      </column>
      <column caption='Recovery Rate %' datatype='real' name='[Calc_Recovery_Rate]' role='measure' type='quantitative'>
        <calculation class='tableau' formula='SUM([recovery_amount]) / NULLIF(SUM([gross_charge_off]), 0)'/>
      </column>
    </datasource>
  </datasources>
  <worksheets>
    <worksheet name='Portfolio Overview'>
      <table>
        <view>
          <datasources><datasource caption='RiskLens_Fact_Loans' name='federated.risklens_loans'/></datasources>
          <aggregation value='true'/>
        </view>
        <style/>
        <panes><pane selection-relaxation-option='selection-relaxation-allow'><view><breakdown value='auto'/></view><mark class='Automatic'/></pane></panes>
        <rows>[federated.risklens_loans].[sum:outstanding_balance:qk]</rows>
        <cols>[federated.risklens_loans].[none:risk_tier:nk]</cols>
      </table>
    </worksheet>
  </worksheets>
  <dashboards>
    <dashboard name='RiskLens Executive Starter'>
      <size maxheight='720' maxwidth='1280' minheight='720' minwidth='1280'/>
    </dashboard>
  </dashboards>
</workbook>
"""
    TWB_OUT.write_text(twb, encoding="utf-8")
    print(f"Native Tableau workbook written: {TWB_OUT} ({TWB_OUT.stat().st_size/1024:.1f} KB)")

def main():
    build_excel()
    build_tableau()

if __name__ == "__main__":
    main()
