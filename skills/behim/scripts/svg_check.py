#!/usr/bin/env python3
"""Lint SVG files for safety, accessibility and logo-readiness.

Usage:
    python svg_check.py FILE.svg [FILE.svg ...] [--logo] [--json]

Always checked
  error    not parseable, root is not <svg>, DOCTYPE/ENTITY present (refused
           for safety), <script>, <foreignObject>, on* event attributes,
           javascript: URLs
  warning  missing viewBox, missing <title>, external http(s) references,
           editor metadata (Inkscape/Sodipodi/Illustrator), file > 200 KB
--logo adds
  error    raster <image> elements, <text> (outline lettering), missing <title>
  warning  strokes (outline them so they scale with the mark), gradients,
           filters/masks/opacity effects (complicate monochrome), more than
           4 distinct colours, more than 400 path commands

Reports element count, path-command count and the distinct fill/stroke
colours, which tells you how many inks a monochrome or spot version needs.
This is a lint, not visual verification: still render the mark at 16/24/32 px.

Exit codes: 0 no errors, 1 errors found, 2 input error.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

from behim_lib import InputError

MAX_BYTES = 5 * 1024 * 1024
LARGE_BYTES = 200 * 1024
EDITOR_NS = ("inkscape", "sodipodi", "adobe.com/illustrator", "ns.adobe.com")
COLOUR_RE = re.compile(r"#(?:[0-9a-fA-F]{3}){1,2}\b|rgba?\([^)]*\)|\b(?:black|white|red|green|blue|yellow|currentColor)\b")
PATH_CMD_RE = re.compile(r"[MmLlHhVvCcSsQqTtAaZz]")


def _local(tag: str) -> str:
    return tag.rsplit("}", 1)[-1] if "}" in tag else tag


def check(path: str | Path, logo: bool = False) -> dict:
    p = Path(path)
    if not p.is_file():
        raise InputError(f"{p}: file not found")
    size = p.stat().st_size
    if size > MAX_BYTES:
        raise InputError(f"{p}: larger than 5 MB")
    raw = p.read_text(encoding="utf-8", errors="replace")
    errors: list[str] = []
    warnings: list[str] = []
    info: dict = {"file": str(p), "bytes": size}

    if re.search(r"<!DOCTYPE|<!ENTITY", raw, flags=re.I):
        errors.append("DOCTYPE/ENTITY declarations are refused (XML entity expansion risk); remove them")
        return {**info, "errors": errors, "warnings": warnings}
    try:
        root = ET.fromstring(raw)
    except ET.ParseError as exc:
        return {**info, "errors": [f"not well-formed XML: {exc}"], "warnings": warnings}
    if _local(root.tag) != "svg":
        errors.append(f"root element is <{_local(root.tag)}>, expected <svg>")

    vb = root.get("viewBox")
    if not vb:
        warnings.append("no viewBox: the graphic will not scale predictably")
    elif len(re.split(r"[\s,]+", vb.strip())) != 4:
        errors.append(f"viewBox '{vb}' must have 4 numbers")

    elements = list(root.iter())
    tags = [_local(e.tag) for e in elements]
    info["elements"] = len(elements)

    if "title" not in tags:
        (errors if logo else warnings).append("no <title>: add one for screen readers (and role=\"img\" on the root)")
    for bad in ("script", "foreignObject"):
        if bad in tags:
            errors.append(f"<{bad}> is not allowed")
    colours: set[str] = set()
    strokes = 0
    path_cmds = 0
    for e in elements:
        tag = _local(e.tag)
        for k, v in e.attrib.items():
            lk = _local(k).lower()
            if lk.startswith("on"):
                errors.append(f"event handler attribute '{lk}' on <{tag}>")
            if lk == "href" and v.strip().lower().startswith("javascript:"):
                errors.append(f"javascript: URL on <{tag}>")
            if lk == "href" and re.match(r"https?://", v.strip(), flags=re.I):
                warnings.append(f"external reference on <{tag}>: {v[:60]}")
        style = e.get("style", "")
        for prop in ("fill", "stroke"):
            val = e.get(prop)
            m = re.search(rf"{prop}\s*:\s*([^;]+)", style)
            if m:
                val = m.group(1).strip()
            if val and val.lower() not in ("none", "transparent") and not val.startswith("url("):
                colours.update(c.lower() for c in COLOUR_RE.findall(val))
                if prop == "stroke":
                    strokes += 1
        if tag == "path":
            path_cmds += len(PATH_CMD_RE.findall(e.get("d", "")))
        if logo and tag == "image":
            errors.append("raster <image> inside a logo; logos must be pure vector")
        if logo and tag == "text":
            errors.append("<text> inside a logo; outline the lettering so it does not depend on installed fonts")
    info["path_commands"] = path_cmds
    info["colours"] = sorted(colours)

    if any(ns in raw for ns in EDITOR_NS) or "metadata" in tags:
        warnings.append("editor metadata present; strip it before delivery")
    if size > LARGE_BYTES:
        warnings.append(f"file is {size // 1024} KB; simplify or optimise")
    if logo:
        if strokes:
            warnings.append(f"{strokes} element(s) use strokes; outline strokes so the mark scales consistently")
        if any(t in tags for t in ("linearGradient", "radialGradient")):
            warnings.append("gradients make monochrome and small-size versions harder; provide a flat version")
        if any(t in tags for t in ("filter", "mask")) or re.search(r"\bopacity\s*[:=]", raw):
            warnings.append("filters, masks or opacity effects complicate monochrome reproduction")
        if len(colours) > 4:
            warnings.append(f"{len(colours)} distinct colours; logos usually need 4 or fewer")
        if path_cmds > 400:
            warnings.append(f"{path_cmds} path commands; simplify for small sizes")
    return {**info, "errors": errors, "warnings": warnings}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Lint SVG files.")
    parser.add_argument("files", nargs="+")
    parser.add_argument("--logo", action="store_true", help="apply stricter logo rules")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)
    try:
        results = [check(f, args.logo) for f in args.files]
    except InputError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps(results, indent=2))
    else:
        for r in results:
            status = "FAIL" if r["errors"] else "ok  "
            extra = f"{r.get('elements', '?')} elements, {r.get('path_commands', 0)} path cmds, colours: {', '.join(r.get('colours', [])) or '-'}"
            print(f"{status} {r['file']}  ({extra})")
            for e in r["errors"]:
                print(f"  error:   {e}")
            for w in r["warnings"]:
                print(f"  warning: {w}")
    return 1 if any(r["errors"] for r in results) else 0


if __name__ == "__main__":
    sys.exit(main())
