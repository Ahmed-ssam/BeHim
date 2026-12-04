#!/usr/bin/env python3
"""Validate one or more Style DNA JSON files.

Usage:
    python validate_dna.py FILE [FILE ...] [--strict] [--json]

Checks, in order:
  1. schema_version major is supported (1.x)
  2. JSON Schema (schemas/style-dna.schema.json)
  3. semantic rules (reference ids resolve, duration min<=max, measured values
     only from measurement methods, reduced-motion strategy present, ...)
  --strict additionally applies the library quality gate.

Exit codes: 0 all valid, 1 at least one invalid, 2 usage / read error.
"""

from __future__ import annotations

import argparse
import json
import sys

from behim_lib import InputError, load_json, validate_dna


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Validate BeHim Style DNA files.")
    parser.add_argument("files", nargs="+", help="Style DNA JSON file(s)")
    parser.add_argument("--strict", action="store_true", help="apply the library quality gate")
    parser.add_argument("--json", action="store_true", help="machine-readable output")
    args = parser.parse_args(argv)

    results = []
    read_error = False
    for f in args.files:
        try:
            dna = load_json(f)
        except InputError as exc:
            results.append({"file": f, "valid": False, "errors": [str(exc)], "warnings": []})
            read_error = True
            continue
        errors, warnings = validate_dna(dna, strict=args.strict)
        results.append({"file": f, "valid": not errors, "errors": errors, "warnings": warnings})

    if args.json:
        print(json.dumps(results, indent=2))
    else:
        for r in results:
            print(f"{'VALID  ' if r['valid'] else 'INVALID'} {r['file']}")
            for e in r["errors"]:
                print(f"  error:   {e}")
            for w in r["warnings"]:
                print(f"  warning: {w}")

    if read_error and all(not r["valid"] for r in results):
        return 2
    return 0 if all(r["valid"] for r in results) else 1


if __name__ == "__main__":
    sys.exit(main())
