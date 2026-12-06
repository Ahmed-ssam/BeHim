"""Master pages: one content.json, six different page architectures.

compose.py calls compose_master() when the deal names a master. Each master has its own hero,
section frames and closing, not one template recoloured:

- plain   (surrealist-dreamscape): headline in a vast sky over a deep plain; sections descend
  from daylight ground to night; exhibits with figure numbers; a lit window at the close.
- gilded  (gustav-klimt): a square gold panel with a dark window for the words and a vertical
  band of lettering; panels with checker borders; mosaic tiles.
- album   (katsushika-hokusai): every section is a print on fibrous paper, with a title cartouche,
  a red seal and text in the margin; the hero print pulls itself block by block.
- poster  (henri-de-toulouse-lautrec): the hero is a lithograph poster with the headline lettered
  into it; sections are bills with hand-cut edges, pasted at slight angles.
- book    (aubrey-beardsley): a book of plates; the title sits inside a framed ink plate; chapters
  with roman numerals, ornamented initials, fleurons and contents-page leaders.
- temple  (hilma-af-klint): strict mirror symmetry about one axis; discs flank the title; steps
  climb the axis in a zigzag; facts are mirrored across it.
"""

from __future__ import annotations

import datetime as _dt
import html
import json
import re
import urllib.parse
from pathlib import Path

import painters
from behim_lib import SKILL_DIR, InputError
from contrast_check import contrast_ratio

MASTERS = SKILL_DIR / "kit" / "masters"


def e(text) -> str:
    return html.escape(str(text), quote=True)


def roman(n: int) -> str:
    out = ""
    for v, s in ((10, "x"), (9, "ix"), (5, "v"), (4, "iv"), (1, "i")):
        while n >= v:
            out += s
            n -= v
    return out


def list_masters() -> list[str]:
    return sorted(p.stem for p in MASTERS.glob("*.json"))


def load_master(master_id: str) -> dict:
    p = MASTERS / f"{master_id}.json"
    if not p.is_file():
        raise InputError(f"no master '{master_id}' in kit/masters (have: {', '.join(list_masters())})")
    return json.loads(p.read_text(encoding="utf-8"))


def pick(items: list[dict], wanted: str | None) -> dict:
    for it in items:
        if it["id"] == wanted:
            return it
    return items[0]


def readable(bg: str, options: list[str]) -> str:
    return max(options, key=lambda c: contrast_ratio(c, bg))


# ------------------------------------------------------------------ shared section pieces

def action(a: dict, cls: str) -> str:
    return f'<a class="{cls}" href="{e(a["href"])}">{e(a["label"])}</a>'


def statement_html(s: dict) -> str:
    text = e(s["text"])
    for h in s.get("highlight", []) or []:
        text = text.replace(e(h), f"<mark>{e(h)}</mark>", 1)
    return f'<p class="m-statement">{text}</p>'


def facts_html(items: list[dict], cls: str = "m-facts") -> str:
    return f'<dl class="{cls}" data-cols style="{cols_style(len(items))}">' + "".join(f'<div><dt>{e(it["label"])}</dt><dd>{e(it["value"])}</dd></div>' for it in items) + "</dl>"


def table_html(s: dict) -> str:
    tb = s["table"]
    tag = s.get("tag_column")
    th = "".join(f'<th scope="col">{e(c)}</th>' for c in tb["columns"])
    rows = ""
    for row in tb["rows"]:
        cells = "".join(f'<td><span class="m-tag">{e(v)}</span></td>' if tag == j else f"<td>{e(v)}</td>" for j, v in enumerate(row))
        rows += f"<tr>{cells}</tr>"
    label = e(s.get("window") or s["heading"])
    cap = f'<figcaption>{e(s["window"])}</figcaption>' if s.get("window") else ""
    return (f'<figure class="m-show">{cap}<div class="m-show__scroll" tabindex="0" role="region" aria-label="{label}">'
            f'<table><thead><tr>{th}</tr></thead><tbody>{rows}</tbody></table></div></figure>')


def faq_html(items: list[dict]) -> str:
    return '<div class="m-faq">' + "".join(f'<details><summary>{e(it["q"])}</summary><p>{e(it["a"])}</p></details>' for it in items) + "</div>"


def visit_html(s: dict) -> str:
    hours = "".join(f'<li><span>{e(h["days"])}</span><span>{e(h["time"])}</span></li>' for h in s.get("hours", []))
    return ('<div class="m-visit">' + f'<p class="m-address">{e(s["address"])}</p>' + (f'<p>{e(s["note"])}</p>' if s.get("note") else "")
            + (f'<ul class="m-hours" aria-label="Opening hours">{hours}</ul>' if hours else "") + "</div>")


def text_html(s: dict) -> str:
    return '<div class="m-prose">' + "".join(f"<p>{e(p)}</p>" for p in s["paragraphs"]) + "</div>"


def grid_cols(n: int, most: int = 5) -> tuple[int, int]:
    """Columns for n cards at desktop and at tablet width, chosen so no card is left alone on the last row.

    Exact rows win (4, then 3, then 5 across); otherwise the count whose last row is fullest."""
    if n <= min(4, most):
        wide = n
    else:
        exact = [c for c in (4, 3, 5) if c <= most and n % c == 0]
        wide = exact[0] if exact else max(range(3, max(3, min(most, 5)) + 1), key=lambda c: ((n % c) / c, c))
    mid = n if n <= 3 else 3 if n % 3 == 0 or n % 2 else 2
    return wide, mid


def cols_style(n: int, most: int = 5) -> str:
    """Grid columns for n items, wide and mid, plus how many columns the last item takes to close a short last row.

    Masters that want no gap at the end of a short row (a Mondrian plane, a Klimt panel) set the last item's span from --last-span."""
    wide, mid = grid_cols(n, most)
    fill = lambda c: c - n % c + 1 if n % c else 1
    return f"--cols:{wide};--cols-mid:{mid};--last-span:{fill(wide)};--last-span-mid:{fill(mid)}"


def items_html(items: list[dict], cls: str, art=None, num=None, most: int = 5) -> str:
    lis = []
    for i, it in enumerate(items):
        a = f'<div class="m-item__art">{art(i)}</div>' if art else ""
        n = f'<span class="m-item__num" aria-hidden="true">{num(i)}</span>' if num else ""
        lis.append(f'<li class="m-item" style="--i:{i}">{a}<div class="m-item__body">{n}<h3>{e(it["title"])}</h3><p>{e(it["text"])}</p></div></li>')
    return f'<ol class="m-items {cls}" data-cols style="{cols_style(len(items), most)}">' + "".join(lis) + "</ol>"


def head(s: dict, extra_before: str = "", tag_cls: str = "m-h2") -> str:
    h = f'{extra_before}<h2 class="{tag_cls}" id="{e(s["_id"])}-h">{e(s["heading"])}</h2>' if s.get("heading") else \
        f'<h2 class="vh" id="{e(s["_id"])}-h">{e(s.get("nav") or s["type"].title())}</h2>'
    intro = f'<p class="m-intro">{e(s["intro"])}</p>' if s.get("intro") else ""
    return f'<header class="m-sec__head">{h}{intro}</header>'


def body_for(s: dict, art=None, num=None, most: int = 5) -> str:
    t = s["type"]
    if t == "features":
        return items_html(s["items"], "m-items--features", art, num, most)
    if t == "steps":
        return items_html(s["items"], "m-items--steps", None, num or (lambda i: f"{i + 1}"))
    if t == "statement":
        return statement_html(s)
    if t == "facts":
        return facts_html(s["items"])
    if t == "showcase":
        return table_html(s)
    if t == "faq":
        return faq_html(s["items"])
    if t == "visit":
        return visit_html(s)
    return text_html(s)


def section(s: dict, inner: str, cls: str = "", style: str = "") -> str:
    st = f' style="{style}"' if style else ""
    return (f'<section class="m-sec m-sec--{s["type"]} {cls}" id="{e(s["_id"])}" aria-labelledby="{e(s["_id"])}-h"{st}>'
            f'<div class="m-sec__in">{inner}</div></section>')


def words(text: str, r, spread: float = 2.4) -> str:
    """Each word gets its own tilt and lift, like letters drawn one by one on the stone."""
    out = []
    for i, w in enumerate(text.split()):
        out.append(f'<span class="lt-word" style="--r:{(r.random() - 0.5) * spread:.1f}deg;--y:{(r.random() - 0.5) * 0.06:.2f}em;--i:{i}">{e(w)}</span>')
    return " ".join(out)


def h1_size(text: str, em: float, column_px: float, phone_px: float, cap: float, floor: float = 30, lines: float = 4) -> tuple[int, int]:
    """Pixel sizes for the h1 so the longest word fits the column and the whole fits in about `lines` lines."""
    longest = max((len(w) for w in text.split()), default=1)
    total = max(len(text), 1)
    desk = min(column_px / (longest * em) * 0.92, column_px * lines / (total * em) * 0.8, cap)
    phone = min(phone_px / (longest * em) * 0.92, phone_px * (lines + 1) / (total * em) * 0.8, desk, 60)
    return max(int(desk), int(floor)), max(int(phone), 24)


# ------------------------------------------------------------------ architectures

def arch_plain(c, m, pal, typ, seed, nav):
    col = pal["colours"]
    hero = c["hero"]
    desk, phone = h1_size(hero["h1"], typ["display"]["em"], 1000, 340, 88)
    acts = action(hero["primary"], "btn btn--placard") + (action(hero["secondary"], "btn btn--quiet") if hero.get("secondary") else "")
    facts = "".join(f"<li>{e(x)}</li>" for x in hero.get("facts", []) or [])
    hero_html = (f'<section class="dr-hero" id="top" aria-labelledby="hero-h">'
                 f'<div class="dr-hero__scene">{painters.dream_scene(seed, col, 1600, 1000, 0.7, "art art--wide")}'
                 f'{painters.dream_scene(seed, col, 820, 1500, 0.68, "art art--tall")}</div>'
                 f'<div class="dr-hero__text">'
                 + (f'<p class="m-eyebrow">{e(hero["eyebrow"])}</p>' if hero.get("eyebrow") else "")
                 + f'<h1 class="m-h1" id="hero-h" style="--h1:{desk}px;--h1n:{desk};--h1-phone:{phone}px">{e(hero["h1"])}</h1>'
                 f'<p class="m-lead">{e(hero["lead"])}</p><div class="m-actions">{acts}</div>'
                 + (f'<ul class="dr-labels">{facts}</ul>' if facts else "")
                 + f'</div><p class="dr-fig" aria-hidden="true"><span>fig. i</span></p></section>')
    secs = c["sections"]
    n = len(secs)
    day = [painters.mix(col["glow"], col["paper"], 0.5), painters.mix(col["glow"], col["plain_far"], 0.45), col["plain_far"]]
    night = [painters.mix(col["plain_near"], col["night"], 0.35), painters.mix(col["plain_near"], col["night"], 0.7), col["night"]]
    split = (n + 1) // 2
    out = []
    kinds = ["sphere", "plinth", "stair", "arch", "cone", "door"]
    fig = [2]

    def figure_no(i):
        fig[0] += 1
        return f"fig. {roman(fig[0])}"

    for i, s in enumerate(secs):
        if i < split:
            t = i / max(split - 1, 1)
            bg = painters.mix(day[0], day[2], t) if split > 1 else day[1]
        else:
            t = (i - split) / max(n - split - 1, 1)
            bg = painters.mix(night[0], night[2], t) if n - split > 1 else night[1]
        fg = readable(bg, [col["ink"], col["paper"]])
        mut = col["muted"] if fg == col["ink"] and contrast_ratio(col["muted"], bg) >= 4.6 else painters.mix(fg, bg, 0.22)
        art = (lambda k: painters.dream_vignette(f"{seed}-{s['_id']}-{k}", col, kinds[k % len(kinds)])) if s["type"] == "features" else None
        num = figure_no if s["type"] == "features" else (lambda k: roman(k + 1)) if s["type"] == "steps" else None
        inner = head(s) + body_for(s, art, num)
        cls = "is-night" if i >= split else "is-day"
        out.append(section(s, inner, cls, f"--bg:{bg};--fg:{fg};--mut:{mut}"))
        if i == split - 1 and n > 1:
            out.append(f'<div class="dr-dusk" aria-hidden="true">{painters.dream_dusk(seed, col, 1600, 420)}</div>')
    close_art = painters.dream_night(seed, col)
    return hero_html, "".join(out), close_art


def arch_gilded(c, m, pal, typ, seed, nav):
    col = pal["colours"]
    hero = c["hero"]
    desk, phone = h1_size(hero["h1"], typ["display"]["em"], 540, 300, 72, lines=5)
    acts = action(hero["primary"], "btn btn--gold") + (action(hero["secondary"], "btn btn--quiet") if hero.get("secondary") else "")
    left = e(hero.get("eyebrow") or c["brand"])
    right = " &middot; ".join(e(x) for x in (hero.get("facts") or [])) or e(c["brand"])
    hero_html = (f'<section class="kl-hero" id="top" aria-labelledby="hero-h">'
                 f'<p class="kl-strip kl-strip--l">{left}</p>'
                 f'<div class="kl-square">{painters.gold_field(seed, col, 900, 900)}'
                 f'<div class="kl-window">'
                 f'<h1 class="m-h1" id="hero-h" style="--h1:{desk}px;--h1n:{desk};--h1-phone:{phone}px">{e(hero["h1"])}</h1>'
                 f'<p class="m-lead">{e(hero["lead"])}</p><div class="m-actions">{acts}</div>'
                 + f'</div></div><p class="kl-strip kl-strip--r">{right}</p></section>')
    out = []
    for i, s in enumerate(c["sections"]):
        art = (lambda k: painters.klimt_tile(f"{seed}-{s['_id']}", col, k)) if s["type"] == "features" else None
        num = (lambda k: roman(k + 1).upper()) if s["type"] in ("features", "steps") else None
        band = f'<div class="kl-band" aria-hidden="true">{painters.gold_field(seed + s["_id"], col, 1400, 120, 40, 0.6)}</div>' if s["type"] == "statement" else ""
        out.append(section(s, band + head(s) + body_for(s, art, num, 4), "kl-panel" + (" kl-panel--alt" if i % 2 else "")))
    close_art = f'<div class="kl-close-art" aria-hidden="true">{painters.gold_field(seed + "-close", col, 1400, 260, 52, 0.8)}</div>'
    return hero_html, "".join(out), close_art


def arch_album(c, m, pal, typ, seed, nav):
    col = pal["colours"]
    hero = c["hero"]
    desk, phone = h1_size(hero["h1"], typ["display"]["em"], 440, 320, 54)
    acts = action(hero["primary"], "btn btn--seal") + (action(hero["secondary"], "btn btn--quiet") if hero.get("secondary") else "")
    initial = c["brand"].strip()[:1].upper()
    disp = typ["display"]["family"]
    hero_html = (f'<section class="hk-hero" id="top" aria-labelledby="hero-h"><div class="hk-sheet hk-sheet--yoko">'
                 f'<figure class="hk-print">{painters.print_scene(seed, col, 2000, 900, "sea", "art art--print hk-print__art")}'
                 f'<div class="hk-seal">{painters.seal(initial, col, 72, disp)}</div></figure>'
                 f'<div class="hk-cartouche"><h1 class="m-h1" id="hero-h" style="--h1:{desk}px;--h1n:{desk};--h1-phone:{phone}px">{e(hero["h1"])}</h1></div>'
                 f'<div class="hk-margin"><p class="m-lead">{e(hero["lead"])}</p><div class="m-actions">{acts}</div>'
                 + (f'<ul class="hk-notes">' + "".join(f"<li>{e(x)}</li>" for x in hero["facts"]) + "</ul>" if hero.get("facts") else "")
                 + (f'<p class="hk-vertical" aria-hidden="true">{e(hero.get("eyebrow") or c["brand"])}</p>')
                 + "</div></div></section>")
    out = []
    variants = ["mountain", "sea", "night"]
    for i, s in enumerate(c["sections"]):
        art = (lambda k: painters.mini_print(f"{seed}-{s['_id']}", col, k + i)) if s["type"] == "features" else None
        num = (lambda k: f"{k + 1}") if s["type"] == "steps" else None
        side = ""
        if s["type"] in ("statement", "faq", "facts"):
            v = variants[i % 3]
            side = f'<figure class="hk-side" aria-hidden="true">{painters.print_scene(seed + s["_id"], col, 700, 1000, v, "art art--print")}</figure>'
        out.append(section(s, side + head(s) + body_for(s, art, num), "hk-sheet" + (" hk-sheet--side" if side else "")))
    close_art = f'<figure class="hk-night" aria-hidden="true">{painters.print_scene(seed + "-close", col, 1500, 560, "night", "art art--print")}</figure>'
    return hero_html, "".join(out), close_art


def arch_poster(c, m, pal, typ, seed, nav):
    col = pal["colours"]
    hero = c["hero"]
    r = painters.rng("poster-words", seed)
    desk, phone = h1_size(hero["h1"], typ["display"]["em"], 780, 340, 120)
    initial = c["brand"].strip()[:1].upper()
    disp = typ["display"]["family"]
    acts = action(hero["primary"], "btn btn--stamp") + (action(hero["secondary"], "btn btn--quiet") if hero.get("secondary") else "")
    hero_html = (f'<section class="lt-hero" id="top" aria-labelledby="hero-h">'
                 f'<div class="lt-hero__art">{painters.poster_scene(seed, col, initial, disp, 1500, 1000, "art art--poster art--wide")}'
                 f'{painters.poster_scene(seed, col, initial, disp, 800, 1400, "art art--poster art--tall")}</div>'
                 f'<div class="lt-hero__text">'
                 + (f'<p class="m-eyebrow">{e(hero["eyebrow"])}</p>' if hero.get("eyebrow") else "")
                 + f'<h1 class="m-h1" id="hero-h" style="--h1:{desk}px;--h1n:{desk};--h1-phone:{phone}px">{words(hero["h1"], r, 3)}</h1>'
                 f'<p class="m-lead lt-band">{e(hero["lead"])}</p><div class="m-actions">{acts}</div>'
                 + (f'<ul class="lt-tickets">' + "".join(f"<li>{e(x)}</li>" for x in hero["facts"]) + "</ul>" if hero.get("facts") else "")
                 + "</div></section>")
    fields = [col["yellow"], col["paper"], col["olive"], col["flesh"], col["slate"], col["paper"]]
    out = []
    for i, s in enumerate(c["sections"]):
        bg = fields[i % len(fields)]
        fg = readable(bg, [col["ink"], col["paper"]])
        mut = col["muted"] if fg == col["ink"] and contrast_ratio(col["muted"], bg) >= 4.6 else painters.mix(fg, bg, 0.2)
        rr = painters.rng("edge", seed, i)
        pts = ", ".join(f"{x}% {rr.randint(0, 22)}px" for x in range(0, 101, 5))
        clip = f"polygon({pts}, 100% 100%, 0 100%)"
        art = (lambda k: painters.bill(f"{seed}-{s['_id']}", col, roman(k + 1).upper(), disp, k + i)) if s["type"] == "features" else None
        num = (lambda k: roman(k + 1).upper()) if s["type"] == "steps" else None
        tilt = f"--tilt:{(rr.random() - 0.5) * 1.6:.2f}deg"
        heading = dict(s)
        inner = head(s) if not s.get("heading") else (
            f'<header class="m-sec__head"><h2 class="m-h2" id="{e(s["_id"])}-h">{words(s["heading"], rr, 2.4)}</h2>'
            + (f'<p class="m-intro">{e(s["intro"])}</p>' if s.get("intro") else "") + "</header>")
        spat = f'<div class="lt-spatter" aria-hidden="true">{painters.spatter_field(seed + s["_id"], col, col["olive"] if bg != col["olive"] else col["yellow"], 1600, 500, 900)}</div>' if s["type"] in ("statement", "showcase") else ""
        out.append(section(heading, spat + inner + body_for(s, art, num), "lt-bill", f"--bg:{bg};--fg:{fg};--mut:{mut};--clip:{clip};{tilt}"))
    close_art = f'<div class="lt-close-art" aria-hidden="true">{painters.spatter_field(seed + "-close", col, col["yellow"], 1600, 500, 1400)}</div>'
    return hero_html, "".join(out), close_art


def arch_book(c, m, pal, typ, seed, nav):
    col = pal["colours"]
    hero = c["hero"]
    desk, phone = h1_size(hero["h1"], typ["display"]["em"], 420, 300, 80)
    disp = typ["display"]["family"]
    acts = action(hero["primary"], "btn btn--ink") + (action(hero["secondary"], "btn btn--quiet") if hero.get("secondary") else "")
    hero_html = (f'<section class="bd-hero" id="top" aria-labelledby="hero-h"><div class="bd-plate">'
                 f'{painters.ink_plate(seed, col, 1400, 900, "art art--plate art--wide")}{painters.ink_plate(seed, col, 800, 1250, "art art--plate art--tall")}'
                 f'<div class="bd-title">'
                 + (f'<p class="m-eyebrow">{e(hero["eyebrow"])}</p>' if hero.get("eyebrow") else "")
                 + f'<h1 class="m-h1" id="hero-h" style="--h1:{desk}px;--h1n:{desk};--h1-phone:{phone}px">{e(hero["h1"])}</h1>'
                 f'<div class="bd-fleuron">{painters.fleuron(col)}</div>'
                 f'<p class="m-lead">{e(hero["lead"])}</p><div class="m-actions">{acts}</div></div></div>'
                 f'<p class="bd-caption">Plate I</p></section>')
    if hero.get("facts"):
        hero_html = hero_html.replace('<p class="bd-caption">Plate I</p>', '<p class="bd-caption">Plate I &middot; ' + " &middot; ".join(e(x) for x in hero["facts"]) + "</p>")
    out = []
    chapter = 0
    for i, s in enumerate(c["sections"]):
        chapter += 1
        before = f'<p class="bd-chapter" aria-hidden="true">{roman(chapter).upper()}</p>'
        num = (lambda k: roman(k + 1)) if s["type"] in ("features", "steps") else None
        intro_initial = ""
        if s.get("intro"):
            letter = s["intro"].strip()[:1]
            intro_initial = f'<span class="bd-initial" aria-hidden="true">{painters.initial_box(letter.upper(), col, disp, 120)}</span>'
        hd = head(s, before)
        if intro_initial:
            hd = hd.replace('<p class="m-intro">', f'<p class="m-intro bd-has-initial">{intro_initial}', 1)
        inner = hd + body_for(s, None, num)
        if s["type"] == "facts":
            inner = inner.replace('class="m-facts"', 'class="m-facts bd-leaders"')
        out.append(section(s, inner, "bd-sec" + (" bd-sec--slab" if s["type"] == "statement" else ""))
                   + (f'<div class="bd-orn" aria-hidden="true">{painters.fleuron(col, 220, 30)}</div>' if i < len(c["sections"]) - 1 else ""))
    return hero_html, "".join(out), ""


def arch_temple(c, m, pal, typ, seed, nav):
    col = pal["colours"]
    hero = c["hero"]
    desk, phone = h1_size(hero["h1"], typ["display"]["em"], 600, 330, 66)
    acc = typ.get("accent", typ["display"])["family"]
    letters = " ".join(c["brand"].upper())
    acts = action(hero["primary"], "btn btn--deep") + (action(hero["secondary"], "btn btn--quiet") if hero.get("secondary") else "")
    hero_html = (f'<section class="kt-hero" id="top" aria-labelledby="hero-h">'
                 f'<div class="kt-disc kt-disc--l" aria-hidden="true">{painters.temple_disc(seed, col, 800, 0, letters, acc)}</div>'
                 f'<div class="kt-hero__text">'
                 + (f'<p class="m-eyebrow">{e(hero["eyebrow"])}</p>' if hero.get("eyebrow") else "")
                 + f'<h1 class="m-h1" id="hero-h" style="--h1:{desk}px;--h1n:{desk};--h1-phone:{phone}px">{e(hero["h1"])}</h1>'
                 f'<p class="m-lead">{e(hero["lead"])}</p><div class="m-actions">{acts}</div>'
                 + (f'<ul class="kt-pair">' + "".join(f"<li>{e(x)}</li>" for x in hero["facts"]) + "</ul>" if hero.get("facts") else "")
                 + f'</div><div class="kt-disc kt-disc--r" aria-hidden="true">{painters.temple_disc(seed, col, 800, 0, letters, acc)}</div></section>')
    out = []
    for i, s in enumerate(c["sections"]):
        art = (lambda k: painters.temple_disc(f"{seed}-{s['_id']}", col, 320, k, "", acc, "art art--disc")) if s["type"] == "features" else None
        num = (lambda k: f"No. {k + 1}") if s["type"] in ("features", "steps") else None
        note = f'<p class="kt-note" aria-hidden="true">{e(s.get("nav") or s["type"])}</p>'
        inner = head(s, note) + body_for(s, art, num)
        if s["type"] == "facts":
            inner = inner.replace('class="m-facts"', 'class="m-facts kt-mirror"')
        out.append(section(s, inner, "kt-sec"))
    close_art = f'<div class="kt-close-disc" aria-hidden="true">{painters.temple_disc(seed + "-close", col, 600, 3, "", acc)}</div>'
    return hero_html, "".join(out), close_art


def arch_panel(c, m, pal, typ, seed, nav):
    """Alphonse Mucha: a screen of three tall arched panels; the title lies like a lintel across a halo."""
    col = pal["colours"]
    hero = c["hero"]
    desk, phone = h1_size(hero["h1"], typ["display"]["em"], 470, 300, 62, lines=4)
    acts = action(hero["primary"], "btn btn--panel") + (action(hero["secondary"], "btn btn--quiet") if hero.get("secondary") else "")
    foot = hero.get("facts") or [c["brand"]]
    hero_html = (f'<section class="mu-hero" id="top" aria-labelledby="hero-h">'
                 f'<div class="mu-side mu-side--l" aria-hidden="true">{painters.mucha_panel(seed, col, 500, 1300, 0)}</div>'
                 f'<div class="mu-wrap"><div class="mu-main">'
                 f'<div class="mu-halo" aria-hidden="true">{painters.halo(seed, col, 700, 0, "art art--halo", False)}</div>'
                 f'<div class="mu-title">'
                 + (f'<p class="m-eyebrow">{e(hero["eyebrow"])}</p>' if hero.get("eyebrow") else "")
                 + f'<h1 class="m-h1" id="hero-h" style="--h1:{desk}px;--h1n:{desk};--h1-phone:{phone}px">{e(hero["h1"])}</h1></div>'
                 f'<p class="m-lead">{e(hero["lead"])}</p><div class="m-actions">{acts}</div>'
                 f'<ul class="mu-foot">' + "".join(f"<li>{e(x)}</li>" for x in foot) + "</ul>"
                 f'</div></div>'
                 f'<div class="mu-side mu-side--r" aria-hidden="true">{painters.mucha_panel(seed, col, 500, 1300, 1)}</div></section>')
    out = []
    secs = c["sections"]
    for i, s in enumerate(secs):
        art = (lambda k: painters.halo(f"{seed}-{s['_id']}", col, 300, k, "art art--halo")) if s["type"] == "features" else None
        num = (lambda k: roman(k + 1).upper()) if s["type"] in ("features", "steps") else None
        sid = s["_id"]
        orn = f'<div class="mu-orn" aria-hidden="true">{painters.sprig(seed + "-" + sid, col)}</div>'
        inner = head(s, orn) + body_for(s, art, num)
        if s["type"] == "statement":
            inner = f'<div class="mu-arch" aria-hidden="true">{painters.halo(seed + s["_id"], col, 600, 2, "art art--halo", False)}</div>' + inner
        out.append(section(s, inner, "mu-sec" + (" mu-sec--alt" if i % 2 else "")))
        if i % 3 == 2 and i < len(secs) - 1:
            out.append(f'<div class="mu-frieze" aria-hidden="true">{painters.mucha_frieze(seed + s["_id"], col)}</div>')
    close_art = f'<div class="mu-frieze" aria-hidden="true">{painters.mucha_frieze(seed + "-close", col)}</div>'
    return hero_html, "".join(out), close_art


def _planes(r, col: dict, n: int, avoid: str = "") -> list[str]:
    """Fills for n small planes: white and grey mostly, at most one primary, never the colour named in `avoid`."""
    prim = [x for x in (col["red"], col["blue"], col["yellow"]) if x != avoid]
    fills = [col["white"] if r.random() < 0.6 else col["grey"] for _ in range(n)]
    if n:
        fills[int(r.random() * n)] = r.choice(prim)
    return fills


def arch_composition(c, m, pal, typ, seed, nav):
    """Piet Mondrian: the page is one composition of unequal planes; words live in the white ones."""
    col = pal["colours"]
    hero = c["hero"]
    r = painters.rng("mondrian", seed)
    desk, phone = h1_size(hero["h1"], typ["display"]["em"], 760, 300, 72, lines=4)
    acts = action(hero["primary"], "btn btn--plane") + (action(hero["secondary"], "btn btn--quiet") if hero.get("secondary") else "")
    # outer planes: left column a/c/e, right column b/d/i, and f beside the lead; text planes t, l, k stay white
    names = ["a", "c", "e", "b", "d", "i", "f"]
    fills = {k: (col["white"] if r.random() < 0.55 else col["grey"]) for k in names}
    prim = [col["red"], col["blue"], col["yellow"]]
    r.shuffle(prim)
    for k, colour in zip(r.sample(["a", "e", "d", "i", "b"], 2) + ["f" if r.random() < 0.5 else "c"], prim):
        fills[k] = colour
    cells = "".join(f'<div class="pm-cell pm-{k}" style="--fill:{fills[k]}" aria-hidden="true"></div>' for k in names)
    cols = [0.5 + r.random() * 0.4, 2.7 + r.random() * 0.5, 0.9 + r.random() * 0.5, 0.35 + r.random() * 0.25]
    track = " ".join(f"minmax(0,{x:.2f}fr)" for x in cols)
    facts = hero.get("facts") or []
    hero_html = (f'<section class="pm-hero" id="top" aria-labelledby="hero-h" style="--cols:{track}">{cells}'
                 f'<div class="pm-cell pm-t">'
                 + (f'<p class="m-eyebrow">{e(hero["eyebrow"])}</p>' if hero.get("eyebrow") else "")
                 + f'<h1 class="m-h1" id="hero-h" style="--h1:{desk}px;--h1n:{desk};--h1-phone:{phone}px">{e(hero["h1"])}</h1></div>'
                 f'<div class="pm-cell pm-l"><p class="m-lead">{e(hero["lead"])}</p><div class="m-actions">{acts}</div></div>'
                 + (f'<ul class="pm-cell pm-k">' + "".join(f"<li>{e(x)}</li>" for x in facts) + "</ul>" if facts
                    else '<div class="pm-cell pm-k" aria-hidden="true"></div>')
                 + "</section>")
    out = []
    last = ""
    for i, s in enumerate(c["sections"]):
        rows = 2 + int(r.random() * 2)
        side = _planes(r, col, rows, last)
        last = next((x for x in side if x in prim), "")
        heights = " ".join(f"{0.6 + r.random() * 1.8:.2f}fr" for _ in range(rows))
        planes = f'<div class="pm-side" aria-hidden="true" style="--rows:{heights}">' + "".join(f'<div style="--fill:{x}"></div>' for x in side) + "</div>"
        num = (lambda k: f"{k + 1:02d}") if s["type"] in ("features", "steps") else None
        body = head(s) + body_for(s, None, num, 4)
        if s["type"] == "statement":
            body += f'<div class="pm-boogie" aria-hidden="true">{painters.boogie(seed + s["_id"], col, 1400, 120)}</div>'
        width = f"{5 + r.random() * 9:.1f}rem"
        cls = "pm-sec pm-sec--" + ("r" if i % 2 else "l")
        out.append(section(s, planes + f'<div class="pm-body">{body}</div>', cls, f"--side:{width}"))
    close_art = f'<div class="pm-close-art" aria-hidden="true">{painters.boogie(seed + "-close", col, 1600, 380)}</div>'
    return hero_html, "".join(out), close_art


def css_url(svg_text: str) -> str:
    """An SVG as a CSS url() value."""
    return 'url("data:image/svg+xml,' + urllib.parse.quote(svg_text, safe=" :/=,;'") + '")'


def _initial_url(col: dict, letter: str, seed: str) -> str:
    """The woodcut ground for a decorated initial; the letter itself stays text, drawn by ::first-letter."""
    return css_url(painters.woodcut_initial("", col, "serif", 160, seed + letter))


def arch_tapestry(c, m, pal, typ, seed, nav):
    """William Morris: a leaf of print in a woodcut border, laid on a dense repeat; red titles and shoulder-notes."""
    col = pal["colours"]
    hero = c["hero"]
    desk, phone = h1_size(hero["h1"], typ["display"]["em"], 560, 290, 66, lines=4)
    acts = action(hero["primary"], "btn btn--block") + (action(hero["secondary"], "btn btn--quiet") if hero.get("secondary") else "")
    notes = hero.get("facts") or []
    init = _initial_url(col, hero["h1"].strip()[:1], seed)
    hero_html = (f'<section class="mo-hero" id="top" aria-labelledby="hero-h">'
                 f'<div class="mo-field" aria-hidden="true">{painters.morris_pattern(seed, col, 1600, 1000, 230)}</div>'
                 f'<div class="mo-leaf"><div class="mo-col">'
                 + (f'<p class="m-eyebrow">{e(hero["eyebrow"])}</p>' if hero.get("eyebrow") else "")
                 + f'<h1 class="m-h1" id="hero-h" style="--h1:{desk}px;--h1n:{desk};--h1-phone:{phone}px;--init:{e(init)}">{e(hero["h1"])}</h1>'
                 f'<p class="m-lead">{e(hero["lead"])}</p><div class="m-actions">{acts}</div></div>'
                 + (f'<ul class="mo-notes">' + "".join(f"<li>{e(x)}</li>" for x in notes) + "</ul>" if notes else "")
                 + "</div></section>")
    out = []
    secs = c["sections"]
    for i, s in enumerate(secs):
        art = (lambda k: painters.flower_block(f"{seed}-{s['_id']}", col, 240, k)) if s["type"] == "features" else None
        num = (lambda k: roman(k + 1)) if s["type"] in ("features", "steps") else None
        note = f'<p class="mo-shoulder" aria-hidden="true">{e(s.get("nav") or "")}</p>' if s.get("nav") else '<p class="mo-shoulder" aria-hidden="true"></p>'
        style = f"--init:{e(_initial_url(col, s['intro'].strip()[:1], seed + s['_id']))}" if s.get("intro") else ""
        body = head(s) + body_for(s, art, num, 3)
        if s["type"] == "statement":
            body = f'<div class="mo-frame">{body}</div>'
        out.append(section(s, f'<div class="mo-text">{body}</div>{note}', "mo-sec", style))
        if i % 2 == 1 and i < len(secs) - 1:
            out.append(f'<div class="mo-band" aria-hidden="true">{painters.morris_pattern(seed + s["_id"], col, 1600, 120, 120)}</div>')
    close_art = f'<div class="mo-band mo-band--close" aria-hidden="true">{painters.morris_pattern(seed + "-close", col, 1600, 240, 200)}</div>'
    return hero_html, "".join(out), close_art


ARCH = {"plain": arch_plain, "gilded": arch_gilded, "album": arch_album, "poster": arch_poster, "book": arch_book, "temple": arch_temple,
        "panel": arch_panel, "composition": arch_composition, "tapestry": arch_tapestry}


# ------------------------------------------------------------------ painted pages (a painting the user made from paint_brief.py)

TEXTURES = ("glaze", "gold", "print", "line", "flat", "brush")


def _rgb(h: str) -> tuple[int, int, int]:
    return int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16)


def _rgba(h: str, a: float) -> str:
    r, g, b = _rgb(h)
    return f"rgba({r},{g},{b},{max(0.0, min(1.0, a)):.3f})"


def palette_gap(colours: dict, art: dict) -> float:
    """How far a master palette sits from the painting: each painting colour's distance to the nearest palette colour, weighted by its share."""
    vals = [_rgb(v) for v in set(colours.values())]
    dist = lambda a, b: sum((a[i] - b[i]) ** 2 for i in range(3)) ** 0.5
    return sum(c["share"] * min(dist(_rgb(c["hex"]), v) for v in vals) for c in art["palette"])


def closest_palette(m: dict, art: dict, wanted: str | None = None) -> dict:
    if wanted:
        return pick(m["palettes"], wanted)
    return min(m["palettes"], key=lambda p: palette_gap(p["colours"], art))


def legible(bg: str, options: list[str], need: float = 4.5) -> tuple[str, str]:
    """(bg, text): the best text colour from options, with bg pushed away from it until the pair reaches `need`."""
    fg = readable(bg, options)
    away = "#000000" if contrast_ratio(fg, "#000000") > contrast_ratio(bg, "#000000") else "#ffffff"
    for _ in range(24):
        if contrast_ratio(fg, bg) >= need:
            break
        bg = painters.mix(bg, away, 0.12)
    return bg, fg


def painted_vars(art: dict, src: str, pal: dict, texture: str) -> tuple[str, list[str], dict]:
    """CSS custom properties for a painted page, the colours they add, and the colours the hero HTML needs."""
    rl, w, nv, cd = art["roles"], art["words"], art["nav"], art["cards"]
    light, dark = art["text_light"], art["text_dark"]
    col = pal["colours"]
    panel = art["zone"] == "panel"
    if panel:  # the words sit on an opaque leaf of the master's paper
        leaf = col.get("paper", rl["light"])
        leaf, wtext = legible(leaf, [col.get("ink", dark), dark], 7)
    else:
        leaf, wtext = rl["light"], w["text"]
    deep, ptext = legible(rl["deep"], [light, dark], 7)  # phones: the copy sits under the picture on its deepest colour
    btn, btn_text = legible(rl["accent"], [light, dark], 5.2)  # the texture overlays shift it a little, so leave room
    gold = texture == "gold"
    if gold:  # gold leaf: the warmest light colour in the painting, else the accent, always with dark letters
        warm = max(art["palette"], key=lambda c: (_rgb(c["hex"])[0] - _rgb(c["hex"])[2]) * (0.3 + c["lum"]))["hex"]
        btn, btn_text = legible(warm, [dark], 5.2)
    fx, fy = art["focal"]["x"], art["focal"]["y"]
    box = art.get("zone_box") or [4, 14, 42, 78]
    shade, alpha = w.get("shade", rl["light"]), float(w.get("alpha", 0))
    top_alpha = max(alpha, float(nv["alpha"])) if art["zone"] == "top" else alpha
    v = {
        "--pt-src": f"url('{urllib.parse.quote(src)}')",
        "--pt-fx": f"{fx}%", "--pt-fy": f"{fy}%",
        "--pt-x0": f"{box[0]}%", "--pt-y0": f"{box[1]}%", "--pt-x1": f"{box[2]}%", "--pt-y1": f"{box[3]}%",
        # phones: --pt-ptext is text on the deep colour (menu, panes); the copy keeps its leaf on a panel painting
        "--pt-wtext": wtext, "--pt-ptext": ptext, "--pt-copy-ptext": wtext if panel else ptext, "--pt-deep": deep, "--pt-leaf": leaf,
        "--pt-pline": _rgba(ptext, 0.3),
        "--pt-shade": _rgba(shade, alpha), "--pt-shade-half": _rgba(shade, alpha * 0.5), "--pt-shade-0": _rgba(shade, 0),
        "--pt-shade-top": _rgba(shade, top_alpha),
        "--pt-nav-text": nv["text"], "--pt-nav-shade": _rgba(nv["shade"], nv["alpha"]), "--pt-nav-shade-0": _rgba(nv["shade"], 0),
        "--pt-card-text": cd["text"], "--pt-card-glass": _rgba(cd["shade"], max(float(cd["alpha"]), 0.42)),
        "--pt-card-line": _rgba(cd["text"], 0.28),
        "--pt-btn": btn, "--pt-btn-text": btn_text, "--pt-btn-deep": painters.mix(btn, deep, 0.35),
        "--pt-accent": rl["accent"], "--pt-light": rl["light"], "--pt-mid": rl["mid"],
    }
    css = "body.m--painted {\n" + "\n".join(f"  {k}: {val};" for k, val in v.items()) + "\n}"
    added = [c["hex"] for c in art["palette"]] + [light, dark, wtext, ptext, deep, leaf, shade, nv["text"], nv["shade"],
                                                 cd["text"], cd["shade"], btn, btn_text, v["--pt-btn-deep"]]
    return css, added, {"panel": panel}


def painted_hero(c: dict, m: dict, typ: dict, seed: str, nav: list[tuple[str, str]], art: dict, texture: str) -> str:
    """The hero of a painted page: the painting full-bleed, the words in its calm zone, and panes that open the sections."""
    hero = c["hero"]
    zone = art["zone"]
    em = typ["display"]["em"]
    if zone in ("top", "centre"):
        desk, phone = h1_size(hero["h1"], em, 980 if zone == "top" else 760, 330, 70, lines=2.6 if zone == "top" else 3.2)
    else:
        desk, phone = h1_size(hero["h1"], em, 520 if zone == "panel" else 560, 330, 72, lines=4.2)
    acts = action(hero["primary"], "btn pt-btn pt-btn--primary") + (action(hero["secondary"], "btn pt-btn pt-btn--ghost") if hero.get("secondary") else "")
    facts = "".join(f"<li>{e(x)}</li>" for x in hero.get("facts", []) or [])
    spots = art.get("spots") or [art["focal"]]
    by_id = {s["_id"]: s for s in c["sections"]}
    panes = []
    for i, (sid, label) in enumerate(nav[:4]):
        s = by_id.get(sid, {})
        sub = s.get("heading") or s.get("intro") or ""
        sp = spots[i % len(spots)]
        panes.append(f'<li><a class="pt-pane" href="#{e(sid)}"><span class="pt-pane__pic" aria-hidden="true" style="--sx:{sp["x"]}%;--sy:{sp["y"]}%"></span>'
                     f'<span class="pt-pane__txt"><span class="pt-pane__k">{e(label)}</span>'
                     + (f'<span class="pt-pane__t">{e(sub)}</span>' if sub else "") + "</span></a></li>")
    pane_html = (f'<nav class="pt-panes" aria-label="On this page" style="--n:{len(panes)}"><ul>' + "".join(panes) + "</ul></nav>") if panes else ""
    grain = sum(map(ord, seed)) % 997  # the grain of the rough edge, fixed by the seed
    return (f'<section class="pt-hero pt-hero--{zone}" id="top" aria-labelledby="hero-h">'
            f'<svg class="pt-defs" aria-hidden="true" focusable="false" width="0" height="0"><filter id="pt-rough" x="-5%" y="-20%" width="110%" height="140%">'
            f'<feTurbulence type="fractalNoise" baseFrequency="0.035 0.09" numOctaves="2" seed="{grain}"/>'
            f'<feDisplacementMap in="SourceGraphic" scale="5" xChannelSelector="R" yChannelSelector="G"/></filter></svg>'
            f'<div class="pt-hero__pic"><img src="{e(art["_src"])}" alt="" width="{art["width"]}" height="{art["height"]}" fetchpriority="high" decoding="async"></div>'
            f'<div class="pt-hero__scrim" aria-hidden="true"></div><div class="pt-hero__top" aria-hidden="true"></div>'
            f'<div class="pt-copy">'
            + (f'<p class="m-eyebrow pt-eyebrow">{e(hero["eyebrow"])}</p>' if hero.get("eyebrow") else "")
            + f'<h1 class="m-h1 pt-h1" id="hero-h" style="--h1:{desk}px;--h1n:{desk};--h1-phone:{phone}px">{e(hero["h1"])}</h1>'
            f'<span class="pt-rule" aria-hidden="true"></span>'
            f'<p class="m-lead pt-lead">{e(hero["lead"])}</p><div class="m-actions pt-actions">{acts}'
            # at the top or centre the copy is short of height, so the facts share the buttons' row
            + (f'<ul class="pt-facts">{facts}</ul>' if facts and zone in ("top", "centre") else "") + "</div>"
            + (f'<ul class="pt-facts">{facts}</ul>' if facts and zone not in ("top", "centre") else "")
            + f"</div>{pane_html}</section>")


def painted_close() -> str:
    return '<div class="pt-band" aria-hidden="true"></div>'


# ------------------------------------------------------------------ page

def root_css(m: dict, pal: dict, typ: dict) -> str:
    col = pal["colours"]
    d, t = typ["display"], typ["text"]
    acc = typ.get("accent", d)
    lines = [f"  --c-{k.replace('_', '-')}: {v};" for k, v in col.items()]
    lines += [
        f"  --f-display: '{d['family']}', {d['fallback']};",
        f"  --f-text: '{t['family']}', {t['fallback']};",
        f"  --f-accent: '{acc['family']}', {acc['fallback']};",
        f"  --d-weight: {d.get('weight', 400)};",
        f"  --d-track: {d.get('tracking', '0')};",
        f"  --d-case: {'uppercase' if d.get('case') == 'upper' else 'none'};",
        f"  --d-lead: {d.get('leading', 1.05)};",
    ]
    if "sky_top" in col:  # text set in the dream sky, and the soft shade that keeps it readable
        sky_text = readable(col["sky_top"], [col["paper"], col["ink"]])
        lines += [f"  --sky-text: {sky_text};", f"  --sky-shade: {col['sky_top'] if sky_text == col['paper'] else col['glow']};"]
    if "gold3" in col:  # gold lettering that stays readable on either ground
        gold = col["gold3"] if contrast_ratio(col["gold3"], col["ground"]) >= contrast_ratio(col["gold1"], col["ground"]) else col["gold1"]
        lines.append(f"  --gold-text: {gold};")
    if m.get("architecture") == "tapestry":  # the woodcut border, as a border-image every framed leaf can use
        lines.append(f"  --mo-border: {css_url(painters.woodcut_border(col))};")
    return ":root {\n" + "\n".join(lines) + "\n}"


def nav_html(c: dict, mark: str, nav: list[tuple[str, str]]) -> str:
    brand = e(c["brand"])
    links = "".join(f'<li><a href="#{e(i)}">{e(label)}</a></li>' for i, label in nav)
    return (f'<header class="nav"><div class="nav__in">'
            f'<a class="brand" href="#top" aria-label="{brand}, back to top">{mark}<span class="brand__name">{brand}</span></a>'
            + (f'<button class="nav__toggle" type="button" aria-expanded="false" aria-controls="menu">Menu</button>'
               f'<nav aria-label="Main"><ul class="nav__links" id="menu">{links}</ul></nav>' if links else "")
            + action(c["hero"]["primary"], "btn nav__cta") + "</div></header>")


def closing_html(c: dict, mark: str, nav: list[tuple[str, str]], art: str, btn_cls: str) -> str:
    close = c["close"]
    brand = e(c["brand"])
    foot_links = (c.get("footer") or {}).get("links") or [{"label": label, "href": f"#{i}"} for i, label in nav]
    note = (c.get("footer") or {}).get("note")
    year = _dt.date.today().year
    return (f'<footer class="closing" id="contact">{art}<div class="closing__in"><div class="close">'
            f'<h2 class="m-h2">{e(close["heading"])}</h2>' + (f'<p>{e(close["text"])}</p>' if close.get("text") else "")
            + action(close["primary"], btn_cls) + '</div><div class="foot">'
            f'<a class="brand" href="#top" aria-label="{brand}, back to top">{mark}<span class="brand__name">{brand}</span></a>'
            + (f'<nav aria-label="Footer"><ul class="foot__links">' + "".join(f'<li><a href="{e(a["href"])}">{e(a["label"])}</a></li>' for a in foot_links)
               + "</ul></nav>" if foot_links else "")
            + f'<p class="foot__legal">&copy; {year} {brand}' + (f" &middot; {e(note)}" if note else "") + "</p></div></div></footer>")


BUTTON = {"plain": "btn btn--placard", "gilded": "btn btn--gold", "album": "btn btn--seal", "poster": "btn btn--stamp",
          "book": "btn btn--ink", "temple": "btn btn--deep", "panel": "btn btn--panel", "composition": "btn btn--plane",
          "tapestry": "btn btn--block"}


def compose_master(content: dict, deal: dict, check, art: dict | None = None) -> str:
    """Render content.json in the dealt master. `check` is compose.check_content (shared validation).

    With `art` (an art_read.analyse() result plus "_src", the painting's URL relative to the page), the hero is the
    painting: the words go in its calm zone, the palette nearest the painting is chosen unless the deal names one,
    and the close shows a band of the same painting. The sections keep the master's own architecture."""
    errors = check(content)
    if errors:
        raise InputError("content.json has problems:\n  - " + "\n  - ".join(errors))
    m = load_master(deal["master"])
    pal = closest_palette(m, art, deal.get("palette")) if art else pick(m["palettes"], deal.get("palette"))
    typ = pick(m["type"], deal.get("type"))
    seed = str(deal.get("seed") or "0")
    arch = m["architecture"]
    texture = (m.get("paint") or {}).get("texture", "flat")
    secs, nav = [], []
    for i, s in enumerate(content["sections"]):
        s = dict(s)
        s["_id"] = s.get("id") or f'{s["type"]}-{i + 1}'
        secs.append(s)
        if s.get("nav"):
            nav.append((s["_id"], s["nav"]))
    nav = nav[:5]
    c = dict(content, sections=secs)
    fonts = {"display": typ["display"]["family"], "text": typ["text"]["family"]}
    mark = painters.logo_mark(m["id"], content["brand"], seed, pal["colours"], fonts, 64)
    hero, sections, close_art = ARCH[arch](c, m, pal, typ, seed, nav)
    kit = MASTERS
    base_css = (kit / "master-base.css").read_text(encoding="utf-8")
    master_css = (kit / f"{m['id']}.css").read_text(encoding="utf-8")
    painted_css, painted_cols = "", []
    if art:
        pvars, painted_cols, _ = painted_vars(art, art["_src"], pal, texture)
        hero = painted_hero(c, m, typ, seed, nav, art, texture)
        close_art = painted_close()
        painted_css = "\n".join(["/* painted: the user's painting is the hero */", pvars, (kit / "master-painted.css").read_text(encoding="utf-8")])
    motion = (kit / "master-motion.js").read_text(encoding="utf-8")
    favicon = "data:image/svg+xml," + urllib.parse.quote(mark, safe=":/=,;'")
    col = pal["colours"]
    allowed = sorted(set(col.values()) | set(painted_cols))
    meta = json.dumps({"master": m["id"], "palette": pal["id"], "type": typ["id"], "seed": seed, "colours": allowed,
                       **({"painted": {"file": art.get("file") or art["_src"], "zone": art["zone"], "texture": texture}} if art else {}),
                       "fonts": [typ["display"]["family"], typ["text"]["family"]] + ([typ["accent"]["family"]] if typ.get("accent") else [])})
    fonts_link = ('<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
                  f'<link rel="stylesheet" href="{e(typ["href"])}">') if deal.get("fonts", "web") == "web" else ""
    theme = art["roles"]["deep"] if art else col.get("paper") if arch not in ("gilded",) else col["ground"]
    lang = e(content.get("lang", "en"))
    return f"""<!doctype html>
<html lang="{lang}" data-master="{e(m['id'])}" data-palette="{e(pal['id'])}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(content['title'])}</title>
<meta name="description" content="{e(content['description'])}">
<meta property="og:title" content="{e(content['title'])}">
<meta property="og:description" content="{e(content['description'])}">
<meta property="og:type" content="website">
<meta name="theme-color" content="{theme}">
<meta name="generator" content="BeHim compose.py (master: {e(m['id'])})">
<link rel="icon" href="{favicon}">
{fonts_link}
<style id="kit">
{root_css(m, pal, typ)}
{base_css}
/* master: {m['id']} */
{master_css}
{painted_css}
</style>
<style id="page">
/* Page rules for this client go here. */
</style>
<script type="application/json" id="behim-deal">{meta}</script>
</head>
<body class="m m--{arch}{' m--painted pt-tex--' + texture if art else ''}">
<!-- BeHim master={m['id']} palette={pal['id']} type={typ['id']} seed={seed}. In the manner of the master's methods; no work is copied. -->
<a class="skip" href="#main">Skip to content</a>
{nav_html(c, mark, nav)}
<main id="main">
{hero}
{sections}
</main>
{closing_html(c, mark, nav, close_art, (BUTTON[arch] if not art else "btn pt-btn pt-btn--primary") + " btn--lg")}
<script>
{motion}
</script>
</body>
</html>
"""


def write_brand(content: dict, deal: dict, out_dir: Path) -> list[Path]:
    """Write mark.svg, logo.svg (mark and wordmark) and banner.svg for the dealt master."""
    m = load_master(deal["master"])
    pal = pick(m["palettes"], deal.get("palette"))
    typ = pick(m["type"], deal.get("type"))
    seed = str(deal.get("seed") or "0")
    col = pal["colours"]
    fonts = {"display": typ["display"]["family"], "text": typ["text"]["family"],
             "italic": bool(re.search(re.escape(typ["text"]["family"].replace(" ", "+")) + r":ital", typ["href"]))}
    name = content["brand"]
    # a banner carries one whole line: the headline, else the title's own words after the name, else the eyebrow;
    # only when none fits is the description cut, and then the cut is marked
    title_rest = re.sub(r"^\s*" + re.escape(name) + r"\s*[:–—|-]\s*", "", content.get("title", ""))
    title_rest = title_rest[:1].upper() + title_rest[1:] if title_rest != content.get("title", "") else ""
    fits = [x for x in (content["hero"].get("h1", ""), title_rest, content["hero"].get("eyebrow", "")) if x and len(x) <= 64]
    line = fits[0] if fits else ""
    if not line:
        words_, line = content["description"].split(), ""
        for w_ in words_:
            if len(line) + len(w_) + 1 > 62:
                line = line.rstrip(",;:") + "\u2026"
                break
            line = (line + " " + w_).strip()
    out_dir.mkdir(parents=True, exist_ok=True)
    mark = painters.logo_mark(m["id"], name, seed, col, fonts, 64)
    imp = f'<style>@import url("{e(typ["href"])}");</style>'
    mark_svg = mark.replace("<svg ", '<svg width="256" height="256" ', 1)
    ink = col.get("ink", "#111111")
    dark_ground = arch_dark(m["architecture"], col)
    ground = col.get("ground", col.get("paper", "#ffffff")) if dark_ground else col.get("paper", col.get("ground", "#ffffff"))
    word_col = col.get("gold3", ink) if m["id"] == "gustav-klimt" and dark_ground else ink
    case = typ["display"].get("case") == "upper" or m["id"] in ("gustav-klimt",)
    word = e(name.upper() if case else name)
    track = 4 if case else 1
    lw = int(172 + len(word) * (64 * typ["display"].get("em", 0.6) + track) * 1.08 + 32)
    logo = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {lw} 160" width="{lw}" height="160" role="img" aria-label="{e(name)}">{imp}'
            f'<rect width="{lw}" height="160" fill="{ground}"/><g transform="translate(24 24)">{painters.sized(mark, 112, 112)}</g>'
            f'<text x="172" y="100" font-family="\'{e(fonts["display"])}\', serif" font-size="64" letter-spacing="{track}" fill="{word_col}">{word}</text></svg>')
    ban = painters.banner(m["id"], name, line, seed, col, fonts).replace(">", ">" + imp, 1)
    files = {"mark.svg": mark_svg.replace(">", ">" + imp, 1) if "<text" in mark_svg else mark_svg, "logo.svg": logo, "banner.svg": ban}
    written = []
    for fn, body in files.items():
        p = out_dir / fn
        p.write_text(body, encoding="utf-8", newline="\n")
        written.append(p)
    return written


def arch_dark(arch: str, col: dict) -> bool:
    return arch == "gilded" and contrast_ratio(col.get("ground", "#000000"), "#000000") < 2
