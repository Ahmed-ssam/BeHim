#!/usr/bin/env python3
"""Build library/index.json from the validated profiles.

Usage:
    python build_index.py [--library DIR] [--check]

Only profiles that pass validation are indexed; the command fails (exit 1) if any
profile is invalid, so a broken profile can never silently drop out of search.
--check reports whether the index is current without writing it.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from behim_lib import LIBRARY_DIR, build_index, load_library, write_text


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Build the BeHim library index.")
    parser.add_argument("--library", type=Path, default=LIBRARY_DIR)
    parser.add_argument("--check", action="store_true", help="only report whether index.json is current")
    args = parser.parse_args(argv)

    profiles, errors, _warnings = load_library(args.library)
    if errors:
        for e in errors:
            print(f"error: {e}")
        print("index not written: fix the errors above (see validate_library.py)")
        return 1

    index = build_index(profiles, args.library)
    text = json.dumps(index, indent=1, ensure_ascii=False) + "\n"
    target = args.library / "index.json"
    if args.check:
        current = target.read_text(encoding="utf-8") if target.is_file() else ""
        ok = current.replace("\r\n", "\n") == text
        print("index.json is current" if ok else "index.json is stale")
        return 0 if ok else 1
    write_text(target, text)
    print(f"wrote {target.name} with {index['count']} profile(s)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
