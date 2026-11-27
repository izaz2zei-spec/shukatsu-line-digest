"""企業リスト companies.xlsx の読み書き。

列: 企業名 / 業界 / 枠 / 状態（対象・対象外）/ 追加者 / リストに入れた理由 /
    平均年収（参考・万円）/ 年収の出典 / 年収の確認日 / 採用ページURL（任意）/ メモ
"""
import datetime as dt
from openpyxl import Workbook, load_workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.utils import get_column_letter

FONT = "Meiryo"
SHEET = "企業リスト"
HEAD = ["企業名", "業界", "枠", "状態", "追加者", "リストに入れた理由",
        "平均年収（参考・万円）", "年収の出典", "年収の確認日", "採用ページURL（任意）", "メモ"]
WIDTH = [30, 22, 20, 10, 16, 40, 14, 36, 14, 30, 30]
WAKU = ["定番人気", "専門（コンサル・IT）", "穴場"]
HEADER_ROW = 3


def read(path="companies.xlsx"):
    ws = load_workbook(path, data_only=True)[SHEET]
    head = [c.value for c in ws[HEADER_ROW]]
    rows = []
    for r in ws.iter_rows(min_row=HEADER_ROW + 1, values_only=True):
        if not r or not r[0]:
            continue
        d = dict(zip(head, r))
        if isinstance(d.get("年収の確認日"), dt.datetime):
            d["年収の確認日"] = d["年収の確認日"].date()
        rows.append(d)
    return rows


def write(rows, path="companies.xlsx"):
    f = lambda **k: Font(name=FONT, **k)
    thin = Side(style="thin", color="D2BFEF")
    border = Border(left=thin, right=thin, top=thin, bottom=thin)
    wb = Workbook()
    ws = wb.active
    ws.title = SHEET
    ws["A1"] = "28卒 締切まとめの対象企業リスト"
    ws["A1"].font = f(size=14, bold=True, color="6A14B8")
    ws["A2"] = ("追加は一番下の行に。必須は「企業名」「枠」「状態」の3つ（枠・状態はプルダウン）。"
                "外すときは行を消さずに状態を「対象外」に。定番人気は平均年収600万円以上の企業だけが掲載されます")
    ws["A2"].font = f(size=9, color="6E6480")
    for c, h in enumerate(HEAD, 1):
        cell = ws.cell(row=HEADER_ROW, column=c, value=h)
        cell.font = f(bold=True, color="FFFFFF")
        cell.fill = PatternFill("solid", fgColor="6A14B8" if c in (1, 3, 4) else "8E5BC8")
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        cell.border = border
        ws.column_dimensions[get_column_letter(c)].width = WIDTH[c - 1]
    ws.row_dimensions[HEADER_ROW].height = 30
    for i, d in enumerate(rows, 1):
        row = HEADER_ROW + i
        for c, h in enumerate(HEAD, 1):
            v = d.get(h, "")
            cell = ws.cell(row=row, column=c, value=v if v not in (None,) else "")
            cell.font = f(size=10, bold=(c == 1))
            cell.border = border
            cell.alignment = Alignment(vertical="center", wrap_text=(c in (6, 8, 11)))
        ws.cell(row=row, column=7).number_format = "#,##0"
        ws.cell(row=row, column=9).number_format = "yyyy/mm/dd"
    last = HEADER_ROW + len(rows) + 300  # 追加用に300行ぶん入力規則を用意
    dv_waku = DataValidation(type="list", formula1='"' + ",".join(WAKU) + '"', allow_blank=True)
    dv_state = DataValidation(type="list", formula1='"対象,対象外"', allow_blank=True)
    dv_by = DataValidation(type="list", formula1='"手動,自動（初期リスト）,自動（ジョブ）"', allow_blank=True)
    for dv, col in ((dv_waku, "C"), (dv_state, "D"), (dv_by, "E")):
        ws.add_data_validation(dv)
        dv.add(f"{col}{HEADER_ROW+1}:{col}{last}")
    ws.freeze_panes = f"B{HEADER_ROW+1}"
    ws.auto_filter.ref = f"A{HEADER_ROW}:{get_column_letter(len(HEAD))}{HEADER_ROW+len(rows)}"
    wb.save(path)
