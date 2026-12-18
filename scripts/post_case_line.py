"""cases/ の最新の問題を、LINEグループに「案内文（解説PDFのリンクつき）＋問題画像」で投稿する。

環境変数
  LINE_CHANNEL_ACCESS_TOKEN  LINEのチャネルアクセストークン（GitHubのSecret）
  LINE_GROUP_ID              投稿先のグループID（GitHubのSecret）
  GITHUB_REPOSITORY          owner/repo（GitHub Actionsが自動で設定）
  FILE_REF                   ファイルを配信するコミットのSHA（なければ main）
  TEST_MODE                  "true" なら先頭に【テスト】をつける
  DRY_RUN                    "true" ならLINEに送らず内容を表示するだけ

PDFと画像は jsDelivr（GitHubのファイルをそのままブラウザで開ける形で配信するCDN）のURLで渡す。
コミットのSHAを指定するので、内容が後から変わることはない。
"""
import json
import os
import sys
import urllib.parse
import urllib.request

sys.path.insert(0, os.path.dirname(__file__))
from build_case import case_number, load  # noqa: E402


def latest_case():
    folders = sorted(d for d in os.listdir("cases") if os.path.isdir(os.path.join("cases", d)) and not d.startswith("_"))
    for d in reversed(folders):
        p = os.path.join("cases", d)
        if os.path.exists(os.path.join(p, "case.pdf")) and os.path.exists(os.path.join(p, "problem.png")):
            return p
    sys.exit("cases/ に case.pdf と problem.png がそろったフォルダがありません")


def cdn(path):
    repo = os.environ.get("GITHUB_REPOSITORY", "OWNER/REPO")
    ref = os.environ.get("FILE_REF") or "main"
    return f"https://cdn.jsdelivr.net/gh/{repo}@{ref}/" + urllib.parse.quote(path)


def build_messages(folder, test=False):
    meta, _ = load(os.path.join(folder, "case.md"))
    no = case_number(os.path.join(folder, "case.md"))
    lines = []
    if test:
        lines.append("【テスト】")
    lines += [
        f"■ ケース面接 練習問題 第{no}問",
        f"「{meta['title']}」",
        f"{meta['type']}｜{meta['frameworks']}｜目安{meta['minutes']}分",
        "",
        f"画像の問題を、まずは{meta['minutes']}分で自分で解いてみてください。",
        "解けたら、解説PDFで答え合わせ👇",
        cdn(f"{folder}/case.pdf"),
        "",
        "解いた答えをこのグループに投稿してもOKです！",
    ]
    text = "\n".join(lines)
    img = cdn(f"{folder}/problem.png")
    return text, [
        {"type": "text", "text": text},
        {"type": "image", "originalContentUrl": img, "previewImageUrl": img},
    ]


def push(messages):
    token = os.environ["LINE_CHANNEL_ACCESS_TOKEN"].strip()
    group = os.environ["LINE_GROUP_ID"].strip()
    body = json.dumps({"to": group, "messages": messages}).encode("utf-8")
    req = urllib.request.Request(
        "https://api.line.me/v2/bot/message/push",
        data=body,
        headers={"Content-Type": "application/json", "Authorization": f"Bearer {token}"},
        method="POST",
    )
    with urllib.request.urlopen(req) as res:
        print("LINE API:", res.status)


if __name__ == "__main__":
    folder = latest_case()
    text, messages = build_messages(folder, test=os.environ.get("TEST_MODE") == "true")
    print(text)
    print("画像:", messages[1]["originalContentUrl"])
    if os.environ.get("DRY_RUN") == "true":
        print("(DRY_RUN のため送信しませんでした)")
    else:
        push(messages)
