"""ケース面接の問題（case.md）から、解説PDFとLINE用の問題画像を作る。

使い方
  python scripts/build_case.py cases/2026-12-22/case.md

出力（case.md と同じフォルダ）
  case.pdf      問題＋解説（A4）
  problem.png   LINEに載せる問題画像（1080×1350）

case.md の形式
  先頭に --- で囲んだ YAML（title, type, frameworks, minutes, problem, answer, note は任意）、
  その下に解説本文を Markdown で書く（## 見出し、表、> 引用、箇条書きが使える）。
  見本は docs/case_sample.md。

番号（第N問）は cases/ 内のフォルダを日付順に数えて決める。
必要なもの: weasyprint, markdown, pyyaml, pdftoppm（poppler-utils）, 日本語フォント（Noto Sans CJK JP）
"""
import glob
import re
import html
import os
import subprocess
import sys
import tempfile

import markdown
import yaml
from weasyprint import HTML

FONT = "'Noto Sans CJK JP', 'Noto Sans JP', 'IPAGothic', sans-serif"
NAVY = "#1F2A44"
GOLD = "#9C6B30"
CREAM = "#FAF6EF"


def load(path):
    text = open(path, encoding="utf-8").read()
    if not text.startswith("---"):
        sys.exit("case.md の先頭に --- で囲んだ項目がありません")
    _, head, body = text.split("---", 2)
    meta = yaml.safe_load(head)
    for k in ("title", "type", "frameworks", "minutes", "problem", "answer"):
        if not meta.get(k):
            sys.exit(f"case.md に {k} がありません")
    return meta, body


def case_number(path):
    folder = os.path.basename(os.path.dirname(os.path.abspath(path)))
    folders = sorted(d for d in os.listdir("cases") if os.path.isdir(os.path.join("cases", d)) and not d.startswith("_"))
    return folders.index(folder) + 1 if folder in folders else len(folders) + 1


def esc(s):
    return html.escape(str(s).strip()).replace("\n", "<br>")


PDF_CSS = f"""
@page {{ size: A4; margin: 16mm 15mm 16mm 15mm;
  @bottom-center {{ content: counter(page) " / " counter(pages); font-family: {FONT}; font-size: 8pt; color: #888; }} }}
body {{ font-family: {FONT}; font-size: 10pt; line-height: 1.7; color: #222; }}
.kicker {{ color: {GOLD}; font-weight: 700; font-size: 9pt; letter-spacing: .08em; }}
h1 {{ font-size: 19pt; color: {NAVY}; margin: 2mm 0 1mm; line-height: 1.35; }}
.tags span {{ display: inline-block; background: {CREAM}; color: {NAVY}; border: 1px solid #E5D9C4;
  border-radius: 10px; padding: 0 8px; margin-right: 4px; font-size: 8.5pt; }}
.box {{ border-radius: 6px; padding: 4mm 5mm; margin: 5mm 0 3mm; }}
.problem {{ background: {CREAM}; border-left: 4px solid {GOLD}; }}
.answer {{ background: #EEF1F7; border-left: 4px solid {NAVY}; }}
.box .label {{ font-weight: 700; font-size: 9pt; color: {GOLD}; margin-bottom: 1mm; }}
.answer .label {{ color: {NAVY}; }}
.note {{ font-size: 8.5pt; color: #777; margin-top: 1mm; }}
.try {{ font-size: 9pt; color: #555; text-align: center; border-top: 1px dashed #bbb; border-bottom: 1px dashed #bbb;
  padding: 2mm 0; margin: 4mm 0; }}
h2 {{ font-size: 13pt; color: {NAVY}; border-bottom: 2px solid {NAVY}; padding-bottom: 1mm; margin: 7mm 0 3mm; }}
h3 {{ font-size: 11pt; color: {NAVY}; margin: 5mm 0 2mm; }}
table {{ border-collapse: collapse; width: 100%; margin: 2mm 0 4mm; font-size: 9pt; page-break-inside: auto; }}
tr {{ page-break-inside: avoid; }}
th {{ background: {NAVY}; color: #fff; text-align: left; padding: 1.5mm 2mm; font-weight: 700; }}
td {{ border-bottom: 1px solid #DDD; padding: 1.5mm 2mm; vertical-align: top; }}
tr:nth-child(even) td {{ background: #FAFAFA; }}
blockquote {{ margin: 2mm 0 4mm; padding: 3mm 4mm; background: {CREAM}; border-radius: 6px; border: none; }}
blockquote p {{ margin: 0; }}
ul, ol {{ padding-left: 5mm; margin: 1mm 0 3mm; }}
li {{ margin-bottom: 1mm; }}
strong {{ color: {NAVY}; }}
.nw {{ white-space: nowrap; }}
p {{ margin: 1.5mm 0; }}
"""


def build_pdf(meta, body, no, out):
    body_html = markdown.markdown(body, extensions=["tables", "sane_lists"])
    # 短いセル（「顧客」「高」「30秒」など）は折り返さない
    body_html = re.sub(r"<(td|th)([^>]*)>([^<]{1,8})</\1>", r'<\1\2 class="nw">\3</\1>', body_html)
    note = f'<div class="note">※{esc(meta["note"])}</div>' if meta.get("note") else ""
    doc = f"""<html><head><meta charset="utf-8"><style>{PDF_CSS}</style></head><body>
<div class="kicker">ケース面接 練習問題 第{no}問</div>
<h1>{esc(meta['title'])}</h1>
<div class="tags"><span>{esc(meta['type'])}</span><span>{esc(meta['frameworks'])}</span><span>目安 {esc(meta['minutes'])}分</span></div>
<div class="box problem"><div class="label">問題</div>{esc(meta['problem'])}{note}</div>
<div class="try">まずは{esc(meta['minutes'])}分、自分で考えてから先を読もう</div>
<div class="box answer"><div class="label">答えの骨子</div>{esc(meta['answer'])}</div>
{body_html}
</body></html>"""
    HTML(string=doc, base_url=".").write_pdf(out)


def build_png(meta, no, out):
    n = len(str(meta["problem"]).strip())
    size = 44 if n <= 150 else 40 if n <= 210 else 36 if n <= 260 else 32 if n <= 320 else 28
    css = f"""
@page {{ size: 1080px 1350px; margin: 0; }}
body {{ margin: 0; font-family: {FONT}; background: {CREAM}; }}
.wrap {{ position: relative; height: 1350px; box-sizing: border-box; padding: 80px 80px 0; }}
.kicker {{ color: {GOLD}; font-weight: 700; font-size: 30px; letter-spacing: .1em; }}
h1 {{ color: {NAVY}; font-size: 54px; line-height: 1.3; margin: 16px 0 24px; }}
.tags span {{ display: inline-block; background: #fff; color: {NAVY}; border: 2px solid #E5D9C4; border-radius: 30px;
  padding: 4px 22px; margin-right: 12px; font-size: 26px; }}
.q {{ background: #fff; border-left: 10px solid {GOLD}; border-radius: 14px; padding: 40px 44px; margin-top: 44px;
  font-size: {size}px; line-height: 1.75; color: #222; }}
.note {{ font-size: 22px; color: #888; margin-top: 14px; }}
.foot {{ position: absolute; left: 0; right: 0; bottom: 0; height: 130px; background: {NAVY}; color: #fff;
  font-size: 30px; font-weight: 700; text-align: center; line-height: 130px; }}
.foot b {{ color: #E9C98F; }}
"""
    note = f'<div class="note">※{esc(meta["note"])}</div>' if meta.get("note") else ""
    doc = f"""<html><head><meta charset="utf-8"><style>{css}</style></head><body><div class="wrap">
<div class="kicker">ケース面接 練習問題 第{no}問</div>
<h1>{esc(meta['title'])}</h1>
<div class="tags"><span>{esc(meta['type'])}</span><span>{esc(meta['frameworks'])}</span><span>目安 {esc(meta['minutes'])}分</span></div>
<div class="q">{esc(meta['problem'])}{note}</div>
<div class="foot">まず{esc(meta['minutes'])}分で解いてから、<b>解説PDF</b>へ</div>
</div></body></html>"""
    with tempfile.TemporaryDirectory() as tmp:
        pdf = os.path.join(tmp, "p.pdf")
        HTML(string=doc).write_pdf(pdf)
        info = subprocess.run(["pdfinfo", pdf], capture_output=True, text=True, check=True).stdout
        if int(info.split("Pages:")[1].split()[0]) != 1:
            sys.exit("問題文が長すぎて画像1枚に収まりません。problem を短くしてください")
        subprocess.run(["pdftoppm", "-png", "-r", "96", "-singlefile", pdf, out[:-4]], check=True)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    path = sys.argv[1]
    meta, body = load(path)
    no = case_number(path)
    folder = os.path.dirname(path)
    build_pdf(meta, body, no, os.path.join(folder, "case.pdf"))
    build_png(meta, no, os.path.join(folder, "problem.png"))
    print(f"第{no}問を作りました: {folder}/case.pdf, {folder}/problem.png")
