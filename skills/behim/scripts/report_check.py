#!/usr/bin/env python3
"""Lint an evaluation report for claims it cannot back up.

Usage:
    python report_check.py EVALUATION.md [--json]

Run it on every report before delivery (core/critic.md, "Claims discipline").
It checks the report against itself, not against the work: it cannot tell
whether a check really happened, only whether the wording claims more than
the recorded method supports.

Errors (exit 1):
  R01 absolute claims: "WCAG compliant", "fully accessible", "pixel-perfect",
      "production-ready", "trademark-safe", "guaranteed", "flawless", ...
  R02 "print-ready" without saying "not print-ready" or "draft" on that line
  R03 visual verification claimed, but no check row used a render, screenshot
      or browser method, or "Inspection tools used" says none
  R04 a check row with no method, a method outside the vocabulary, or a
      "pass" whose method is "not checked"
  R05 numeric quality scores ("8/10", "score: 92", "95% quality")
  R06 a required section is missing or still holds template placeholders
  R07 "Remaining limitations" is empty
Warnings:
  W01 a device, browser or assistive technology is named as tested; make sure
      it really was, and give the version
  W02 a blocking check passed by code review alone; say "pass (code review)"
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

from behim_lib import InputError

REQUIRED_SECTIONS = ["Intended Style DNA", "Principles", "Checks", "Issues", "Originality", "Remaining limitations"]
METHODS = ("script", "screenshot", "render", "browser", "dom", "code review", "inspection", "not checked",
           "measurement", "simulation", "manual", "user")
VISUAL_METHODS = ("screenshot", "render", "browser", "dom")
ABSOLUTE = re.compile(
    r"\b(wcag[- ]?(2\.\d )?(aa |aaa )?compliant|fully accessible|100\s?% accessible|accessible to (all|everyone)|"
    r"pixel[- ]perfect|production[- ]ready|flawless|bullet[- ]?proof|trademark[- ](safe|clear(ed)?)|"
    r"legally (safe|clear)|guaranteed?( to be)? original|no copyright (issues|risk)|works (on|in) all browsers|"
    r"perfect(ly)? accessible|fully responsive on all devices)\b", re.I)
PRINT_READY = re.compile(r"\bprint[- ]ready\b", re.I)
VISUAL_CLAIM = re.compile(r"\bvisually verified\b|\bvisual verification:\s*\**\s*yes\b", re.I)
SCORE = re.compile(r"\b\d{1,2}\s?/\s?10\b|\b(score|rating|grade|quality)\s*[:=]?\s*\d{1,3}\s*(%|/100|points)?|"
                   r"\b\d{1,3}\s?%\s+(quality|fidelity|on[- ]brand|on[- ]style|original)\b", re.I)
TESTED_ON = re.compile(r"\btested (on|in|with) (safari|ios|iphone|android|firefox|edge|chrome|voiceover|nvda|jaws|"
                       r"talkback|a screen reader|screen readers)\b", re.I)
PLACEHOLDER = re.compile(r"<[^>\n]{2,60}>|YYYY-MM-DD|^\s*\|?\s*…\s*\|", re.M)
REAL_TAGS = {
    "a", "abbr", "article", "aside", "b", "blockquote", "body", "br", "button", "caption", "circle", "code", "defs",
    "desc", "details", "dialog", "div", "ellipse", "em", "figcaption", "figure", "footer", "foreignobject", "form",
    "g", "h1", "h2", "h3", "h4", "h5", "h6", "head", "header", "hr", "html", "i", "iframe", "image", "img", "input",
    "kbd", "label", "li", "line", "lineargradient", "link", "main", "mask", "meta", "nav", "ol", "option", "p",
    "path", "picture", "polygon", "polyline", "pre", "radialgradient", "rect", "script", "section", "select",
    "small", "source", "span", "strong", "style", "sub", "summary", "sup", "svg", "symbol", "table", "tbody", "td",
    "text", "textarea", "th", "thead", "title", "tr", "tspan", "ul", "use", "video",
}
NEGATED = re.compile(r"\b(not|never|no|isn't|is not|cannot|can't|without|avoid|banned)\b", re.I)
# A negation directly before a claim ("**not** visually verified", "not yet visually verified"),
# but not one earlier in the sentence ("No issues; visually verified").
NEGATED_JUST_BEFORE = re.compile(r"\b(not|never|no|isn't|wasn't|without)\b(\W+(yet|been|fully|actually))?\W*$", re.I)


def sections(text: str) -> dict[str, str]:
    out, cur, buf = {}, None, []
    for line in text.splitlines():
        m = re.match(r"^##\s+(?:\d+\.\s*)?(.+?)\s*$", line)
        if m:
            if cur is not None:
                out[cur] = "\n".join(buf)
            cur, buf = m.group(1), []
        elif cur is not None:
            buf.append(line)
    if cur is not None:
        out[cur] = "\n".join(buf)
    return out


def table_rows(body: str) -> tuple[list[str], list[tuple[int, list[str]]]]:
    header, rows = [], []
    lines = body.splitlines()
    for i, line in enumerate(lines):
        if not line.strip().startswith("|"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if not header:
            header = [c.lower() for c in cells]
        elif not all(re.fullmatch(r":?-{2,}:?", c) for c in cells if c):
            rows.append((i, cells))
    return header, rows


def strip_code(line: str) -> str:
    return re.sub(r"`[^`]*`", "", line)


def check(text: str) -> tuple[list[dict], list[dict]]:
    errors: list[dict] = []
    warnings: list[dict] = []
    lines = text.splitlines()

    def err(rule, ln, msg):
        errors.append({"rule": rule, "line": ln, "message": msg})

    def warn(rule, ln, msg):
        warnings.append({"rule": rule, "line": ln, "message": msg})

    in_comment = False
    for n, raw in enumerate(lines, 1):
        if "<!--" in raw:
            in_comment = True
        if in_comment:
            if "-->" in raw:
                in_comment = False
            continue
        line = strip_code(raw)
        for m in ABSOLUTE.finditer(line):
            if not NEGATED.search(line[:m.start()]):
                err("R01", n, f'absolute claim "{m.group(0)}"; state what was checked instead')
        if PRINT_READY.search(line) and not re.search(r"\b(not|draft|never|only (be )?claimed)\b", line, re.I):
            err("R02", n, '"print-ready" claimed; allowed only after a full pre-flight against the printer\'s spec')
        for m in SCORE.finditer(line):
            if not re.search(r"\d+(\.\d+)?:1\b", m.group(0)):
                err("R05", n, f'numeric quality score "{m.group(0).strip()}"; BeHim reports no numeric scores')
        m = TESTED_ON.search(line)
        if m and not NEGATED.search(line[:m.start()]):
            warn("W01", n, f'"{m.group(0)}": confirm it really happened and give the version')

    secs = sections(text)
    keys = list(secs)
    for req in REQUIRED_SECTIONS:
        if not any(k.lower().startswith(req.lower()) for k in keys):
            err("R06", 0, f"missing section '## {req}…'")
    for k, body in secs.items():
        for m in PLACEHOLDER.finditer(body):
            tag = re.fullmatch(r"</?([a-zA-Z][\w-]*)(\s[^>]*)?/?>", m.group(0))
            if tag and tag.group(1).lower() in REAL_TAGS:
                continue  # an HTML/SVG element named in the report, not a template slot
            err("R06", 0, f"section '{k}' still contains a template placeholder: {m.group(0).strip()[:40]}")
            break
    lim = next((b for k, b in secs.items() if k.lower().startswith("remaining limitations")), None)
    if lim is not None and not re.search(r"\w", re.sub(r"<!--.*?-->", "", lim, flags=re.S)):
        err("R07", 0, "'Remaining limitations' is empty; every piece of work has some")

    visual_rows = 0
    check_key = next((k for k in keys if k.lower().startswith("checks")), None)
    if check_key:
        header, rows = table_rows(secs[check_key])
        mi = next((i for i, h in enumerate(header) if h.startswith("method")), None)
        ri = next((i for i, h in enumerate(header) if h.startswith("result")), None)
        si = next((i for i, h in enumerate(header) if h.startswith("sev")), None)
        if mi is None:
            err("R04", 0, "the Checks table has no Method column")
        else:
            for _i, cells in rows:
                if len(cells) <= mi:
                    continue
                method = cells[mi].lower()
                result = cells[ri].lower() if ri is not None and len(cells) > ri else ""
                label = cells[0][:50]
                if not method or method in ("—", "-", "…"):
                    err("R04", 0, f"check '{label}' has no method")
                    continue
                if not any(v in method for v in METHODS) and "`" not in cells[mi] and ".py" not in method:
                    err("R04", 0, f"check '{label}': method '{cells[mi]}' is not a recognised method")
                if "not checked" in method and re.search(r"\bpass", result):
                    err("R04", 0, f"check '{label}' says pass but its method is 'not checked'")
                # "not checked (no browser)" names a visual tool but is not a visual method
                if "not checked" not in method and any(v in method for v in VISUAL_METHODS):
                    visual_rows += 1
                sev = cells[si].strip().upper() if si is not None and len(cells) > si else ""
                if sev == "B" and re.fullmatch(r"\**pass\**", result.strip()) and method.strip() == "code review":
                    warn("W02", 0, f"blocking check '{label}' passed by code review alone; write 'pass (code review)'")
    claims_visual = []
    for n, raw in enumerate(lines, 1):
        line = strip_code(raw)
        if any(not NEGATED_JUST_BEFORE.search(line[:m.start()]) for m in VISUAL_CLAIM.finditer(line)):
            claims_visual.append(n)
    tools_none = re.search(r"inspection tools used:\**\s*(none|n/a|-|—)\s*$", text, re.I | re.M)
    if claims_visual and (visual_rows == 0 or tools_none):
        err("R03", claims_visual[0], "visual verification claimed, but no check used a screenshot, render or browser method"
            + (" and the header lists no inspection tools" if tools_none else ""))
    return errors, warnings


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Lint an evaluation report for unverifiable claims.")
    ap.add_argument("report", type=Path)
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)
    try:
        if not args.report.is_file():
            raise InputError(f"{args.report}: file not found")
        errors, warnings = check(args.report.read_text(encoding="utf-8", errors="replace"))
    except InputError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps({"errors": errors, "warnings": warnings}, indent=2))
    else:
        for e in errors:
            print(f"error   {e['rule']} line {e['line'] or '-'}: {e['message']}")
        for w in warnings:
            print(f"warning {w['rule']} line {w['line'] or '-'}: {w['message']}")
        print(f"{'FAIL' if errors else 'OK'}: {len(errors)} error(s), {len(warnings)} warning(s)")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
