#!/usr/bin/env python3
"""その日の号を Discord の Webhook に送る（GitHub Actions 用）。

使い方:
    DISCORD_WEBHOOK_URL=... python3 scripts/notify_discord.py 2026-12-05
    python3 scripts/notify_discord.py 2026-12-05 --dry-run   # 送らずに中身を表示

環境変数:
    DISCORD_WEBHOOK_URL  送信先。未設定なら何もせず正常終了する。
    PAGES_BASE_URL       ページの公開URL（省略時は GITHUB_REPOSITORY から組み立てる）
    WAIT_FOR_PAGE        "1" なら、GitHub Pages にその日のページが出るまで最大5分待つ
"""
import json
import os
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TOP_N = 5
UA = "it-news-digest/1.0"


def pages_base() -> str:
    base = os.environ.get("PAGES_BASE_URL", "").strip()
    if base:
        return base.rstrip("/")
    repo = os.environ.get("GITHUB_REPOSITORY", "yu04401/cluade-it-news")
    owner, name = repo.split("/", 1)
    return f"https://{owner.lower()}.github.io/{name}"


def cut(s: str, n: int) -> str:
    s = " ".join(str(s).split())
    return s if len(s) <= n else s[: n - 1] + "…"


def build_payload(d: dict, page_url: str) -> dict:
    items = sorted(d.get("items", []), key=lambda x: x.get("rank", 99))
    lines = []
    for it in items[:TOP_N]:
        title = cut(it["title"], 90).replace("[", "［").replace("]", "］")
        lines.append(f"**{it['rank']}.** [{title}]({it['url']}) `{it['category']}`")
    rest = len(items) - TOP_N
    more = f"\n\n…ほか{rest}件は[ページ]({page_url})で" if rest > 0 else ""
    desc = f"{cut(d.get('trend', ''), 600)}\n\n" + "\n".join(lines) + more
    return {
        "username": "ITニュース朝刊",
        "allowed_mentions": {"parse": []},
        "embeds": [{
            "title": f"ITニュース朝刊 {d['date']}",
            "url": page_url,
            "description": desc[:4000],
            "color": 0x1F5FBF,
            "footer": {"text": f"{len(items)}件"},
        }],
    }


def wait_for_page(url: str, tries: int = 10, interval: int = 30) -> None:
    for i in range(tries):
        try:
            req = urllib.request.Request(url, method="HEAD", headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=15) as r:
                if r.status == 200:
                    print(f"ページを確認: {url}")
                    return
        except Exception as e:  # noqa: BLE001
            print(f"ページ待ち {i + 1}/{tries}: {e}")
        time.sleep(interval)
    print("ページの公開を確認できませんでしたが、そのまま送ります")


def main() -> int:
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    dry = "--dry-run" in sys.argv
    if not args:
        print("ERROR: 日付を指定してください（YYYY-MM-DD）", file=sys.stderr)
        return 1
    date = args[0]
    src = ROOT / "data" / f"{date}.json"
    if not src.exists():
        print(f"ERROR: {src} がありません", file=sys.stderr)
        return 1
    d = json.loads(src.read_text(encoding="utf-8"))
    page_url = f"{pages_base()}/daily/{date}.html"
    payload = build_payload(d, page_url)

    if dry:
        print(json.dumps(payload, ensure_ascii=False, indent=1))
        return 0

    hook = os.environ.get("DISCORD_WEBHOOK_URL", "").strip()
    if not hook:
        print("DISCORD_WEBHOOK_URL が未設定のため送信しません")
        return 0

    if os.environ.get("WAIT_FOR_PAGE") == "1":
        wait_for_page(page_url)

    body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    req = urllib.request.Request(
        hook, data=body, method="POST",
        headers={"Content-Type": "application/json", "User-Agent": UA},
    )
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            print(f"送信しました: {date}（HTTP {r.status}）")
    except urllib.error.HTTPError as e:
        print(f"ERROR: Discord への送信に失敗（HTTP {e.code}）: {e.read()[:300]!r}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
