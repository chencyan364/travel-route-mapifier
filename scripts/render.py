#!/usr/bin/env python3
"""Render a Leaflet route map from a days.json file.

Pure stdlib. Reads JSON describing a multi-day route, injects it into
``assets/template.html`` and writes a single-file HTML (Leaflet is loaded
from a CDN by the template itself, so there are no extra assets to ship).

Usage
-----
    python render.py <days.json> <output.html> [--title "..."] [--subtitle "..."]
    python render.py --stdin <output.html> [--title "..."] [--subtitle "..."]
    cat days.json | python render.py --stdin tour.html --title "标题"

The input JSON may be either a list of day objects, or an object of the
form ``{"title": "...", "subtitle": "...", "days": [...]}`` (in which
case ``--title`` / ``--subtitle`` are ignored unless the embedded values
are empty).

JSON shape expected for each day::

    {
      "day": 1,                    # int, 1-based
      "color": "#27ae60",          # optional, falls back to the 10-color cycle
      "name": "D1 集合日",          # optional, defaults to "D{day}"
      "points": [
        {"name": "...", "label": "...", "lat": 41.76, "lng": 86.10, "info": "..."}
      ]
    }
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Iterable, List

# --- Defaults ---------------------------------------------------------------

# 10-color palette, mirrors references/extraction-rules.md §5. Used when a
# day object doesn't carry its own ``color``.
DAY_COLORS: List[str] = [
    "#27ae60", "#2980b9", "#16a085", "#f39c12", "#d35400",
    "#8e44ad", "#c0392b", "#e74c3c", "#9b59b6", "#34495e",
]

SCRIPT_DIR = Path(__file__).resolve().parent
TEMPLATE_PATH = SCRIPT_DIR.parent / "assets" / "template.html"

# --- I/O helpers ------------------------------------------------------------


def _configure_stdio() -> None:
    """Avoid UnicodeEncodeError on Windows consoles that default to GBK."""
    if hasattr(sys.stdout, "buffer"):
        import io
        sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
        sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding="utf-8")


def load_json(source: str | None, *, use_stdin: bool) -> Any:
    """Load JSON from a file path, or from stdin when ``use_stdin`` is True."""
    if use_stdin:
        return json.loads(sys.stdin.read())
    if not source:
        raise ValueError("either a JSON file path or --stdin is required")
    text = Path(source).read_text(encoding="utf-8")
    return json.loads(text)


def _unwrap(data: Any) -> tuple[List[dict], dict]:
    """Return (days, extras) where extras may carry title/subtitle."""
    if isinstance(data, dict) and "days" in data:
        days = data.get("days") or []
        extras = {k: v for k, v in data.items() if k != "days"}
        return days, extras
    if isinstance(data, list):
        return data, {}
    raise ValueError(
        "input JSON must be a list of day objects, or an object with a 'days' key"
    )


def _normalize_days(days: Iterable[dict]) -> List[dict]:
    """Fill in defaults so the template can rely on every field being present."""
    normalized: List[dict] = []
    for idx, day in enumerate(days, start=1):
        day_num = int(day.get("day", idx))
        normalized.append({
            "day": day_num,
            "color": day.get("color") or DAY_COLORS[(day_num - 1) % len(DAY_COLORS)],
            "name": day.get("name") or f"D{day_num}",
            "points": list(day.get("points") or []),
        })
    return normalized


# --- Core render ------------------------------------------------------------


def render(
    days: List[dict],
    output: Path,
    *,
    title: str,
    subtitle: str,
    template_path: Path = TEMPLATE_PATH,
) -> None:
    if not template_path.exists():
        raise FileNotFoundError(f"template not found: {template_path}")

    normalized = _normalize_days(days)
    if not normalized:
        raise ValueError("no days to render (input 'days' is empty)")

    template = template_path.read_text(encoding="utf-8")
    last_day = normalized[-1]["day"]
    payload = json.dumps(normalized, ensure_ascii=False)

    html = (
        template
        .replace("__TITLE__", title)
        .replace("__SUBTITLE__", subtitle)
        .replace("__LAST_DAY__", str(last_day))
        .replace("__DAYS_JSON__", payload)
    )
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(html, encoding="utf-8")
    print(f"[OK] wrote {output} ({len(html)} bytes, {len(normalized)} days)")


# --- CLI --------------------------------------------------------------------


def _build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        description="Render a Leaflet route map from a days.json file."
    )
    p.add_argument("json", nargs="?", help="path to days.json")
    p.add_argument("output", help="output HTML path")
    p.add_argument("--stdin", action="store_true", help="read JSON from stdin")
    p.add_argument("--title", default="旅游路线图")
    p.add_argument("--subtitle", default="")
    return p


def main(argv: list[str] | None = None) -> int:
    _configure_stdio()
    args = _build_parser().parse_args(argv)

    if not args.stdin and not args.json:
        print("error: provide a JSON file or use --stdin", file=sys.stderr)
        return 2

    raw = load_json(args.json, use_stdin=args.stdin)
    days, extras = _unwrap(raw)

    title = extras.get("title") or args.title
    subtitle = extras.get("subtitle") or args.subtitle

    render(days, Path(args.output), title=title, subtitle=subtitle)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
