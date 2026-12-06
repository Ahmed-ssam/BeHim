#!/usr/bin/env python3
"""Write the prompts that get a page designed as a picture, so mockup.py can rebuild it as a real website.

The image model designs the page: the art, the layout and the look of the interface, with the page's real words.
BeHim then rebuilds it as real HTML (mockup.py). The brief has up to three prompts, used in one chat, in order:

  mockup  the whole page: art and interface together, 1536x1024 landscape, with the exact words in quotes
  clean   an edit of the mockup with every word, button, card and icon removed (the art BeHim builds on)
  phone   an edit that recomposes the same painting for a tall phone screen, with no words (optional)

The mockup step also carries a short version of its prompt (`short`), with the same words and layout, for the free
image models (imagegen.py --provider auto), which read only the start of a long prompt.

The words come from content.json (the brief's own facts). Image models misspell long text, so the headline and
the short line must be short; give --headline and --lead when the content's are long. The style comes from a
master (--master) or your own words (--style), and kit/mockup-rules.json adds BeHim's rules and the owner's.
A protected or living artist is never named (core/originality-policy.md).

Usage:
    python mockup_brief.py --content content.json --master gustav-klimt --headline "Bread / *baked* / at dawn"
    python mockup_brief.py --content content.json --style "moody oil painting, candle light" --out .behim/in
Then: python imagegen.py --brief .behim/in/brief.json   (writes PROMPTS.md to paste into your image tool)

Exit codes: 0 written, 2 bad input.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import imagegen  # noqa: E402
import masterpage  # noqa: E402
from behim_lib import InputError  # noqa: E402
from paint_brief import palette_line, protected_names, zone_sentence  # noqa: E402

RULES = Path(__file__).resolve().parent.parent / "kit" / "mockup-rules.json"
LAYOUTS = ("hero-cards", "hero-centre")
MAX_HEADLINE, MAX_LEAD, MAX_LABEL = 48, 90, 22


def headline_lines(text: str) -> tuple[list[str], list[str]]:
    """'The / *Surreal* / Experience' -> (['The', 'Surreal', 'Experience'], ['Surreal']): lines and accent words."""
    lines = [ln.strip() for ln in text.split("/") if ln.strip()]
    accents = re.findall(r"\*([^*]+)\*", text)
    return [ln.replace("*", "") for ln in lines], [a.strip() for a in accents]


ORDINALS = ("first", "second", "third", "fourth", "fifth", "sixth")


def quoted(items: list[str]) -> str:
    q = [f'"{i}"' for i in items]
    return q[0] if len(q) == 1 else ", ".join(q[:-1]) + " and " + q[-1]


def rule_groups(path: Path | None) -> tuple[list[str], list[str]]:
    """(BeHim's rules, the owner's rules) from the rules file."""
    p = path or RULES
    try:
        r = json.loads(p.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as ex:
        raise InputError(f"cannot read the rules file {p}: {ex}") from None
    if r.get("schema") != "behim.mockup-rules/1":
        raise InputError(f"{p} is not a BeHim mockup rules file")
    groups = []
    for group in ("rules", "owner"):
        texts = [(item["text"] if isinstance(item, dict) else str(item)).strip() for item in r.get(group, [])]
        groups.append([t for t in texts if t])
    return groups[0], groups[1]


def load_rules(path: Path | None) -> list[str]:
    """Every rule, the owner's last so they win a conflict."""
    own, owner = rule_groups(path)
    return own + owner


def style_lines(master: str | None, style: str | None, palette: str | None) -> tuple[list[str], str, str]:
    """(lines describing the art, zone, tone) from a master's painting block or from the user's own words."""
    if master:
        m = masterpage.load_master(master)
        paint = m.get("paint")
        if not paint:
            raise InputError(f"master {master} has no painting block")
        pal = masterpage.pick(m["palettes"], palette)
        named = f", in the manner of {paint['named_as']} (a new composition, not a copy of any work)" if paint.get("named") else ""
        manner = re.sub(r"^(?:a|an) ", "", paint["manner"])
        lines = [f"The art is a {manner}{named}.", f"Medium: {paint['medium']}.", f"The hand: {paint['hand']}.", f"Light: {paint['light']}.",
                 f"Colour: {palette_line(pal['colours'])}."]
        if style:
            lines.append(f"Also: {style.strip().rstrip('.')}.")
        return lines, paint.get("zone", "left"), paint.get("zone_tone", "dark")
    if style:
        return [f"The art: {style.strip().rstrip('.')}."], "left", "dark"
    return ["The art is a richly painted, cinematic illustration with real depth, texture and light."], "left", "dark"


ZONE_SHORT = {"left": "the left two-fifths", "right": "the right two-fifths", "top": "the upper two-fifths"}


def cut(text: str, limit: int) -> str:
    text = text.strip().rstrip(".")
    return text if len(text) <= limit else text[:limit].rsplit(" ", 1)[0].rstrip(",;:")


def compact(brand, master, style, palette, what, zone, tone, layout, menu, navb, hl, accents, lead, primary, cards,
            rules_path) -> str:
    """The same page in a short prompt (about 1,200 characters plus the owner's rules), for free models that read
    only the start of a long one. Same words, same layout; the art and the rules in brief."""
    if master:
        m = masterpage.load_master(master)
        paint = m["paint"]
        pal = masterpage.pick(m["palettes"], palette)
        named = f", in the manner of {paint['named_as']}" if paint.get("named") else ""
        hexes = list(dict.fromkeys(v for k, v in pal["colours"].items() if k not in ("accent_ink", "muted")))[:6]
        art = (f"Art: a {cut(re.sub(r'^(?:a|an) ', '', paint['manner']), 90)}{named}; {cut(paint['medium'], 110)}. "
               f"Colours close to {', '.join(hexes)}.")
        if style:
            art += f" Also: {cut(style, 120)}."
    elif style:
        art = f"Art: {cut(style, 200)}."
    else:
        art = "Art: a richly painted, cinematic illustration with real depth, texture and light."
    letters = "light" if tone == "dark" else "dark"
    side = "left" if layout == "hero-cards" else "centred, upper half"
    menu_words = f", a menu of {len(menu)} link{'s' if len(menu) > 1 else ''} {quoted(menu)}" if menu else ""
    bar = f'On top of the art, a top bar: logo "{brand}" at the left' + menu_words + ", then a search icon" + (f' and a pill button "{navb}"' if navb else "") + " at the right."
    # Free models draw a "/" between quoted lines as a real character (seen on Cloudflare on 2026-12-06): name each line
    if len(hl) == 1:
        head = f'Large serif headline ({side}), one line: "{hl[0]}".'
    else:
        head = f"Large serif headline ({side}), in {len(hl)} lines: " + ", ".join(
            f'{ORDINALS[i] if i < len(ORDINALS) else "next"} line "{x}"' for i, x in enumerate(hl)) + "."
    if accents:
        head += f" Only {quoted(accents)} {'is' if len(accents) == 1 else 'are'} italic, in the accent colour."
    parts = [f'Website landing page for "{brand}", as a flat full-screen screenshot, 3:2 landscape: no browser window, no device.',
             art, f"Subject: {cut(what, 200)}.",
             f"Keep {ZONE_SHORT.get(zone, 'a band across the middle')} calm and {tone} for {letters} headline letters; keep the bottom fifth simple.",
             bar, head, f'Below it: "{lead}"' + ("" if lead.rstrip()[-1:] in ".!?" else "."), f'A pill button "{primary}" with an arrow.']
    if layout == "hero-cards" and cards:
        parts.append(f"Along the bottom, {len(cards)} dark glass cards, titled from left to right {quoted(cards)}.")
    parts.append("Serif headline and card titles; sans-serif menu, line and buttons. Spell the quoted words exactly; no other text, "
                 "no watermark, no signature, no real logos or real people. An original composition.")
    parts += rule_groups(rules_path)[1]
    return " ".join(parts)


def build(content: dict, *, master=None, style=None, palette=None, subject=None, headline=None, lead=None, nav=None,
          nav_button=None, cards=None, layout="hero-cards", rules_path=None, phone=True) -> dict:
    if layout not in LAYOUTS:
        raise InputError(f"unknown layout {layout!r}; use one of {', '.join(LAYOUTS)}")
    brand = content["brand"].strip()
    hero = content["hero"]
    head = headline or hero["h1"]
    if len(head.replace("*", "").replace("/", " ")) > MAX_HEADLINE:
        raise InputError(f"the headline is {len(head)} characters; image models misspell long text. Give a short one with --headline "
                         "(up to six words; '/' starts a new line, *word* is the accent), and use the same words on the page.")
        # (the long h1 can still go in the page's first section)
    short = lead or hero["lead"]
    if len(short) > MAX_LEAD:
        raise InputError(f"the short line is {len(short)} characters; give one of at most {MAX_LEAD} with --lead")
    primary = hero["primary"]["label"]
    secs = content.get("sections", [])
    menu = nav or [s.get("nav") for s in secs if s.get("nav")][:4]
    navb = nav_button if nav_button is not None else (content.get("close", {}).get("primary", {}).get("label") or "")
    card_titles = cards or [s.get("nav") or s.get("heading") for s in secs if s.get("nav") or s.get("heading")][:3]
    for label in [primary, navb, *menu, *card_titles]:
        if label and len(label) > MAX_LABEL:
            raise InputError(f"the label {label!r} is longer than {MAX_LABEL} characters: give shorter menu, button or card labels")
    what = subject or f"the world of {brand}: {content['description']}"
    free = " ".join(x for x in (what, style or "", head, short, brand, " ".join(menu), " ".join(card_titles)) if x)
    hits = protected_names(free)
    if hits:
        raise InputError(f"the brief names {', '.join(hits)}: protected or living artists are never named in a prompt. "
                         "Describe the look in your own words, or pick a master.")
    lines, zone, tone = style_lines(master, style, palette)
    if layout == "hero-centre":
        zone = "top"
    hl, accents = headline_lines(head)
    accent = f' The word{"s" if len(accents) > 1 else ""} {quoted(accents)} in an accent colour and italic.' if accents else ""
    side = "on the left" if layout == "hero-cards" else "centred in the upper half"
    ui = [f'- Top bar: the logo "{brand}" at the left' + (f", the menu {quoted(menu)}" if menu else "")
          + (f', then a search icon and a pill button "{navb}" at the right.' if navb else ", then a search icon at the right."),
          f"- The headline, large, {side}, on {len(hl)} line{'s' if len(hl) > 1 else ''}: " + " / ".join(f'"{x}"' for x in hl) + "." + accent,
          f'- Under it, one short line: "{short}"' + ("" if short.rstrip()[-1:] in ".!?" else "."),
          f'- One pill button: "{primary}", with a small arrow.']
    if layout == "hero-cards" and card_titles:
        ui.append(f"- Along the bottom, {len(card_titles)} translucent dark glass cards side by side, each with a small picture on the left, "
                  f"a title and an arrow: {quoted(card_titles)}.")
    rules = load_rules(rules_path)
    mockup = "\n".join([
        f'Design the landing page of a website for "{brand}" ({content["description"].strip().rstrip(".")}). '
        "Show it as a flat, full-screen screenshot of the page, 1536x1024, 3:2 landscape.", "",
        *lines, f"Subject: {what.strip().rstrip('.')}.", zone_sentence(zone, tone, "hero") + " Keep the bottom fifth simple, so the cards read.", "",
        "The interface, drawn crisply on top of the art:", *ui, "",
        "Rules:", *[f"- {r}" for r in rules],
    ])
    small = compact(brand, master, style, palette, what, zone, tone, layout, menu, navb, hl, accents, short, primary,
                    card_titles, rules_path)
    clean = ("Make the same picture again with all of the interface removed: every word, the logo, the menu, the search icon, every button "
             "and every card. Keep the painting exactly as it is everywhere else, at the same size and framing, and paint the places where "
             "the interface was so they continue the picture naturally. There must be no text at all.")
    steps = [{"id": "mockup", "aspect": "landscape", "from": None, "prompt": mockup, "short": small},
             {"id": "clean", "aspect": "landscape", "from": "mockup", "prompt": clean}]
    if phone:
        steps.append({"id": "phone", "aspect": "portrait", "from": "clean", "optional": True, "prompt":
                      "Recompose this same painting for a tall phone screen: 2:3 portrait, 1024x1536. Keep the same world, light, palette and "
                      "main subject. Put the subject in the lower two-thirds and keep the top third calm (open sky or plain shadow) for a "
                      "headline. No text, no interface, no frame."})
    for s in steps:
        leak = protected_names(s["prompt"])
        if leak:
            raise InputError(f"internal: the {s['id']} prompt names {', '.join(leak)}")
    return {"schema": "behim.mockup-brief/1", "brand": brand, "layout": layout, "master": master,
            "words": {"logo": brand, "menu": menu, "nav_button": navb, "headline": hl, "accent": accents, "lead": short,
                      "primary": primary, "cards": card_titles if layout == "hero-cards" else []},
            "steps": steps}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Write the prompts that get a page designed as a picture (then imagegen.py, then mockup.py).")
    ap.add_argument("--content", required=True, help="content.json (page-content schema): the words and facts")
    ap.add_argument("--master", choices=masterpage.list_masters(), help="a master whose painting method sets the look")
    ap.add_argument("--style", help="the look in your own words (with or without --master)")
    ap.add_argument("--palette", help="the master's palette id")
    ap.add_argument("--subject", help="what the art shows (default: the content's description)")
    ap.add_argument("--headline", help="short headline drawn in the picture and used on the page; '/' breaks a line, *word* is the accent")
    ap.add_argument("--lead", help=f"the short line under the headline (at most {MAX_LEAD} characters)")
    ap.add_argument("--nav", action="append", help="a menu item (repeatable; default: the sections' nav labels)")
    ap.add_argument("--nav-button", help="the pill button in the top bar ('' for none; default: the closing action's label)")
    ap.add_argument("--card", action="append", dest="cards", help="a card title (repeatable; default: the first three sections)")
    ap.add_argument("--layout", default="hero-cards", choices=list(LAYOUTS))
    ap.add_argument("--rules", help="rules file (default: kit/mockup-rules.json)")
    ap.add_argument("--no-phone", action="store_true", help="leave out the phone painting")
    ap.add_argument("--out", default=".behim/in", help="folder for brief.json and PROMPTS.md (default .behim/in)")
    a = ap.parse_args(argv)
    try:
        content = json.loads(Path(a.content).read_text(encoding="utf-8"))
        b = build(content, master=a.master, style=a.style, palette=a.palette, subject=a.subject, headline=a.headline, lead=a.lead,
                  nav=a.nav, nav_button=a.nav_button, cards=a.cards, layout=a.layout, rules_path=Path(a.rules) if a.rules else None,
                  phone=not a.no_phone)
    except (InputError, OSError, ValueError, KeyError) as ex:
        print(f"mockup_brief: {ex}", file=sys.stderr)
        return 2
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "brief.json").write_text(json.dumps(b, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    (out / "PROMPTS.md").write_text(imagegen.manual_markdown(b, out), encoding="utf-8")
    print(f"Wrote {out / 'brief.json'} and {out / 'PROMPTS.md'} ({len(b['steps'])} prompts).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
