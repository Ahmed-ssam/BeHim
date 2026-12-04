#!/usr/bin/env python3
"""Build the Style Catalogue (skills/behim/library/catalogue.json) from Wikidata.

The catalogue is the library's broad, shallow layer: visual styles known by name,
with dates, places, related styles, a few associated artists and links to start
research from. It is **not research**. Entries carry no Style DNA, and BeHim treats
them as leads to research, never as evidence. The researched layer is the profiles
(see docs/STYLE_LIBRARY_GUIDE.md).

Data: Wikidata, which is CC0 1.0. Wikipedia and the Getty AAT appear only as links
and identifiers taken from Wikidata.

This is a maintainer tool. It is the only file in the repository that uses the
network, it is not shipped with the skill, and the skill's scripts only read the
committed catalogue.json.

Usage:
    python tools/build_catalogue.py fetch [--endpoint URL] [--user-agent UA] [--cache DIR]
    python tools/build_catalogue.py build [--cache DIR] [--check]
    python tools/build_catalogue.py relink [--check]

  fetch   run the SPARQL queries, save the raw results in the cache, then build
  build   rebuild catalogue.json from the cached results (offline)
  relink  apply PROFILE_LINKS to the committed catalogue.json (offline); run it after
          adding a researched profile that has a catalogue entry

Exit codes: 0 ok, 1 --check found differences or a query failed, 2 input error.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import sys
import time
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LIBRARY = ROOT / "skills" / "behim" / "library"
CATALOGUE = LIBRARY / "catalogue.json"
INDEX = LIBRARY / "index.json"
DEFAULT_CACHE = ROOT / ".cache" / "catalogue"
DEFAULT_ENDPOINT = "https://qlever.dev/api/wikidata"  # mirrors Wikidata; query.wikidata.org also works
DEFAULT_USER_AGENT = "style-catalogue-builder/1.0 (python-urllib)"

# Catalogue kinds, in priority order: an item in several classes gets the first kind.
KINDS = ("aesthetic", "design-language", "movement", "lettering", "technique", "style",
         "decorative", "genre", "architecture")

# Wikidata classes that count as visual styles: (QID, label, kind, minimum sitelinks).
# Membership is direct (P31), not through subclasses: the subclass tree pulls in
# literary and musical movements, fashion, and individual prints and paintings.
# "Sitelinks" is the number of Wikimedia sites with an article on the item, a rough
# notability floor. Wikidata's generic "style" class (Q1292119) is left out: it mixes
# martial-arts schools, cuisine and dynasties with a few design styles.
CLASSES = (
    ("Q113561882", "Internet aesthetic", "aesthetic", 3),
    ("Q1437680", "design language", "design-language", 3),
    ("Q968159", "art movement", "movement", 5),
    ("Q3326867", "painting movement", "movement", 5),
    ("Q2736610", "artistic school", "movement", 5),
    ("Q1887220", "school of painting", "movement", 5),
    ("Q33260112", "handwriting style", "lettering", 3),
    ("Q118872183", "script style", "lettering", 3),
    ("Q11177771", "artistic technique", "technique", 5),
    ("Q1231896", "painting technique", "technique", 5),
    ("Q271588", "printmaking", "technique", 5),
    ("Q3514338", "printing technique", "technique", 3),
    ("Q1792644", "art style", "style", 5),
    ("Q65266274", "art style of an area", "style", 5),
    ("Q17399019", "style of painting", "style", 5),
    ("Q129102445", "type of graphics", "style", 3),
    ("Q20819322", "tattoo style", "decorative", 3),
    ("Q24017852", "pottery style", "decorative", 5),
    ("Q56147411", "rug style", "decorative", 5),
    ("Q124457446", "school of carpet weaving", "decorative", 5),
    ("Q1792379", "art genre", "genre", 5),
    ("Q16743958", "genre of painting", "genre", 5),
    ("Q32880", "architectural style", "architecture", 5),
    ("Q25484644", "architectural style of an area", "architecture", 5),
    ("Q217175", "architectural order", "architecture", 5),
)

# Broad classes. An item that is only in these is dropped when Wikidata also types it
# as one of BLOCK_TYPES: a culture, period or state rather than a style, or a
# non-visual genre. KEEP lists the exceptions, checked by hand.
WEAK = {"Q1792644", "Q65266274", "Q17399019", "Q129102445", "Q1792379", "Q16743958",
        "Q11177771", "Q1231896"}
BLOCK_TYPES = {
    "Q11042": "culture", "Q19958368": "culture of an area", "Q11514315": "historical period",
    "Q6428674": "era", "Q816829": "periodization", "Q3448837": "middle chronology",
    "Q465299": "archaeological culture", "Q8432": "civilization", "Q2718886": "civilization",
    "Q28171280": "ancient civilization", "Q3024240": "historical country",
    "Q50068795": "historical Chinese state", "Q836688": "ancient Chinese state",
    "Q12857432": "Chinese dynasty", "Q164950": "dynasty", "Q48349": "empire",
    "Q96196009": "former or current state", "Q3502482": "cultural region",
    "Q1620908": "historical region", "Q4204501": "historical ethnic group",
    "Q5494543": "language community", "Q12909644": "political ideology",
    "Q188451": "music genre", "Q107356781": "song type", "Q4393922": "vocal sound",
    "Q223393": "literary genre", "Q108465955": "fiction genre", "Q4894405": "journalism genre",
    "Q201658": "film genre", "Q129768629": "web video genre", "Q1555508": "radio program",
    "Q49148153": "pornography genre", "Q11410": "game", "Q8188561": "letter case",
}
KEEP = {"Q15733887": "vaporwave is a visual aesthetic as well as a music genre"}

# Items that pass the filters but aren't visual styles. Checked by hand against each
# item's Wikidata description (2026-12-04 snapshot).
_NON_VISUAL = {
    "music": ("Q9162904", "Q189045", "Q2956171", "Q1414130", "Q1344860", "Q254890", "Q3879286",
              "Q1471717", "Q7023407", "Q10770871", "Q11895763"),
    "literature": ("Q3577663", "Q1371360", "Q2302005", "Q2783150", "Q2247333", "Q8253", "Q9503",
                   "Q3315360", "Q4827403", "Q2336124"),
    "theatre, film or performance": ("Q2501058", "Q9485200", "Q1474763", "Q3408764", "Q2293082",
                                     "Q194662", "Q4224122", "Q585697", "Q6875309", "Q989963"),
    "philosophy or general concept": ("Q4745501", "Q2502127", "Q460501", "Q1660060", "Q3326349",
                                      "Q468427", "Q2145270", "Q6004134"),
    "not a visual style": ("Q29167055", "Q113940039", "Q1182040", "Q203161", "Q1753602", "Q2393642",
                           "Q324020", "Q1957814"),
    "too general to be a lead": ("Q36649",),
}
EXCLUDE: dict[str, str] = {q: reason for reason, qs in _NON_VISUAL.items() for q in qs}

# Catalogue entries that have a researched profile: Wikidata QID -> profile id.
# Checked by hand; tests/unit/test_catalogue.py keeps it in sync with catalogue.json.
PROFILE_LINKS: dict[str, str] = {
    "Q177725": "abstract-expressionism", "Q173782": "art-deco", "Q34636": "art-nouveau",
    "Q37853": "baroque", "Q124354": "bauhaus", "Q864599": "biomorphism", "Q219540": "chiaroscuro",
    "Q170593": "collage", "Q207103": "constructivism", "Q42934": "cubism", "Q207445": "de-stijl",
    "Q80113": "expressionism", "Q131221": "futurism", "Q40415": "impressionism",
    "Q1273221": "memphis-design", "Q173436": "minimalism", "Q134147": "pop-art", "Q4692": "renaissance",
    "Q122960": "rococo", "Q39427": "surrealism", "Q2140911": "swiss-international-style",
    # batch 5 (2026-12-04)
    "Q182331": "op-art", "Q6034": "dada", "Q330369": "arts-and-crafts", "Q185905": "ukiyo-e",
    "Q696160": "psychedelic-art",
}

MAX_ALIASES = 8
MAX_PLACES = 3
MAX_ARTISTS = 3
MAX_SUMMARY = 220

PREFIXES = """PREFIX wd: <http://www.wikidata.org/entity/>
PREFIX wdt: <http://www.wikidata.org/prop/direct/>
PREFIX p: <http://www.wikidata.org/prop/>
PREFIX psv: <http://www.wikidata.org/prop/statement/value/>
PREFIX wikibase: <http://wikiba.se/ontology#>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
PREFIX schema: <http://schema.org/>
PREFIX skos: <http://www.w3.org/2004/02/skos/core#>
"""


def itemset() -> str:
    pairs = " ".join(f"(wd:{q} {n})" for q, _label, _kind, n in CLASSES)
    return (f"VALUES (?cls ?min) {{ {pairs} }}\n"
            "  ?item wdt:P31 ?cls ; wikibase:sitelinks ?sl .\n"
            "  FILTER(?sl >= ?min)\n"
            "  FILTER NOT EXISTS { ?item wdt:P31 wd:Q5 }\n")


def queries() -> dict[str, str]:
    s = itemset()
    return {
        "items": f"""SELECT DISTINCT ?item ?cls ?sl ?label ?desc ?article WHERE {{
  {s}  ?item rdfs:label ?label . FILTER(LANG(?label) = "en")
  OPTIONAL {{ ?item schema:description ?desc . FILTER(LANG(?desc) = "en") }}
  OPTIONAL {{ ?article schema:about ?item ; schema:isPartOf <https://en.wikipedia.org/> }}
}}""",
        "aliases": f"""SELECT DISTINCT ?item ?alias WHERE {{
  {s}  ?item skos:altLabel ?alias . FILTER(LANG(?alias) = "en")
}}""",
        "dates": f"""SELECT DISTINCT ?item ?prop ?time ?precision WHERE {{
  {s}  {{ ?item p:P571/psv:P571 ?v . BIND("start" AS ?prop) }}
  UNION {{ ?item p:P580/psv:P580 ?v . BIND("start" AS ?prop) }}
  UNION {{ ?item p:P576/psv:P576 ?v . BIND("end" AS ?prop) }}
  UNION {{ ?item p:P582/psv:P582 ?v . BIND("end" AS ?prop) }}
  ?v wikibase:timeValue ?time ; wikibase:timePrecision ?precision .
}}""",
        "relations": f"""SELECT DISTINCT ?item ?prop ?target WHERE {{
  {s}  VALUES (?p ?prop) {{ (wdt:P279 "parent") (wdt:P361 "parent") (wdt:P737 "influenced_by")
                        (wdt:P155 "follows") (wdt:P156 "followed_by") }}
  ?item ?p ?target .
}}""",
        "places": f"""SELECT DISTINCT ?item ?prop ?place ?placeLabel WHERE {{
  {s}  VALUES (?p ?prop) {{ (wdt:P495 "origin") (wdt:P17 "country") (wdt:P276 "location") }}
  ?item ?p ?place . ?place rdfs:label ?placeLabel . FILTER(LANG(?placeLabel) = "en")
}}""",
        "types": f"""SELECT DISTINCT ?item ?type WHERE {{
  {s}  ?item wdt:P31 ?type .
}}""",
        "aat": f"""SELECT DISTINCT ?item ?aat WHERE {{
  {s}  ?item wdt:P1014 ?aat .
}}""",
        "artists": f"""SELECT DISTINCT ?item ?person ?name ?psl WHERE {{
  {s}  ?person wdt:P135 ?item ; wdt:P31 wd:Q5 ; wikibase:sitelinks ?psl ; rdfs:label ?name .
  FILTER(LANG(?name) = "en")
}}""",
    }


# ------------------------------------------------------------------ fetching

def run_query(endpoint: str, query: str, user_agent: str, retries: int = 4) -> list[dict]:
    """POST one SPARQL query; return the bindings as {var: value} dicts. Retries 429/5xx."""
    data = urllib.parse.urlencode({"query": PREFIXES + query}).encode()
    headers = {"User-Agent": user_agent, "Accept": "application/sparql-results+json",
               "Content-Type": "application/x-www-form-urlencoded"}
    for attempt in range(retries + 1):
        req = urllib.request.Request(endpoint, data=data, headers=headers)
        try:
            with urllib.request.urlopen(req, timeout=300) as r:
                payload = json.load(r)
            return [{k: v["value"] for k, v in b.items()} for b in payload["results"]["bindings"]]
        except urllib.error.HTTPError as exc:
            if exc.code not in (429, 500, 502, 503, 504) or attempt == retries:
                raise
            wait = exc.headers.get("Retry-After", "")
            delay = min(int(wait), 120) if wait.isdigit() else 10 * (attempt + 1)
        except urllib.error.URLError:
            if attempt == retries:
                raise
            delay = 10 * (attempt + 1)
        print(f"  retrying in {delay}s", file=sys.stderr)
        time.sleep(delay)
    raise RuntimeError("unreachable")


def fetch(endpoint: str, user_agent: str, cache: Path, pause: float = 2.0) -> None:
    cache.mkdir(parents=True, exist_ok=True)
    for name, q in queries().items():
        t = time.time()
        rows = run_query(endpoint, q, user_agent)
        (cache / f"{name}.json").write_text(json.dumps(rows, ensure_ascii=False), encoding="utf-8")
        print(f"{name}: {len(rows)} rows ({time.time() - t:.1f}s)")
        time.sleep(pause)
    meta = {"endpoint": endpoint, "retrieved": dt.datetime.now(dt.timezone.utc).date().isoformat()}
    (cache / "meta.json").write_text(json.dumps(meta, indent=1) + "\n", encoding="utf-8")


def load_cache(cache: Path) -> tuple[dict[str, list[dict]], dict]:
    if not (cache / "meta.json").is_file():
        raise FileNotFoundError(f"no cached query results in {cache}; run 'fetch' first")
    raw = {name: json.loads((cache / f"{name}.json").read_text(encoding="utf-8")) for name in queries()}
    meta = json.loads((cache / "meta.json").read_text(encoding="utf-8"))
    return raw, meta


# ------------------------------------------------------------------ building

def qid(uri: str) -> str:
    return uri.rsplit("/", 1)[-1]


def slugify(text: str) -> str:
    ascii_text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", ascii_text.lower()).strip("-")


def year(time_value: str) -> int | None:
    m = re.match(r"^([+-]?\d+)-", time_value)
    return int(m.group(1)) if m else None


def clean(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def build(raw: dict[str, list[dict]], meta: dict, links: dict[str, str] | None = None) -> dict:
    """Turn cached query results into the catalogue. Pure and deterministic."""
    links = PROFILE_LINKS if links is None else links
    kind_of = {q: kind for q, _l, kind, _n in CLASSES}
    label_of = {q: label for q, label, _k, _n in CLASSES}
    rank = {k: i for i, k in enumerate(KINDS)}

    min_links = {q: n for q, _l, _k, n in CLASSES}
    types: dict[str, set[str]] = {}
    for row in raw["types"]:
        types.setdefault(qid(row["item"]), set()).add(qid(row["type"]))

    items: dict[str, dict] = {}
    for row in raw["items"]:
        q, cls = qid(row["item"]), qid(row["cls"])
        if q in EXCLUDE or cls not in kind_of or int(row["sl"]) < min_links[cls]:
            continue
        name = clean(row["label"])
        if not name or re.fullmatch(r"Q\d+", name):
            continue
        it = items.setdefault(q, {"name": name, "classes": set(), "sitelinks": int(row["sl"]),
                                  "desc": "", "article": ""})
        it["classes"].add(cls)
        if row.get("desc") and not it["desc"]:
            it["desc"] = clean(row["desc"])
        if row.get("article") and not it["article"]:
            it["article"] = row["article"]

    for q in [q for q, it in items.items()
              if it["classes"] <= WEAK and types.get(q, set()) & BLOCK_TYPES.keys() and q not in KEEP]:
        del items[q]

    # ids: most notable first gets the plain slug; later collisions get the QID appended
    slug_of: dict[str, str] = {}
    taken: set[str] = set()
    for q in sorted(items, key=lambda q: (-items[q]["sitelinks"], int(q[1:]))):
        base = slugify(items[q]["name"]) or q.lower()
        s = base if base not in taken else f"{base}-{q.lower()}"
        taken.add(s)
        slug_of[q] = s

    aliases: dict[str, set[str]] = {}
    for row in raw["aliases"]:
        aliases.setdefault(qid(row["item"]), set()).add(clean(row["alias"]))

    starts: dict[str, list[tuple[int, int]]] = {}
    ends: dict[str, list[tuple[int, int]]] = {}
    for row in raw["dates"]:
        y = year(row["time"])
        if y is None:
            continue
        target = starts if row["prop"] == "start" else ends
        target.setdefault(qid(row["item"]), []).append((y, int(row["precision"])))

    rels: dict[str, dict[str, set[str]]] = {}
    for row in raw["relations"]:
        q, t = qid(row["item"]), qid(row["target"])
        if t in items and t != q:
            rels.setdefault(q, {}).setdefault(row["prop"], set()).add(slug_of[t])

    place_order = {"origin": 0, "country": 1, "location": 2}
    places: dict[str, list[tuple[int, str]]] = {}
    for row in raw["places"]:
        places.setdefault(qid(row["item"]), []).append((place_order[row["prop"]], clean(row["placeLabel"])))

    aat: dict[str, set[str]] = {}
    for row in raw["aat"]:
        aat.setdefault(qid(row["item"]), set()).add(row["aat"])

    artists: dict[str, dict[str, tuple[int, str]]] = {}
    for row in raw["artists"]:
        people = artists.setdefault(qid(row["item"]), {})
        people[qid(row["person"])] = (int(row["psl"]), clean(row["name"]))

    entries = []
    for q, it in items.items():
        kind = min((kind_of[c] for c in it["classes"]), key=rank.__getitem__)
        e: dict = {"id": slug_of[q], "name": it["name"]}
        al = sorted({a for a in aliases.get(q, ()) if a.lower() != it["name"].lower()},
                    key=lambda a: (len(a), a.lower(), a))[:MAX_ALIASES]
        if al:
            e["aliases"] = al
        e["kind"] = kind
        summary = it["desc"] or label_of[min(it["classes"], key=lambda c: (rank[kind_of[c]], c))]
        e["summary"] = summary if len(summary) <= MAX_SUMMARY else summary[:MAX_SUMMARY - 1].rstrip() + "…"
        era = {}
        if q in starts:
            era["start"] = min(y for y, _p in starts[q])
        if q in ends:
            era["end"] = max(y for y, _p in ends[q])
        if era:
            if any(p < 9 for y, p in starts.get(q, []) + ends.get(q, [])):
                era["approximate"] = True
            e["era"] = era
        if q in places:
            seen: list[str] = []
            for _o, name in sorted(places[q]):
                if name not in seen:
                    seen.append(name)
            e["places"] = seen[:MAX_PLACES]
        for key, prop in (("parents", "parent"), ("influenced_by", "influenced_by"),
                          ("follows", "follows"), ("followed_by", "followed_by")):
            targets = rels.get(q, {}).get(prop)
            if targets:
                e[key] = sorted(targets)
        if q in artists:
            people = sorted(artists[q].values(), key=lambda p: (-p[0], p[1]))
            e["artists"] = [name for _sl, name in people[:MAX_ARTISTS]]
            e["artists_total"] = len(people)
        e["sitelinks"] = it["sitelinks"]
        e["wikidata"] = q
        if it["article"]:
            e["wikipedia"] = it["article"]
        if q in aat:
            e["aat"] = sorted(aat[q])[0]
        if q in links:
            e["profile"] = links[q]
        entries.append(e)

    entries.sort(key=lambda e: e["id"])
    counts = {k: sum(e["kind"] == k for e in entries) for k in KINDS}
    return {
        "catalogue_version": 1,
        "about": ("Visual styles known by name, from Wikidata. Index layer only: no Style DNA and "
                  "no research. Treat an entry as a lead to research, not as evidence."),
        "source": "Wikidata (CC0 1.0). Wikipedia and Getty AAT appear only as links and identifiers.",
        "endpoint": meta["endpoint"],
        "retrieved": meta["retrieved"],
        "selection": [{"wikidata": q, "class": label, "kind": kind, "min_sitelinks": n}
                      for q, label, kind, n in CLASSES],
        "count": len(entries),
        "kinds": counts,
        "linked_profiles": sum("profile" in e for e in entries),
        "entries": entries,
    }


def dump(catalogue: dict) -> str:
    """Header fields indented; one entry per line, so diffs stay readable."""
    head = {k: v for k, v in catalogue.items() if k != "entries"}
    text = json.dumps(head, indent=1, ensure_ascii=False)[:-2]
    lines = [json.dumps(e, ensure_ascii=False, separators=(",", ":")) for e in catalogue["entries"]]
    return text + ',\n "entries": [\n' + ",\n".join(lines) + "\n ]\n}\n"


def relink(catalogue: dict, links: dict[str, str] | None = None) -> dict:
    links = PROFILE_LINKS if links is None else links
    out = json.loads(json.dumps(catalogue))
    for e in out["entries"]:
        e.pop("profile", None)
        if e["wikidata"] in links:
            e["profile"] = links[e["wikidata"]]
    out["linked_profiles"] = sum("profile" in e for e in out["entries"])
    return out


def write_or_check(text: str, check: bool) -> int:
    current = CATALOGUE.read_text(encoding="utf-8") if CATALOGUE.is_file() else ""
    if check:
        if current == text:
            print("catalogue.json is current")
            return 0
        print("catalogue.json is out of date")
        return 1
    CATALOGUE.write_text(text, encoding="utf-8", newline="\n")
    print(f"wrote {CATALOGUE.relative_to(ROOT)} ({len(text.encode('utf-8')) // 1024} KB)")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Build the BeHim style catalogue from Wikidata.")
    sub = parser.add_subparsers(dest="cmd", required=True)
    f = sub.add_parser("fetch", help="query Wikidata, cache the results, then build")
    f.add_argument("--endpoint", default=DEFAULT_ENDPOINT)
    f.add_argument("--user-agent", default=DEFAULT_USER_AGENT)
    f.add_argument("--cache", type=Path, default=DEFAULT_CACHE)
    b = sub.add_parser("build", help="rebuild catalogue.json from the cache (offline)")
    b.add_argument("--cache", type=Path, default=DEFAULT_CACHE)
    b.add_argument("--check", action="store_true")
    r = sub.add_parser("relink", help="apply PROFILE_LINKS to the committed catalogue (offline)")
    r.add_argument("--check", action="store_true")
    args = parser.parse_args(argv)

    if args.cmd == "fetch":
        try:
            fetch(args.endpoint, args.user_agent, args.cache)
        except (urllib.error.URLError, TimeoutError) as exc:
            print(f"error: query failed: {exc}", file=sys.stderr)
            return 1
    if args.cmd in ("fetch", "build"):
        try:
            raw, meta = load_cache(args.cache)
        except FileNotFoundError as exc:
            print(f"error: {exc}", file=sys.stderr)
            return 2
        return write_or_check(dump(build(raw, meta)), getattr(args, "check", False))
    if not CATALOGUE.is_file():
        print("error: catalogue.json does not exist; run 'fetch' first", file=sys.stderr)
        return 2
    current = json.loads(CATALOGUE.read_text(encoding="utf-8"))
    return write_or_check(dump(relink(current)), args.check)


if __name__ == "__main__":
    sys.exit(main())
