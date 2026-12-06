#!/usr/bin/env python3
"""Deal a web design direction: a master (or a movement style), then its palette, type and seed.

A model asked for "a distinctive design" picks the same answer every time. This script
picks instead, at random, weighted by how well each option suits the kind of client, and
away from the folder's recent deals, so the next page gets something else.

By default it deals a **master** (kit/masters/<id>.json): one artist's hand and page
architecture, with rare fonts and a knowledge profile (kit/masters/<id>.md) to read before
composing. With --movements, or --style, it deals from the older movement styles
(kit/styles/<id>.json), where every page shares one layout family.

Usage:
    python deal.py --kind software                 # deal a master for a software client
    python deal.py --master hilma-af-klint         # the user named a master: deal only its parts
    python deal.py --kind place --count 3          # three candidates; the first is written
    python deal.py --movements --kind culture      # deal a movement style instead
    python deal.py --style bauhaus                 # the user named a movement style
    python deal.py --list

Writes .behim/deal.json (the direction compose.py builds from) and appends to
.behim/history.json in the current folder. Prints a direction card; --json prints JSON.

Standard library only. No network.
"""

from __future__ import annotations

import argparse
import datetime as _dt
import json
import random
import secrets
import sys
from pathlib import Path

from behim_lib import SKILL_DIR

STYLES_DIR = SKILL_DIR / "kit" / "styles"
MASTERS_DIR = SKILL_DIR / "kit" / "masters"
RECENT_MASTERS = 3
KINDS = ("software", "product", "service", "place", "culture", "community")
KIND_HELP = {
    "software": "apps, SaaS, AI, developer tools, games",
    "product": "a physical product or a brand that sells goods",
    "service": "people are hired: studios, clinics, firms, trades",
    "place": "people come to it: cafes, shops, hotels, venues",
    "culture": "museums, festivals, events, publications, artists",
    "community": "volunteer groups, libraries, clubs, charities",
}
RECENT_STYLES = 6
HISTORY_KEEP = 40


class DealError(Exception):
    pass


def load_styles(styles_dir: Path = STYLES_DIR) -> dict[str, dict]:
    styles = {}
    for p in sorted(styles_dir.glob("*.json")):
        s = json.loads(p.read_text(encoding="utf-8"))
        styles[s["id"]] = s
    if not styles:
        raise DealError(f"no web styles found in {styles_dir}")
    return styles


def load_masters(masters_dir: Path = MASTERS_DIR) -> dict[str, dict]:
    masters = {}
    for p in sorted(masters_dir.glob("*.json")):
        m = json.loads(p.read_text(encoding="utf-8"))
        if m.get("schema") == "behim.master/1":
            masters[m["id"]] = m
    if not masters:
        raise DealError(f"no masters found in {masters_dir}")
    return masters


def read_history(path: Path) -> list[dict]:
    if not path.is_file():
        return []
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return []
    return data.get("deals", []) if isinstance(data, dict) else []


def weighted_pick(r: random.Random, items: list[tuple[str, float]]) -> str:
    total = sum(w for _, w in items)
    x = r.uniform(0, total)
    for item, w in items:
        x -= w
        if x <= 0:
            return item
    return items[-1][0]


def fresh_first(r: random.Random, options: list[str], used: list[str]) -> str:
    """A random option not used recently; if all were, the one used longest ago."""
    unused = [o for o in options if o not in used]
    if unused:
        return r.choice(unused)
    return min(options, key=lambda o: max(i for i, u in enumerate(used) if u == o))


def deal_one(styles: dict, history: list[dict], r: random.Random, kind: str | None,
             style: str | None, exclude: set[str], fonts: str, taken: set[str]) -> dict:
    if style:
        if style not in styles:
            raise DealError(f"no web translation for '{style}'. Web-ready styles: {', '.join(sorted(styles))}")
        sid = style
        why = "named by the user"
    else:
        recent = [h.get("style") for h in history[-RECENT_STYLES:]]
        pool = [(sid, s["kinds"].get(kind, 1)) for sid, s in styles.items()
                if sid not in exclude and sid not in taken and s["kinds"].get(kind, 1) > 0]
        fresh = [(sid, w) for sid, w in pool if sid not in recent]
        candidates = fresh or pool
        if not candidates:
            raise DealError("every style is excluded")
        sid = weighted_pick(r, [(i, float(w) ** 2) for i, w in candidates])
        why = f"dealt for a {kind} client" + ("" if fresh else " (every style was used recently)")
    s = styles[sid]
    used_pal = [h.get("palette") for h in history if h.get("style") == sid]
    used_hero = [h.get("hero") for h in history[-6:]]
    layout = s["layout"]
    palette = fresh_first(r, [p["id"] for p in s["palettes"]], used_pal)
    type_id = r.choice([t["id"] for t in s["type"]])
    hero = fresh_first(r, layout["heroes"], used_hero)
    band = sid in ("arts-and-crafts", "op-art") or r.random() < 0.45
    return {
        "schema": "behim.deal/1",
        "kind": kind,
        "style": sid,
        "style_name": s["name"],
        "profile": s["profile"],
        "palette": palette,
        "type": type_id,
        "fonts": fonts,
        "hero": hero,
        "nav": r.choice(layout.get("nav", ["left"])),
        "variants": {"features": r.choice(layout["features"]), "steps": r.choice(layout["steps"])},
        "rhythm": r.choice(["alt-odd", "alt-even"]),
        "band": band,
        "seed": f"{r.getrandbits(32):08x}",
        "why": why,
        "dealt": _dt.date.today().isoformat(),
    }


def deal_master(masters: dict, history: list[dict], r: random.Random, kind: str | None,
                master: str | None, exclude: set[str], fonts: str, taken: set[str]) -> dict:
    if master:
        if master not in masters:
            raise DealError(f"no master '{master}'. Masters: {', '.join(sorted(masters))}")
        mid, why = master, "named by the user"
    else:
        recent = [h.get("master") for h in history if h.get("master")][-RECENT_MASTERS:]
        pool = [(mid, m["kinds"].get(kind, 1)) for mid, m in masters.items()
                if mid not in exclude and mid not in taken and m["kinds"].get(kind, 1) > 0]
        fresh = [(mid, w) for mid, w in pool if mid not in recent]
        candidates = fresh or pool
        if not candidates:
            raise DealError("every master is excluded")
        mid = weighted_pick(r, [(i, float(w) ** 2) for i, w in candidates])
        why = f"dealt for a {kind} client" + ("" if fresh else " (every master was used recently)")
    m = masters[mid]
    used_pal = [h.get("palette") for h in history if h.get("master") == mid]
    return {
        "schema": "behim.deal/1",
        "kind": kind,
        "master": mid,
        "master_name": m["name"],
        "architecture": m["architecture"],
        "profile": f"kit/masters/{mid}.md",
        "palette": fresh_first(r, [p["id"] for p in m["palettes"]], used_pal),
        "type": r.choice([t["id"] for t in m["type"]]),
        "fonts": fonts,
        "seed": f"{r.getrandbits(32):08x}",
        "why": why,
        "dealt": _dt.date.today().isoformat(),
    }


def master_card(d: dict, masters: dict) -> str:
    m = masters[d["master"]]
    p = next(p for p in m["palettes"] if p["id"] == d["palette"])
    t = next(t for t in m["type"] if t["id"] == d["type"])
    ranks = f"{t['display']['family']} ({t['display']['rank']}) display, {t['text']['family']} ({t['text']['rank']}) text"
    if t.get("accent"):
        ranks += f", {t['accent']['family']} ({t['accent']['rank']}) accent"
    fonts = ranks if d["fonts"] == "web" else f"system fallbacks for {ranks}"
    lines = [
        f"Direction: {m['name']}, a master ({d['why']})",
        f"  Basis:    {m['basis']}",
        f"  Page:     the '{m['architecture']}' architecture",
        f"  Palette:  {p['name']} ({d['palette']}): " + ", ".join(f"{k} {v}" for k, v in list(p["colours"].items())[:6]),
        f"  Type:     {fonts}. Ranks are Google Fonts popularity out of 1,961",
        f"  Seed:     {d['seed']}",
        f"  Profile:  {d['profile']}  (read it before writing copy or composing)",
    ]
    return "\n".join(lines)


def card(d: dict, styles: dict) -> str:
    s = styles[d["style"]]
    p = next(p for p in s["palettes"] if p["id"] == d["palette"])
    t = next(t for t in s["type"] if t["id"] == d["type"])
    font = t["display"].split(",")[0].strip('"')
    if d["fonts"] == "web" and t.get("web"):
        font = t["web"]["display"].strip('"')
    lines = [
        f"Direction: {s['name']} ({d['why']})",
        f"  Basis:    {s['basis']}",
        f"  Palette:  {p['name']} - bg {p['bg']}, ink {p['ink']}, accent {p['accent']}, motif {' '.join(p['motif'])}",
        f"  Type:     {d['type']} ({font} display, weight {t['display_weight']}{', ' + t['display_case'] if t['display_case'] != 'none' else ''})",
        f"  Hero:     {d['hero']}   Nav: {d['nav']}   Features: {d['variants']['features']}   Steps: {d['variants']['steps']}   Band: {'yes' if d['band'] else 'no'}",
        f"  Seed:     {d['seed']} (artwork: motifs.py --style {d['style']} --seed {d['seed']})",
        f"  Profile:  library/{s['profile']}.md",
    ]
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Deal a web design direction: a master by default, or a movement style.")
    ap.add_argument("--kind", choices=KINDS, help="the kind of client: " + "; ".join(f"{k} = {v}" for k, v in KIND_HELP.items()))
    ap.add_argument("--master", help="use this master (the user named it); only its parts are dealt")
    ap.add_argument("--movements", action="store_true", help="deal a movement style (kit/styles) instead of a master")
    ap.add_argument("--style", help="use this movement style (the user named it); only its parts are dealt")
    ap.add_argument("--exclude", default="", help="comma-separated master or style ids to leave out")
    ap.add_argument("--count", type=int, default=1, help="deal this many different directions (1-5); the first is written")
    ap.add_argument("--fonts", choices=("system", "web"), default=None,
                    help="web fonts from Google Fonts (default for masters: their rare fonts are the point) or "
                         "system font stacks (default for movement styles; no external requests)")
    ap.add_argument("--seed", help="a fixed random seed, for a repeatable deal")
    ap.add_argument("--dir", default=".", help="the project folder (default: current)")
    ap.add_argument("--no-write", action="store_true", help="print only; write neither deal.json nor history")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--list", action="store_true", help="list the web-ready styles and their best kinds")
    a = ap.parse_args(argv)

    use_masters = not (a.movements or a.style)
    if a.master and not use_masters:
        ap.error("--master can't be combined with --movements or --style")
    try:
        styles = load_styles()
        masters = load_masters()
    except DealError as e:
        print(f"error: {e}", file=sys.stderr)
        return 2
    if a.list:
        print("Masters (dealt by default):")
        for mid, m in masters.items():
            best = ", ".join(k for k, w in sorted(m["kinds"].items(), key=lambda kv: -kv[1]) if w >= 3)
            print(f"  {mid:28} {m['name']}, '{m['architecture']}' page  (best for: {best or '-'})")
        print("Movement styles (--movements or --style):")
        for sid, s in styles.items():
            best = ", ".join(k for k, w in sorted(s["kinds"].items(), key=lambda kv: -kv[1]) if w >= 3)
            print(f"  {sid:28} {s['name']}  (best for: {best or '-'})")
        return 0
    if not a.kind and not a.style and not a.master:
        ap.error("--kind is required unless --master or --style names one")
    fonts = a.fonts or ("web" if use_masters else "system")
    if not 1 <= a.count <= 5:
        ap.error("--count must be 1 to 5")

    folder = Path(a.dir)
    hist_path = folder / ".behim" / "history.json"
    history = read_history(hist_path)
    r = random.Random(a.seed) if a.seed else random.Random(secrets.randbits(64))
    exclude = {x.strip() for x in a.exclude.split(",") if x.strip()}
    deals, taken = [], set()
    try:
        for _ in range(a.count if not (a.style or a.master) else 1):
            if use_masters:
                d = deal_master(masters, history, r, a.kind, a.master, exclude, fonts, taken)
                taken.add(d["master"])
            else:
                d = deal_one(styles, history, r, a.kind, a.style, exclude, fonts, taken)
                taken.add(d["style"])
            deals.append(d)
    except DealError as e:
        print(f"error: {e}", file=sys.stderr)
        return 2

    if not a.no_write:
        (folder / ".behim").mkdir(parents=True, exist_ok=True)
        (folder / ".behim" / "deal.json").write_text(json.dumps(deals[0], indent=2) + "\n", encoding="utf-8")
        keys = ("master", "palette", "type", "seed", "kind", "dealt") if use_masters else \
            ("style", "palette", "type", "hero", "seed", "kind", "dealt")
        entry = {k: deals[0][k] for k in keys}
        history = (history + [entry])[-HISTORY_KEEP:]
        hist_path.write_text(json.dumps({"deals": history}, indent=2) + "\n", encoding="utf-8")

    if a.json:
        print(json.dumps(deals if a.count > 1 else deals[0], indent=2))
    else:
        for i, d in enumerate(deals, 1):
            if len(deals) > 1:
                print(f"[{i}]{' (written to .behim/deal.json)' if i == 1 and not a.no_write else ''}")
            print(master_card(d, masters) if use_masters else card(d, styles))
        if not a.no_write:
            first = deals[0].get("master") or deals[0]["style"]
            print("\nWritten: .behim/deal.json. Build it with compose.py; deal again with --exclude "
                  f"{first} if the user rejects it.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
