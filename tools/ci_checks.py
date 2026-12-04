"""Repository checks for CI, beyond the unit tests.

  - every .json file parses
  - every .yml/.yaml file parses (PyYAML; skipped with a note if it isn't installed,
    unless --require-yaml)
  - every .py file compiles with the Python 3.10 grammar
  - every Markdown file is UTF-8, has no tabs or control characters, and starts with
    a level-1 heading, in Markdown or as <h1> (templates and HTML-comment-only files
    are exempt)
  - every .svg file parses as XML
  - tools/secret_scan.py finds no secrets or personal data

Usage:
    python tools/ci_checks.py [--require-yaml]

Exit codes: 0 all passed, 1 a check failed.
"""

from __future__ import annotations

import argparse
import ast
import json
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import secret_scan  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
H1_EXEMPT = {"PULL_REQUEST_TEMPLATE.md", "prompt.md", "evaluation-report.md"}


def tracked(suffixes: tuple[str, ...]):
    return [p for p in secret_scan.files(ROOT) if p.suffix.lower() in suffixes]


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Repository checks for CI.")
    ap.add_argument("--require-yaml", action="store_true", help="fail if PyYAML is missing")
    args = ap.parse_args(argv)
    errors: list[str] = []
    rel = lambda p: p.relative_to(ROOT).as_posix()  # noqa: E731

    jsons = tracked((".json",))
    for p in jsons:
        try:
            json.loads(p.read_text(encoding="utf-8"))
        except (ValueError, UnicodeDecodeError) as exc:
            errors.append(f"JSON  {rel(p)}: {exc}")

    yamls = tracked((".yml", ".yaml"))
    try:
        import yaml  # type: ignore
    except ImportError:
        yaml = None
        msg = f"YAML  PyYAML not installed; {len(yamls)} file(s) not parsed"
        if args.require_yaml:
            errors.append(msg)
        else:
            print(f"note: {msg}")
    if yaml:
        for p in yamls:
            try:
                yaml.safe_load(p.read_text(encoding="utf-8"))
            except yaml.YAMLError as exc:
                errors.append(f"YAML  {rel(p)}: {exc}")

    pys = tracked((".py",))
    for p in pys:
        try:
            ast.parse(p.read_text(encoding="utf-8"), filename=str(p), feature_version=(3, 10))
        except SyntaxError as exc:
            errors.append(f"PY    {rel(p)}:{exc.lineno}: {exc.msg} (Python 3.10 grammar)")

    mds = tracked((".md",))
    for p in mds:
        try:
            text = p.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            errors.append(f"MD    {rel(p)}: not UTF-8")
            continue
        if re.search(r"[\x00-\x08\x09\x0b\x0c\x0e-\x1f]", text):
            errors.append(f"MD    {rel(p)}: tab or control character")
        body = text.lstrip("﻿").lstrip()
        starts_ok = body.startswith(("<!--", "---", "# ", "<h1"))  # "<h1": a heading made of an image, as in the README
        if p.name not in H1_EXEMPT and not starts_ok:
            errors.append(f"MD    {rel(p)}: does not start with a level-1 heading")

    svgs = tracked((".svg",))
    for p in svgs:
        try:
            ET.fromstring(p.read_bytes())
        except ET.ParseError as exc:
            errors.append(f"SVG   {rel(p)}: {exc}")

    findings = secret_scan.scan(ROOT)
    errors += [f"SCAN  {f['rule']} {f['file']}:{f['line']} {f['message']}" for f in findings]

    for e in errors:
        print(e)
    print(f"{'FAIL' if errors else 'OK'}: {len(jsons)} JSON, {len(yamls)} YAML, {len(pys)} Python, "
          f"{len(mds)} Markdown, {len(svgs)} SVG files checked; secret scan {len(findings)} finding(s); "
          f"{len(errors)} problem(s)")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
