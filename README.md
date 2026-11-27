# shukatsu-line-digest

28卒向けの本選考・インターンの締切情報を2週間ごとにまとめ、LINEグループに投稿する仕組みです。

## ファイル構成

| パス | 中身 |
|---|---|
| `companies.csv` | 対象企業のリスト。毎回この「有効=TRUE」の全企業の締切を確認します |
| `output/28sotsu_shimekiri_YYYY-MM-DD.xlsx` | 各回の締切まとめ（締切が近い順） |
| `scripts/post_line.py` | 最新のExcelを読んで、要約とリンクをLINEに投稿するスクリプト |
| `.github/workflows/post-to-line.yml` | Excelが追加されたら自動で投稿するGitHub Actions |

## 企業を追加・除外するとき

`companies.csv` をGitHub上で開き、鉛筆マーク（Edit）から編集します。

- 追加：最後の行に1行足し、「追加者」を `手動`、「有効」を `TRUE` にする
- 除外：行は消さず、「有効」を `FALSE` にする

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
