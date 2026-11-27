"""締切情報のJSONから、締切まとめExcel（output/28sotsu_shimekiri_YYYY-MM-DD.xlsx）を作る。

使い方:
  python scripts/build_digest.py data/digest_YYYY-MM-DD.json

JSONの形式:
{
  "base_date": "2026-11-29",
  "items": [
    {"deadline": "2026-12-01", "company": "丸紅", "industry": "総合商社", "waku": "定番人気",
     "kind": "インターン", "title": "Marubeni Winter Internship 2027",
     "salary": 1220, "salary_source": "ワンキャリア転職（社員クチコミ平均）",
     "feature": "...", "appeal": "...", "benefits": "...",
     "deadline_source": "ワンキャリア 冬インターン特集", "deadline_url": "https://...", "note": ""}
  ]
}
salary が null の行は「データ不足」と表示する。
"""
import datetime as dt
import json
import sys

from openpyxl import Workbook
from openpyxl.formatting.rule import FormulaRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

FONT = "Meiryo"
HEAD = ["No", "締切日", "残り日数", "企業名", "業界", "枠", "区分", "募集内容",
        "平均年収（参考・万円）", "年収の出典", "特徴", "魅力", "福利厚生", "締切の出典", "備考"]
WIDTH = [8, 12, 9, 26, 16, 16, 10, 34, 12, 26, 40, 40, 40, 30, 28]
HR = 4


def build(data):
    base = dt.date.fromisoformat(data["base_date"])
    items = sorted(data["items"], key=lambda x: (x["deadline"], x["company"]))
    out = f"output/28sotsu_shimekiri_{base.isoformat()}.xlsx"
    f = lambda **k: Font(name=FONT, **k)
    thin = Side(style="thin", color="D2BFEF")
    border = Border(left=thin, right=thin, top=thin, bottom=thin)

    wb = Workbook()
    ws = wb.active
    ws.title = "締切一覧"
    ws["A1"] = "28卒 本選考・インターン締切まとめ"
    ws["A1"].font = f(size=14, bold=True, color="6A14B8")
    ws["A2"] = "基準日"
    ws["A2"].font = f(bold=True)
    ws["B2"] = base
    ws["B2"].number_format = "yyyy/mm/dd"
    ws["B2"].font = f(color="0000FF", bold=True)
    ws["D2"] = ("← 残り日数はこの日付から計算。締切7日以内は赤、14日以内は黄色。"
                "締切は変更されることがあるため、応募前に必ず各社のマイページで確認してください")
    ws["D2"].font = f(size=9, color="6E6480")

    for c, h in enumerate(HEAD, 1):
        cell = ws.cell(row=HR, column=c, value=h)
        cell.font = f(bold=True, color="FFFFFF")
        cell.fill = PatternFill("solid", fgColor="6A14B8")
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        cell.border = border
        ws.column_dimensions[get_column_letter(c)].width = WIDTH[c - 1]
    ws.row_dimensions[HR].height = 32

    for i, x in enumerate(items, 1):
        row = HR + i
        src = x.get("deadline_source", "")
        if x.get("deadline_url"):
            src = f"{src}\n{x['deadline_url']}" if src else x["deadline_url"]
        vals = [i, dt.date.fromisoformat(x["deadline"]), f"=B{row}-$B$2", x["company"], x.get("industry", ""),
                x.get("waku", ""), x.get("kind", ""), x.get("title", ""),
                x["salary"] if x.get("salary") is not None else "データ不足", x.get("salary_source", ""),
                x.get("feature", ""), x.get("appeal", ""), x.get("benefits", ""), src, x.get("note", "")]
        for c, v in enumerate(vals, 1):
            cell = ws.cell(row=row, column=c, value=v)
            cell.font = f(size=10, bold=(c == 4))
            cell.alignment = Alignment(vertical="top", wrap_text=True,
                                       horizontal="center" if c in (1, 2, 3, 6, 7, 9) else "left")
            cell.border = border
        ws.cell(row=row, column=2).number_format = "[$-411]m/d(aaa)"
        ws.cell(row=row, column=3).number_format = '0"日"'
        if x.get("salary") is not None:
            ws.cell(row=row, column=9).number_format = "#,##0"
        if i % 2 == 0:
            for c in range(1, len(HEAD) + 1):
                ws.cell(row=row, column=c).fill = PatternFill("solid", fgColor="F3ECFC")
        ws.row_dimensions[row].height = 75

    if items:
        last = HR + len(items)
        rng = f"C{HR+1}:C{last}"
        ws.conditional_formatting.add(rng, FormulaRule(formula=[f"AND(C{HR+1}>=0,C{HR+1}<=7)"],
                                      fill=PatternFill("solid", fgColor="FFC7CE"), font=Font(name=FONT, color="9C0006", bold=True)))
        ws.conditional_formatting.add(rng, FormulaRule(formula=[f"AND(C{HR+1}>7,C{HR+1}<=14)"],
                                      fill=PatternFill("solid", fgColor="FFEB9C"), font=Font(name=FONT, color="9C5700", bold=True)))
        ws.auto_filter.ref = f"A{HR}:{get_column_letter(len(HEAD))}{last}"
    ws.freeze_panes = "E5"

    n = wb.create_sheet("見方と注意")
    notes = [
        ("このファイルについて", ""),
        ("対象", "28卒向けの本選考・インターン（毎週日曜に更新）"),
        ("掲載期間", "基準日から約1か月以内に締切がある募集"),
        ("枠の意味", "定番人気＝就活人気が高く平均年収600万円以上の企業／専門（コンサル・IT）＝コンサル・IT系の注目企業／穴場＝知名度に比べて待遇が良い企業や手動で追加した優良企業"),
        ("", ""),
        ("注意点", ""),
        ("締切日", "就活サイトや採用ページの掲載情報をもとにしています。日程の変更や追加募集があるため、応募前に必ず各社の採用ページ・マイページで確認してください"),
        ("平均年収", "あくまで参考値です。口コミサイトや就活サイトの回答平均（一部は有価証券報告書）で、出典ごとに集計方法が違います。新卒の初任給ではありません"),
        ("福利厚生", "口コミサイト・就活サイト・採用ページに掲載されている制度の一部です。「要確認」は情報が少なかったものです"),
    ]
    for i, (a, b) in enumerate(notes, 1):
        n.cell(row=i, column=1, value=a).font = f(bold=True, size=11 if b == "" else 10, color="6A14B8" if b == "" else "1E0B33")
        c = n.cell(row=i, column=2, value=b)
        c.font = f(size=10)
        c.alignment = Alignment(wrap_text=True, vertical="top")
    n.column_dimensions["A"].width = 16
    n.column_dimensions["B"].width = 90

    wb.save(out)
    return out, len(items)


if __name__ == "__main__":
    data = json.load(open(sys.argv[1], encoding="utf-8"))
    out, n = build(data)
    print(f"{out} を作成しました（{n}件）")
