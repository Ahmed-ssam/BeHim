#!/usr/bin/env python3
"""Search the Style Library index without loading profiles into context.

Usage:
    python search_library.py "organic editorial ornament" [--medium web] [--kind movement]
                             [--limit 5] [--include-drafts] [--json]
    python search_library.py --related bauhaus [--json]

Ranking is deterministic field-weighted token matching:
  exact name/alias phrase +12, name token +5, alias token +4, tag +3,
  summary token +1, id token +3. Tokens match exactly or by shared stem
  (common prefix of >= 5 letters covering all but <= 2 letters of the shorter).
--medium keeps profiles rated 'strong' or 'good' for that medium.

Prints a compact table: id, kind, score, path, summary. Read only the matched
<path>.md / .json files afterwards.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

from behim_lib import INDEX_PATH, InputError, load_json

MEDIUMS = ("web", "brand", "graphic", "print", "illustration")
STOPWORDS = {"a", "an", "and", "the", "of", "in", "on", "for", "with", "to", "style", "design", "inspired", "like"}


# British -> American spelling, so "colour" finds "color" (applied to queries and index text alike)
SPELLING = (("colour", "color"), ("grey", "gray"), ("centre", "center"), ("organis", "organiz"), ("stylis", "styliz"), ("modell", "model"))


def normalise(token: str) -> str:
    for brit, us in SPELLING:
        if token.startswith(brit):
            return us + token[len(brit):]
    return token


def tokens(text: str) -> list[str]:
    return [normalise(t) for t in re.findall(r"[a-z0-9]+", text.lower()) if t not in STOPWORDS]


def _match(q: str, t: str) -> bool:
    """Exact match, or a shared stem: common prefix >= 5 letters that covers all
    but at most 2 letters of the shorter word (geometry~geometric, minimal~minimalism)."""
    if q == t:
        return True
    n = 0
    for a, b in zip(q, t):
        if a != b:
            break
        n += 1
    return n >= 5 and n >= min(len(q), len(t)) - 2


def score(entry: dict, query: str) -> int:
    q_tokens = tokens(query)
    if not q_tokens:
        return 0
    phrase = " ".join(q_tokens)
    s = 0
    names = [entry["name"]] + list(entry.get("aliases", []))
    if any(" ".join(tokens(n)) == phrase for n in names):
        s += 12
    fields = [
        (tokens(entry["name"]), 5),
        ([t for a in entry.get("aliases", []) for t in tokens(a)], 4),
        ([t for tag in entry.get("tags", []) for t in tokens(tag)], 3),
        (tokens(entry["id"]), 3),
        (tokens(entry.get("summary", "")), 1),
    ]
    for q in q_tokens:
        for field_tokens, weight in fields:
            if any(_match(q, t) for t in field_tokens):
                s += weight
    return s


def search(index: dict, query: str, medium: str | None = None, kind: str | None = None,
           limit: int = 5, include_drafts: bool = False) -> list[dict]:
    hits = []
    for e in index.get("profiles", []):
        if not include_drafts and e.get("status") == "draft":
            continue
        if kind and e["kind"] != kind:
            continue
        if medium and e["mediums"].get(medium) not in ("strong", "good"):
            continue
        sc = score(e, query)
        if sc > 0:
            hits.append({**e, "score": sc})
    hits.sort(key=lambda h: (-h["score"], h["id"]))
    return hits[:limit]


def related(index: dict, pid: str) -> dict:
    by_id = {e["id"]: e for e in index.get("profiles", [])}
    if pid not in by_id:
        raise InputError(f"profile '{pid}' is not in the index")
    out: dict[str, list[str]] = {k: list(v) for k, v in by_id[pid].get("relations", {}).items()}
    # reverse edges: who points at pid
    for e in index.get("profiles", []):
        for rel, targets in e.get("relations", {}).items():
            if pid in targets and e["id"] != pid:
                out.setdefault(f"referenced_by:{rel}", []).append(e["id"])
    return {k: sorted(set(v)) for k, v in sorted(out.items())}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Search the BeHim style library index.")
    parser.add_argument("query", nargs="?", help="free-text query")
    parser.add_argument("--related", metavar="ID", help="show graph neighbours of a profile")
    parser.add_argument("--medium", choices=MEDIUMS)
    parser.add_argument("--kind", choices=["movement", "graphic_movement", "digital_style", "creator", "technique"])
    parser.add_argument("--limit", type=int, default=5)
    parser.add_argument("--include-drafts", action="store_true")
    parser.add_argument("--index", type=Path, default=INDEX_PATH)
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)

    if not args.query and not args.related:
        parser.error("give a query or --related ID")
    if args.limit < 1 or args.limit > 50:
        parser.error("--limit must be between 1 and 50")
    try:
        index = load_json(args.index)
    except InputError as exc:
        print(f"error: {exc}. Build it with: python scripts/build_index.py", file=sys.stderr)
        return 2

    if args.related:
        try:
            rel = related(index, args.related)
        except InputError as exc:
            print(f"error: {exc}", file=sys.stderr)
            return 1
        if args.json:
            print(json.dumps(rel, indent=2))
        else:
            for k, v in rel.items():
                print(f"{k}: {', '.join(v)}")
        return 0

    hits = search(index, args.query, args.medium, args.kind, args.limit, args.include_drafts)
    if args.json:
        print(json.dumps([{k: h[k] for k in ("id", "name", "kind", "score", "path", "summary")} for h in hits], indent=2))
    elif not hits:
        print("no matches; try broader words, drop --medium/--kind, or analyse references directly")
    else:
        for h in hits:
            print(f"{h['id']:<32} {h['kind']:<17} {h['score']:>3}  library/{h['path']}")
            print(f"    {h['summary']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
