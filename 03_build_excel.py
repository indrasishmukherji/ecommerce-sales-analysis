"""
03_build_excel.py - builds excel/NovaMart_Sales_Analysis.xlsx
All analysis tables are live formulas (SUMIFS / COUNTIFS) over the 'Data' sheet, so they recalculate
when the status filter on the Dashboard or the discount cap on 'Discount' is changed.
"""
import pandas as pd
from pathlib import Path
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter as L
from openpyxl.chart import LineChart, BarChart, Reference
from openpyxl.formatting.rule import ColorScaleRule, DataBarRule
from openpyxl.comments import Comment

ROOT = Path(__file__).resolve().parents[1]
f = pd.read_csv(ROOT / "data/clean/sales_flat.csv", parse_dates=["order_date"])
f["first_line_flag"] = (~f.duplicated("order_id")).astype(int)

cols = ["order_id", "order_date", "order_year", "order_month", "customer_id", "region", "state", "segment", "age_group",
        "category", "sub_category", "product_name", "quantity", "discount", "gross_sales", "discount_amount",
        "net_sales", "profit", "order_status", "first_line_flag"]
D = {c: L(i + 1) for i, c in enumerate(cols)}          # column letters in Data
N = len(f) + 1                                        # last data row
def rng(c): return f"Data!${D[c]}$2:${D[c]}${N}"
STATUS = "Dashboard!$C$4"

FONT = "Arial"
NAVY, ORANGE, LIGHT, GREYF = "1F4E79", "E8833A", "DCE6F1", "F2F2F2"
base = Font(name=FONT, size=10)
bold = Font(name=FONT, size=10, bold=True)
white_b = Font(name=FONT, size=10, bold=True, color="FFFFFF")
blue_in = Font(name=FONT, size=10, color="0000FF", bold=True)
green_x = Font(name=FONT, size=10, color="008000")           # cross-sheet links
hdr_fill = PatternFill("solid", fgColor=NAVY)
in_fill = PatternFill("solid", fgColor="FFFF00")
tot_fill = PatternFill("solid", fgColor=LIGHT)
thin = Side(style="thin", color="BFBFBF"); box = Border(left=thin, right=thin, top=thin, bottom=thin)
INR_M = '"₹"#,##0.00,,"M"'; INR = '"₹"#,##0'; PCT = "0.0%"; INT = "#,##0"

wb = Workbook()

def title(ws, text, sub=None):
    ws["A1"] = text; ws["A1"].font = Font(name=FONT, size=16, bold=True, color=NAVY)
    if sub: ws["A2"] = sub; ws["A2"].font = Font(name=FONT, size=10, italic=True, color="595959")
    ws.sheet_view.showGridLines = False

def header(ws, row, labels, col=1):
    for i, t in enumerate(labels):
        c = ws.cell(row=row, column=col + i, value=t); c.font = white_b; c.fill = hdr_fill; c.border = box
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    ws.row_dimensions[row].height = 30

def put(ws, ref, v, fmt=None, font=base, fill=None, border=True, align=None):
    c = ws[ref]; c.value = v; c.font = font
    if fmt: c.number_format = fmt
    if fill: c.fill = fill
    if border: c.border = box
    if align: c.alignment = Alignment(horizontal=align)
    return c

def widths(ws, ws_widths):
    for k, v in ws_widths.items(): ws.column_dimensions[k].width = v

def sumifs(val, **crit):
    s = f"SUMIFS({rng(val)}"
    for k, v in crit.items(): s += f",{rng(k)},{v}"
    return s + f",{rng('order_status')},{STATUS})"

# ===================================================================== README
ws0 = wb.active; ws0.title = "README"
title(ws0, "NovaMart E-commerce — Sales Analysis Workbook", "Excel component of the NovaMart data analytics portfolio project")
lines = [
    ("Purpose", "Interactive analysis of 2 years (2024–2025) of order data for a fictional Indian online retailer."),
    ("Data", "'Data' sheet = cleaned line-item table (19,815 rows) produced by python/02_data_cleaning.py. Synthetic data."),
    ("How it works", "Every number on Dashboard / Monthly / Category / Region / Discount is a live SUMIFS/COUNTIFS formula over 'Data'."),
    ("Inputs (yellow cells)", "Dashboard!C4 = order status counted as revenue (default 'Delivered').  Discount!C14 = discount cap for the what-if scenario."),
    ("Revenue definition", "Net sales (after discount) of orders whose status equals the filter in Dashboard!C4. Cancelled/Returned orders are excluded by default."),
    ("Colour code", "Blue text = input cell · Black = formula · Green = link to another sheet."),
    ("Sheets", "Dashboard (KPIs + charts) · Monthly (trend, YoY) · Category · Region (region/state/segment/age) · Discount (margin by band + what-if) · Data"),
    ("Helper column", "Data!T 'first_line_flag' = 1 on the first line of each order; lets SUMIFS count distinct orders without slow array formulas."),
]
for i, (k, v) in enumerate(lines, start=4):
    put(ws0, f"A{i}", k, font=bold, fill=tot_fill); put(ws0, f"B{i}", v); ws0[f"B{i}"].alignment = Alignment(wrap_text=True, vertical="top")
    ws0.row_dimensions[i].height = 32
widths(ws0, {"A": 24, "B": 120})

# ===================================================================== DATA
wd = wb.create_sheet("Data")
wd.append(cols)
for r in f[cols].itertuples(index=False):
    wd.append([v.to_pydatetime() if hasattr(v, "to_pydatetime") else v for v in r])
for i, c in enumerate(cols, 1):
    h = wd.cell(row=1, column=i); h.font = white_b; h.fill = hdr_fill
    wd.column_dimensions[L(i)].width = max(12, len(c) + 3)
wd.column_dimensions[D["product_name"]].width = 26
for row in wd.iter_rows(min_row=2, max_row=N):
    for c in row: c.font = base
    row[cols.index("order_date")].number_format = "yyyy-mm-dd"
    row[cols.index("discount")].number_format = "0%"
    for k in ("gross_sales", "discount_amount", "net_sales", "profit"): row[cols.index(k)].number_format = "#,##0.00"
wd.freeze_panes = "A2"; wd.auto_filter.ref = f"A1:{L(len(cols))}{N}"

# ===================================================================== MONTHLY
wm = wb.create_sheet("Monthly")
title(wm, "Monthly Trend & Year-over-Year Growth", "Revenue and profit by calendar month; years are inputs so you can compare any two years")
put(wm, "A3", "Year 1", font=bold); put(wm, "B3", 2024, font=blue_in, fill=in_fill, fmt="0")
put(wm, "A4", "Year 2", font=bold); put(wm, "B4", 2025, font=blue_in, fill=in_fill, fmt="0")
header(wm, 6, ["Month #", "Month"])
heads = ['="Revenue "&$B$3', '="Revenue "&$B$4', "YoY growth", '="Profit "&$B$3', '="Profit "&$B$4', '="Margin "&$B$3', '="Margin "&$B$4']
header(wm, 6, heads, col=3)
months = ["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"]
for i, mname in enumerate(months):
    r = 7 + i
    put(wm, f"A{r}", i + 1, fmt="0", align="center"); put(wm, f"B{r}", mname)
    put(wm, f"C{r}", "=" + sumifs("net_sales", order_year="$B$3", order_month=f"$A{r}"), INR_M)
    put(wm, f"D{r}", "=" + sumifs("net_sales", order_year="$B$4", order_month=f"$A{r}"), INR_M)
    put(wm, f"E{r}", f"=IF(C{r}=0,0,D{r}/C{r}-1)", PCT)
    put(wm, f"F{r}", "=" + sumifs("profit", order_year="$B$3", order_month=f"$A{r}"), INR_M)
    put(wm, f"G{r}", "=" + sumifs("profit", order_year="$B$4", order_month=f"$A{r}"), INR_M)
    put(wm, f"H{r}", f"=IF(C{r}=0,0,F{r}/C{r})", PCT); put(wm, f"I{r}", f"=IF(D{r}=0,0,G{r}/D{r})", PCT)
put(wm, "A19", "Total", font=bold, fill=tot_fill); put(wm, "B19", "", fill=tot_fill)
for col, fmt in zip("CDFG", [INR_M]*4): put(wm, f"{col}19", f"=SUM({col}7:{col}18)", fmt, bold, tot_fill)
put(wm, "E19", "=IF(C19=0,0,D19/C19-1)", PCT, bold, tot_fill)
put(wm, "H19", "=IF(C19=0,0,F19/C19)", PCT, bold, tot_fill); put(wm, "I19", "=IF(D19=0,0,G19/D19)", PCT, bold, tot_fill)
put(wm, "A21", "Festive share (Oct+Nov) of Year 2 revenue", font=bold, border=False)
put(wm, "F21", "=(D16+D17)/D19", PCT, bold)
wm.conditional_formatting.add("E7:E18", ColorScaleRule(start_type="min", start_color="F8696B", mid_type="num", mid_value=0, mid_color="FFFFFF", end_type="max", end_color="63BE7B"))
widths(wm, {"A": 11, "B": 10, **{k: 15 for k in "CDEFGHI"}}); wm.freeze_panes = "A7"

# ===================================================================== CATEGORY
wc = wb.create_sheet("Category")
title(wc, "Category & Sub-category Performance", "Revenue vs profitability — scale does not equal profit")
cats = f.groupby("category").net_sales.sum().sort_values(ascending=False).index.tolist()
header(wc, 4, ["Category", "Revenue", "Profit", "Margin %", "Revenue share", "Units sold", "Avg discount %"])
for i, cname in enumerate(cats):
    r = 5 + i
    put(wc, f"A{r}", cname)
    put(wc, f"B{r}", "=" + sumifs("net_sales", category=f"$A{r}"), INR_M)
    put(wc, f"C{r}", "=" + sumifs("profit", category=f"$A{r}"), INR_M)
    put(wc, f"D{r}", f"=IF(B{r}=0,0,C{r}/B{r})", PCT)
    put(wc, f"E{r}", f"=IF($B$11=0,0,B{r}/$B$11)", PCT)
    put(wc, f"F{r}", "=" + sumifs("quantity", category=f"$A{r}"), INT)
    put(wc, f"G{r}", f"=IFERROR({sumifs('discount_amount', category=f'$A{r}')}/{sumifs('gross_sales', category=f'$A{r}')},0)", PCT)
r = 11
put(wc, "A11", "Total", font=bold, fill=tot_fill)
put(wc, "B11", "=SUM(B5:B10)", INR_M, bold, tot_fill); put(wc, "C11", "=SUM(C5:C10)", INR_M, bold, tot_fill)
put(wc, "D11", "=IF(B11=0,0,C11/B11)", PCT, bold, tot_fill); put(wc, "E11", "=SUM(E5:E10)", PCT, bold, tot_fill)
put(wc, "F11", "=SUM(F5:F10)", INT, bold, tot_fill); put(wc, "G11", "", fill=tot_fill)
wc.conditional_formatting.add("D5:D10", ColorScaleRule(start_type="min", start_color="F8696B", mid_type="percentile", mid_value=50, mid_color="FFEB84", end_type="max", end_color="63BE7B"))
wc.conditional_formatting.add("B5:B10", DataBarRule(start_type="num", start_value=0, end_type="max", color="5B9BD5"))

sub = f.groupby(["category", "sub_category"]).net_sales.sum().reset_index().sort_values(["category", "net_sales"], ascending=[True, False])
header(wc, 14, ["Sub-category", "Category", "Revenue", "Profit", "Margin %"])
for i, row in enumerate(sub.itertuples(index=False)):
    r = 15 + i
    put(wc, f"A{r}", row.sub_category); put(wc, f"B{r}", row.category)
    put(wc, f"C{r}", "=" + sumifs("net_sales", sub_category=f"$A{r}"), INR_M)
    put(wc, f"D{r}", "=" + sumifs("profit", sub_category=f"$A{r}"), INR_M)
    put(wc, f"E{r}", f"=IF(C{r}=0,0,D{r}/C{r})", PCT)
last_sub = 14 + len(sub)
wc.conditional_formatting.add(f"E15:E{last_sub}", ColorScaleRule(start_type="min", start_color="F8696B", mid_type="percentile", mid_value=50, mid_color="FFEB84", end_type="max", end_color="63BE7B"))
widths(wc, {"A": 24, "B": 22, "C": 14, "D": 14, "E": 14, "F": 12, "G": 14})

# ===================================================================== REGION
wr = wb.create_sheet("Region")
title(wr, "Geography & Customer Mix", "Revenue, profit and margin by region, state, customer segment and age group")
def block(ws, top, label, field, values):
    header(ws, top, [label, "Revenue", "Profit", "Margin %", "Share of revenue"])
    n = len(values); tot = top + n + 1
    for i, v in enumerate(values):
        r = top + 1 + i
        put(ws, f"A{r}", v)
        put(ws, f"B{r}", "=" + sumifs("net_sales", **{field: f"$A{r}"}), INR_M)
        put(ws, f"C{r}", "=" + sumifs("profit", **{field: f"$A{r}"}), INR_M)
        put(ws, f"D{r}", f"=IF(B{r}=0,0,C{r}/B{r})", PCT)
        put(ws, f"E{r}", f"=IF($B${tot}=0,0,B{r}/$B${tot})", PCT)
    put(ws, f"A{tot}", "Total", font=bold, fill=tot_fill)
    put(ws, f"B{tot}", f"=SUM(B{top+1}:B{tot-1})", INR_M, bold, tot_fill); put(ws, f"C{tot}", f"=SUM(C{top+1}:C{tot-1})", INR_M, bold, tot_fill)
    put(ws, f"D{tot}", f"=IF(B{tot}=0,0,C{tot}/B{tot})", PCT, bold, tot_fill); put(ws, f"E{tot}", f"=SUM(E{top+1}:E{tot-1})", PCT, bold, tot_fill)
    ws.conditional_formatting.add(f"B{top+1}:B{tot-1}", DataBarRule(start_type="num", start_value=0, end_type="max", color="5B9BD5"))
    return tot + 2
def order_by(field): return f.groupby(field).net_sales.sum().sort_values(ascending=False).index.tolist()
nxt = block(wr, 4, "Region", "region", order_by("region"))
nxt = block(wr, nxt, "State", "state", order_by("state"))
nxt = block(wr, nxt, "Customer segment", "segment", order_by("segment"))
nxt = block(wr, nxt, "Age group", "age_group", sorted(f.age_group.unique()))
widths(wr, {"A": 22, "B": 15, "C": 15, "D": 12, "E": 16})

# ===================================================================== DISCOUNT
wx = wb.create_sheet("Discount")
title(wx, "Discount Analysis & What-if Scenario", "Does deeper discounting protect margin or give it away?")
header(wx, 4, ["Discount band", "Lower bound (>)", "Upper bound (<=)", "Line items", "Revenue", "Profit", "Margin %", "Avg units / line"])
bands = [("0%", -1, 0), ("1–10%", 0, .10), ("11–20%", .10, .20), ("21–30%", .20, .30)]
for i, (lab, lo, hi) in enumerate(bands):
    r = 5 + i
    put(wx, f"A{r}", lab); put(wx, f"B{r}", lo, "0%", blue_in); put(wx, f"C{r}", hi, "0%", blue_in)
    crit = f'{rng("discount")},">"&$B{r},{rng("discount")},"<="&$C{r},{rng("order_status")},{STATUS}'
    put(wx, f"D{r}", f"=COUNTIFS({crit})", INT)
    put(wx, f"E{r}", f"=SUMIFS({rng('net_sales')},{crit})", INR_M)
    put(wx, f"F{r}", f"=SUMIFS({rng('profit')},{crit})", INR_M)
    put(wx, f"G{r}", f"=IF(E{r}=0,0,F{r}/E{r})", PCT)
    put(wx, f"H{r}", f"=IF(D{r}=0,0,SUMIFS({rng('quantity')},{crit})/D{r})", "0.00")
wx.conditional_formatting.add("G5:G8", ColorScaleRule(start_type="min", start_color="F8696B", end_type="max", end_color="63BE7B"))
put(wx, "A9", "Read-across: units per line barely change across bands, so deeper discounts give away margin without bigger baskets.", font=Font(name=FONT, size=9, italic=True), border=False)

put(wx, "A11", "WHAT-IF: cap the maximum discount", font=Font(name=FONT, size=12, bold=True, color=NAVY), border=False)
put(wx, "A12", "Assumption: order volumes stay unchanged when the cap is applied (supported by the flat units/line above).", font=Font(name=FONT, size=9, italic=True), border=False)
put(wx, "A14", "Discount cap (input)", font=bold); put(wx, "C14", 0.15, "0%", blue_in, in_fill)
wx["C14"].comment = Comment("Change this cell. Any line discounted above the cap is re-priced at the cap.", "Analyst")
cap = "$C$14"
over = f'{rng("discount")},">"&{cap},{rng("order_status")},{STATUS}'
rows = [
    ("Line items affected by cap", f"=COUNTIFS({over})", INT),
    ("Share of all line items", f"=IFERROR(C15/COUNTIFS({rng('order_status')},{STATUS}),0)", PCT),
    ("Extra discount currently given above cap", f"=SUMIFS({rng('discount_amount')},{over})-{cap}*SUMIFS({rng('gross_sales')},{over})", INR_M),
    ("Current profit", f"=SUMIFS({rng('profit')},{rng('order_status')},{STATUS})", INR_M),
    ("Profit with cap", "=C18+C17", INR_M),
    ("Current margin", f"=IFERROR(C18/SUMIFS({rng('net_sales')},{rng('order_status')},{STATUS}),0)", PCT),
    ("Margin with cap", f"=IFERROR(C19/(SUMIFS({rng('net_sales')},{rng('order_status')},{STATUS})+C17),0)", PCT),
    ("Profit uplift %", "=IF(C18=0,0,C19/C18-1)", PCT),
]
for i, (lab, frm, fmt) in enumerate(rows):
    r = 15 + i
    put(wx, f"A{r}", lab); wx.merge_cells(f"A{r}:B{r}"); put(wx, f"C{r}", frm, fmt, bold if i in (4, 7) else base)
widths(wx, {"A": 24, "B": 18, "C": 18, "D": 12, "E": 15, "F": 15, "G": 12, "H": 16})

# ===================================================================== DASHBOARD
wdb = wb.create_sheet("Dashboard", 1)
title(wdb, "NovaMart — Executive Sales Dashboard", "Jan 2024 – Dec 2025 · amounts in INR · all figures are live formulas over the Data sheet")
put(wdb, "B4", "Status filter ►", font=bold, border=False)
put(wdb, "C4", "Delivered", font=blue_in, fill=in_fill)
wdb["C4"].comment = Comment("Input. Try: Delivered, Returned, Cancelled", "Analyst")
put(wdb, "D4", "◄ input: order status counted as revenue (try 'Returned' or 'Cancelled' to size lost revenue)", font=Font(name=FONT, size=9, italic=True), border=False)

kp = [("Revenue", "=" + sumifs("net_sales"), INR_M), ("Profit", "=" + sumifs("profit"), INR_M),
      ("Profit margin", "=IF(B7=0,0,C7/B7)", PCT), ("Orders", "=" + sumifs("first_line_flag"), INT),
      ("Avg order value", "=IF(E7=0,0,B7/E7)", INR), ("Units sold", "=" + sumifs("quantity"), INT)]
for i, (lab, frm, fmt) in enumerate(kp):
    col = L(2 + i)
    c = put(wdb, f"{col}6", lab, font=white_b, fill=hdr_fill, align="center")
    c = put(wdb, f"{col}7", frm, fmt, Font(name=FONT, size=16, bold=True, color=NAVY), tot_fill, align="center")
wdb.row_dimensions[7].height = 34

header(wdb, 9, ["Year", "Revenue", "Profit", "Margin %"], col=2)
for i, y in enumerate([2024, 2025]):
    r = 10 + i
    put(wdb, f"B{r}", y, "0", blue_in, align="center")
    put(wdb, f"C{r}", "=" + sumifs("net_sales", order_year=f"$B{r}"), INR_M)
    put(wdb, f"D{r}", "=" + sumifs("profit", order_year=f"$B{r}"), INR_M)
    put(wdb, f"E{r}", f"=IF(C{r}=0,0,D{r}/C{r})", PCT)
put(wdb, "B12", "Growth", font=bold, fill=tot_fill)
put(wdb, "C12", "=IF(C10=0,0,C11/C10-1)", PCT, bold, tot_fill); put(wdb, "D12", "=IF(D10=0,0,D11/D10-1)", PCT, bold, tot_fill)
put(wdb, "E12", "=E11-E10", '+0.0%;-0.0%', bold, tot_fill)

put(wdb, "G9", "Key takeaways (update automatically)", font=Font(name=FONT, size=11, bold=True, color=NAVY), border=False)
tk = [
    '="• Revenue grew "&TEXT(C12,"0.0%")&" YoY and profit "&TEXT(D12,"0.0%")&"."',
    '="• Oct–Nov deliver "&TEXT(Monthly!F21,"0%")&" of annual revenue (2 of 12 months)."',
    '="• "&INDEX(Category!A5:A10,MATCH(MAX(Category!B5:B10),Category!B5:B10,0))&" is "&TEXT(MAX(Category!E5:E10),"0%")&" of revenue at only "&TEXT(INDEX(Category!D5:D10,MATCH(MAX(Category!B5:B10),Category!B5:B10,0)),"0%")&" margin."',
    '="• Margin falls from "&TEXT(Discount!G5,"0%")&" (no discount) to "&TEXT(Discount!G8,"0%")&" (21–30% off)."',
    '="• Capping discounts at "&TEXT(Discount!C14,"0%")&" would lift profit by "&TEXT(Discount!C22,"0.0%")&"."',
]
for i, t in enumerate(tk): 
    c = wdb.cell(row=10 + i, column=7, value=t); c.font = base
widths(wdb, {"A": 3, "B": 16, "C": 18, "D": 16, "E": 14, "F": 16, "G": 18, "H": 14, "I": 14})

# charts
def style(ch, ttl, w=15.5, h=7.5):
    ch.title = ttl; ch.width, ch.height = w, h; ch.roundedCorners = False
    ch.legend.overlay = False; ch.title.overlay = False
    ch.x_axis.delete = False; ch.y_axis.delete = False
lc = LineChart(); style(lc, "Monthly revenue: Year 2 vs Year 1")
lc.add_data(Reference(wm, min_col=3, max_col=4, min_row=6, max_row=18), titles_from_data=True)
lc.set_categories(Reference(wm, min_col=2, min_row=7, max_row=18))
lc.y_axis.numFmt = '0.0,,"M"'; lc.y_axis.title = "₹ million"; lc.y_axis.title.overlay = False
lc.series[0].graphicalProperties.line.solidFill = "9AA5B1"; lc.series[1].graphicalProperties.line.solidFill = NAVY
lc.series[1].graphicalProperties.line.width = 32000
for s_ in lc.series: s_.smooth = False
wdb.add_chart(lc, "B16")

bc = BarChart(); bc.type = "bar"; style(bc, "Revenue by category")
bc.add_data(Reference(wc, min_col=2, min_row=4, max_row=10), titles_from_data=True)
bc.set_categories(Reference(wc, min_col=1, min_row=5, max_row=10)); bc.legend = None
bc.y_axis.numFmt = '0,,"M"'; bc.x_axis.scaling.orientation = "maxMin"
bc.series[0].graphicalProperties.solidFill = NAVY
wdb.add_chart(bc, "H16")

mc = BarChart(); mc.type = "col"; style(mc, "Profit margin by category")
mc.add_data(Reference(wc, min_col=4, min_row=4, max_row=10), titles_from_data=True)
mc.set_categories(Reference(wc, min_col=1, min_row=5, max_row=10)); mc.legend = None
mc.y_axis.numFmt = "0%"; mc.series[0].graphicalProperties.solidFill = ORANGE
wdb.add_chart(mc, "B32")

dc = BarChart(); dc.type = "col"; style(dc, "Margin by discount band")
dc.add_data(Reference(wx, min_col=7, min_row=4, max_row=8), titles_from_data=True)
dc.set_categories(Reference(wx, min_col=1, min_row=5, max_row=8)); dc.legend = None
dc.y_axis.numFmt = "0%"; dc.series[0].graphicalProperties.solidFill = "C0392B"
wdb.add_chart(dc, "H32")

wb._sheets = [wb["README"], wb["Dashboard"], wb["Monthly"], wb["Category"], wb["Region"], wb["Discount"], wb["Data"]]
for s in wb.worksheets: s.sheet_properties.tabColor = NAVY if s.title not in ("Data", "README") else "9AA5B1"
(ROOT / "excel").mkdir(exist_ok=True)
wb.save(ROOT / "excel" / "NovaMart_Sales_Analysis.xlsx")
print("saved; data rows:", N - 1)
