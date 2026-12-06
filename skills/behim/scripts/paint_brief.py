#!/usr/bin/env python3
"""Write the painting brief for a page: the prompt to paste into your own image tool.

BeHim does not paint; an image model does. BeHim art-directs. The brief sets the master's
medium and hand, the light, the palette, the brief's own subject, and a calm area kept clear
for the words. Then `compose.py --art PAINTING` builds the real page around the result:
it places the words where the painting is calm, takes the colours from it, and checks
contrast on the real pixels (see art_read.py and browser_check.py).

The prompt names an artist only when they died more than 100 years ago, so their work is out
of copyright even under the longest terms (life + 100). Otherwise it describes the method.
It never names a work, and it always asks for no text, no signature and no real likeness.

Usage:
    python paint_brief.py --master gustav-klimt --subject "a bakery's ovens at dawn, loaves and wheat sheaves"
    python paint_brief.py --deal .behim/deal.json --content content.json --format banner --out .behim/paint-banner.md
    python paint_brief.py --master william-morris --subject "hedgerow plants of the Cotswolds" --json

Exit codes: 0 written, 2 bad input (unknown master, a protected artist named in the subject).
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import unicodedata
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import masterpage  # noqa: E402
from behim_lib import InputError  # noqa: E402

FORMATS = {
    "hero": ("16:9 landscape, at least 1600 pixels wide (1920 x 1080 is ideal)", "hero.png"),
    "banner": ("about 1.9:1 landscape (1200 x 630), or 16:9 for BeHim to crop", "banner.png"),
    "emblem": ("square, 1:1, at least 1024 pixels", "emblem.png"),
}
# Artists whose estates are protected or who are living: never named in a prompt (core/originality-policy.md).
# A guard against the common requests, not a complete list; the policy applies to everyone.
PROTECTED = ("dali", "magritte", "chirico", "tanguy", "max ernst", "miro", "picasso", "kahlo", "warhol", "basquiat",
             "hockney", "kusama", "banksy", "haring", "lichtenstein", "rothko", "pollock", "hopper", "o'keeffe", "okeeffe")


def plain(text: str) -> str:
    """Lower case without accents, for matching names."""
    return "".join(ch for ch in unicodedata.normalize("NFKD", text.lower()) if not unicodedata.combining(ch))


def protected_names(text: str) -> list[str]:
    t = plain(text)
    return [n for n in PROTECTED if re.search(r"(?<![a-z])" + re.escape(n) + r"(?![a-z])", t)]


def zone_sentence(zone: str, tone: str, fmt: str) -> str:
    calm = "calm and dark" if tone == "dark" else "calm and light"
    letters = "light" if tone == "dark" else "dark"
    share = "the left half" if fmt == "banner" else "the left two-fifths"
    if fmt == "emblem":
        return "Centre the subject with a plain margin all round; nothing touches the edges."
    if zone == "panel":
        return "Fill the picture edge to edge with no empty ground: the words will sit on a separate panel laid over it."
    if zone in ("left", "right"):
        side = share if zone == "left" else share.replace("left", "right")
        other = "right" if zone == "left" else "left"
        return (f"Keep {side} of the picture {calm}: open sky, shadow or plain ground with no objects and little detail, "
                f"where a headline will be set in {letters} letters. Place the main subject {other} of centre.")
    if zone == "top":
        return (f"Keep the upper two-fifths of the picture {calm}: open sky or plain ground with no objects and little detail, "
                f"where a headline will be set in {letters} letters. Let the subject rise from the lower part of the picture.")
    return (f"Keep a horizontal band across the middle third {calm}, with no objects, where a headline will be set in "
            f"{letters} letters; gather the detail and ornament at the sides, top and bottom, framing that band.")


def palette_line(colours: dict) -> str:
    skip = {"accent_ink", "muted"}
    seen, parts = set(), []
    for k, v in colours.items():
        if k in skip or v in seen:
            continue
        seen.add(v)
        parts.append(f"{k.replace('_', ' ')} {v}")
    return "a limited palette close to these colours: " + ", ".join(parts[:10])


def build(master_id: str, subject: str, fmt: str = "hero", palette: str | None = None, zone: str | None = None) -> dict:
    """The painting brief as data: the prompt, the format, and what compose.py needs to know."""
    if fmt not in FORMATS:
        raise InputError(f"unknown format {fmt!r}; use one of {', '.join(FORMATS)}")
    m = masterpage.load_master(master_id)
    paint = m.get("paint")
    if not paint:
        raise InputError(f"master {master_id} has no painting block")
    hits = protected_names(subject)
    if hits:
        raise InputError(f"the subject names {', '.join(hits)}: protected or living artists are never named in a prompt. "
                         "Describe the subject from the brief's own world; the master supplies the method.")
    pal = masterpage.pick(m["palettes"], palette)
    zone = zone or paint["zone"]
    tone = paint.get("zone_tone", "dark")
    named = (f", in the manner of {paint['named_as']}: a new composition made with the artist's methods, not a copy of any existing work"
             if paint.get("named") else ": a new composition, not a copy of any existing work")
    size, filename = FORMATS[fmt]
    bottom = " Keep the bottom fifth simple, so small cards can sit over it." if fmt == "hero" and zone in ("left", "right", "top") else ""
    avoid = ["any text, letters, numbers, signature, monogram or watermark", "a frame or border", "a copy of any existing artwork",
             "the likeness of any real person"] + list(paint.get("avoid", []))
    subject = subject.strip().rstrip(".")
    lines = [
        f"A new, original {re.sub(r'^(?:a|an) ', '', paint['manner'])}{named}.",
        f"Subject: {subject}.",
        f"Medium: {paint['medium']}.",
        f"The hand: {paint['hand']}.",
        f"Light: {paint['light']}.",
        f"Composition: {paint['composition']}. {zone_sentence(zone, tone, fmt)}{bottom}",
        f"Colour: {palette_line(pal['colours'])}.",
        f"Format: {size}.",
        "Do not include: " + "; ".join(avoid) + ".",
    ]
    prompt = "\n".join(lines)
    leak = protected_names(prompt)
    if leak:  # the master files themselves must never put a protected name into a prompt
        raise InputError(f"internal: the prompt for {master_id} names {', '.join(leak)}")
    return {"schema": "behim.paint/1", "master": master_id, "palette": pal["id"], "format": fmt, "zone": zone, "tone": tone,
            "size": size, "suggested_file": filename, "named": bool(paint.get("named")), "texture": paint.get("texture", "flat"),
            "prompt": prompt}


def as_markdown(b: dict, content_name: str = "content.json") -> str:
    art = b["suggested_file"]
    if b["format"] == "hero":
        use = (f"3. Save it next to the content file (PNG, JPEG or WebP), for example `{art}`, then run:\n\n"
               f"```\npython compose.py {content_name} --master {b['master']} --palette {b['palette']} --art {art}\n```\n\n")
    else:  # compose.py places hero paintings only; say so rather than name a flag that does not exist
        use = (f"3. Save it as `{art}` (PNG, JPEG or WebP). compose.py places only hero paintings: use this one as the "
               f"share image, or in your own layout with the page's colours and fonts.\n\n")
    return (f"# Painting brief: {b['format']} for master `{b['master']}`\n\n"
            f"1. Paste the prompt below into the image tool you use. Make it **{b['size']}**.\n"
            f"2. Look at the result before you use it. Regenerate if it has text, a signature, a face you recognise, "
            f"or no calm area for the words ({b['zone']}).\n"
            + use + f"## Prompt\n\n```text\n{b['prompt']}\n```\n")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Write the painting brief (an image prompt) for a master page.")
    src = ap.add_mutually_exclusive_group(required=True)
    src.add_argument("--master", choices=masterpage.list_masters())
    src.add_argument("--deal", help="a deal.json with a master")
    ap.add_argument("--content", help="content.json: its description is the subject when --subject is not given")
    ap.add_argument("--subject", help="what the painting shows, from the brief's own world (write this yourself)")
    ap.add_argument("--format", default="hero", choices=list(FORMATS))
    ap.add_argument("--palette", help="palette id (default: the deal's, else the master's first)")
    ap.add_argument("--zone", choices=["left", "right", "top", "centre", "panel"], help="where the words go (default: the master's)")
    ap.add_argument("--out", help="write the brief here (Markdown); default: print it")
    ap.add_argument("--json", action="store_true", help="print the brief as JSON")
    a = ap.parse_args(argv)
    try:
        master, palette = a.master, a.palette
        if a.deal:
            d = json.loads(Path(a.deal).read_text(encoding="utf-8"))
            if not d.get("master"):
                raise InputError(f"{a.deal} deals a movement style, not a master; painted pages need a master")
            master, palette = d["master"], palette or d.get("palette")
        subject = a.subject
        if not subject:
            if not a.content:
                raise InputError("give --subject (what the painting shows), or --content to use the page description")
            c = json.loads(Path(a.content).read_text(encoding="utf-8"))
            subject = f"the world of {c['brand']}: {c['description']}"
        b = build(master, subject, a.format, palette, a.zone)
    except (InputError, OSError, ValueError, KeyError) as ex:
        print(f"paint_brief: {ex}", file=sys.stderr)
        return 2
    text = json.dumps(b, indent=2, ensure_ascii=False) if a.json else as_markdown(b, Path(a.content).name if a.content else "content.json")
    if a.out:
        Path(a.out).parent.mkdir(parents=True, exist_ok=True)
        Path(a.out).write_text(text + ("\n" if a.json else ""), encoding="utf-8")
        print(f"Wrote {a.out}: {b['format']} brief for {b['master']} ({b['palette']}).")
    else:
        print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
