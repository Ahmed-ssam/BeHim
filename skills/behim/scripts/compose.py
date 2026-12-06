#!/usr/bin/env python3
"""Compose a complete, single-file landing page from a content file and a dealt direction.

The agent writes the words (content.json, from the brief); deal.py has dealt the style,
palette, type, hero and section variants; this script renders them with BeHim's kit:
one CSS system, the style's tokens and rules, seeded artwork from motifs.py, and a small
motion layer. The result is one HTML file with everything inline (no external files,
unless --fonts web was dealt and the brief allows web fonts).

Usage:
    python compose.py content.json                      # reads .behim/deal.json, writes index.html
    python compose.py content.json --deal my-deal.json --out page.html
    python compose.py --example > content.json          # a filled-in example to start from

Refine the page by hand afterwards if the brief needs it, inside the system: change
tokens and add page rules in the <style id="page"> block, not a second system.

Standard library only. No network.
"""

from __future__ import annotations

import argparse
import datetime as _dt
import html
import json
import re
import shutil
import sys
import urllib.parse
from pathlib import Path

from behim_lib import SKILL_DIR, InputError, load_schema, validate
from contrast_check import contrast_ratio
import motifs
import masterpage

KIT = SKILL_DIR / "kit"
STYLES = KIT / "styles"

LIMITS = {  # type: (min items, max items)
    "features": (2, 6), "steps": (2, 6), "facts": (2, 8), "faq": (2, 8),
}

EXAMPLE = {
    "brand": "Fieldnote",
    "title": "Fieldnote: shared survey notes for small ecology teams",
    "description": "Fieldnote keeps a small ecology team's survey notes, photos and species counts in one shared notebook that works offline.",
    "lang": "en",
    "hero": {
        "h1": "Survey notes your whole ecology team can read",
        "lead": "Record counts, photos and weather on site, offline, and find them again by species, place or date.",
        "primary": {"label": "Start a free trial", "href": "#start"},
        "secondary": {"label": "See the notebook", "href": "#notebook"},
        "facts": ["Works offline", "For teams of 2 to 15"],
    },
    "sections": [
        {"type": "features", "id": "features", "nav": "Features", "heading": "What a survey day needs",
         "items": [{"title": "Counts by species", "text": "Tally as you walk; totals add up per transect."},
                   {"title": "Photos in place", "text": "Each photo sits beside the count it proves."},
                   {"title": "Offline first", "text": "Notes sync when the team is back in signal."}]},
        {"type": "showcase", "id": "notebook", "nav": "Notebook", "heading": "One notebook per site",
         "window": "Hartmoor Fen - June surveys",
         "table": {"columns": ["Ref", "Species", "Count", "Status"],
                   "rows": [["T1-04", "Reed bunting", "6", "Checked"], ["T1-07", "Water vole", "2", "Needs photo"],
                            ["T2-01", "Marsh harrier", "1", "Checked"]]},
         "tag_column": 3},
        {"type": "statement", "text": "A survey is only as good as the notes the next person can read.",
         "highlight": ["the next person can read"]},
        {"type": "faq", "id": "faq", "nav": "Questions", "heading": "Questions",
         "items": [{"q": "Does it work without signal?", "a": "Yes. Notes are stored on the device and sync later."},
                   {"q": "Can we export our data?", "a": "Describe only what the brief says; this is an example."}]},
    ],
    "close": {"heading": "Take Fieldnote on your next survey", "text": "Try it with your team on one site first.",
              "primary": {"label": "Start a free trial", "href": "#start"}},
    "footer": {"links": [{"label": "Features", "href": "#features"}, {"label": "Questions", "href": "#faq"}]},
}


class ComposeError(Exception):
    pass


def e(text) -> str:
    return html.escape(str(text), quote=True)


def mix(a: str, b: str, t: float) -> str:
    """Mix two hex colours: t=0 gives a, t=1 gives b."""
    pa = [int(a[i:i + 2], 16) for i in (1, 3, 5)]
    pb = [int(b[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(x + (y - x) * t):02x}" for x, y in zip(pa, pb))


# ------------------------------------------------------------------ loading and checks

def load_style(style_id: str) -> dict:
    p = STYLES / f"{style_id}.json"
    if not p.is_file():
        raise ComposeError(f"no web style '{style_id}' in kit/styles")
    return json.loads(p.read_text(encoding="utf-8"))


def check_content(c: dict) -> list[str]:
    errors = validate(c, load_schema("page-content.schema.json"))
    seen_ids = set()
    for i, s in enumerate(c.get("sections", []) if isinstance(c.get("sections"), list) else []):
        where = f"sections[{i}] ({s.get('type')})"
        t = s.get("type")
        if t in LIMITS:
            items = s.get("items")
            lo, hi = LIMITS[t]
            if not isinstance(items, list) or not lo <= len(items) <= hi:
                errors.append(f"{where}: needs {lo} to {hi} items")
            else:
                keys = ("q", "a") if t == "faq" else ("label", "value") if t == "facts" else ("title", "text")
                for j, it in enumerate(items):
                    if not isinstance(it, dict) or any(not str(it.get(k, "")).strip() for k in keys):
                        errors.append(f"{where}: items[{j}] needs {' and '.join(keys)}")
        if t in ("features", "steps", "faq", "showcase", "visit", "text") and not str(s.get("heading", "")).strip():
            errors.append(f"{where}: needs a heading")
        if t == "statement":
            text = str(s.get("text", ""))
            if not 20 <= len(text) <= 400:
                errors.append(f"{where}: text must be 20 to 400 characters")
            for h in s.get("highlight", []) or []:
                if h not in text:
                    errors.append(f"{where}: highlight '{h}' is not in the text")
        if t == "showcase":
            tb = s.get("table") or {}
            cols, rows = tb.get("columns"), tb.get("rows")
            if not isinstance(cols, list) or not 2 <= len(cols) <= 6:
                errors.append(f"{where}: table.columns needs 2 to 6 names")
            elif not isinstance(rows, list) or not 2 <= len(rows) <= 8 or any(not isinstance(r, list) or len(r) != len(cols) for r in rows):
                errors.append(f"{where}: table.rows needs 2 to 8 rows, each with {len(cols)} cells")
        if t == "visit" and not str(s.get("address", "")).strip():
            errors.append(f"{where}: needs an address")
        if t == "text" and not s.get("paragraphs"):
            errors.append(f"{where}: needs paragraphs")
        sid = s.get("id")
        if sid:
            if sid in seen_ids:
                errors.append(f"{where}: id '{sid}' is used twice")
            seen_ids.add(sid)
    for path, action in actions(c):
        if action.get("href", "").strip() == "#":
            errors.append(f"{path}: href '#' goes nowhere; link a section id, a page or a mailto:")
    return errors


def actions(c: dict):
    h = c.get("hero", {}) if isinstance(c.get("hero"), dict) else {}
    for k in ("primary", "secondary"):
        if isinstance(h.get(k), dict):
            yield f"hero.{k}", h[k]
    if isinstance(c.get("close"), dict) and isinstance(c["close"].get("primary"), dict):
        yield "close.primary", c["close"]["primary"]
    for i, a in enumerate((c.get("footer") or {}).get("links", []) or []):
        if isinstance(a, dict):
            yield f"footer.links[{i}]", a


# ------------------------------------------------------------------ tokens

def tokens(style: dict, deal: dict) -> tuple[str, dict, dict]:
    pal = next((p for p in style["palettes"] if p["id"] == deal["palette"]), None)
    typ = next((t for t in style["type"] if t["id"] == deal["type"]), None)
    if pal is None or typ is None:
        raise ComposeError(f"the deal names palette '{deal['palette']}' or type '{deal['type']}', which {style['id']} doesn't have")
    shape, layout = style["shape"], style["layout"]
    bg, ink, accent, a_ink = pal["bg"], pal["ink"], pal["accent"], pal["accent_ink"]
    if contrast_ratio(a_ink, accent) >= 4.5:
        action, action_ink = accent, a_ink
    else:
        action, action_ink = ink, bg
    inv_bg, inv_ink = ink, bg
    if contrast_ratio(accent, inv_bg) >= 3 and contrast_ratio(a_ink, accent) >= 4.5:
        inv_action, inv_action_ink = accent, a_ink
    else:
        inv_action, inv_action_ink = bg, ink
    disp, text = typ["display"], typ["text"]
    if deal.get("fonts") == "web" and typ.get("web"):
        disp = f'{typ["web"]["display"]}, {disp}'
        text = f'{typ["web"]["text"]}, {text}'
    density = {"low": "clamp(88px, 12vw, 168px)", "medium": "clamp(72px, 10vw, 136px)", "high": "clamp(56px, 8vw, 104px)"}
    radius = shape["radius"]
    radius_btn = "999px" if int(re.sub(r"\D", "", radius) or 0) >= 18 else radius
    shadow = {"none": "none", "hard": f"6px 6px 0 {ink}", "soft": "0 18px 40px -22px rgb(0 0 0 / 0.35)"}[shape["shadow"]]
    m = (pal["motif"] + [accent] * 4)[:4]
    v = {
        "--bg": bg, "--surface": pal["surface"], "--ink": ink, "--muted": pal["muted"],
        "--accent": accent, "--accent-ink": a_ink, "--action": action, "--action-ink": action_ink,
        "--m1": m[0], "--m2": m[1], "--m3": m[2], "--m4": m[3],
        "--line": mix(bg, ink, 0.16), "--tag": mix(bg, accent, 0.2), "--hl": mix(bg, accent, 0.45),
        "--inv-bg": inv_bg, "--inv-ink": inv_ink, "--inv-muted": mix(inv_bg, inv_ink, 0.78),
        "--inv-line": mix(inv_bg, inv_ink, 0.22), "--inv-action": inv_action, "--inv-action-ink": inv_action_ink,
        "--font-display": disp, "--font-text": text, "--font-mono": typ["mono"],
        "--dw": str(typ["display_weight"]), "--dt": typ["display_tracking"], "--dcase": typ["display_case"],
        "--dstyle": typ["display_style"], "--dlh": str(typ["display_leading"]), "--tw": str(typ["text_weight"]),
        "--radius": radius, "--radius-btn": radius_btn, "--bw": shape["border"], "--shadow": shadow, "--rule": shape["rule"],
        "--scale": str(layout.get("scale", 1.0)), "--sec": density[layout.get("density", "medium")],
        "--wrap": "1200px", "--gut": "clamp(20px, 5vw, 64px)", "--gap": "clamp(16px, 2.4vw, 32px)",
        "--ease": "cubic-bezier(0.2, 0.7, 0.2, 1)",
    }
    css = ":root {\n" + "\n".join(f"  {k}: {val};" for k, val in v.items()) + "\n  color-scheme: " + ("dark" if pal["dark"] else "light") + ";\n}"
    return css, pal, typ


def favicon(style: str, seed: str, pal: dict) -> str:
    svg = motifs.mark(style, seed)
    m = (pal["motif"] + [pal["accent"]] * 4)[:4]
    rules = (f".f1{{fill:{m[0]}}}.f2{{fill:{m[1]}}}.f3{{fill:{m[2]}}}.f4{{fill:{m[3]}}}.fi{{fill:{pal['ink']}}}"
             f".fb{{fill:{pal['bg']}}}.fs{{fill:{pal['surface']}}}.sa{{stroke:{m[0]};fill:none}}.si{{stroke:{pal['ink']}}}.nofill{{fill:none}}")
    svg = svg.replace("<defs>", "").replace("</defs>", "")
    svg = re.sub(r"(<svg[^>]*>)", lambda mm: mm.group(1) + f"<style>{rules}</style>", svg, count=1)
    return "data:image/svg+xml," + urllib.parse.quote(svg)


# ------------------------------------------------------------------ rendering

def head_block(s: dict) -> str:
    out = f'<header class="sec__head">'
    if s.get("heading"):
        out += f'<h2 class="h2" id="{e(s["_id"])}-h">{e(s["heading"])}</h2>'
    if s.get("intro"):
        out += f'<p class="intro">{e(s["intro"])}</p>'
    return out + "</header>"


def render_features(s, deal, style_id):
    v = deal["variants"]["features"]
    cards = []
    for i, it in enumerate(s["items"]):
        if v == "numbered":
            body = f'<span class="num" aria-hidden="true">{i + 1:02d}</span><div><h3 class="h3">{e(it["title"])}</h3><p>{e(it["text"])}</p></div>'
        elif v == "rows":
            art = motifs.draw(style_id, f'{deal["seed"]}-f{i}', "tile")
            body = f'<div class="card__art">{art}</div><div><h3 class="h3">{e(it["title"])}</h3><p>{e(it["text"])}</p></div>'
        elif v == "grid":
            body = f'<span class="card__mark" aria-hidden="true"></span><h3 class="h3">{e(it["title"])}</h3><p>{e(it["text"])}</p>'
        else:
            body = f'<h3 class="h3">{e(it["title"])}</h3><p>{e(it["text"])}</p>'
        cards.append(f'<article class="card">{body}</article>')
    return head_block(s) + f'<div class="features">{"".join(cards)}</div>', f"v-{v}"


def render_steps(s, deal, style_id):
    lis = "".join(f'<li><h3 class="h3">{e(it["title"])}</h3><p>{e(it["text"])}</p></li>' for it in s["items"])
    return head_block(s) + f'<ol class="steps">{lis}</ol>', f'v-{deal["variants"]["steps"]}'


def render_statement(s, deal, style_id):
    text = e(s["text"])
    for h in s.get("highlight", []) or []:
        text = text.replace(e(h), f"<mark>{e(h)}</mark>", 1)
    head = f'<h2 class="vh" id="{e(s["_id"])}-h">{e(s.get("heading") or "In short")}</h2>'
    art = motifs.draw(style_id, f'{deal["seed"]}-statement', "tile")
    return head + f'<div class="statement-wrap"><p class="statement">{text}</p><div class="statement__art" data-reveal>{art}</div></div>', ""


def render_facts(s, deal, style_id):
    rows = "".join(f'<div><dt>{e(it["label"])}</dt><dd>{e(it["value"])}</dd></div>' for it in s["items"])
    return (head_block(s) if s.get("heading") else "") + f'<dl class="facts">{rows}</dl>', ""


def render_showcase(s, deal, style_id):
    tb = s["table"]
    tag = s.get("tag_column")
    th = "".join(f'<th scope="col">{e(c)}</th>' for c in tb["columns"])
    trs = ""
    for row in tb["rows"]:
        cells = []
        for j, v in enumerate(row):
            cells.append(f'<td><span class="tag">{e(v)}</span></td>' if tag == j else f"<td>{e(v)}</td>")
        trs += f"<tr>{''.join(cells)}</tr>"
    win = f'<b>{e(s.get("window", ""))}</b>' if s.get("window") else ""
    frame = (f'<div class="showcase__frame"><div class="showcase__bar" aria-hidden="true"><i></i><i></i><i></i>{win}</div>'
             f'<div class="showcase__scroll" tabindex="0" role="region" aria-label="{e(s.get("window") or s["heading"])}">'
             f'<table><thead><tr>{th}</tr></thead><tbody>{trs}</tbody></table></div></div>')
    return head_block(s) + f'<div class="showcase">{frame}</div>', ""


def render_faq(s, deal, style_id):
    det = "".join(f'<details><summary>{e(it["q"])}</summary><p>{e(it["a"])}</p></details>' for it in s["items"])
    return head_block(s) + f'<div class="faq">{det}</div>', ""


def render_visit(s, deal, style_id):
    hours = "".join(f'<li><span>{e(h["days"])}</span><span>{e(h["time"])}</span></li>' for h in s.get("hours", []))
    left = f'<p class="address">{e(s["address"])}</p>' + (f'<p>{e(s["note"])}</p>' if s.get("note") else "")
    right = f'<ul class="hours" aria-label="Opening hours">{hours}</ul>' if hours else ""
    return head_block(s) + f'<div class="visit"><div>{left}</div><div>{right}</div></div>', ""


def render_text(s, deal, style_id):
    ps = "".join(f"<p>{e(p)}</p>" for p in s["paragraphs"])
    return head_block(s) + f'<div class="prose">{ps}</div>', ""


RENDER = {"features": render_features, "steps": render_steps, "statement": render_statement, "facts": render_facts,
          "showcase": render_showcase, "faq": render_faq, "visit": render_visit, "text": render_text}

# The h1's column at 1440 wide (px) and the lines it may take there.
HERO_COLUMN = {"split": (584, 4), "asymmetric": (481, 4), "poster": (595, 3), "frame": (661, 3),
               "editorial": (1200, 3), "centre": (995, 3), "index": (892, 3)}
PHONE_COLUMN = 350


def fit_h1(text: str, layout: str, em: float, scale: float) -> tuple[int, int]:
    """Font sizes (px) for the h1 at 1440 and on a phone, from its length and the face's width.

    The widest the text may be is its column; the longest word must fit on one line.
    The browser check verifies the result (line count, overflow)."""
    width, lines = HERO_COLUMN.get(layout, (584, 4))
    chars = max(len(text), 1)
    longest = max((len(w) for w in text.split()), default=1)
    cap = (124 if layout == "editorial" else 96) * scale
    desk = min(width * lines / (chars * em) * 0.9, width / (longest * em) * 0.95, cap)
    phone = min(PHONE_COLUMN * 5 / (chars * em) * 0.9, PHONE_COLUMN / (longest * em) * 0.95, 56)
    return max(int(desk), 34), max(int(phone), 24)


HERO_SIZE = {"split": (800, 640), "asymmetric": (800, 800), "poster": (1440, 900), "frame": (1440, 900),
             "editorial": (1500, 440), "centre": (1500, 470), "index": (1500, 470)}


def action_html(a: dict, cls: str) -> str:
    return f'<a class="btn {cls}" href="{e(a["href"])}">{e(a["label"])}</a>'


def render_hero(c: dict, deal: dict, style_id: str, nav: list[tuple[str, str]], em: float = 0.56, scale: float = 1.0) -> str:
    h = c["hero"]
    layout = deal["hero"]
    desk, phone = fit_h1(h["h1"], layout, em, scale)
    art = motifs.draw(style_id, deal["seed"], "hero", HERO_SIZE.get(layout, (800, 640)))
    parts = []
    if h.get("eyebrow"):
        parts.append(f'<p class="eyebrow" data-enter style="--d:0">{e(h["eyebrow"])}</p>')
    parts.append(f'<h1 class="h1" data-enter style="--d:1; --h1: {desk}px; --h1n: {desk}; --h1-min: {phone}px">{e(h["h1"])}</h1>')
    sub = f'<p class="lead" data-enter style="--d:2">{e(h["lead"])}</p>'
    acts = action_html(h["primary"], "btn--primary btn--lg")
    if h.get("secondary"):
        acts += action_html(h["secondary"], "btn--ghost btn--lg")
    sub += f'<div class="actions" data-enter style="--d:3">{acts}</div>'
    if h.get("facts"):
        sub += '<ul class="hero__facts" data-enter style="--d:4">' + "".join(f"<li>{e(f)}</li>" for f in h["facts"]) + "</ul>"
    if layout == "editorial":
        parts.append(f'<div class="hero__sub"><div>{sub}</div></div>')
    else:
        parts.append(sub)
    text = f'<div class="hero__text">{"".join(parts)}</div>'
    art_html = f'<div class="hero__art" data-enter style="--d:2">{art}</div>'
    index = ""
    if layout == "index" and nav:
        index = '<ol class="hero__index">' + "".join(
            f'<li><a href="#{e(i)}"><span>{n + 1:02d}</span>{e(label)}</a></li>' for n, (i, label) in enumerate(nav)) + "</ol>"
    return (f'<section class="hero hero--{layout}" id="top" aria-labelledby="hero-h">'
            f'<div class="wrap hero__grid">{index}{text}{art_html}</div></section>').replace('<h1 class="h1"', '<h1 class="h1" id="hero-h"', 1)


def compose(content: dict, deal: dict, base_css: str | None = None, motion_js: str | None = None) -> str:
    errors = check_content(content)
    if errors:
        raise ComposeError("content.json has problems:\n  - " + "\n  - ".join(errors))
    style = load_style(deal["style"])
    root_css, pal, typ = tokens(style, deal)
    base_css = base_css if base_css is not None else (KIT / "base.css").read_text(encoding="utf-8")
    motion_js = motion_js if motion_js is not None else (KIT / "motion.js").read_text(encoding="utf-8")
    style_css = "\n".join(style.get("css", []))
    sid, seed = style["id"], deal["seed"]

    sections, nav = [], []
    alt_parity = 1 if deal.get("rhythm") == "alt-odd" else 0
    for i, s in enumerate(content["sections"]):
        s = dict(s)
        s["_id"] = s.get("id") or f'{s["type"]}-{i + 1}'
        inner, variant = RENDER[s["type"]](s, deal, sid)
        alt = " sec--alt" if (i % 2 == alt_parity and s["type"] != "statement") else ""
        cls = f'sec sec--{s["type"]}{alt}' + (f" {variant}" if variant else "")
        sections.append(f'<section class="{cls}" id="{e(s["_id"])}" aria-labelledby="{e(s["_id"])}-h"><div class="wrap">{inner}</div></section>')
        if s.get("nav"):
            nav.append((s["_id"], s["nav"]))
    nav = nav[:5]
    if deal.get("band"):
        band = motifs.draw(sid, f"{seed}-band", "band", (1600, 300))
        sections.append(f'<div class="band" aria-hidden="true" data-reveal>{band}</div>')

    mark = motifs.mark(sid, seed)
    brand = c_brand = e(content["brand"])
    links = "".join(f'<li><a href="#{e(i)}">{e(label)}</a></li>' for i, label in nav)
    cta = action_html(content["hero"]["primary"], "btn--primary nav__cta")
    nav_html = (f'<header class="nav nav--{deal.get("nav", "left")}"><div class="wrap nav__in">'
                f'<a class="brand" href="#top" aria-label="{c_brand}, back to top">{mark}<span class="brand__name">{brand}</span></a>'
                + (f'<button class="nav__toggle" type="button" aria-expanded="false" aria-controls="menu">Menu</button>'
                   f'<nav aria-label="Main"><ul class="nav__links" id="menu">{links}</ul></nav>' if links else "")
                + f'{cta}</div></header>')

    close = content["close"]
    foot_links = (content.get("footer") or {}).get("links") or [{"label": label, "href": f"#{i}"} for i, label in nav]
    year = _dt.date.today().year
    note = (content.get("footer") or {}).get("note")
    closing = (f'<footer class="closing" id="contact"><div class="wrap"><div class="close">'
               f'<h2 class="h2">{e(close["heading"])}</h2>' + (f'<p>{e(close["text"])}</p>' if close.get("text") else "")
               + action_html(close["primary"], "btn--primary btn--lg") + '</div><div class="foot">'
               f'<a class="brand" href="#top" aria-label="{c_brand}, back to top">{mark}<span class="brand__name">{brand}</span></a>'
               + (f'<nav aria-label="Footer"><ul class="foot__links">' + "".join(
                   f'<li><a href="{e(a["href"])}">{e(a["label"])}</a></li>' for a in foot_links) + "</ul></nav>" if foot_links else "")
               + f'<p class="foot__legal">&copy; {year} {brand}' + (f" &middot; {e(note)}" if note else "") + "</p></div></div></footer>")

    fonts_link = ""
    if deal.get("fonts") == "web" and typ.get("web"):
        fonts_link = ('<link rel="preconnect" href="https://fonts.googleapis.com">'
                      '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
                      f'<link rel="stylesheet" href="{e(typ["web"]["href"])}">')
    allowed = sorted({pal[k] for k in ("bg", "surface", "ink", "muted", "accent", "accent_ink")} | set(pal["motif"]))
    deal_meta = json.dumps({"style": sid, "palette": pal["id"], "type": typ["id"], "hero": deal["hero"], "seed": seed,
                            "colours": allowed, "fonts": [typ["display"].split(",")[0].strip().strip('"'),
                                                          typ["text"].split(",")[0].strip().strip('"')]})
    lang = e(content.get("lang", "en"))
    page = f"""<!doctype html>
<html lang="{lang}" data-kind="{e(deal.get('kind') or '')}" data-style="{e(sid)}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(content['title'])}</title>
<meta name="description" content="{e(content['description'])}">
<meta property="og:title" content="{e(content['title'])}">
<meta property="og:description" content="{e(content['description'])}">
<meta property="og:type" content="website">
<meta name="theme-color" content="{pal['bg']}">
<meta name="generator" content="BeHim compose.py">
<link rel="icon" href="{favicon(sid, seed, pal)}">
{fonts_link}<style id="kit">
{root_css}
{base_css}
/* style: {sid} */
{style_css}
</style>
<style id="page">
/* Page rules for this client go here. */
</style>
<script type="application/json" id="behim-deal">{deal_meta}</script>
</head>
<body>
<!-- BeHim deal: style={sid} palette={pal['id']} type={typ['id']} hero={deal['hero']} features={deal['variants']['features']} seed={seed} -->
<a class="skip" href="#main">Skip to content</a>
{nav_html}
<main id="main">
{render_hero(content, deal, sid, nav, typ.get("em", 0.56), float(style["layout"].get("scale", 1.0)))}
{chr(10).join(sections)}
</main>
{closing}
<script>
{motion_js}
</script>
</body>
</html>
"""
    return page


def read_painting(image: Path, out: Path, master_id: str, zone: str | None = None, pre_read: str | None = None) -> dict:
    """Read the painting (art_read.py) and copy it next to the page as <page>-art<ext>. Returns the reading plus _src."""
    if not image.is_file():
        raise InputError(f"{image} not found")
    ext = image.suffix.lower()
    if ext not in (".png", ".jpg", ".jpeg", ".webp"):
        raise InputError(f"{image.name}: use a PNG, JPEG or WebP painting")
    if pre_read:
        art = json.loads(Path(pre_read).read_text(encoding="utf-8"))
        if art.get("schema") != "behim.art/1":
            raise InputError(f"{pre_read} is not an art_read.py --json result")
    else:
        import art_read  # starts a headless browser, so only when a painting is given
        prefer = zone or (masterpage.load_master(master_id).get("paint") or {}).get("zone")
        try:
            art = art_read.read_art(image, prefer)
        except art_read.bc.CheckError as ex:
            raise InputError(f"could not read the painting: {ex}") from ex
    dest = out.parent / f"{out.stem}-art{ext}"
    dest.parent.mkdir(parents=True, exist_ok=True)
    if image.resolve() != dest.resolve():
        shutil.copyfile(image, dest)
    art["_src"] = dest.name
    return art


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Compose a single-file landing page from content.json and a deal.")
    ap.add_argument("content", nargs="?", help="the page content (see --example)")
    ap.add_argument("--deal", default=".behim/deal.json", help="the dealt direction (default .behim/deal.json)")
    ap.add_argument("--out", default="index.html")
    ap.add_argument("--example", action="store_true", help="print an example content file")
    ap.add_argument("--master", choices=masterpage.list_masters(), help="render in this master instead of the deal file")
    ap.add_argument("--palette", help="with --master: palette id (default: the master's first)")
    ap.add_argument("--type", help="with --master: type pairing id (default: the master's first)")
    ap.add_argument("--seed", help="with --master: seed for the artwork (default 1)")
    ap.add_argument("--brand", metavar="DIR", help="with a master: also write mark.svg, logo.svg and banner.svg to DIR")
    ap.add_argument("--art", metavar="IMAGE", help="with a master: a painting made from paint_brief.py's prompt becomes the hero "
                    "(read with the system's Chrome or Edge, copied next to the page)")
    ap.add_argument("--art-zone", choices=["left", "right", "top", "centre", "panel"], help="with --art: where the words go "
                    "(default: the master's; kept unless the painting is clearly busier there)")
    ap.add_argument("--art-read", metavar="JSON", help="with --art: use this art_read.py --json result instead of reading the image again")
    a = ap.parse_args(argv)
    if a.example:
        print(json.dumps(EXAMPLE, indent=2, ensure_ascii=False))
        return 0
    if not a.content:
        ap.error("give a content file, or --example")
    try:
        content = json.loads(Path(a.content).read_text(encoding="utf-8"))
        deal = {} if a.master else json.loads(Path(a.deal).read_text(encoding="utf-8"))
    except FileNotFoundError as ex:
        print(f"error: {ex.filename} not found" + (" (run deal.py first)" if ex.filename and "deal" in str(ex.filename) else ""), file=sys.stderr)
        return 2
    except ValueError as ex:
        print(f"error: not valid JSON: {ex}", file=sys.stderr)
        return 2
    if a.master:
        deal = {"schema": "behim.deal/1", "master": a.master, "palette": a.palette, "type": a.type, "seed": a.seed or "1", "fonts": "web"}
    art = None
    if a.art:
        if not deal.get("master"):
            print("error: --art needs a master (--master, or a deal with one); movement styles have no painting brief", file=sys.stderr)
            return 2
        try:
            art = read_painting(Path(a.art), Path(a.out), deal["master"], a.art_zone, a.art_read)
        except (InputError, OSError, ValueError) as ex:
            print(f"error: {ex}", file=sys.stderr)
            return 2
    try:
        page = masterpage.compose_master(content, deal, check_content, art) if deal.get("master") else compose(content, deal)
        if deal.get("master") and a.brand:
            for p in masterpage.write_brand(content, deal, Path(a.brand)):
                print(f"Wrote {p}")
    except (ComposeError, InputError, KeyError) as ex:
        print(f"error: {ex}", file=sys.stderr)
        return 1
    Path(a.out).write_text(page, encoding="utf-8", newline="\n")
    if art:
        w = art["words"]
        print(f"Wrote {a.out} ({len(page):,} bytes): master {deal['master']}, painted hero from {a.art} "
              f"(copied to {art['_src']}): words {art['zone']}, {w['tone']}, shade {w.get('alpha')}.")
        if art.get("note"):
            print(f"Note: {art['note']}.")
    elif deal.get("master"):
        print(f"Wrote {a.out} ({len(page):,} bytes): master {deal['master']}, seed {deal.get('seed')}.")
    else:
        print(f"Wrote {a.out} ({len(page):,} bytes): {deal['style_name']}, {deal['palette']}, {deal['hero']} hero, seed {deal['seed']}.")
    print("Next: refine the copy, then run browser_check.py on the page and look at its screenshots.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
