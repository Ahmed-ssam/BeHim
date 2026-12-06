"""Generate the README artwork in assets/: an animated banner built around the
BeHim! logo, feature cards, a pipeline diagram and buttons, all as SVG.

Maintainer tool. The artwork is drawn from code so the geometry stays exact,
and the one fact it states (one engine: web and UI only) is checked against
the repository. Colours are sampled from the logo
(assets/logo.webp), the project's visual identity.

Usage:
    python tools/make_readme_art.py              # write assets/*.svg
    python tools/make_readme_art.py --check      # exit 1 if assets/ is out of date
    python tools/make_readme_art.py --out DIR    # write somewhere else (previews)

Notes:
  - Every animation is CSS inside the SVG, so it plays when GitHub shows the
    file as an image. No scripts (they don't run there) and no external files:
    the banner embeds the logo as a data URI.
  - A prefers-reduced-motion rule stops all animation. The static frame is the
    finished picture.
  - Text uses the viewer's system fonts, so its width varies a little between
    platforms. Layouts leave room for that.

Exit codes: 0 ok, 1 out of date (--check), 2 input error.
"""

from __future__ import annotations

import argparse
import base64
import json
import math
import sys
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent.parent
SKILL = ROOT / "skills" / "behim"
ASSETS = ROOT / "assets"
LOGO = ASSETS / "logo.webp"

# Sampled from the logo: background, cream lettering, orange, purple.
INK, CREAM, ORANGE, PURPLE = "#050512", "#FEF3E4", "#FE7B11", "#A452FB"
# Derived for UI surfaces and text.
PANEL, LINE = "#101126", "#262848"
MUTED, DIM = "#B3AEC6", "#736F8F"
ORANGE_SOFT, PURPLE_SOFT = "#FFAE62", "#C79BFF"

SANS = "'Segoe UI', 'Helvetica Neue', Helvetica, Arial, sans-serif"
MONO = "ui-monospace, 'SF Mono', 'Cascadia Mono', Consolas, 'Liberation Mono', monospace"
REDUCED = "@media (prefers-reduced-motion: reduce){*{animation:none!important}}"

# Where things are in the 1254 x 1254 logo, measured from the image.
LOGO_SIZE = 1254
LOGO_CIRCLE = (632.5, 440.0, 333.0)   # the thin circle around the head: centre x, y and radius
LOGO_STAR = (959.0, 213.0, 30.0, 34.0)  # the four-point star: centre x, y, half-width, half-height


def n(v: float) -> str:
    """Compact number: one decimal, no trailing .0."""
    s = f"{v:.1f}"
    s = s[:-2] if s.endswith(".0") else s
    return "0" if s == "-0" else s


def facts() -> dict:
    index = json.loads((SKILL / "library" / "index.json").read_text(encoding="utf-8"))
    engines = sorted(p.name for p in (SKILL / "engines").iterdir() if p.is_dir())
    return {"styles": index["count"], "engines": engines}


def document(w: int, h: int, title: str, desc: str, css: str, body: str, defs: str = "") -> str:
    head = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
            f'role="img" aria-labelledby="title desc">\n'
            f'<title id="title">{escape(title)}</title>\n<desc id="desc">{escape(desc)}</desc>\n')
    css = "\n".join(line.strip() for line in css.strip().splitlines())
    out = head + f"<style>\n{css}\n{REDUCED}\n</style>\n"
    if defs:
        out += f"<defs>\n{defs.strip()}\n</defs>\n"
    return out + body.strip() + "\n</svg>\n"


def sparkle(cx: float, cy: float, rx: float, ry: float) -> str:
    """Path for a thin four-point star like the one in the logo."""
    wx, wy = rx * 0.13, ry * 0.13
    return (f"M{n(cx)} {n(cy - ry)}Q{n(cx + wx)} {n(cy - wy)} {n(cx + rx)} {n(cy)}"
            f"Q{n(cx + wx)} {n(cy + wy)} {n(cx)} {n(cy + ry)}Q{n(cx - wx)} {n(cy + wy)} {n(cx - rx)} {n(cy)}"
            f"Q{n(cx - wx)} {n(cy - wy)} {n(cx)} {n(cy - ry)}Z")


# ---------------------------------------------------------------- banner

def banner() -> str:
    w, h = 1280, 440
    scale, ix, iy = 0.42, -24.0, 0.0          # the logo's placement on the left
    size = LOGO_SIZE * scale
    at = lambda x, y: (ix + x * scale, iy + y * scale)  # noqa: E731  logo pixel -> banner
    ccx, ccy = at(*LOGO_CIRCLE[:2])
    cr = LOGO_CIRCLE[2] * scale
    sx, sy = at(*LOGO_STAR[:2])
    srx, sry = LOGO_STAR[2] * scale, LOGO_STAR[3] * scale
    logo64 = base64.b64encode(LOGO.read_bytes()).decode("ascii")
    x0 = 548  # text column

    css = f"""
text{{font-family:{SANS}}}
.mono{{font-family:{MONO}}}
.logo{{animation:logo 1.1s ease-out both}}
@keyframes logo{{from{{opacity:0}}to{{opacity:1}}}}
.rise{{animation:rise .8s ease-out both}}
@keyframes rise{{from{{opacity:0;transform:translateY(12px)}}to{{opacity:1;transform:translateY(0)}}}}
.orbit{{opacity:0;transform-box:fill-box;transform-origin:center;animation:orbit 9s ease-in-out 1.2s infinite}}
@keyframes orbit{{0%{{transform:rotate(-100deg);opacity:0}}6%{{opacity:1}}62%{{transform:rotate(62deg);opacity:1}}
70%,100%{{transform:rotate(62deg);opacity:0}}}}
.flash{{opacity:0;transform-box:fill-box;transform-origin:center;animation:flash 4.5s ease-in-out 2s infinite}}
@keyframes flash{{0%,100%{{opacity:0;transform:scale(.6)}}12%{{opacity:.95;transform:scale(1.15)}}30%{{opacity:0;transform:scale(1)}}}}
.twinkle{{transform-box:fill-box;transform-origin:center;animation:twinkle 3.6s ease-in-out infinite}}
@keyframes twinkle{{0%,100%{{opacity:0;transform:scale(.2) rotate(0deg)}}20%{{opacity:1;transform:scale(1) rotate(45deg)}}
45%{{opacity:0;transform:scale(.2) rotate(90deg)}}}}
"""
    defs = f"""
<clipPath id="frame"><rect width="{w}" height="{h}" rx="20"/></clipPath>
<linearGradient id="edge" x1="440" x2="{n(ix + size)}" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="#fff"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
<mask id="logomask"><rect x="0" y="0" width="440" height="{h}" fill="#fff"/><rect x="440" y="0" width="{n(ix + size - 440)}" height="{h}" fill="url(#edge)"/></mask>
<radialGradient id="violet" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="{PURPLE}" stop-opacity=".2"/><stop offset="1" stop-color="{PURPLE}" stop-opacity="0"/></radialGradient>
<radialGradient id="amber" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="{ORANGE}" stop-opacity=".13"/><stop offset="1" stop-color="{ORANGE}" stop-opacity="0"/></radialGradient>
<radialGradient id="glint" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#fff" stop-opacity=".9"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient>
"""
    twinkles = [(1212, 74, 15, 18, 0.0), (488, 146, 9, 11, 1.3), (1238, 312, 11, 13, 2.4)]
    body = f"""
<g clip-path="url(#frame)">
<rect width="{w}" height="{h}" fill="{INK}"/>
<ellipse cx="1120" cy="410" rx="380" ry="250" fill="url(#violet)"/>
<ellipse cx="880" cy="30" rx="330" ry="170" fill="url(#amber)"/>
<g class="logo"><image href="data:image/webp;base64,{logo64}" x="{n(ix)}" y="{n(iy)}" width="{n(size)}" height="{n(size)}" mask="url(#logomask)"/></g>
<g class="orbit"><circle cx="{n(ccx)}" cy="{n(ccy)}" r="{n(cr + 16)}" fill="none"/>
<circle cx="{n(ccx + cr)}" cy="{n(ccy)}" r="11" fill="{ORANGE}" opacity=".3"/><circle cx="{n(ccx + cr)}" cy="{n(ccy)}" r="4.5" fill="{ORANGE}"/></g>
<g class="flash"><circle cx="{n(sx)}" cy="{n(sy)}" r="{n(sry * 1.1)}" fill="url(#glint)" opacity=".5"/><path d="{sparkle(sx, sy, srx, sry)}" fill="#fff"/></g>
{"".join(f'<path class="twinkle" d="{sparkle(x, y, rx, ry)}" fill="{CREAM}" style="animation-delay:{n(d)}s"/>' for x, y, rx, ry, d in twinkles)}
<text class="rise" x="{x0}" y="168" font-size="44" font-weight="700" fill="{CREAM}" style="animation-delay:.6s">Understand the Style.</text>
<text class="rise" x="{x0}" y="226" font-size="44" font-weight="700" fill="{CREAM}" style="animation-delay:.78s">Master Its Language.</text>
<text class="rise" x="{x0}" y="284" font-size="44" font-weight="700" fill="{ORANGE}" style="animation-delay:.96s">Create Something Original.</text>
</g>
"""
    desc = ("Animated banner. On the left, the BeHim! logo: a classical head collaged with orange, cream and "
            "purple shapes, wavy stripes and a thin circle, above the BeHim! wordmark. A small orange light "
            "travels along the circle and the logo's star glints. On the right, the tagline: Understand the "
            "Style. Master Its Language. Create Something Original.")
    return document(w, h, "BeHim! Universal Style Intelligence Engine. Understand the Style. Master Its "
                    "Language. Create Something Original.", desc, css, body, defs)


# ---------------------------------------------------------------- feature cards

def icon(kind: str) -> str:
    """Icons are drawn around (0,0); the caller translates them into place."""
    if kind == "orbit":
        return (f'<circle r="19" fill="none" stroke="{LINE}" stroke-width="1.5" stroke-dasharray="2 4"/>'
                f'<g class="orbit"><circle r="26" fill="none"/>'
                f'<circle cy="-19" r="6.5" fill="{CREAM}"/>'
                f'<rect x="10.5" y="3.5" width="12" height="12" fill="{PURPLE}"/>'
                f'<polygon points="-16.5,3 -9.5,16 -23.5,16" fill="{ORANGE}"/></g>')
    if kind == "ladder":
        colours = [ORANGE, PURPLE, CREAM, ORANGE_SOFT, PURPLE_SOFT]
        rows = []
        for j, y in enumerate((-20, -10, 0, 10, 20)):
            rows.append(f'<g class="twist" style="animation-delay:{n(-j * 0.22)}s">'
                        f'<path d="M-15 {y}H15" stroke="{colours[j]}" stroke-width="3.5" stroke-linecap="round"/>'
                        f'<circle cx="-17" cy="{y}" r="3.5" fill="{CREAM}"/><circle cx="17" cy="{y}" r="3.5" fill="{DIM}"/></g>')
        return "".join(rows)
    if kind == "blend":
        return (f'<circle class="mixl" cx="-9" r="16" fill="{ORANGE}"/>'
                f'<circle class="mixr" cx="9" r="16" fill="{PURPLE}" style="mix-blend-mode:screen"/>')
    if kind == "bars":
        bars = [(-14, 40, ORANGE), (0, 28, PURPLE), (14, 34, CREAM)]
        return "".join(f'<rect class="lamp" x="-20" y="{y - 4.5}" width="{bw}" height="9" rx="4.5" fill="{col}" '
                       f'style="animation-delay:{n(j * 0.6)}s"/>' for j, (y, bw, col) in enumerate(bars))
    if kind == "ring":
        dots = [f'<circle r="20" fill="none" stroke="{LINE}" stroke-width="1.5"/>']
        for j in range(7):
            a = -math.pi / 2 + j * 2 * math.pi / 7
            dots.append(f'<circle class="pass" cx="{n(20 * math.cos(a))}" cy="{n(20 * math.sin(a))}" r="4.5" '
                        f'fill="{ORANGE}" style="animation-delay:{n(j * 0.4)}s"/>')
        return "".join(dots)
    if kind == "check":
        return (f'<rect x="-21" y="-23" width="42" height="46" rx="6" fill="none" stroke="{LINE}" stroke-width="2"/>'
                f'<path class="tick" d="M-11 1L-3 9L12 -9" pathLength="1" fill="none" stroke="{PURPLE_SOFT}" '
                f'stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/>')
    raise ValueError(kind)


def features(fx: dict) -> str:
    if fx["engines"] != ["digital-experience"]:
        raise SystemExit("make_readme_art: the feature card says 'Web and UI only'; update it first")
    cards = [
        ("Principles, not copies", ["Learns why a style works,", "not how to copy it."], "orbit"),
        ("Evidence-backed DNA", ["Every trait records how it", "is known, and how sure."], "ladder"),
        ("Weighted blends", ["Mixes 2 to 5 styles, with", "weights and a conflict table."], "blend"),
        ("Web and UI only", ["Sites, apps and design", "systems, checked in a browser."], "bars"),
        ("Seven-pass critic", ["Mechanical to originality.", "Each finding names its method."], "ring"),
        ("Honest reports", ["A linter rejects claims", "that weren't checked."], "check"),
    ]
    w, h, cw, ch, gap = 1280, 520, 400, 240, 40
    css = f"""
text{{font-family:{SANS}}}
.mono{{font-family:{MONO}}}
.card{{animation:rise .7s ease-out both}}
@keyframes rise{{from{{opacity:0;transform:translateY(14px)}}to{{opacity:1;transform:translateY(0)}}}}
.orbit{{transform-box:fill-box;transform-origin:center;animation:orbit 14s linear infinite}}
@keyframes orbit{{from{{transform:rotate(0deg)}}to{{transform:rotate(360deg)}}}}
.twist{{transform-box:fill-box;transform-origin:center;animation:twist 1.8s ease-in-out infinite alternate}}
@keyframes twist{{from{{transform:scaleX(1)}}to{{transform:scaleX(-1)}}}}
.mixl{{animation:mixl 4s ease-in-out infinite alternate}}
.mixr{{animation:mixr 4s ease-in-out infinite alternate}}
@keyframes mixl{{from{{transform:translateX(-5px)}}to{{transform:translateX(3px)}}}}
@keyframes mixr{{from{{transform:translateX(5px)}}to{{transform:translateX(-3px)}}}}
.lamp{{animation:lamp 1.8s ease-in-out infinite}}
@keyframes lamp{{0%,100%{{opacity:.35}}30%{{opacity:1}}}}
.pass{{opacity:.25;animation:pass 2.8s linear infinite}}
@keyframes pass{{0%{{opacity:1}}40%,100%{{opacity:.25}}}}
.tick{{stroke-dasharray:1;stroke-dashoffset:0;animation:tick 3.2s ease-out infinite}}
@keyframes tick{{0%{{stroke-dashoffset:1;opacity:1}}30%{{stroke-dashoffset:0}}80%{{stroke-dashoffset:0;opacity:1}}95%,100%{{stroke-dashoffset:0;opacity:0}}}}
"""
    parts = []
    for i, (title, lines, kind) in enumerate(cards):
        cx, cy = (i % 3) * (cw + gap), (i // 3) * (ch + gap)
        desc = "".join(f'<text x="28" y="{186 + j * 30}" font-size="21" fill="{MUTED}">{escape(t)}</text>'
                       for j, t in enumerate(lines))
        parts.append(
            f'<g transform="translate({cx} {cy})"><g class="card" style="animation-delay:{n(0.1 + i * 0.08)}s">'
            f'<rect x="1" y="1" width="{cw - 2}" height="{ch - 2}" rx="18" fill="{PANEL}" stroke="{LINE}" stroke-width="1.5"/>'
            f'<rect x="28" y="28" width="76" height="76" rx="16" fill="{INK}" stroke="{LINE}" stroke-width="1.5"/>'
            f'<g transform="translate(66 66)">{icon(kind)}</g>'
            f'<path d="{sparkle(cw - 40, 48, 7, 8)}" fill="{ORANGE if i % 2 == 0 else PURPLE_SOFT}"/>'
            f'<text x="28" y="150" font-size="27" font-weight="700" fill="{CREAM}">{escape(title)}</text>'
            f"{desc}</g></g>")
    desc = "Six feature cards: " + "; ".join(f"{t}: {' '.join(l)}" for t, l, _ in cards)
    return document(w, h, "What BeHim does", desc, css, "\n".join(parts))


# ---------------------------------------------------------------- pipeline

def pipeline() -> str:
    stages = [("Understand", "the brief"), ("Investigate", "references"), ("Select", "style or blend"),
              ("Style DNA", "validated"), ("Direction", "stated, not asked"), ("Execute", "one engine"),
              ("Critique", "7 passes"), ("Refine", "up to 3 rounds"), ("Deliver", "linted report")]
    w, h, y, left, right, gate = 1280, 250, 128, 70.0, 1210.0, 4
    xs = [left + i * (right - left) / 8 for i in range(9)]
    t_gate, t_hold, t_end = 36.0, 52.0, 88.0

    def at(x: float) -> float:  # % of the cycle at which the pulse reaches x
        if x <= xs[gate]:
            return 3 + (x - left) / (xs[gate] - left) * (t_gate - 3)
        return t_hold + (x - xs[gate]) / (right - xs[gate]) * (t_end - t_hold)

    span = right - left
    rules = [
        f"text{{font-family:{SANS}}}", f".mono{{font-family:{MONO}}}",
        ".pulse{opacity:0;animation:pulse 11s linear infinite}",
        f"@keyframes pulse{{0%{{transform:translateX(0);opacity:0}}3%{{transform:translateX(0);opacity:1}}"
        f"{n(t_gate)}%,{n(t_hold)}%{{transform:translateX({n(xs[gate] - left)}px)}}"
        f"{n(t_end)}%{{transform:translateX({n(span)}px);opacity:1}}"
        f"97%,100%{{transform:translateX({n(span)}px);opacity:0}}}}",
        ".fill{transform-box:fill-box;transform-origin:left center;animation:grow 11s linear infinite}",
        f"@keyframes grow{{0%,3%{{transform:scaleX(0);opacity:1}}"
        f"{n(t_gate)}%,{n(t_hold)}%{{transform:scaleX({(xs[gate] - left) / span:.3f})}}"
        f"{n(t_end)}%{{transform:scaleX(1);opacity:1}}97%,100%{{transform:scaleX(1);opacity:0}}}}",
        ".halo{transform-box:fill-box;transform-origin:center;opacity:0;animation:halo 11s ease-out infinite}",
        f"@keyframes halo{{0%,{n(t_gate - 0.1)}%{{opacity:0;transform:scale(.7)}}{n(t_gate + 4)}%{{opacity:.7}}"
        f"{n(t_hold)}%{{opacity:0;transform:scale(1.35)}}100%{{opacity:0;transform:scale(1.35)}}}}",
        ".loop{stroke-dasharray:5 6;animation:march 1.2s linear infinite}",
        "@keyframes march{to{stroke-dashoffset:-11}}",
    ]
    nodes = []
    for i, ((label, sub), x) in enumerate(zip(stages, xs)):
        t = t_gate if i == gate else at(x)
        lit = PURPLE if i == gate else ORANGE
        rules.append(f".s{i}{{stroke:{lit};animation:s{i} 11s linear infinite}}")
        rules.append(f"@keyframes s{i}{{0%,{n(t - 0.1)}%{{stroke:{LINE}}}{n(t)}%,92%{{stroke:{lit}}}97%,100%{{stroke:{LINE}}}}}")
        rules.append(f".n{i}{{fill:{CREAM};animation:n{i} 11s linear infinite}}")
        rules.append(f"@keyframes n{i}{{0%,{n(t - 0.1)}%{{fill:{DIM}}}{n(t)}%,92%{{fill:{CREAM}}}97%,100%{{fill:{DIM}}}}}")
        label_fill = PURPLE_SOFT if i == gate else CREAM
        if i == gate:
            shape = (f'<circle class="halo" cx="{n(x)}" cy="{y}" r="38" fill="none" stroke="{PURPLE}" stroke-width="2"/>'
                     f'<polygon class="s{i}" points="{n(x)},{y - 32} {n(x + 32)},{y} {n(x)},{y + 32} {n(x - 32)},{y}" '
                     f'fill="{PANEL}" stroke-width="2.5"/>')
        else:
            shape = f'<circle class="s{i}" cx="{n(x)}" cy="{y}" r="24" fill="{PANEL}" stroke-width="2.5"/>'
        nodes.append(
            f"{shape}<text class=\"mono n{i}\" x=\"{n(x)}\" y=\"{y + 5}\" text-anchor=\"middle\" font-size=\"15\" "
            f"font-weight=\"700\">{i + 1}</text>"
            f'<text x="{n(x)}" y="{y + 60}" text-anchor="middle" font-size="19" font-weight="600" fill="{label_fill}">{label}</text>'
            f'<text class="mono" x="{n(x)}" y="{y + 84}" text-anchor="middle" font-size="13" fill="{DIM}">{escape(sub)}</text>')
    xr, xc = xs[7], xs[6]
    # Its own dark panel, so the light labels stay readable on GitHub's light theme too.
    body = f"""
<rect width="{w}" height="{h}" rx="20" fill="{INK}"/>
<path d="M{n(left)} {y}H{n(right)}" stroke="{LINE}" stroke-width="3"/>
<path class="fill" d="M{n(left)} {y}H{n(right)}" stroke="{ORANGE}" stroke-width="3"/>
<path class="loop" d="M{n(xr)} {y - 30}C{n(xr)} {y - 72} {n(xc)} {y - 72} {n(xc)} {y - 34}" fill="none" stroke="{MUTED}" stroke-width="2"/>
<path d="M{n(xc - 6)} {y - 41}L{n(xc)} {y - 31}L{n(xc + 6)} {y - 41}" fill="none" stroke="{MUTED}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
<text class="mono" x="{n((xr + xc) / 2)}" y="{y - 78}" text-anchor="middle" font-size="13" fill="{MUTED}">refine loop</text>
<text class="mono" x="{n(xs[gate])}" y="{y - 46}" text-anchor="middle" font-size="13" letter-spacing="2" fill="{PURPLE_SOFT}">YOU STEER</text>
<path d="{sparkle(1238, 40, 9, 11)}" fill="{CREAM}" opacity=".8"/>
<g class="pulse"><circle cx="{n(left)}" cy="{y}" r="13" fill="{ORANGE}" opacity=".25"/><circle cx="{n(left)}" cy="{y}" r="6" fill="{ORANGE}"/></g>
{"".join(nodes)}
"""
    desc = ("The nine stages: " + ", ".join(f"{i + 1} {s[0]} ({s[1]})" for i, s in enumerate(stages))
            + ". A pulse moves along the track and pauses where BeHim states its direction, then builds without stopping; "
            "the user steers with their next prompt. Refine loops back to Critique.")
    return document(w, h, "How BeHim works: nine stages from a prompt to a checked result", desc, "\n".join(rules), body)


# ---------------------------------------------------------------- buttons

BUTTON_ICONS = {
    "install": "M10 2.5V13M5.5 8.5L10 13L14.5 8.5M3.5 17H16.5",
    "usage": "M10 5.5C8 4 5.5 3.6 2.5 3.8V15.8C5.5 15.6 8 16 10 17.5C12 16 14.5 15.6 17.5 15.8V3.8C14.5 3.6 12 4 10 5.5ZM10 5.5V17.5",
    "examples": "M3 3H8.5V8.5H3ZM11.5 3H17V8.5H11.5ZM3 11.5H8.5V17H3ZM11.5 11.5H17V17H11.5Z",
}


def button(key: str, label: str, primary: bool) -> str:
    w, h = 232, 56
    bg, fg = (ORANGE, INK) if primary else (PANEL, CREAM)
    est = len(label) * 9.6  # rough width of 17px semibold text
    text_x = w / 2 + 14
    icon_x = text_x - est / 2 - 30
    css = f"text{{font-family:{SANS}}}"
    defs = ""
    shine = ""
    if primary:
        css += (f"\n.shine{{animation:shine 5s ease-in-out infinite}}"
                f"\n@keyframes shine{{0%{{transform:translateX(-90px)}}35%,100%{{transform:translateX({w + 40}px)}}}}")
        defs = (f'<clipPath id="pill"><rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="14"/></clipPath>'
                f'<linearGradient id="gloss" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/>'
                f'<stop offset=".5" stop-color="#fff" stop-opacity=".45"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>')
        shine = (f'<g clip-path="url(#pill)"><rect class="shine" x="0" y="-10" width="60" height="{h + 20}" '
                 f'fill="url(#gloss)" transform="skewX(-20)"/></g>')
    stroke = "" if primary else f' stroke="{LINE}" stroke-width="1.5"'
    body = (f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="14" fill="{bg}"{stroke}/>{shine}'
            f'<g transform="translate({n(icon_x)} 18)"><path d="{BUTTON_ICONS[key]}" fill="none" stroke="{fg}" '
            f'stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/></g>'
            f'<text x="{n(text_x)}" y="34" text-anchor="middle" font-size="17" font-weight="600" fill="{fg}">{escape(label)}</text>')
    return document(w, h, label, f"Button: {label}", css, body, defs)


# ---------------------------------------------------------------- main

def render() -> dict[str, str]:
    fx = facts()
    return {
        "banner.svg": banner(),
        "features.svg": features(fx),
        "pipeline.svg": pipeline(),
        "btn-install.svg": button("install", "Install BeHim", True),
        "btn-usage.svg": button("usage", "Usage guide", False),
        "btn-examples.svg": button("examples", "Worked examples", False),
    }


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Generate the README artwork.")
    ap.add_argument("--check", action="store_true", help="exit 1 if the files in assets/ differ")
    ap.add_argument("--out", default=str(ASSETS), help="output folder (default: assets/)")
    args = ap.parse_args(argv)
    if not LOGO.is_file():
        print(f"error: {LOGO} is missing", file=sys.stderr)
        return 2
    out = Path(args.out)
    files = render()
    if args.check:
        stale = [name for name, text in files.items()
                 if not (out / name).is_file() or (out / name).read_bytes().decode("utf-8") != text]
        for name in stale:
            print(f"out of date: {name}")
        print("FAIL: run python tools/make_readme_art.py" if stale else f"OK: {len(files)} files up to date")
        return 1 if stale else 0
    out.mkdir(parents=True, exist_ok=True)
    for name, text in files.items():
        (out / name).write_bytes(text.encode("utf-8"))
        print(f"wrote {name} ({len(text.encode('utf-8')) // 1024 + 1} KB)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
