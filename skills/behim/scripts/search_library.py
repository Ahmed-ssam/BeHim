#!/usr/bin/env python3
"""Search the Style Library without loading profiles into context.

Usage:
    python search_library.py "organic editorial ornament" [--medium web] [--kind movement]
                             [--limit 5] [--leads 5] [--include-drafts] [--json]
    python search_library.py --related bauhaus [--json]
    python search_library.py --show op-art [--json]

The library has two layers:
  profiles   researched styles with Style DNA (index.json). Searched first.
  catalogue  about 1,600 visual styles known by name, from Wikidata (catalogue.json):
             dates, places, related styles and links. NOT research and no DNA.
             Matches are listed after the profiles as "catalogue leads".

Ranking is deterministic field-weighted token matching:
  exact name/alias phrase +12, name token +5, alias token +4, tag +3, id token +3,
  artist token +2 (catalogue), summary or place token +1. Tokens match exactly or
  by shared stem (common prefix of >= 5 letters covering all but <= 2 letters of
  the shorter). --medium keeps profiles rated 'strong' or 'good' for that medium.
  --medium and --kind filter profiles only: catalogue entries have neither rating.
  Leads also get +3 for each matched query word beyond the first, architecture
  entries get -4, a lead needs a score of at least 3, and ties go to the more
  notable entry (more Wikipedia language editions).

Prints a compact table. Read only the matched <path>.md / .json files afterwards.
--show prints one catalogue entry with starting sources for research.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

from behim_lib import CATALOGUE_PATH, INDEX_PATH, InputError, load_json

MEDIUMS = ("web", "brand", "graphic", "print", "illustration")
# "art" is a stopword because it is in hundreds of style names ("pop art", "Islamic art")
STOPWORDS = {"a", "an", "and", "the", "of", "in", "on", "for", "with", "to", "style", "design", "inspired", "like",
             "art", "arts"}
MIN_LEAD_SCORE = 3
KIND_PENALTY = {"architecture": 4}  # BeHim designs for screens and print; buildings are context
LEAD_NOTE = ("catalogue only: named in Wikidata, not researched. Read at least two sources before "
             "using it, and record how each trait is known (core/style-dna.md)")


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


def _fields(entry: dict) -> list[tuple[list[str], int]]:
    return [
        (tokens(entry["name"]), 5),
        ([t for a in entry.get("aliases", []) for t in tokens(a)], 4),
        ([t for tag in entry.get("tags", []) for t in tokens(tag)], 3),
        (tokens(entry["id"]), 3),
        ([t for a in entry.get("artists", []) for t in tokens(a)], 2),
        (tokens(entry.get("summary", "")), 1),
        ([t for p in entry.get("places", []) for t in tokens(p)], 1),
    ]


def score(entry: dict, query: str, coverage: bool = False) -> int:
    """Field-weighted score. With coverage=True (catalogue leads), each query word
    beyond the first that matches anywhere adds 3, so entries that match more of
    the query rank above entries that match one word in many fields."""
    q_tokens = tokens(query)
    if not q_tokens:
        return 0
    phrase = " ".join(q_tokens)
    s = 0
    names = [entry["name"]] + list(entry.get("aliases", []))
    if any(" ".join(tokens(n)) == phrase for n in names):
        s += 12
    fields = _fields(entry)
    matched = 0
    for q in q_tokens:
        hit = False
        for field_tokens, weight in fields:
            if any(_match(q, t) for t in field_tokens):
                s += weight
                hit = True
        matched += hit
    if coverage and matched > 1:
        s += 3 * (matched - 1)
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


def search_catalogue(catalogue: dict, query: str, limit: int = 5) -> list[dict]:
    """Catalogue leads: entries without a researched profile, best match first."""
    hits = []
    for e in catalogue.get("entries", []):
        if "profile" in e:
            continue  # the researched profile is searched instead
        sc = score(e, query, coverage=True) - KIND_PENALTY.get(e["kind"], 0)
        if sc >= MIN_LEAD_SCORE:
            hits.append({**e, "score": sc})
    hits.sort(key=lambda h: (-h["score"], -h.get("sitelinks", 0), h["id"]))
    return hits[:limit]


def catalogue_relations(catalogue: dict, cid: str) -> dict[str, list[str]]:
    entries = catalogue.get("entries", [])
    by_id = {e["id"]: e for e in entries}
    if cid not in by_id:
        raise InputError(f"'{cid}' is not in the catalogue")
    e = by_id[cid]
    out = {k: list(e[k]) for k in ("parents", "influenced_by", "follows", "followed_by") if e.get(k)}
    for other in entries:
        if cid in other.get("parents", []):
            out.setdefault("narrower", []).append(other["id"])
        if cid in other.get("influenced_by", []):
            out.setdefault("influenced", []).append(other["id"])
    return {k: sorted(set(v)) for k, v in sorted(out.items())}


def related(index: dict, pid: str, catalogue: dict | None = None) -> dict:
    """Graph neighbours of a profile (plus its catalogue entry's), or of a catalogue entry."""
    by_id = {e["id"]: e for e in index.get("profiles", [])}
    if pid not in by_id:
        if catalogue is not None and any(e["id"] == pid for e in catalogue.get("entries", [])):
            return catalogue_relations(catalogue, pid)
        raise InputError(f"'{pid}' is not in the index" + (" or the catalogue" if catalogue is not None else ""))
    out: dict[str, list[str]] = {k: list(v) for k, v in by_id[pid].get("relations", {}).items()}
    # reverse edges: who points at pid
    for e in index.get("profiles", []):
        for rel, targets in e.get("relations", {}).items():
            if pid in targets and e["id"] != pid:
                out.setdefault(f"referenced_by:{rel}", []).append(e["id"])
    result = {k: sorted(set(v)) for k, v in sorted(out.items())}
    if catalogue is not None:
        linked = next((e for e in catalogue.get("entries", []) if e.get("profile") == pid), None)
        if linked:
            for k, v in catalogue_relations(catalogue, linked["id"]).items():
                result[f"catalogue:{k}"] = v
    return result


def era_text(era: dict) -> str:
    def y(n: int) -> str:
        return f"{-n} BCE" if n < 0 else str(n)
    start, end = era.get("start"), era.get("end")
    text = (y(start) if start is not None else "?") + "–" + (y(end) if end is not None else "")
    return ("c. " if era.get("approximate") else "") + text


def show(catalogue: dict, index: dict, cid: str) -> list[str]:
    entries = {e["id"]: e for e in catalogue.get("entries", [])}
    profiles = {p["id"]: p for p in index.get("profiles", [])}
    if cid not in entries:
        linked = next((e for e in entries.values() if e.get("profile") == cid), None)
        if linked is None:
            if cid in profiles:
                return [f"{cid}: researched profile, library/{profiles[cid]['path']} (no catalogue entry)"]
            raise InputError(f"'{cid}' is not in the catalogue or the index")
        cid = linked["id"]
    e = entries[cid]
    profile = profiles.get(e.get("profile", ""))
    status = f"researched profile: library/{profile['path']}" if profile else "catalogue only, not researched"
    lines = [f"{e['id']}: {e['name']}  [{e['kind']}; {status}]", f"  {e['summary']}"]
    if e.get("aliases"):
        lines.append(f"  Also called: {', '.join(e['aliases'])}")
    facts = []
    if e.get("era"):
        facts.append(f"Era: {era_text(e['era'])}")
    if e.get("places"):
        facts.append(f"Places: {', '.join(e['places'])}")
    if facts:
        lines.append("  " + "   ".join(facts))
    for key, label in (("parents", "Broader"), ("narrower", "Narrower"), ("influenced_by", "Influenced by"),
                       ("influenced", "Influenced"), ("follows", "Follows"), ("followed_by", "Followed by")):
        rel = catalogue_relations(catalogue, cid).get(key)
        if rel:
            lines.append(f"  {label}: {', '.join(rel[:12])}" + (f" (+{len(rel) - 12} more)" if len(rel) > 12 else ""))
    if e.get("artists"):
        lines.append(f"  Artists linked in Wikidata ({e.get('artists_total', len(e['artists']))}): {', '.join(e['artists'])}")
    lines.append("  Start research here:")
    lines.append(f"    https://www.wikidata.org/wiki/{e['wikidata']}")
    if e.get("wikipedia"):
        lines.append(f"    {e['wikipedia']}")
    if e.get("aat"):
        lines.append(f"    http://vocab.getty.edu/page/aat/{e['aat']}")
    if not profile:
        lines.append(f"  Note: {LEAD_NOTE}.")
    return lines


def load_catalogue(path: Path) -> dict | None:
    """The catalogue is optional: without it, search works on profiles alone."""
    return load_json(path) if path.is_file() else None


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Search the BeHim style library.")
    parser.add_argument("query", nargs="?", help="free-text query")
    parser.add_argument("--related", metavar="ID", help="show graph neighbours of a profile or catalogue entry")
    parser.add_argument("--show", metavar="ID", help="show one catalogue entry and where to start research")
    parser.add_argument("--medium", choices=MEDIUMS)
    parser.add_argument("--kind", choices=["movement", "graphic_movement", "digital_style", "creator", "technique"])
    parser.add_argument("--limit", type=int, default=5, help="profiles to list (1-50)")
    parser.add_argument("--leads", type=int, default=5, help="catalogue leads to list (0-20; 0 turns them off)")
    parser.add_argument("--include-drafts", action="store_true")
    parser.add_argument("--index", type=Path, default=INDEX_PATH)
    parser.add_argument("--catalogue", type=Path, default=CATALOGUE_PATH)
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)

    if sum(bool(x) for x in (args.query, args.related, args.show)) != 1:
        parser.error("give one of: a query, --related ID, --show ID")
    if args.limit < 1 or args.limit > 50:
        parser.error("--limit must be between 1 and 50")
    if args.leads < 0 or args.leads > 20:
        parser.error("--leads must be between 0 and 20")
    try:
        index = load_json(args.index)
    except InputError as exc:
        print(f"error: {exc}. Build it with: python scripts/build_index.py", file=sys.stderr)
        return 2
    try:
        catalogue = load_catalogue(args.catalogue)
    except InputError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2

    if args.show:
        if catalogue is None:
            print(f"error: no catalogue at {args.catalogue}", file=sys.stderr)
            return 2
        try:
            lines = show(catalogue, index, args.show)
        except InputError as exc:
            print(f"error: {exc}", file=sys.stderr)
            return 1
        if args.json:
            entry = next((e for e in catalogue["entries"] if args.show in (e["id"], e.get("profile"))), None)
            print(json.dumps(entry, indent=2, ensure_ascii=False))
        else:
            print("\n".join(lines))
        return 0

    if args.related:
        try:
            rel = related(index, args.related, catalogue)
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
    leads = search_catalogue(catalogue, args.query, args.leads) if catalogue and args.leads else []
    if args.json:
        out = [{"source": "profile", **{k: h[k] for k in ("id", "name", "kind", "score", "path", "summary")}}
               for h in hits]
        out += [{"source": "catalogue", **{k: h[k] for k in ("id", "name", "kind", "score", "summary", "wikidata")}}
                for h in leads]
        print(json.dumps(out, indent=2, ensure_ascii=False))
        return 0
    if not hits:
        print("no researched profile matches; try broader words, drop --medium/--kind, or analyse references directly")
    for h in hits:
        print(f"{h['id']:<32} {h['kind']:<17} {h['score']:>3}  library/{h['path']}")
        print(f"    {h['summary']}")
    if leads:
        print("\nCatalogue leads (named in Wikidata, not researched; run --show ID before using one):")
        for h in leads:
            summary = h["summary"] if len(h["summary"]) <= 90 else h["summary"][:89].rstrip() + "…"
            print(f"  {h['id']:<30} {h['kind']:<15} {h['score']:>3}  {h['name']}: {summary}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
