#!/usr/bin/env python3
"""渲染路线图 HTML。

Usage:
    python render.py <days.json> <output.html> [--title "..."] [--subtitle "..."]
    python render.py --stdin <output.html> [--title "..."] [--subtitle "..."]

模板路径：assets/template.html（与脚本同目录的上一级）
"""
import argparse
import json
import sys
from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parent.parent
TEMPLATE = SKILL_ROOT / "assets" / "template.html"


def render(days: list, output: Path, title: str, subtitle: str) -> None:
    template = TEMPLATE.read_text(encoding="utf-8")
    last_day = days[-1]["day"] if days else 1
    html = (
        template
        .replace("__TITLE__", title)
        .replace("__SUBTITLE__", subtitle)
        .replace("__LAST_DAY__", str(last_day))
        .replace("__DAYS_JSON__", json.dumps(days, ensure_ascii=False))
    )
    output.write_text(html, encoding="utf-8")
    try:
        print(f"[OK] wrote {output} ({len(html)} bytes, {len(days)} days)")
    except UnicodeEncodeError:
        print(f"[OK] wrote {output} ({len(html)} bytes, {len(days)} days)")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("json", nargs="?", help="days.json 路径")
    ap.add_argument("output", help="输出 HTML 路径")
    ap.add_argument("--stdin", action="store_true", help="从 stdin 读 JSON")
    ap.add_argument("--title", default="旅游路线图")
    ap.add_argument("--subtitle", default="")
    args = ap.parse_args()

    if args.stdin:
        data = json.loads(sys.stdin.read())
    else:
        if not args.json:
            ap.error("需要 days.json 或 --stdin")
        data = json.loads(Path(args.json).read_text(encoding="utf-8"))

    # 兼容 {days: [...]} 包装或纯 [...]
    if isinstance(data, dict) and "days" in data:
        days = data["days"]
        title = data.get("title") or args.title
        subtitle = data.get("subtitle") or args.subtitle
    else:
        days = data
        title, subtitle = args.title, args.subtitle

    render(days, Path(args.output), title, subtitle)


if __name__ == "__main__":
    main()
