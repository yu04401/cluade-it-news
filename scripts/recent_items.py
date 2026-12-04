#!/usr/bin/env python3
"""過去の号に載せた記事を一覧し、今日の号との重複を調べる。

使い方:
    python3 scripts/recent_items.py                      # 直近3号の見出しとURLを表示
    python3 scripts/recent_items.py --days 5
    python3 scripts/recent_items.py --check 2026-12-06   # data/2026-12-06.json と直近の号を突き合わせる

--check は、同じURL、または見出しがよく似た記事を「DUP?」として出力する。
続報（新しい事実が加わったもの）なら残してよいが、同じ内容の繰り返しなら差し替える。
"""
import argparse
import json
import re
import sys
from difflib import SequenceMatcher
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def load(date: str) -> dict:
    return json.loads((DATA / f"{date}.json").read_text(encoding="utf-8"))


def norm_url(u: str) -> str:
    u = re.sub(r"^https?://(www\.)?", "", u.strip().lower())
    return u.split("?", 1)[0].split("#", 1)[0].rstrip("/")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--days", type=int, default=3, help="さかのぼる号の数")
    ap.add_argument("--check", metavar="DATE", help="この日の号を過去の号と突き合わせる")
    a = ap.parse_args()

    dates = sorted(p.stem for p in DATA.glob("*.json") if DATE_RE.match(p.stem))
    past = [d for d in dates if not a.check or d < a.check][-a.days:]

    if not a.check:
        for d in reversed(past):
            print(f"## {d}")
            for it in sorted(load(d)["items"], key=lambda x: x["rank"]):
                print(f"- {it['title']}\n  {it['url']}")
            print()
        return 0

    today = load(a.check)["items"]
    old = [(d, it) for d in past for it in load(d)["items"]]
    found = 0
    for it in sorted(today, key=lambda x: x["rank"]):
        for d, o in old:
            same_url = norm_url(it["url"]) == norm_url(o["url"])
            ratio = SequenceMatcher(None, it["title"], o["title"]).ratio()
            if same_url or ratio >= 0.6:
                found += 1
                why = "同じURL" if same_url else f"見出しの類似度 {ratio:.2f}"
                print(f"DUP? {it['rank']}位「{it['title']}」 ← {d}「{o['title']}」（{why}）")
    print(f"確認した過去の号: {', '.join(past) or 'なし'} / 重複の疑い: {found}件")
    return 0


if __name__ == "__main__":
    sys.exit(main())
