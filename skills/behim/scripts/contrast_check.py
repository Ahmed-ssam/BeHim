#!/usr/bin/env python3
"""WCAG 2.2 contrast checker (relative luminance, SC 1.4.3 / 1.4.6 / 1.4.11).

Usage:
    python contrast_check.py FOREGROUND BACKGROUND [--json]
    python contrast_check.py --pairs pairs.json [--json]

Colours are hex: #rgb or #rrggbb. pairs.json is a list of
    {"name": "body text", "fg": "#111", "bg": "#fff", "use": "text|large-text|ui"}
"use" selects the threshold that must pass: text 4.5, large-text 3.0, ui 3.0
(non-text contrast). Default is "text".

Formula (W3C Understanding SC 1.4.3, sRGB): channel c = v/255;
c <= 0.04045 ? c/12.92 : ((c+0.055)/1.055)^2.4; L = 0.2126R+0.7152G+0.0722B;
ratio = (Llight+0.05)/(Ldark+0.05). Ratios are NOT rounded before comparison.

Exit codes: 0 all required thresholds pass, 1 at least one fails, 2 input error.
"""

from __future__ import annotations

import argparse
import json
import re
import sys

from behim_lib import InputError, load_json

HEX = re.compile(r"^#?([0-9a-fA-F]{3}|[0-9a-fA-F]{6})$")
THRESHOLDS = {"text": 4.5, "large-text": 3.0, "ui": 3.0}


def parse_hex(value: str) -> tuple[int, int, int]:
    m = HEX.match(value.strip())
    if not m:
        raise InputError(f"'{value}' is not a hex colour like #1a1a1a or #fff")
    h = m.group(1)
    if len(h) == 3:
        h = "".join(ch * 2 for ch in h)
    return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)


def _channel(v: int) -> float:
    c = v / 255
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def luminance(rgb: tuple[int, int, int]) -> float:
    r, g, b = (_channel(v) for v in rgb)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast_ratio(fg: str, bg: str) -> float:
    l1, l2 = luminance(parse_hex(fg)), luminance(parse_hex(bg))
    hi, lo = max(l1, l2), min(l1, l2)
    return (hi + 0.05) / (lo + 0.05)


def assess(fg: str, bg: str, use: str = "text") -> dict:
    if use not in THRESHOLDS:
        raise InputError(f"use must be one of {sorted(THRESHOLDS)}")
    ratio = contrast_ratio(fg, bg)
    return {
        "fg": fg, "bg": bg, "use": use,
        "ratio": round(ratio, 2),
        "required": THRESHOLDS[use],
        "pass": ratio >= THRESHOLDS[use],
        "aa_text": ratio >= 4.5, "aa_large_text": ratio >= 3.0,
        "aaa_text": ratio >= 7.0, "ui_non_text": ratio >= 3.0,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="WCAG contrast checker.")
    parser.add_argument("fg", nargs="?")
    parser.add_argument("bg", nargs="?")
    parser.add_argument("--use", choices=sorted(THRESHOLDS), default="text")
    parser.add_argument("--pairs", help="JSON file with a list of pairs")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)
    try:
        if args.pairs:
            items = load_json(args.pairs)
            if not isinstance(items, list):
                raise InputError("pairs file must contain a JSON list")
            results = [{"name": it.get("name", f"pair {i + 1}"), **assess(it["fg"], it["bg"], it.get("use", "text"))}
                       for i, it in enumerate(items)]
        elif args.fg and args.bg:
            results = [{"name": "pair", **assess(args.fg, args.bg, args.use)}]
        else:
            parser.error("give FOREGROUND BACKGROUND or --pairs FILE")
    except (InputError, KeyError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps(results, indent=2))
    else:
        for r in results:
            mark = "PASS" if r["pass"] else "FAIL"
            print(f"{mark}  {r['ratio']:>5.2f}:1  need {r['required']}:1 ({r['use']})  {r['fg']} on {r['bg']}  {r['name']}")
    return 0 if all(r["pass"] for r in results) else 1


if __name__ == "__main__":
    sys.exit(main())
