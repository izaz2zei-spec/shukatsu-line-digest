# shukatsu-line-digest

28卒向けの本選考・インターンの締切情報を毎週日曜にまとめ、LINEグループに投稿する仕組みです。

## ファイル構成

| パス | 中身 |
|---|---|
| `companies.xlsx` | 対象企業のリスト。毎回この「状態=対象」の全企業の締切を確認します |
| `data/digest_YYYY-MM-DD.json` | 各回に集めた締切情報（Excelの元データ） |
| `output/28sotsu_shimekiri_YYYY-MM-DD.xlsx` | 各回の締切まとめ（締切が近い順） |
| `scripts/build_digest.py` | 締切情報のJSONから締切まとめExcelを作るスクリプト |
| `scripts/companies_io.py` | 企業リストExcelの読み書き |
| `scripts/post_line.py` | 最新のExcelを読んで、要約とリンクをLINEに投稿するスクリプト |
| `.github/workflows/post-to-line.yml` | Excelが追加されたら自動で投稿するGitHub Actions |

## 企業を追加・除外するとき

1. `companies.xlsx` を開き、右上の「…」→「Download」でダウンロード
2. Excelで編集して保存
   - 追加：一番下の行に、「企業名」「枠」「状態」の3つを入れる（枠・状態はプルダウン）。年収などは空欄でOK（ジョブが調べて記入）
   - 除外：行は消さずに、「状態」を「対象外」にする
   - 定番人気は平均年収600万円以上の企業だけが掲載されます。年収に関係なく載せたい企業は「穴場」に
3. リポジトリのトップで「Add file」→「Upload files」から、同じファイル名でアップロードして「Commit changes」（上書きされます）

企業リストを更新しても、LINEには投稿されません。

## 掲載ルール

- 基準日から約1か月以内に締切がある募集を掲載
- 「定番人気」枠は平均年収（参考値）600万円以上の企業のみ
- 平均年収は口コミサイト・就活サイトの参考値。出典はExcelの「年収の出典」列に記載
- 締切は就活サイトの掲載情報をもとにしているため、応募前に各社のマイページで要確認

## テスト投稿

Actions タブ →「LINEに締切まとめを投稿」→「Run workflow」で、最新のExcelを【テスト】つきで投稿できます。

## 必要なSecret

- `LINE_CHANNEL_ACCESS_TOKEN`：LINEのチャネルアクセストークン（長期）
- `LINE_GROUP_ID`：投稿先のLINEグループID
