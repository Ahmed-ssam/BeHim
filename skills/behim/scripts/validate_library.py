#!/usr/bin/env python3
"""Validate the curated Style Library and check that index.json is current.

Usage:
    python validate_library.py [--library DIR] [--no-index-check]

For every library/<category>/<id>.json:
  * profile schema + Style DNA schema (strict quality gate)
  * sibling <id>.md exists with the required research sections
  * reviewed/published profiles cite >= 2 references with URLs
  * living creators are principle-only
  * every relation points to an existing profile
Finally confirms library/index.json equals a fresh build (run build_index.py to fix).

Exit codes: 0 valid, 1 problems found.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from behim_lib import LIBRARY_DIR, build_index, load_library


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Validate the BeHim style library.")
    parser.add_argument("--library", type=Path, default=LIBRARY_DIR, help="library directory (default: the skill's)")
    parser.add_argument("--no-index-check", action="store_true", help="skip the index.json freshness check")
    args = parser.parse_args(argv)

    profiles, errors, warnings = load_library(args.library)
    if not args.no_index_check:
        index_path = args.library / "index.json"
        fresh = build_index(profiles, args.library)
        if not index_path.is_file():
            errors.append("index.json is missing; run: python scripts/build_index.py")
        else:
            try:
                current = json.loads(index_path.read_text(encoding="utf-8"))
            except json.JSONDecodeError:
                current = None
            if current != fresh:
                errors.append("index.json is stale; run: python scripts/build_index.py")

    for w in warnings:
        print(f"warning: {w}")
    for e in errors:
        print(f"error:   {e}")
    print(f"{len(profiles)} valid profile(s), {len(errors)} error(s), {len(warnings)} warning(s)")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
