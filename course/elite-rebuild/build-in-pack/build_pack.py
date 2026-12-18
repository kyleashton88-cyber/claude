#!/usr/bin/env python3
"""Build the Grid Bot Elite downloadable workbook.

Educational content only, not financial advice. Every prefilled number is an
EXAMPLE. Formulas guard divides by zero and blank inputs. Run this file to
rewrite Grid_Bot_Elite_Build_In_Pack.xlsx next to this script.
"""

from __future__ import annotations

from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from openpyxl.workbook.properties import CalcProperties
from openpyxl.worksheet.datavalidation import DataValidation

HERE = Path(__file__).resolve().parent
OUT = HERE / "Grid_Bot_Elite_Build_In_Pack.xlsx"

NAVY = "050A12"
TEAL = "14E0C8"
WHITE = "FFFFFF"
MUTED = "A0C4BE"
INK = "050A12"
INPUT_BG = "FFFFFF"
CALC_BG = "07141E"
BAND = "0E2428"
DISCLAIMER = "Educational content only, not financial advice."

thin = Border(
    left=Side(style="thin", color=TEAL),
    right=Side(style="thin", color=TEAL),
    top=Side(style="thin", color=TEAL),
    bottom=Side(style="thin", color=TEAL),
)
fill_navy = PatternFill("solid", fgColor=NAVY)
fill_calc = PatternFill("solid", fgColor=CALC_BG)
fill_input = PatternFill("solid", fgColor=INPUT_BG)
fill_head = PatternFill("solid", fgColor=TEAL)
fill_band = PatternFill("solid", fgColor=BAND)
font_title = Font(name="Calibri", size=18, bold=True, color=TEAL)
font_white = Font(name="Calibri", size=12, color=WHITE)
font_white_bold = Font(name="Calibri", size=12, bold=True, color=WHITE)
font_muted = Font(name="Calibri", size=11, italic=True, color=MUTED)
font_head = Font(name="Calibri", size=12, bold=True, color=NAVY)
font_input = Font(name="Calibri", size=12, bold=True, color=INK)
font_calc = Font(name="Calibri", size=12, bold=True, color=TEAL)
font_label = Font(name="Calibri", size=12, color=WHITE)
center = Alignment(horizontal="center", vertical="center", wrap_text=True)
left_align = Alignment(horizontal="left", vertical="center", wrap_text=True)


def paint(ws, last_col: int, last_row: int) -> None:
    ws.sheet_view.showGridLines = False
    ws.sheet_view.zoomScale = 110
    ws.page_setup.orientation = "landscape"
    ws.page_setup.fitToPage = True
    ws.page_setup.fitToWidth = 1
    ws.page_setup.fitToHeight = 1
    ws.page_setup.paperSize = ws.PAPERSIZE_TABLOID
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    ws.oddFooter.center.text = DISCLAIMER
    ws.oddFooter.center.font = "Calibri"
    ws.oddFooter.center.size = 10
    ws.sheet_properties.tabColor = TEAL
    for row in ws.iter_rows(min_row=1, max_row=last_row, min_col=1, max_col=last_col):
        for cell in row:
            if cell.fill is None or cell.fill.fgColor is None or cell.fill.fgColor.rgb in (None, "00000000"):
                cell.fill = fill_navy
            if cell.font is None or cell.font.color is None:
                cell.font = font_white
            if cell.alignment is None or cell.alignment.wrap_text is not True:
                cell.alignment = left_align


def title(ws, text: str, cols: int) -> None:
    ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=cols)
    cell = ws.cell(1, 1, text)
    cell.font = font_title
    cell.fill = fill_navy
    cell.alignment = left_align
    ws.row_dimensions[1].height = 28
    ws.merge_cells(start_row=2, start_column=1, end_row=2, end_column=cols)
    note = ws.cell(2, 1, DISCLAIMER + "  Prefilled numbers are EXAMPLE figures for study, not a forecast.")
    note.font = font_muted
    note.fill = fill_navy
    ws.row_dimensions[2].height = 22


def section(ws, row: int, text: str, cols: int) -> None:
    ws.merge_cells(start_row=row, start_column=1, end_row=row, end_column=cols)
    cell = ws.cell(row, 1, text)
    cell.font = Font(name="Calibri", size=13, bold=True, color=TEAL)
    cell.fill = fill_band
    for col in range(1, cols + 1):
        ws.cell(row, col).fill = fill_band
        ws.cell(row, col).font = Font(name="Calibri", size=13, bold=True, color=TEAL)


def label(ws, row: int, text: str) -> None:
    cell = ws.cell(row, 1, text)
    cell.font = font_label
    cell.fill = fill_navy
    cell.alignment = left_align


def input_cell(ws, row: int, col: int, value, fmt: str | None = None):
    cell = ws.cell(row, col, value)
    cell.font = font_input
    cell.fill = fill_input
    cell.border = thin
    cell.alignment = center
    if fmt:
        cell.number_format = fmt
    return cell


def calc(ws, row: int, col: int, formula: str, fmt: str | None = None):
    cell = ws.cell(row, col, formula)
    cell.font = font_calc
    cell.fill = fill_calc
    cell.border = thin
    cell.alignment = center
    if fmt:
        cell.number_format = fmt
    return cell


def head(ws, row: int, headers: list[str]) -> None:
    for col, text in enumerate(headers, 1):
        cell = ws.cell(row, col, text)
        cell.font = font_head
        cell.fill = fill_head
        cell.alignment = center
        cell.border = thin
    ws.row_dimensions[row].height = 32
    ws.auto_filter.ref = None


def widths(ws, sizes: list[float]) -> None:
    for index, size in enumerate(sizes, 1):
        ws.column_dimensions[get_column_letter(index)].width = size


def sheet_allocator(wb: Workbook):
    ws = wb.active
    ws.title = "Capital Allocator"
    cols = 7
    title(ws, "Multi-Layer Capital Allocator  ·  Core / Scalp / Opportunity", cols)
    section(ws, 4, "INPUTS  ·  edit the white cells", cols)
    rows = [
        (5, "Total paper capital (EXAMPLE)", 10000, '"$"#,##0.00', "dollars"),
        (6, "Idle buffer share", 0.15, "0.00%", "of total capital, held off the grids"),
        (7, "Core share of deployable", 0.60, "0.00%", "of capital after the idle buffer"),
        (8, "Scalp share of deployable", 0.25, "0.00%", "of capital after the idle buffer"),
        (9, "Opportunity share of deployable", 0.15, "0.00%", "of capital after the idle buffer"),
        (10, "Core share on the primary exchange", 0.70, "0.00%", "rest of Core goes to the secondary exchange"),
        (11, "Scalp share on the primary exchange", 0.50, "0.00%", "rest of Scalp goes to the secondary exchange"),
        (12, "Opportunity share on the primary exchange", 0.40, "0.00%", "rest of Opportunity goes to the secondary exchange"),
    ]
    for row, name, value, fmt, note in rows:
        label(ws, row, name)
        input_cell(ws, row, 3, value, fmt)
        ws.cell(row, 4, note).font = font_muted
        ws.cell(row, 4).fill = fill_navy
    label(ws, 13, "Primary exchange")
    input_cell(ws, 13, 3, "Bybit")
    label(ws, 14, "Secondary exchange")
    input_cell(ws, 14, 3, "Pionex")
    ws["D13"] = "type the venue name"
    ws["D14"] = "type the venue name"
    ws["D13"].font = font_muted
    ws["D14"].font = font_muted

    section(ws, 16, "CALCULATED  ·  teal cells are formulas", cols)
    calc_rows = [
        (17, "Deployable capital", "=C5*(1-C6)", '"$"#,##0.00'),
        (18, "Layer share sum", "=C7+C8+C9", "0.00%"),
        (19, "Share status", '=IF(ABS(C18-1)<0.000001,"OK","SHARES MUST SUM TO 1")', None),
        (20, "Core capital", "=C17*C7", '"$"#,##0.00'),
        (21, "Scalp capital", "=C17*C8", '"$"#,##0.00'),
        (22, "Opportunity capital", "=C17*C9", '"$"#,##0.00'),
        (23, "Idle cash", "=C5*C6", '"$"#,##0.00'),
        (24, "Allocated plus idle", "=C20+C21+C22+C23", '"$"#,##0.00'),
        (25, "Balance status", '=IF(ABS(C24-C5)<0.01,"BALANCED","OUT OF BALANCE")', None),
        (
            26,
            "Range status",
            '=IF(OR(C6<0,C6>1,C7<0,C7>1,C8<0,C8>1,C9<0,C9>1,C10<0,C10>1,C11<0,C11>1,C12<0,C12>1),"SHARE OUT OF RANGE","SHARES IN RANGE")',
            None,
        ),
    ]
    for row, name, formula, fmt in calc_rows:
        label(ws, row, name)
        calc(ws, row, 3, formula, fmt)

    section(ws, 28, "SPLIT ACROSS THE TWO EXCHANGES", cols)
    head(ws, 29, ["Layer", "Primary", "Primary capital", "Secondary", "Secondary capital", "Layer total", "Primary share"])
    layers = [
        (30, "Core", "=$C$13", "=C20*C10", "=$C$14", "=C20*(1-C10)", "=C30+E30", "=C10"),
        (31, "Scalp", "=$C$13", "=C21*C11", "=$C$14", "=C21*(1-C11)", "=C31+E31", "=C11"),
        (32, "Opportunity", "=$C$13", "=C22*C12", "=$C$14", "=C22*(1-C12)", "=C32+E32", "=C12"),
    ]
    for row, name, *formulas in layers:
        ws.cell(row, 1, name).font = font_white_bold
        ws.cell(row, 1).fill = fill_navy
        for col, formula in enumerate(formulas, 2):
            fmt = '"$"#,##0.00' if col in (3, 5, 6) else ("0.00%" if col == 7 else None)
            calc(ws, row, col, formula, fmt)
    label(ws, 33, "Totals")
    calc(ws, 33, 3, "=SUM(C30:C32)", '"$"#,##0.00')
    calc(ws, 33, 5, "=SUM(E30:E32)", '"$"#,##0.00')
    calc(ws, 33, 6, "=SUM(F30:F32)", '"$"#,##0.00')
    ws["A35"] = "Primary book equals the sum of the primary column. Secondary book is the rest. Idle cash is on neither book."
    ws["A35"].font = font_muted
    ws.merge_cells("A35:G35")
    widths(ws, [46, 22, 24, 28, 24, 20, 18])
    ws.row_dimensions[19].height = 22
    ws.row_dimensions[26].height = 22
    dv = DataValidation(type="decimal", operator="between", formula1="0", formula2="1", allow_blank=False)
    dv.error = "Enter a share from 0 to 1"
    dv.errorTitle = "Share"
    dv.add("C6:C12")
    ws.add_data_validation(dv)
    return ws


def sheet_atr(wb: Workbook):
    ws = wb.create_sheet("ATR Spacing")
    cols = 5
    title(ws, "14-Period ATR Spacing and Rebalance Calculator  ·  Arithmetic and Geometric", cols)
    section(ws, 4, "EXAMPLE PRICE PATH  ·  15 closes, 14 true ranges", cols)
    head(ws, 5, ["Period", "High", "Low", "Close", "True range"])
    # A gentle range around 2000. Teaching path, not a market history.
    closes = [2000, 2020, 1985, 2030, 1975, 2010, 1960, 2035, 1990, 2018, 1978, 2022, 1992, 2016, 1995]
    for index, close in enumerate(closes):
        row = 6 + index
        high = close + 36
        low = close - 32
        input_cell(ws, row, 1, index + 1, "0")
        input_cell(ws, row, 2, high, "#,##0.00")
        input_cell(ws, row, 3, low, "#,##0.00")
        input_cell(ws, row, 4, close, "#,##0.00")
        if index == 0:
            calc(ws, row, 5, f"=B{row}-C{row}", "#,##0.00")
        else:
            prev = row - 1
            calc(
                ws,
                row,
                5,
                f"=MAX(B{row}-C{row},ABS(B{row}-D{prev}),ABS(C{row}-D{prev}))",
                "#,##0.00",
            )
    section(ws, 22, "14-PERIOD ATR", cols)
    label(ws, 23, "ATR (average of the 14 true ranges)")
    calc(ws, 23, 3, "=AVERAGE(E7:E20)", "#,##0.00")
    label(ws, 24, "Last close")
    calc(ws, 24, 3, "=D20", "#,##0.00")
    label(ws, 25, "ATR share of the last close")
    calc(ws, 25, 3, '=IF(C24=0,"",C23/C24)', "0.00%")

    section(ws, 27, "SPACING  ·  arithmetic step and geometric ratio", cols)
    inputs = [
        (28, "Upper price", 2100, "#,##0.00"),
        (29, "Lower price", 1900, "#,##0.00"),
        (30, "Line count", 9, "0"),
        (31, "Fee each side (share of price)", 0.0006, "0.00%"),
        (32, "Last price for the rebalance test", 2010, "#,##0.00"),
    ]
    for row, name, value, fmt in inputs:
        label(ws, row, name)
        input_cell(ws, row, 3, value, fmt)
    label(ws, 34, "Gaps (lines minus one)")
    calc(ws, 34, 3, "=MAX(0,C30-1)", "0")
    label(ws, 35, "Arithmetic step")
    calc(ws, 35, 3, '=IF(C34=0,"",(C28-C29)/C34)', "#,##0.00")
    label(ws, 36, "Mid price")
    calc(ws, 36, 3, '=IF(C28+C29=0,"",(C28+C29)/2)', "#,##0.00")
    label(ws, 37, "Arithmetic step share of mid")
    calc(ws, 37, 3, '=IF(OR(C35="",C36="",C36=0),"",C35/C36)', "0.00%")
    label(ws, 38, "Geometric ratio")
    calc(ws, 38, 3, '=IF(OR(C34=0,C29<=0,C28<=0),"",(C28/C29)^(1/C34))', "0.000000")
    label(ws, 39, "Geometric step share")
    calc(ws, 39, 3, '=IF(C38="","",C38-1)', "0.00%")
    label(ws, 40, "Round trip fee share")
    calc(ws, 40, 3, "=2*C31", "0.00%")
    label(ws, 41, "Arithmetic step divided by round trip fee")
    calc(ws, 41, 3, '=IF(OR(C37="",C40=0),"",C37/C40)', "0.00")
    label(ws, 42, "Spacing versus fee")
    calc(ws, 42, 3, '=IF(C41="","",IF(C41>=3,"GAP CLEARS 3X ROUND TRIP FEE","GAP IS TIGHT VERSUS FEE"))')
    label(ws, 44, "Band width")
    calc(ws, 44, 3, "=C28-C29", "#,##0.00")
    label(ws, 45, "Suggested lower")
    calc(ws, 45, 3, "=IF(C32>C28,C32-C44,IF(C32<C29,C32,C29))", "#,##0.00")
    label(ws, 46, "Suggested upper")
    calc(ws, 46, 3, "=IF(C32>C28,C32,IF(C32<C29,C32+C44,C28))", "#,##0.00")
    label(ws, 47, "Rebalance status")
    calc(ws, 47, 3, '=IF(OR(C32>C28,C32<C29),"PRICE IS OUTSIDE THE BAND","PRICE IS INSIDE THE BAND")')
    ws["A49"] = "A tight gap means the round trip fee is large next to the step. Widen the step or use fewer lines. Do not add lines to fix a tight gap."
    ws["A49"].font = font_muted
    ws.merge_cells("A49:E49")
    widths(ws, [52, 16, 18, 16, 22])
    ws.auto_filter.ref = "A5:E20"
    return ws


def sheet_liq(wb: Workbook):
    ws = wb.create_sheet("Liquidation Scale")
    cols = 6
    title(ws, "Liquidation Distance and Scaling Calculator  ·  10000 to 100000 EXAMPLE", cols)
    section(ws, 4, "INPUTS  ·  isolated approximation for study", cols)
    inputs = [
        (5, "Entry price (EXAMPLE)", 2000, "#,##0.00"),
        (6, "Leverage", 3, "0.00"),
        (7, "Maintenance margin share", 0.005, "0.00%"),
        (8, "Extra buffer share of notional", 0.05, "0.00%"),
        (9, "Side (1 long, -1 short)", 1, "0"),
    ]
    for row, name, value, fmt in inputs:
        label(ws, row, name)
        input_cell(ws, row, 3, value, fmt)
    section(ws, 11, "DISTANCE  ·  the venue price and the cash you set aside are different", cols)
    label(ws, 12, "Liquidation price (EXAMPLE approximation)")
    calc(ws, 12, 3, '=IF(OR(C6<=0,C5<=0),"",IF(C9>=0,C5*(1-1/C6+C7),C5*(1+1/C6-C7)))', "#,##0.00")
    label(ws, 13, "Distance share from entry to that price")
    calc(ws, 13, 3, '=IF(OR(C12="",C5=0),"",ABS(C5-C12)/C5)', "0.00%")
    label(ws, 14, "Set-aside share (initial margin minus maintenance plus buffer)")
    calc(ws, 14, 3, '=IF(C6<=0,"",1/C6-C7+C8)', "0.00%")
    label(ws, 15, "Set-aside status")
    calc(ws, 15, 3, '=IF(C14="","",IF(C14<=0,"BUFFER DOES NOT COVER MAINTENANCE","SET ASIDE COVERS MAINTENANCE PLUS BUFFER"))')
    section(ws, 17, "SCALE  ·  distance share stays put, cash scales", cols)
    head(ws, 18, ["Notional", "Initial margin", "Maintenance", "Buffer cash", "Cash set aside", "Distance share"])
    for offset, notional in enumerate((10000, 25000, 50000, 75000, 100000)):
        row = 19 + offset
        input_cell(ws, row, 1, notional, '"$"#,##0')
        calc(ws, row, 2, f'=IF($C$6<=0,"",A{row}/$C$6)', '"$"#,##0.00')
        calc(ws, row, 3, f"=A{row}*$C$7", '"$"#,##0.00')
        calc(ws, row, 4, f"=A{row}*$C$8", '"$"#,##0.00')
        calc(ws, row, 5, f"=B{row}+D{row}", '"$"#,##0.00')
        calc(ws, row, 6, f'=$C$13', "0.00%")
    ws["A25"] = "The distance share is copied from the entry calculation. It does not grow because the notional grows. The cash set aside does."
    ws["A25"].font = font_muted
    ws.merge_cells("A25:F25")
    widths(ws, [62, 20, 18, 18, 20, 18])
    dv = DataValidation(type="list", formula1='"1,-1"', allow_blank=False)
    dv.add("C9")
    ws.add_data_validation(dv)
    return ws


def sheet_risk(wb: Workbook):
    ws = wb.create_sheet("Weekly Risk")
    cols = 6
    title(ws, "Weekly Risk Review and Pair Correlation Exposure Buckets", cols)
    section(ws, 4, "PAIRS  ·  correlation is an input you type, not a measured claim", cols)
    head(ws, 5, ["Pair", "Exchange", "Layer", "Notional", "Correlation input EXAMPLE", "Bucket"])
    pairs = [
        ("Bitcoin spot", "Bybit", "Core", 3000, 1.00),
        ("Ether spot", "Bybit", "Core", 1500, 0.89),
        ("Bitcoin spot", "Pionex", "Scalp", 800, 0.97),
        ("Ether spot", "Pionex", "Scalp", 400, 0.86),
        ("Pair C", "Bybit", "Opportunity", 500, 0.42),
        ("Pair D", "Pionex", "Opportunity", 300, 0.20),
        ("Pair E", "Bybit", "Core", 700, -0.10),
        ("Pair F", "Pionex", "Scalp", 250, 0.55),
        ("Pair G", "Bybit", "Opportunity", 200, 0.15),
        ("Pair H", "Pionex", "Core", 450, 0.78),
    ]
    for index, (pair, exch, layer, notional, corr) in enumerate(pairs):
        row = 6 + index
        input_cell(ws, row, 1, pair)
        input_cell(ws, row, 2, exch)
        input_cell(ws, row, 3, layer)
        input_cell(ws, row, 4, notional, '"$"#,##0.00')
        input_cell(ws, row, 5, corr, "0.00")
        calc(ws, row, 6, f'=IF(E{row}="","",IF(E{row}>=0.8,"SAME",IF(E{row}>=0.5,"RELATED","SEPARATE")))')
    section(ws, 17, "BUCKETS", cols)
    label(ws, 18, "Total notional")
    calc(ws, 18, 3, "=SUM(D6:D15)", '"$"#,##0.00')
    label(ws, 19, "Same-bucket cap (EXAMPLE)")
    input_cell(ws, 19, 3, 5000, '"$"#,##0.00')
    label(ws, 20, "Same-bucket notional")
    calc(ws, 20, 3, '=SUMIF(F6:F15,"SAME",D6:D15)', '"$"#,##0.00')
    label(ws, 21, "Related-bucket notional")
    calc(ws, 21, 3, '=SUMIF(F6:F15,"RELATED",D6:D15)', '"$"#,##0.00')
    label(ws, 22, "Separate-bucket notional")
    calc(ws, 22, 3, '=SUMIF(F6:F15,"SEPARATE",D6:D15)', '"$"#,##0.00')
    label(ws, 23, "Same bucket versus cap")
    calc(ws, 23, 3, '=IF(C20>C19,"OVER CAP","INSIDE CAP")')
    label(ws, 24, "Largest single notional")
    calc(ws, 24, 3, "=MAX(D6:D15)", '"$"#,##0.00')
    label(ws, 25, "Largest line share of the book")
    calc(ws, 25, 3, '=IF(C18=0,"",C24/C18)', "0.00%")
    ws["A27"] = "SAME means the correlation input is 0.80 or higher. RELATED is 0.50 to 0.80. Anything lower, including a negative input, is SEPARATE."
    ws["A27"].font = font_muted
    ws.merge_cells("A27:F27")
    widths(ws, [28, 16, 18, 16, 32, 16])
    ws.auto_filter.ref = "A5:F15"
    dv = DataValidation(type="decimal", operator="between", formula1="-1", formula2="1")
    dv.add("E6:E15")
    ws.add_data_validation(dv)
    return ws


def sheet_month(wb: Workbook):
    ws = wb.create_sheet("Monthly Tracker")
    cols = 11
    title(ws, "Monthly Compounding and Idle-Cash Buffer Tracker", cols)
    section(ws, 4, "INPUTS", cols)
    label(ws, 5, "Idle buffer share")
    input_cell(ws, 5, 3, 0.15, "0.00%")
    label(ws, 6, "Month 1 starting capital (EXAMPLE)")
    input_cell(ws, 6, 3, 10000, '"$"#,##0.00')
    section(ws, 8, "TWELVE MONTHS  ·  a negative realised result is allowed", cols)
    head(
        ws,
        9,
        [
            "Month",
            "Start",
            "Realised result EXAMPLE",
            "Trading fees",
            "Funding fees",
            "Transfers in",
            "Transfers out",
            "Net change",
            "End capital",
            "Idle cash",
            "Deployable",
        ],
    )
    # Teaching series: small closed results, fees, one funding month, one transfer, one down month.
    results = [120, 80, -40, 60, 30, 90, -25, 40, 70, 15, -10, 50]
    trade_fees = [40, 35, 30, 38, 28, 42, 33, 36, 41, 29, 31, 37]
    funding = [15, 12, 18, 10, 14, 16, 11, 13, 17, 9, 12, 15]
    tin = [0, 0, 0, 0, 200, 0, 0, 0, 0, 0, 0, 0]
    tout = [0, 0, 0, 50, 0, 0, 0, 0, 0, 100, 0, 0]
    for index in range(12):
        row = 10 + index
        input_cell(ws, row, 1, index + 1, "0")
        if index == 0:
            calc(ws, row, 2, "=$C$6", '"$"#,##0.00')
        else:
            calc(ws, row, 2, f"=I{row-1}", '"$"#,##0.00')
        input_cell(ws, row, 3, results[index], '"$"#,##0.00')
        input_cell(ws, row, 4, trade_fees[index], '"$"#,##0.00')
        input_cell(ws, row, 5, funding[index], '"$"#,##0.00')
        input_cell(ws, row, 6, tin[index], '"$"#,##0.00')
        input_cell(ws, row, 7, tout[index], '"$"#,##0.00')
        calc(ws, row, 8, f"=C{row}-D{row}-E{row}+F{row}-G{row}", '"$"#,##0.00')
        calc(ws, row, 9, f"=B{row}+H{row}", '"$"#,##0.00')
        calc(ws, row, 10, f"=I{row}*$C$5", '"$"#,##0.00')
        calc(ws, row, 11, f"=I{row}-J{row}", '"$"#,##0.00')
    label(ws, 23, "Sum of realised results")
    calc(ws, 23, 3, "=SUM(C10:C21)", '"$"#,##0.00')
    label(ws, 24, "Sum of trading fees")
    calc(ws, 24, 3, "=SUM(D10:D21)", '"$"#,##0.00')
    label(ws, 25, "Sum of funding fees")
    calc(ws, 25, 3, "=SUM(E10:E21)", '"$"#,##0.00')
    label(ws, 26, "Net transfers (in minus out)")
    calc(ws, 26, 3, "=SUM(F10:F21)-SUM(G10:G21)", '"$"#,##0.00')
    label(ws, 27, "End minus start")
    calc(ws, 27, 3, "=I21-B10", '"$"#,##0.00')
    label(ws, 28, "Check (end minus start, minus results, plus fees, minus net transfers)")
    calc(ws, 28, 3, "=C27-C23+C24+C25-C26", '"$"#,##0.00')
    label(ws, 29, "Reconciliation status")
    calc(ws, 29, 3, '=IF(ABS(C28)<0.01,"CHECK IS ZERO","CHECK IS OFF")')
    ws["A31"] = "A transfer is not a realised result. A fee is not a transfer. The check is zero when those buckets are not mixed."
    ws["A31"].font = font_muted
    ws.merge_cells("A31:K31")
    widths(ws, [14, 16, 28, 16, 16, 16, 16, 16, 16, 16, 16])
    ws.freeze_panes = "A10"
    return ws


def sheet_kill(wb: Workbook):
    ws = wb.create_sheet("Kill Switch Log")
    cols = 10
    title(ws, "Circuit Breaker and Kill-Switch Trigger Log", cols)
    section(ws, 4, "LOG  ·  ABOVE trips when observed is greater or equal, BELOW when it is less or equal", cols)
    head(
        ws,
        5,
        ["When", "Exchange", "Layer", "Trigger", "Direction", "Threshold", "Observed", "State", "Action", "Reset note"],
    )
    rows = [
        ("Week 1", "Bybit", "Core", "Price leave band", "ABOVE", 1, 0.4, "Watch", ""),
        ("Week 1", "Pionex", "Scalp", "Margin free share", "BELOW", 0.20, 0.12, "Stop new lines", ""),
        ("Week 2", "Bybit", "Scalp", "Cross venue gap", "ABOVE", 0.01, 0.004, "Watch", "back inside"),
        ("Week 2", "Pionex", "Core", "Daily debit share", "ABOVE", 0.02, 0.008, "Watch", ""),
        ("Week 3", "Bybit", "Opportunity", "ATR leave", "ABOVE", 1, 1.4, "Flatten the layer", ""),
        ("Week 3", "Pionex", "Opportunity", "Alert age hours", "ABOVE", 6, 2, "Watch", "alert fired"),
        ("Week 4", "Bybit", "Core", "Funding debit share", "ABOVE", 0.03, 0.01, "Watch", ""),
        ("Week 4", "Pionex", "Scalp", "Order reject count", "ABOVE", 3, 5, "Rebuild line size", "open"),
    ]
    for index, values in enumerate(rows):
        row = 6 + index
        for col, value in enumerate(values, 1):
            if col in (6, 7):
                input_cell(ws, row, col, value, "0.00")
            else:
                input_cell(ws, row, col, value)
        calc(
            ws,
            row,
            8,
            f'=IF(OR(E{row}="",F{row}="",G{row}=""),"",IF(E{row}="ABOVE",IF(G{row}>=F{row},"BREACH","INSIDE"),IF(E{row}="BELOW",IF(G{row}<=F{row},"BREACH","INSIDE"),"SET DIRECTION")))',
        )
    # blank template rows the viewer can fill
    for index in range(8, 15):
        row = 6 + index
        for col in range(1, 11):
            if col == 8:
                calc(
                    ws,
                    row,
                    8,
                    f'=IF(OR(E{row}="",F{row}="",G{row}=""),"",IF(E{row}="ABOVE",IF(G{row}>=F{row},"BREACH","INSIDE"),IF(E{row}="BELOW",IF(G{row}<=F{row},"BREACH","INSIDE"),"SET DIRECTION")))',
                )
            elif col in (6, 7):
                input_cell(ws, row, col, None, "0.00")
            else:
                input_cell(ws, row, col, None)
    section(ws, 22, "COUNTS", cols)
    label(ws, 23, "Breach count")
    calc(ws, 23, 3, '=COUNTIF(H6:H20,"BREACH")', "0")
    label(ws, 24, "Inside count")
    calc(ws, 24, 3, '=COUNTIF(H6:H20,"INSIDE")', "0")
    label(ws, 25, "Open breaches (breach with an empty reset note)")
    calc(ws, 25, 3, '=COUNTIFS(H6:H20,"BREACH",J6:J20,"")', "0")
    ws["A27"] = "A reset note closes the row for the count of open breaches. Clearing the note opens it again. This log does not send an order."
    ws["A27"].font = font_muted
    ws.merge_cells("A27:J27")
    widths(ws, [14, 14, 16, 24, 14, 14, 14, 16, 22, 18])
    dv = DataValidation(type="list", formula1='"ABOVE,BELOW"', allow_blank=True)
    dv.add("E6:E20")
    ws.add_data_validation(dv)
    ws.freeze_panes = "A6"
    return ws


def sheet_rubric(wb: Workbook):
    ws = wb.create_sheet("Capstone Rubric")
    cols = 6
    title(ws, "Elite Capstone 100-Point Self-Assessment Rubric", cols)
    section(ws, 4, "SCORE YOUR PAPER PLAN  ·  the EXAMPLE column is a finished teaching case", cols)
    head(ws, 5, ["Criterion", "Max points", "Self score", "Capped self score", "EXAMPLE score", "EXAMPLE capped"])
    criteria = [
        ("Regime named, with the evidence you used", 12, 12),
        ("Core, Scalp, and Opportunity shares sum to one", 14, 10),
        ("Bybit and Pionex each have a written role", 12, 12),
        ("14-period ATR spacing, arithmetic and geometric", 14, 8),
        ("Liquidation distance and an extra buffer", 12, 12),
        ("Portfolio cap and correlation buckets", 10, 6),
        ("Kill switch triggers written as numbers", 10, 10),
        ("Recovery steps after a stop", 8, 8),
        ("Records path for the month", 8, 4),
    ]
    for index, (name, max_points, example) in enumerate(criteria):
        row = 6 + index
        ws.cell(row, 1, name).font = font_white
        ws.cell(row, 1).fill = fill_navy
        ws.cell(row, 1).alignment = left_align
        cell = ws.cell(row, 2, max_points)
        cell.font = font_calc
        cell.fill = fill_calc
        cell.border = thin
        cell.alignment = center
        cell.number_format = "0"
        input_cell(ws, row, 3, None, "0")
        calc(ws, row, 4, f'=IF(C{row}="", "", MIN(MAX(C{row},0), B{row}))', "0")
        input_cell(ws, row, 5, example, "0")
        calc(ws, row, 6, f"=MIN(MAX(E{row},0),B{row})", "0")
    label(ws, 16, "Total")
    calc(ws, 16, 2, "=SUM(B6:B14)", "0")
    calc(ws, 16, 4, '=IF(COUNT(C6:C14)=0,"",SUM(D6:D14))', "0")
    calc(ws, 16, 6, "=SUM(F6:F14)", "0")
    label(ws, 18, "Self-score band")
    calc(
        ws,
        18,
        3,
        '=IF(COUNT(C6:C14)=0,"ENTER SELF SCORES",IF(D16>=90,"READY FOR REVIEW",IF(D16>=75,"REVISE GAPS",IF(D16>=60,"REWORK PLAN","REBUILD ON PAPER"))))',
    )
    label(ws, 19, "EXAMPLE band")
    calc(
        ws,
        19,
        3,
        '=IF(F16>=90,"READY FOR REVIEW",IF(F16>=75,"REVISE GAPS",IF(F16>=60,"REWORK PLAN","REBUILD ON PAPER")))',
    )
    ws["A21"] = "90 and above: ready for review. 75 to 89: revise the gaps. 60 to 74: rework the plan. Under 60: rebuild on paper. This is a study score, not a grade from an exchange."
    ws["A21"].font = font_muted
    ws.merge_cells("A21:F21")
    widths(ws, [62, 16, 16, 22, 18, 20])
    dv = DataValidation(type="whole", operator="between", formula1="0", formula2="14", allow_blank=True)
    dv.add("C6:C14")
    ws.add_data_validation(dv)
    return ws


def build() -> Path:
    wb = Workbook()
    wb.calculation.calcMode = "auto"
    wb.calculation.fullCalcOnLoad = True
    sheet_allocator(wb)
    sheet_atr(wb)
    sheet_liq(wb)
    sheet_risk(wb)
    sheet_month(wb)
    sheet_kill(wb)
    sheet_rubric(wb)
    # Drop unused imports' side effects by touching calc properties explicitly.
    wb.calculation = CalcProperties(calcMode="auto", fullCalcOnLoad=True, forceFullCalc=True)
    for ws in wb.worksheets:
        paint(ws, ws.max_column, max(ws.max_row, 5))
        ws.page_setup.horizontalCentered = True
        ws.sheet_view.view = "normal"
        ws.print_title_rows = "1:2"
        ws.oddHeader.left.text = "Grid Bot Elite  ·  EXAMPLE"
    wb.save(OUT)
    return OUT


if __name__ == "__main__":
    path = build()
    print(path)
