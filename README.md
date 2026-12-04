# ITニュース朝刊

Claude の定期実行が毎朝、Web 検索で国内外のITニュースを自分で探して上位10件を要約し、6時ごろまでに HTML にして保存するリポジトリです。新しい号が main に push されると、GitHub Actions が Discord に見出しとリンクを送ります。

## 構成

| パス | 内容 |
| --- | --- |
| `CLAUDE.md` | 毎朝の手順（ニュースの探し方・選び方・出力形式） |
| `data/YYYY-MM-DD.json` | その日の10件の要約データ |
| `template/page.html` | HTMLテンプレート |
| `scripts/build.py` | JSON を検証して HTML を生成 |
| `scripts/fetch_feeds.py` | RSSフィードと記事本文を直接取得（見落とし確認・本文確認用） |
| `scripts/recent_items.py` | 過去の号の見出し一覧と、今日の号との重複チェック |
| `scripts/notify_discord.py` | その日の号を Discord の Webhook に送る |
| `.github/workflows/discord-notify.yml` | 新しい号の push で Discord 送信を実行 |
| `docs/index.html` | 最新号 |
| `docs/daily/YYYY-MM-DD.html` | 各日の号 |
| `docs/archive.html` | バックナンバー一覧 |

## 手動で作る

```
python3 scripts/build.py            # 最新の data から生成
python3 scripts/build.py 2026-11-03 # 日付を指定
```

## スマホで見る

GitHub Pages を `main` ブランチの `/docs` フォルダで公開すると、`docs/index.html` がそのまま最新号のページになります。

公開後の URL: https://yu04401.github.io/cluade-it-news/ （最新号）、`/daily/YYYY-MM-DD.html`（各日の号）

スケジュール実行のクラウド環境では、フィードの各ドメインをネットワークの許可ドメインに入れておく必要があります。

## Discord に送る

1. Discord で送りたいチャンネルの設定 → 連携サービス → ウェブフック → 新しいウェブフック を作り、URL をコピーする。
2. GitHub のこのリポジトリの Settings → Secrets and variables → Actions → New repository secret で、名前 `DISCORD_WEBHOOK_URL`、値にコピーした URL を登録する。
3. Actions タブの「Discord に朝刊を送る」→ Run workflow で試しに最新号を送れる。

シークレットが未設定のあいだは、ワークフローは何も送らずに成功で終わります。
