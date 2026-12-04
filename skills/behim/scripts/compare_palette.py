#!/usr/bin/env python3
"""Compare the colours actually used in an output against a Style DNA palette.

Usage:
    python compare_palette.py --dna style-dna.json OUTPUT [OUTPUT ...]
                              [--threshold 12] [--json]

OUTPUT may be:
  * text files (.css .scss .html .svg .js .jsx .tsx .vue .json .md): CSS
    colours (#rgb, #rgba, #rrggbb, #rrggbbaa, rgb(), rgba(), hsl(), hsla())
    are collected with their occurrence counts; named colours and var()
    values are not resolved;
  * images (.png, or .jpg/.webp with optional Pillow): a measured palette is
    extracted (see analyze_palette.py) and weighted by area share.

--dna accepts a Style DNA or a library profile (its "dna" is used).

For every output colour the nearest DNA swatch is found by CIE76 delta E.
Colours farther than --threshold (default 12; ~2.3 is a just-noticeable
difference) are reported as OFF-PALETTE. DNA swatches never matched are
reported as UNUSED. This is evidence for the critic, not a verdict:
derived tints, photographs and antialiasing legitimately add colours.

Exit codes: 0 no off-palette colours, 1 off-palette colours found, 2 input error.
"""

from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from pathlib import Path

from behim_lib import InputError, load_json
from image_io import css_colours, delta_e, hex_to_rgb, rgb_to_hex

TEXT_SUFFIXES = {".css", ".scss", ".sass", ".less", ".html", ".htm", ".svg", ".js", ".jsx", ".ts", ".tsx", ".vue", ".json", ".md"}
IMAGE_SUFFIXES = {".png", ".jpg", ".jpeg", ".webp", ".gif"}
MAX_TEXT_BYTES = 5 * 1024 * 1024


def dna_palette(path: str) -> list[dict]:
    data = load_json(path)
    if isinstance(data, dict) and "dna" in data and "kind" in data:
        data = data["dna"]
    try:
        swatches = data["visual_language"]["color"]["palette"]["swatches"]
    except (KeyError, TypeError):
        raise InputError(f"{path}: no visual_language.color.palette.swatches to compare against")
    return swatches


def colours_from_text(path: Path) -> Counter:
    if path.stat().st_size > MAX_TEXT_BYTES:
        raise InputError(f"{path}: text file larger than 5 MB")
    text = path.read_text(encoding="utf-8", errors="replace")
    found: Counter = Counter()
    for rgb, alpha in css_colours(text):
        if alpha > 0:  # fully transparent values add no colour
            found[rgb_to_hex(rgb)] += 1
    return found


def colours_from_image(path: Path) -> Counter:
    from analyze_palette import extract
    result = extract([str(path)], 8)
    return Counter({s["hex"]: round(s["share"] * 1000) for s in result["swatches"]})


def compare(dna_path: str, outputs: list[str], threshold: float = 12.0) -> dict:
    swatches = dna_palette(dna_path)
    dna_rgbs = [(s["hex"].upper(), hex_to_rgb(s["hex"]), s.get("role", "")) for s in swatches]
    used: Counter = Counter()
    for o in outputs:
        p = Path(o)
        if not p.is_file():
            raise InputError(f"{p}: file not found")
        suffix = p.suffix.lower()
        if suffix in TEXT_SUFFIXES:
            used.update(colours_from_text(p))
        elif suffix in IMAGE_SUFFIXES:
            used.update(colours_from_image(p))
        else:
            raise InputError(f"{p}: unsupported file type '{suffix}'")
    rows = []
    matched: set[str] = set()
    for hx, count in sorted(used.items(), key=lambda kv: (-kv[1], kv[0])):
        rgb = hex_to_rgb(hx)
        best = min(dna_rgbs, key=lambda d: delta_e(rgb, d[1]))
        de = delta_e(rgb, best[1])
        on = de <= threshold
        if on:
            matched.add(best[0])
        rows.append({"colour": hx, "weight": count, "nearest": best[0], "nearest_role": best[2],
                     "delta_e": round(de, 1), "on_palette": on})
    unused = [{"hex": h, "role": r} for h, _rgb, r in dna_rgbs if h not in matched]
    return {"threshold": threshold, "colours": rows,
            "off_palette": [r for r in rows if not r["on_palette"]], "unused_dna_swatches": unused}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Compare output colours against a Style DNA palette.")
    parser.add_argument("outputs", nargs="+")
    parser.add_argument("--dna", required=True)
    parser.add_argument("--threshold", type=float, default=12.0)
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)
    if args.threshold <= 0:
        parser.error("--threshold must be positive")
    try:
        result = compare(args.dna, args.outputs, args.threshold)
    except InputError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps(result, indent=2))
    else:
        for r in result["colours"]:
            mark = "ok " if r["on_palette"] else "OFF"
            print(f"{mark} {r['colour']}  x{r['weight']:<5} nearest {r['nearest']} ({r['nearest_role'] or '-'})  dE {r['delta_e']}")
        if result["unused_dna_swatches"]:
            print("unused DNA swatches: " + ", ".join(f"{u['hex']} ({u['role']})" for u in result["unused_dna_swatches"]))
        print(f"{len(result['off_palette'])} off-palette colour(s) at threshold dE {result['threshold']}")
    return 1 if result["off_palette"] else 0


if __name__ == "__main__":
    sys.exit(main())
