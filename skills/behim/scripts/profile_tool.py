#!/usr/bin/env python3
"""Manage custom (user) Style DNA profiles, kept outside the skill directory.

Usage:
    python profile_tool.py roots
    python profile_tool.py list
    python profile_tool.py new ID --name "Name" [--scope project|personal|env]
    python profile_tool.py save DNA.json [--scope project|personal|env] [--note "why"]
    python profile_tool.py show ID
    python profile_tool.py export ID --format json|yaml [--out FILE]

Global option: --project-dir DIR (default: current directory).

Lookup roots, in priority order:
    $BEHIM_HOME/styles      (only if BEHIM_HOME is set)        scope 'env'
    <project>/.behim/styles                                      scope 'project'
    ~/.behim/styles                                              scope 'personal'

Layout of a profile:  <root>/<id>/profile.json   (a Style DNA)
                      <root>/<id>/history/<version>-<n>.json (previous versions)

`save` validates the DNA, snapshots the previous version into history/, and
refuses ids that are not kebab-case (prevents path traversal). Nothing is ever
written outside the chosen root. Reference images are never copied.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from behim_lib import (
    InputError, SKILL_DIR, custom_roots, dump_json, load_json, require_slug, to_yaml,
    validate_dna, write_text,
)

TEMPLATE = SKILL_DIR / "templates" / "custom-profile.json"


def _root(scope: str, project_dir: Path | None) -> Path:
    for label, root in custom_roots(project_dir):
        if label == scope:
            return root
    raise InputError("scope 'env' needs the BEHIM_HOME environment variable" if scope == "env" else f"unknown scope '{scope}'")


def _find(pid: str, project_dir: Path | None) -> Path:
    require_slug(pid)
    for _label, root in custom_roots(project_dir):
        p = root / pid / "profile.json"
        if p.is_file():
            return p
    raise InputError(f"custom profile '{pid}' not found (see: profile_tool.py roots)")


def cmd_roots(args) -> int:
    for label, root in custom_roots(args.project_dir):
        print(f"{label:<9} {root}{'' if root.is_dir() else '  (not created yet)'}")
    return 0


def cmd_list(args) -> int:
    found = False
    for label, root in custom_roots(args.project_dir):
        if not root.is_dir():
            continue
        for d in sorted(p for p in root.iterdir() if (p / "profile.json").is_file()):
            try:
                dna = load_json(d / "profile.json")
                print(f"{d.name:<32} {label:<9} v{dna.get('version', '?'):<8} {dna.get('name', '')}")
            except InputError as exc:
                print(f"{d.name:<32} {label:<9} unreadable: {exc}")
            found = True
    if not found:
        print("no custom profiles yet")
    return 0


def _save(dna: dict, root: Path, note: str | None) -> Path:
    pid = require_slug(dna.get("id", ""), "dna.id")
    target = root / pid / "profile.json"
    if target.is_file():
        old = load_json(target)
        hist = target.parent / "history"
        n = len(list(hist.glob("*.json"))) + 1 if hist.is_dir() else 1
        write_text(hist / f"{old.get('version', '0.0.0')}-{n}.json", dump_json(old))
    if note:
        dna = {**dna, "notes": (dna.get("notes", "") + f"\n[saved] {note}").strip()}
    write_text(target, dump_json(dna))
    return target


def cmd_new(args) -> int:
    require_slug(args.id)
    root = _root(args.scope, args.project_dir)
    if (root / args.id / "profile.json").exists():
        raise InputError(f"'{args.id}' already exists in {root}; use 'save' to update it")
    dna = load_json(TEMPLATE)
    dna["id"], dna["name"] = args.id, args.name
    errors, _ = validate_dna(dna)
    if errors:
        raise InputError("template is invalid (please report this bug):\n  " + "\n  ".join(errors))
    print(f"created {_save(dna, root, None)}")
    return 0


def cmd_save(args) -> int:
    dna = load_json(args.file)
    errors, warnings = validate_dna(dna)
    for w in warnings:
        print(f"warning: {w}")
    if errors:
        for e in errors:
            print(f"error: {e}")
        print("not saved")
        return 1
    print(f"saved {_save(dna, _root(args.scope, args.project_dir), args.note)}")
    return 0


def cmd_show(args) -> int:
    sys.stdout.write(dump_json(load_json(_find(args.id, args.project_dir))))
    return 0


def cmd_export(args) -> int:
    dna = load_json(_find(args.id, args.project_dir))
    text = to_yaml(dna) if args.format == "yaml" else dump_json(dna)
    if args.out:
        write_text(args.out, text)
        print(f"exported {args.id} to {args.out}")
    else:
        sys.stdout.write(text)
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Manage BeHim custom style profiles.")
    parser.add_argument("--project-dir", type=Path, default=None)
    sub = parser.add_subparsers(dest="cmd", required=True)
    sub.add_parser("roots").set_defaults(fn=cmd_roots)
    sub.add_parser("list").set_defaults(fn=cmd_list)
    p = sub.add_parser("new"); p.add_argument("id"); p.add_argument("--name", required=True)
    p.add_argument("--scope", choices=["project", "personal", "env"], default="project"); p.set_defaults(fn=cmd_new)
    p = sub.add_parser("save"); p.add_argument("file", type=Path)
    p.add_argument("--scope", choices=["project", "personal", "env"], default="project"); p.add_argument("--note")
    p.set_defaults(fn=cmd_save)
    p = sub.add_parser("show"); p.add_argument("id"); p.set_defaults(fn=cmd_show)
    p = sub.add_parser("export"); p.add_argument("id"); p.add_argument("--format", choices=["json", "yaml"], default="json")
    p.add_argument("--out", type=Path); p.set_defaults(fn=cmd_export)
    args = parser.parse_args(argv)
    try:
        return args.fn(args)
    except InputError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
