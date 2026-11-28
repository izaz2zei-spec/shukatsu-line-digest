"""output/ にある最新の締切まとめExcelを読み、LINEグループに要約とリンクを投稿する。

環境変数
  LINE_CHANNEL_ACCESS_TOKEN  LINEのチャネルアクセストークン（GitHubのSecret）
  LINE_GROUP_ID              投稿先のグループID（GitHubのSecret）
  GITHUB_REPOSITORY          owner/repo（GitHub Actionsが自動で設定）
  TEST_MODE                  "true" なら先頭に【テスト】をつける
  DRY_RUN                    "true" ならLINEに送らず内容を表示するだけ
"""
import datetime as dt
import glob
import json
import os
import sys
import urllib.parse
import urllib.request

from openpyxl import load_workbook

WEEK = "月火水木金土日"
HEADER_ROW = 4  # 締切一覧シートの見出し行


def latest_excel():
    files = sorted(glob.glob("output/28sotsu_shimekiri_*.xlsx"))
    if not files:
        sys.exit("output/ に締切まとめのExcelがありません")
    return files[-1]


def read_rows(path):
    ws = load_workbook(path, data_only=True)["締切一覧"]
    head = [c.value for c in ws[HEADER_ROW]]
    col = {name: i for i, name in enumerate(head)}
    base = ws["B2"].value
    base = base.date() if isinstance(base, dt.datetime) else base
    rows = []
    for r in ws.iter_rows(min_row=HEADER_ROW + 1, values_only=True):
        if not r[col["企業名"]]:
            continue
        d = r[col["締切日"]]
        d = d.date() if isinstance(d, dt.datetime) else d
        rows.append({"date": d, "name": r[col["企業名"]], "kind": r[col["区分"]], "title": r[col["募集内容"]]})
    rows.sort(key=lambda x: x["date"])
    return base, rows


def build_message(path, base, rows, test=False):
    repo = os.environ.get("GITHUB_REPOSITORY", "OWNER/REPO")
    url = f"https://raw.githubusercontent.com/{repo}/main/" + urllib.parse.quote(path)
    lines = []
    if test:
        lines.append("【テスト】")
    lines.append(f"■ 28卒 締切まとめ（{base.month}/{base.day}更新）")
    lines.append(f"今回は {len(rows)} 社。締切が近い3社はこちら")
    lines.append("")
    for x in rows[:3]:
        d = x["date"]
        title = x["title"] or ""
        if len(title) > 24:
            title = title[:24] + "…"
        lines.append(f"・{d.month}/{d.day}({WEEK[d.weekday()]}) {x['name']}")
        lines.append(f"　{x['kind']}｜{title}")
    lines.append("")
    viewer = "https://view.officeapps.live.com/op/view.aspx?src=" + urllib.parse.quote(url, safe="")
    lines.append("▼全社の一覧（スマホはこちら・ブラウザで表示）")
    lines.append(viewer)
    lines.append("")
    lines.append("▼Excelファイルをダウンロード（PC向け）")
    lines.append(url)
    lines.append("")
    companies_url = f"https://raw.githubusercontent.com/{repo}/main/companies.xlsx"
    lines.append("▼対象企業の一覧（採用ページのリンクつき・気になる企業は各自でも確認を）")
    lines.append("https://view.officeapps.live.com/op/view.aspx?src=" + urllib.parse.quote(companies_url, safe=""))
    lines.append("")
    lines.append("※締切は変更されることがあります。応募前に必ず各社のマイページで確認してください")
    return "\n".join(lines)


def push(text):
    token = os.environ["LINE_CHANNEL_ACCESS_TOKEN"].strip()
    group = os.environ["LINE_GROUP_ID"].strip()
    body = json.dumps({"to": group, "messages": [{"type": "text", "text": text}]}).encode("utf-8")
    req = urllib.request.Request(
        "https://api.line.me/v2/bot/message/push",
        data=body,
        headers={"Content-Type": "application/json", "Authorization": f"Bearer {token}"},
        method="POST",
    )
    with urllib.request.urlopen(req) as res:
        print("LINE API:", res.status)


if __name__ == "__main__":
    path = latest_excel()
    base, rows = read_rows(path)
    text = build_message(path, base, rows, test=os.environ.get("TEST_MODE") == "true")
    print(text)
    if os.environ.get("DRY_RUN") == "true":
        print("(DRY_RUN のため送信しませんでした)")
    else:
        push(text)
