"""Painters: the hand-made parts of BeHim's master pages, drawn as seeded SVG.

Each master paints with its own marks, not with one shared set of shapes:

- surrealist-dreamscape: a deep plain under a graded sky, small hard objects and soft cloth,
  shadows raked long by a low sun, a door that holds the night.
- gustav-klimt: gold leaf laid in slightly crooked squares, with spirals, eyes, stacked
  rectangles and ringed flowers set into it.
- katsushika-hokusai: a key block of outlines, colour blocks printed slightly off register,
  graded bokashi skies, mist bands, wood grain and paper fibre.
- henri-de-toulouse-lautrec: flat lithographic fields, a steep floor diagonal, spatter,
  and a cropped black foreground form (here the brand's own initial).
- aubrey-beardsley: a large black mass against white paper, white hairlines inside the black,
  stippled outlines, whiplash stems.
- hilma-af-klint: symmetrical diagrams, halves of meaningful colour, spirals, petals and
  small letters.
- alphonse-mucha: tall panels with arched tops, a halo of rainbow bands and mosaic tiles,
  whiplash stems with leaves and flowers in fine contour and flat pastel.
- piet-mondrian: unequal planes divided by black lines that run to the edges, a few primary
  planes; in the late manner, coloured lines broken into small blocks.
- william-morris: an all-over turnover repeat of stems, ribbed leaves and flowers in pale outline
  on a dark ground; woodcut borders, blocks and initials.

Same master, seed and size give the same picture. Ornament is aria-hidden. Standard library only.
"""

from __future__ import annotations

import hashlib
import math
import random
from html import escape

# ------------------------------------------------------------------ shared tools


def rng(*parts) -> random.Random:
    digest = hashlib.sha256("|".join(str(p) for p in parts).encode("utf-8")).hexdigest()
    return random.Random(int(digest[:16], 16))


def uid(*parts) -> str:
    return "p" + hashlib.sha256("|".join(str(p) for p in parts).encode("utf-8")).hexdigest()[:6]


def f(x: float) -> str:
    s = f"{x:.1f}"
    return s[:-2] if s.endswith(".0") else s


def mix(a: str, b: str, t: float) -> str:
    pa = [int(a[i:i + 2], 16) for i in (1, 3, 5)]
    pb = [int(b[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(x + (y - x) * t):02x}" for x, y in zip(pa, pb))


def svg(w: float, h: float, body: str, defs: str = "", cls: str = "art", label: str = "", fit: str = "slice") -> str:
    aria = f' role="img" aria-label="{escape(label)}"' if label else ' aria-hidden="true" focusable="false"'
    par = {"slice": "xMidYMid slice", "meet": "xMidYMid meet", "bottom": "xMidYMax slice"}.get(fit, fit)
    return (f'<svg class="{cls}" viewBox="0 0 {f(w)} {f(h)}" preserveAspectRatio="{par}" '
            f'xmlns="http://www.w3.org/2000/svg"{aria}>' + (f"<defs>{defs}</defs>" if defs else "") + body + "</svg>")


def noise(fid: str, seed: int, freq: float = 0.8, alpha: float = 0.25, octaves: int = 3) -> str:
    """A filter that paints grey noise only; put it on a rect with mix-blend-mode multiply."""
    return (f'<filter id="{fid}" x="0" y="0" width="100%" height="100%">'
            f'<feTurbulence type="fractalNoise" baseFrequency="{freq}" numOctaves="{octaves}" seed="{seed}" stitchTiles="stitch"/>'
            f'<feColorMatrix type="saturate" values="0"/>'
            f'<feComponentTransfer><feFuncA type="linear" slope="{alpha}"/></feComponentTransfer></filter>')


def rough(fid: str, seed: int, freq: float = 0.035, scale: float = 5) -> str:
    """Displaces edges so cut paper, printed ink and brushed shapes stop looking machine-made."""
    return (f'<filter id="{fid}" x="-4%" y="-4%" width="108%" height="108%">'
            f'<feTurbulence type="fractalNoise" baseFrequency="{freq}" numOctaves="2" seed="{seed}"/>'
            f'<feDisplacementMap in="SourceGraphic" scale="{scale}" xChannelSelector="R" yChannelSelector="G"/></filter>')


def grain_rect(fid: str, w: float, h: float, opacity: float = 1.0) -> str:
    return f'<rect width="{f(w)}" height="{f(h)}" fill="none" filter="url(#{fid})" style="mix-blend-mode:multiply" opacity="{opacity}"/>'


def smooth(points: list[tuple[float, float]], closed: bool = True, tension: float = 1.0) -> str:
    """Catmull-Rom through the points, written as cubic Beziers."""
    pts = list(points)
    if len(pts) < 3:
        return "M" + " L".join(f"{f(x)},{f(y)}" for x, y in pts)
    out = [f"M{f(pts[0][0])},{f(pts[0][1])}"]
    count = len(pts) if closed else len(pts) - 1
    for i in range(count):
        p0 = pts[(i - 1) % len(pts)] if (closed or i > 0) else pts[0]
        p1, p2 = pts[i], pts[(i + 1) % len(pts)]
        p3 = pts[(i + 2) % len(pts)] if (closed or i + 2 < len(pts)) else p2
        c1 = (p1[0] + (p2[0] - p0[0]) / 6 * tension, p1[1] + (p2[1] - p0[1]) / 6 * tension)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6 * tension, p2[1] - (p3[1] - p1[1]) / 6 * tension)
        out.append(f"C{f(c1[0])},{f(c1[1])} {f(c2[0])},{f(c2[1])} {f(p2[0])},{f(p2[1])}")
    return " ".join(out) + (" Z" if closed else "")


def hand_poly(points: list[tuple[float, float]], r: random.Random, amp: float, steps: int = 3) -> str:
    """A polygon whose edges wobble a little, like paper cut by hand or a flat printed by stone."""
    out = []
    for i, (x1, y1) in enumerate(points):
        x2, y2 = points[(i + 1) % len(points)]
        for k in range(steps):
            t = k / steps
            jx = (r.random() - 0.5) * amp if k else 0
            jy = (r.random() - 0.5) * amp if k else 0
            out.append((x1 + (x2 - x1) * t + jx, y1 + (y2 - y1) * t + jy))
    return "M" + " L".join(f"{f(x)},{f(y)}" for x, y in out) + " Z"


def spiral_path(cx: float, cy: float, r_end: float, turns: float, start: float = 0.0, clockwise: bool = True) -> str:
    pts = []
    steps = max(12, int(turns * 28))
    for i in range(steps + 1):
        t = i / steps
        a = start + (1 if clockwise else -1) * t * turns * 2 * math.pi
        rr = r_end * t
        pts.append((cx + math.cos(a) * rr, cy + math.sin(a) * rr))
    return smooth(pts, closed=False)


def spatter(r: random.Random, x: float, y: float, w: float, h: float, count: int, colour: str,
            rmin: float = 0.5, rmax: float = 2.4, bias: float = 1.0, opacity: float = 1.0) -> str:
    """Lithographic spatter: dots of mixed size, denser towards one edge when bias > 1."""
    dots = []
    for _ in range(count):
        px = x + r.random() * w
        py = y + h * (r.random() ** bias)
        rad = rmin + (rmax - rmin) * r.random() ** 3
        dots.append(f'<circle cx="{px:.0f}" cy="{py:.0f}" r="{f(rad)}"/>')
    return f'<g fill="{colour}" opacity="{opacity}">' + "".join(dots) + "</g>"


# ------------------------------------------------------------------ surrealist dreamscape

def _shadow(p: str, x0: float, x1: float, y: float, length: float, slope: float, taper: float = 0.85) -> str:
    """A long cast shadow from the base segment x0..x1 at y, thrown right and slightly down."""
    dx, dy = length, length * slope
    w = x1 - x0
    tip0 = (x0 + dx, y + dy)
    tip1 = (x0 + dx + w * taper, y + dy)
    return (f'<path d="M{f(x0)},{f(y)} L{f(x1)},{f(y)} L{f(tip1[0])},{f(tip1[1])} L{f(tip0[0])},{f(tip0[1])} Z" '
            f'fill="url(#{p}sh)"/>')


def _dream_object(kind: str, p: str, c: dict, x: float, y: float, s: float, hy: float, h: float) -> str:
    """One object standing on the plain with its base centred at (x, y)."""
    depth = (y - hy) / max(h - hy, 1)
    slope = 0.08 + depth * 0.22
    stone, shade = c["stone"], mix(c["stone"], c["shadow"], 0.38)
    top = mix(c["stone"], "#ffffff", 0.25)
    out = []
    if kind == "plinth":
        bw, bh, dpt = 120 * s, 84 * s, 26 * s
        x0, x1 = x - bw / 2, x + bw / 2
        out.append(_shadow(p, x0, x1 + dpt, y, bh * 4.6, slope))
        out.append(f'<path d="M{f(x1)},{f(y)} L{f(x1 + dpt)},{f(y - dpt * 0.55)} L{f(x1 + dpt)},{f(y - bh - dpt * 0.55)} L{f(x1)},{f(y - bh)} Z" fill="{shade}"/>')
        out.append(f'<rect x="{f(x0)}" y="{f(y - bh)}" width="{f(bw)}" height="{f(bh)}" fill="{stone}"/>')
        out.append(f'<path d="M{f(x0)},{f(y - bh)} L{f(x1)},{f(y - bh)} L{f(x1 + dpt)},{f(y - bh - dpt * 0.55)} L{f(x0 + dpt)},{f(y - bh - dpt * 0.55)} Z" fill="{top}"/>')
        # soft cloth laid over the hard block: the drape hangs past the front edge in slow folds
        cloth, fold = c["cloth"], mix(c["cloth"], c["shadow"], 0.22)
        hem = []
        n = 5
        for i in range(n + 1):
            t = i / n
            hx = x0 - 6 * s + (bw * 0.62) * t
            hy2 = y - bh + (bh * (0.95 - 0.55 * t)) + math.sin(t * math.pi * 2.2) * 7 * s
            hem.append((hx, hy2))
        d = (f"M{f(x0 + dpt * 0.4)},{f(y - bh - dpt * 0.5)} L{f(x0 + bw * 0.72)},{f(y - bh - dpt * 0.4)} "
             f"C{f(x0 + bw * 0.70)},{f(y - bh + 4 * s)} {f(x0 + bw * 0.62)},{f(y - bh + 10 * s)} {f(hem[-1][0])},{f(hem[-1][1])} ")
        for hx, hy2 in reversed(hem[:-1]):
            d += f"L{f(hx)},{f(hy2)} "
        d += f"C{f(x0 - 10 * s)},{f(y - bh * 0.6)} {f(x0 - 4 * s)},{f(y - bh - 2 * s)} {f(x0 + dpt * 0.4)},{f(y - bh - dpt * 0.5)} Z"
        out.append(f'<path d="{d}" fill="{cloth}"/>')
        for k in range(3):
            fx = x0 + bw * (0.1 + 0.18 * k)
            fl = bh * (0.62 - 0.12 * k)
            out.append(f'<path d="M{f(fx)},{f(y - bh + 3 * s)} c{f(5 * s)},{f(fl * 0.3)} {f(1 * s)},{f(fl * 0.7)} {f(-1 * s)},{f(fl)} '
                       f'c{f(4 * s)},{f(-fl * 0.25)} {f(7 * s)},{f(-fl * 0.7)} {f(1 * s)},{f(-fl)} Z" fill="{fold}" opacity=".45"/>')
    elif kind == "sphere":
        rad = 30 * s
        out.append(f'<ellipse cx="{f(x + rad * 0.2)}" cy="{f(y)}" rx="{f(rad * 1.05)}" ry="{f(rad * 0.22)}" fill="{c["shadow"]}" opacity=".55"/>')
        out.append(_shadow(p, x - rad * 0.8, x + rad * 0.8, y, rad * 7.5, slope, 0.6))
        out.append(f'<circle cx="{f(x)}" cy="{f(y - rad)}" r="{f(rad)}" fill="url(#{p}sp)"/>')
    elif kind == "figure":
        hgt = 34 * s
        out.append(_shadow(p, x - 2 * s, x + 2 * s, y, hgt * 9, slope, 1.0))
        out.append(f'<path d="M{f(x - 3.2 * s)},{f(y)} L{f(x - 1.6 * s)},{f(y - hgt * 0.78)} L{f(x + 1.6 * s)},{f(y - hgt * 0.78)} L{f(x + 3.2 * s)},{f(y)} Z" fill="{c["shadow"]}"/>')
        out.append(f'<circle cx="{f(x)}" cy="{f(y - hgt * 0.88)}" r="{f(3.4 * s)}" fill="{c["shadow"]}"/>')
    elif kind in ("door", "wall"):
        fw, fh, th = (64 * s, 132 * s, 12 * s) if kind == "door" else (150 * s, 118 * s, 10 * s)
        x0 = x - fw / 2
        out.append(_shadow(p, x0, x0 + fw + th, y, fh * 3.6, slope))
        out.append(f'<path d="M{f(x0 + fw)},{f(y)} L{f(x0 + fw + th)},{f(y - th * 0.6)} L{f(x0 + fw + th)},{f(y - fh - th * 0.6)} L{f(x0 + fw)},{f(y - fh)} Z" fill="{shade}"/>')
        out.append(f'<rect x="{f(x0)}" y="{f(y - fh)}" width="{f(fw)}" height="{f(fh)}" fill="{stone}"/>')
        ox, oy, ow, oh = (x0 + 10 * s, y - fh + 10 * s, fw - 20 * s, fh - 10 * s) if kind == "door" else \
                         (x0 + fw * 0.32, y - fh * 0.78, fw * 0.36, fh * 0.42)
        # the opening holds the night: a juxtaposition, not a view through
        out.append(f'<rect x="{f(ox)}" y="{f(oy)}" width="{f(ow)}" height="{f(oh)}" fill="{c["night"]}"/>')
        mr = min(ow, oh) * 0.16
        out.append(f'<circle cx="{f(ox + ow * 0.66)}" cy="{f(oy + oh * 0.26)}" r="{f(mr)}" fill="{c["star"]}"/>'
                   f'<circle cx="{f(ox + ow * 0.66 + mr * 0.45)}" cy="{f(oy + oh * 0.26 - mr * 0.2)}" r="{f(mr * 0.9)}" fill="{c["night"]}"/>')
        rr = rng(p, kind, x)
        out.append("".join(f'<circle cx="{f(ox + rr.random() * ow)}" cy="{f(oy + rr.random() * oh * 0.8)}" r="{f(0.6 + rr.random() * s)}" fill="{c["star"]}"/>' for _ in range(7)))
    elif kind == "cone":
        bw, ch = 70 * s, 110 * s
        out.append(_shadow(p, x - bw / 2, x + bw / 2, y, ch * 3.8, slope, 0.15))
        out.append(f'<path d="M{f(x - bw / 2)},{f(y)} L{f(x)},{f(y - ch)} L{f(x + bw / 2)},{f(y)} Z" fill="url(#{p}cn)"/>')
    elif kind == "arch":
        aw, ah, t = 110 * s, 96 * s, 16 * s
        out.append(_shadow(p, x - aw / 2, x + aw / 2, y, ah * 3.4, slope))
        out.append(f'<path d="M{f(x - aw / 2)},{f(y)} L{f(x - aw / 2)},{f(y - ah + aw / 2)} A{f(aw / 2)},{f(aw / 2)} 0 0 1 {f(x + aw / 2)},{f(y - ah + aw / 2)} '
                   f'L{f(x + aw / 2)},{f(y)} L{f(x + aw / 2 - t)},{f(y)} L{f(x + aw / 2 - t)},{f(y - ah + aw / 2)} '
                   f'A{f(aw / 2 - t)},{f(aw / 2 - t)} 0 0 0 {f(x - aw / 2 + t)},{f(y - ah + aw / 2)} L{f(x - aw / 2 + t)},{f(y)} Z" fill="{stone}"/>')
    elif kind == "stair":
        steps, sw, sh = 6, 22 * s, 16 * s
        out.append(_shadow(p, x - sw * steps / 2, x + sw * steps / 2, y, sh * steps * 3.2, slope, 0.5))
        for i in range(steps):
            out.append(f'<rect x="{f(x - sw * steps / 2 + i * sw)}" y="{f(y - sh * (i + 1))}" width="{f(sw * (steps - i))}" height="{f(sh)}" '
                       f'fill="{mix(stone, c["shadow"], 0.06 * i)}"/>')
    return "".join(out)


def _dream_defs(p: str, c: dict, w: float, h: float, hy: float, sunx: float, seed: int) -> str:
    return (f'<linearGradient id="{p}sky" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="0" y2="{f(hy)}">'
            f'<stop offset="0" stop-color="{c["sky_top"]}"/><stop offset=".58" stop-color="{c["sky_mid"]}"/>'
            f'<stop offset="1" stop-color="{c["glow"]}"/></linearGradient>'
            f'<radialGradient id="{p}sun" gradientUnits="userSpaceOnUse" cx="{f(sunx)}" cy="{f(hy)}" r="{f(max(w, h) * 0.5)}">'
            f'<stop offset="0" stop-color="{c["glow"]}" stop-opacity=".95"/><stop offset="1" stop-color="{c["glow"]}" stop-opacity="0"/></radialGradient>'
            f'<linearGradient id="{p}pl" gradientUnits="userSpaceOnUse" x1="0" y1="{f(hy)}" x2="0" y2="{f(h)}">'
            f'<stop offset="0" stop-color="{c["plain_far"]}"/><stop offset=".45" stop-color="{mix(c["plain_far"], c["plain_near"], 0.55)}"/>'
            f'<stop offset="1" stop-color="{c["plain_near"]}"/></linearGradient>'
            f'<linearGradient id="{p}sh" x1="0" x2="1" y1="0" y2="0"><stop offset="0" stop-color="{c["shadow"]}" stop-opacity=".72"/>'
            f'<stop offset="1" stop-color="{c["shadow"]}" stop-opacity="0"/></linearGradient>'
            f'<radialGradient id="{p}sp" cx=".34" cy=".3" r=".8"><stop offset="0" stop-color="{mix(c["stone"], "#ffffff", 0.6)}"/>'
            f'<stop offset=".55" stop-color="{c["stone"]}"/><stop offset="1" stop-color="{mix(c["stone"], c["shadow"], 0.55)}"/></radialGradient>'
            f'<linearGradient id="{p}cn" x1="0" x2="1"><stop offset="0" stop-color="{mix(c["stone"], "#ffffff", 0.3)}"/>'
            f'<stop offset="1" stop-color="{mix(c["stone"], c["shadow"], 0.45)}"/></linearGradient>'
            + noise(f"{p}n", seed % 997, 0.9, 0.2)
            + f'<filter id="{p}b" x="-20%" y="-50%" width="140%" height="200%"><feGaussianBlur stdDeviation="{f(max(w, h) * 0.004)}"/></filter>')


def dream_scene(seed: str, c: dict, w: float = 1600, h: float = 1000, horizon: float = 0.62, cls: str = "art") -> str:
    """The hero plain. Portrait sizes get a tighter, taller composition."""
    r = rng("dream", seed, w, h)
    p = uid("dream", seed, w, h)
    hy = h * horizon
    sunx = w * (0.14 + r.random() * 0.1)
    out = [f'<rect width="{f(w)}" height="{f(hy + 1)}" fill="url(#{p}sky)"/>',
           f'<rect width="{f(w)}" height="{f(hy + 1)}" fill="url(#{p}sun)"/>']
    for k in range(2 if w > h else 1):
        side = (0.04 + r.random() * 0.14) if k == 0 else (0.78 + r.random() * 0.14)
        cx, cy = w * side, hy * (0.62 + r.random() * 0.18)
        puffs = "".join(f'<ellipse cx="{f(cx + (i - 2) * w * 0.022 + r.random() * 8)}" cy="{f(cy - abs(i - 2) * -3 - r.random() * 6)}" '
                        f'rx="{f(w * (0.03 + r.random() * 0.02))}" ry="{f(h * (0.012 + r.random() * 0.01))}"/>' for i in range(5))
        out.append(f'<g fill="{c["glow"]}" opacity=".55" filter="url(#{p}b)">{puffs}</g>')
    far = mix(c["sky_mid"], c["plain_far"], 0.42)
    lit = mix(far, c["glow"], 0.45)
    out.append(f'<path d="M0,{f(hy + 1)} ' + " ".join(f"L{f(w * t / 24)},{f(hy - h * (0.004 + 0.006 * r.random()))}" for t in range(25))
               + f' L{f(w)},{f(hy + 1)} Z" fill="{far}" opacity=".7"/>')
    side = r.choice((0.0, 1.0))
    cw, ch = w * (0.3 + r.random() * 0.12), h * (0.07 + r.random() * 0.04)
    cx0 = w * 0.02 if side == 0 else w * 0.98 - cw
    prof = [(cx0, hy + 1)]
    for i in range(1, 9):
        t = i / 9
        bump = math.sin(t * math.pi) ** 0.6 * ch * (0.6 + 0.4 * r.random())
        prof.append((cx0 + cw * t, hy - bump))
    prof.append((cx0 + cw, hy + 1))
    out.append(f'<path d="{smooth(prof, True, 0.8)}" fill="{far}"/>')
    lit_prof = [(x, y) for x, y in prof[: len(prof) // 2 + 1]] + [(prof[len(prof) // 2][0] - cw * 0.06, hy + 1)]
    out.append(f'<path d="{smooth(lit_prof, True, 0.8)}" fill="{lit}" opacity=".55"/>')
    out.append(f'<rect x="{f(w * 0.58)}" y="{f(hy - 2)}" width="{f(w * 0.42)}" height="3" fill="{mix(c["sky_mid"], c["glow"], 0.5)}"/>')
    out.append(f'<rect y="{f(hy)}" width="{f(w)}" height="{f(h - hy)}" fill="url(#{p}pl)"/>')
    vx = w * 0.5
    for k in range(-9, 10):
        out.append(f'<line x1="{f(vx)}" y1="{f(hy)}" x2="{f(vx + k * w * 0.16)}" y2="{f(h)}" stroke="{c["plain_near"]}" stroke-width="1" opacity=".13"/>')
    for k in range(1, 9):
        yy = hy + (h - hy) * (k / 9) ** 2
        out.append(f'<line x1="0" y1="{f(yy)}" x2="{f(w)}" y2="{f(yy)}" stroke="{c["plain_near"]}" stroke-width="{f(0.6 + k * 0.15)}" opacity=".1"/>')
    # a shadow enters from outside the frame: its object is never shown
    sy = hy + (h - hy) * (0.5 + r.random() * 0.2)
    out.append(f'<path d="M0,{f(sy)} L{f(w * 0.46)},{f(sy + (h - hy) * 0.05)} L{f(w * 0.46)},{f(sy + (h - hy) * 0.075)} L0,{f(sy + (h - hy) * 0.06)} Z" fill="url(#{p}sh)"/>')
    portrait = h > w
    if portrait:
        plan = [("figure", 0.62, 0.03, 0.4), ("door" if r.random() < 0.6 else "wall", 0.22, 0.2, 0.7),
                ("plinth", 0.58, 0.48, 1.05), ("sphere", 0.3, 0.74, 0.95)]
    else:
        # the centre column (about 0.27 to 0.73 of the width) carries the headline, the button and the facts,
        # so the tall objects stand outside it; only the low sphere sits inside, well below the text
        plan = [("figure", 0.76 + r.random() * 0.04, 0.03, 0.42), ("door" if r.random() < 0.6 else "wall", 0.12 + r.random() * 0.06, 0.24, 0.85),
                ("plinth", 0.8 + r.random() * 0.04, 0.5, 1.25), ("sphere", 0.36 + r.random() * 0.06, 0.78, 1.0)]
    for kind, fx, fy, s in plan:
        yy = hy + (h - hy) * fy + 4
        out.append(f'<g class="dr-obj">{_dream_object(kind, p, c, w * fx, yy, s * (w / 1600 if not portrait else w / 820), hy, h)}</g>')
    out.append(grain_rect(f"{p}n", w, h, 0.5))
    return svg(w, h, "".join(out), _dream_defs(p, c, w, h, hy, sunx, int(r.random() * 999)), cls, fit="bottom")


def dream_vignette(seed: str, c: dict, kind: str, w: float = 360, h: float = 240) -> str:
    """One object on its own patch of plain, for features and exhibits."""
    p = uid("dreamv", seed, kind)
    hy = h * 0.42
    body = (f'<rect width="{f(w)}" height="{f(hy + 1)}" fill="url(#{p}sky)"/>'
            f'<rect y="{f(hy)}" width="{f(w)}" height="{f(h - hy)}" fill="url(#{p}pl)"/>'
            + _dream_object(kind, p, c, w * 0.36, hy + (h - hy) * 0.55, w / 360 * 0.95, hy, h)
            + grain_rect(f"{p}n", w, h, 0.4))
    return svg(w, h, body, _dream_defs(p, c, w, h, hy, w * 0.1, 7), "art art--vignette")


def dream_dusk(seed: str, c: dict, w: float = 1600, h: float = 420) -> str:
    r = rng("dreamdusk", seed)
    p = uid("dreamdusk", seed)
    hy = h * 0.66
    sunx = w * (0.62 + r.random() * 0.2)
    col = dict(c, sky_top=mix(c["sky_top"], c["night"], 0.45), sky_mid=mix(c["sky_mid"], c["glow"], 0.25))
    fx = w * (0.18 + r.random() * 0.12)
    body = (f'<rect width="{f(w)}" height="{f(hy + 1)}" fill="url(#{p}sky)"/><rect width="{f(w)}" height="{f(hy + 1)}" fill="url(#{p}sun)"/>'
            f'<circle cx="{f(sunx)}" cy="{f(hy)}" r="{f(h * 0.07)}" fill="{c["glow"]}"/>'
            f'<rect y="{f(hy)}" width="{f(w)}" height="{f(h - hy)}" fill="url(#{p}pl)"/>'
            f'<path d="M{f(fx - 2)},{f(hy + 30)} L{f(fx + 2)},{f(hy + 30)} L{f(-w * 0.1)},{f(h * 0.94)} L{f(-w * 0.1)},{f(h * 0.86)} Z" fill="{c["shadow"]}" opacity=".55"/>'
            f'<path d="M{f(fx - 3)},{f(hy + 30)} L{f(fx - 1.5)},{f(hy + 6)} L{f(fx + 1.5)},{f(hy + 6)} L{f(fx + 3)},{f(hy + 30)} Z" fill="{c["shadow"]}"/>'
            f'<circle cx="{f(fx)}" cy="{f(hy + 3)}" r="3" fill="{c["shadow"]}"/>'
            + grain_rect(f"{p}n", w, h, 0.5))
    return svg(w, h, body, _dream_defs(p, col, w, h, hy, sunx, 3), "art art--dusk", fit="bottom")


def dream_night(seed: str, c: dict, w: float = 1600, h: float = 700) -> str:
    r = rng("dreamnight", seed)
    p = uid("dreamnight", seed)
    hy = h * 0.74
    stars = "".join(f'<circle cx="{r.random() * w:.0f}" cy="{r.random() * hy * 0.9:.0f}" r="{f(0.5 + r.random() ** 3 * 1.8)}" '
                    f'fill="{c["star"]}" opacity="{f(0.4 + r.random() * 0.6)}"/>' for _ in range(140))
    mx, my, mr = w * 0.78, h * 0.2, h * 0.06
    body = (f'<rect width="{f(w)}" height="{f(h)}" fill="{c["night"]}"/>{stars}'
            f'<circle cx="{f(mx)}" cy="{f(my)}" r="{f(mr)}" fill="{c["star"]}"/><circle cx="{f(mx + mr * 0.42)}" cy="{f(my - mr * 0.18)}" r="{f(mr * 0.9)}" fill="{c["night"]}"/>'
            f'<rect y="{f(hy)}" width="{f(w)}" height="{f(h - hy)}" fill="{mix(c["night"], c["plain_near"], 0.25)}"/>'
            f'<line x1="0" y1="{f(hy)}" x2="{f(w)}" y2="{f(hy)}" stroke="{mix(c["night"], c["glow"], 0.35)}" stroke-width="1.5"/>'
            # one lit window in a lone wall: the only warm light on the plain
            f'<rect x="{f(w * 0.1)}" y="{f(hy - h * 0.12)}" width="{f(w * 0.04)}" height="{f(h * 0.12)}" fill="{mix(c["night"], c["stone"], 0.16)}"/>'
            f'<rect x="{f(w * 0.113)}" y="{f(hy - h * 0.095)}" width="{f(w * 0.014)}" height="{f(h * 0.035)}" fill="{c["glow"]}"/>'
            f'<path d="M{f(w * 0.113)},{f(hy)} L{f(w * 0.127)},{f(hy)} L{f(w * 0.2)},{f(h)} L{f(w * 0.08)},{f(h)} Z" fill="{c["glow"]}" opacity=".08"/>'
            + grain_rect(f"{p}n", w, h, 0.5))
    return svg(w, h, body, noise(f"{p}n", 11, 0.9, 0.2), "art art--night", fit="bottom")


# ------------------------------------------------------------------ gustav klimt

def _gold_defs(p: str, c: dict) -> str:
    g = [c["gold1"], c["gold2"], c["gold3"], c["gold4"]]
    defs = ""
    for k, (x2, y2, order) in enumerate([(1, 1, (0, 1, 2, 3)), (0, 1, (3, 2, 1, 0)), (1, 0, (1, 2, 3, 1))]):
        stops = "".join(f'<stop offset="{f(i / 3)}" stop-color="{g[o]}"/>' for i, o in enumerate(order))
        defs += f'<linearGradient id="{p}g{k}" x1="0" y1="0" x2="{x2}" y2="{y2}">{stops}</linearGradient>'
    return defs


def _eye(cx: float, cy: float, s: float, c: dict, iris: str) -> str:
    return (f'<path d="M{f(cx - s)},{f(cy)} Q{f(cx)},{f(cy - s * 0.62)} {f(cx + s)},{f(cy)} Q{f(cx)},{f(cy + s * 0.62)} {f(cx - s)},{f(cy)} Z" '
            f'fill="{c["ivory"]}" stroke="{c["black"]}" stroke-width="{f(max(s * 0.09, 0.8))}"/>'
            f'<circle cx="{f(cx)}" cy="{f(cy)}" r="{f(s * 0.28)}" fill="{iris}"/><circle cx="{f(cx)}" cy="{f(cy)}" r="{f(s * 0.11)}" fill="{c["black"]}"/>')


def _flower(cx: float, cy: float, s: float, c: dict, cols: list[str]) -> str:
    out = ""
    for k, col in enumerate(cols):
        out += f'<circle cx="{f(cx)}" cy="{f(cy)}" r="{f(s * (1 - k / len(cols)))}" fill="{col}"/>'
    return out


def gold_field(seed: str, c: dict, w: float = 900, h: float = 900, cell: float | None = None, density: float = 1.0,
               cls: str = "art art--gold") -> str:
    """Laid gold leaf with ornament set into it, in flowing vertical streams."""
    r = rng("klimt", seed, w, h)
    p = uid("klimt", seed, w, h)
    cell = cell or max(w, h) / 15
    out = [f'<rect width="{f(w)}" height="{f(h)}" fill="{c["gold1"]}"/>']
    j = 0
    y = 0.0
    while y < h:
        x = -(r.random() * cell * 0.5) if j % 2 else 0.0
        while x < w:
            g = r.choice((0, 0, 1, 2))
            jx, jy = (r.random() - 0.5) * 1.6, (r.random() - 0.5) * 1.6
            out.append(f'<rect x="{f(x + jx)}" y="{f(y + jy)}" width="{f(cell - 1.2)}" height="{f(cell - 1.2)}" fill="url(#{p}g{g})" '
                       f'opacity="{f(0.82 + r.random() * 0.18)}"/>')
            x += cell
        y += cell
        j += 1
    colours = [c["lapis"], c["malachite"], c["oxblood"], c["rose"]]
    streams = []
    for k in range(3):
        streams.append((w * (0.12 + 0.38 * k + (r.random() - 0.5) * 0.12), w * (0.1 + r.random() * 0.1), k % 3))
    count = int(26 * density * (w * h) / (900 * 900))
    for cx0, half, kind in streams:
        sway = r.random() * 2 * math.pi
        for i in range(count):
            yy = r.random() * h
            xx = cx0 + math.sin(yy / h * 3 + sway) * w * 0.05 + (r.random() - 0.5) * half * 2
            s = cell * (0.28 + r.random() * 0.3)
            if kind == 0:
                rw, rh = s * 1.1, s * 2.1
                out.append(f'<rect x="{f(xx - rw / 2)}" y="{f(yy - rh / 2)}" width="{f(rw)}" height="{f(rh)}" fill="{c["black"]}"/>'
                           f'<rect x="{f(xx - rw * 0.3)}" y="{f(yy - rh * 0.4)}" width="{f(rw * 0.6)}" height="{f(rh * 0.8)}" fill="{c["ivory"]}"/>'
                           f'<rect x="{f(xx - rw * 0.12)}" y="{f(yy - rh * 0.25)}" width="{f(rw * 0.24)}" height="{f(rh * 0.5)}" fill="{r.choice(colours)}"/>')
            elif kind == 1:
                out.append(f'<path d="{spiral_path(xx, yy, s * 1.1, 2.6, r.random() * 6)}" fill="none" stroke="{c["black"]}" '
                           f'stroke-width="{f(max(cell * 0.035, 1))}" stroke-linecap="round"/>')
            else:
                if r.random() < 0.45:
                    out.append(_eye(xx, yy, s * 1.2, c, r.choice(colours)))
                else:
                    out.append(_flower(xx, yy, s * 0.8, c, [c["ivory"], r.choice(colours), c["gold3"], c["black"]]))
    for _ in range(int(count * 1.5)):
        xx, yy, s = r.random() * w, r.random() * h, cell * (0.08 + r.random() * 0.1)
        out.append(f'<circle cx="{f(xx)}" cy="{f(yy)}" r="{f(s)}" fill="{r.choice([c["black"], c["ivory"], c["gold3"]])}"/>')
    out.append(f'<rect class="kl-shine" width="{f(w)}" height="{f(h)}" fill="url(#{p}sh)"/>')
    out.append(grain_rect(f"{p}n", w, h, 0.55))
    defs = (_gold_defs(p, c) + noise(f"{p}n", 5, 1.1, 0.28)
            + f'<linearGradient id="{p}sh" x1="0" y1="0" x2="1" y2="1"><stop offset=".35" stop-color="#fff" stop-opacity="0"/>'
              f'<stop offset=".5" stop-color="#fff" stop-opacity=".22"/><stop offset=".65" stop-color="#fff" stop-opacity="0"/></linearGradient>')
    return svg(w, h, "".join(out), defs, cls)


def klimt_tile(seed: str, c: dict, motif: int, size: float = 240) -> str:
    """A small gilded square carrying one ornament: spiral, eye, stacked rectangles, flower or checker."""
    r = rng("klimt-tile", seed, motif)
    p = uid("klimt-tile", seed, motif)
    s = size
    body = [f'<rect width="{f(s)}" height="{f(s)}" fill="url(#{p}g0)"/>']
    m = motif % 5
    if m == 0:
        body.append(f'<path d="{spiral_path(s / 2, s / 2, s * 0.38, 3.2, r.random() * 6)}" fill="none" stroke="{c["black"]}" stroke-width="{f(s * 0.03)}" stroke-linecap="round"/>')
    elif m == 1:
        body.append(_eye(s / 2, s / 2, s * 0.36, c, c["lapis"]))
    elif m == 2:
        for i in range(3):
            body.append(f'<rect x="{f(s * (0.18 + i * 0.23))}" y="{f(s * 0.2)}" width="{f(s * 0.16)}" height="{f(s * 0.6)}" fill="{c["black"]}"/>'
                        f'<rect x="{f(s * (0.215 + i * 0.23))}" y="{f(s * 0.26)}" width="{f(s * 0.09)}" height="{f(s * 0.48)}" fill="{c["ivory"]}"/>')
    elif m == 3:
        body.append(_flower(s / 2, s / 2, s * 0.34, c, [c["ivory"], c["oxblood"], c["gold3"], c["malachite"], c["black"]]))
    else:
        q = s / 8
        body.append("".join(f'<rect x="{f(q * (i + 2))}" y="{f(q * (k + 2))}" width="{f(q)}" height="{f(q)}" fill="{c["black"] if (i + k) % 2 else c["ivory"]}"/>'
                            for i in range(4) for k in range(4)))
    body.append(grain_rect(f"{p}n", s, s, 0.5))
    return svg(s, s, "".join(body), _gold_defs(p, c) + noise(f"{p}n", 3, 1.2, 0.3), "art art--tile", fit="meet")


# ------------------------------------------------------------------ katsushika hokusai

def _mountain(mx: float, base: float, bw: float, peak: float, c: dict, body: str) -> tuple[str, str, str]:
    top = bw * 0.035
    side = (f"M{f(mx - bw / 2)},{f(base)} Q{f(mx - bw * 0.16)},{f(base - (base - peak) * 0.35)} {f(mx - top)},{f(peak)} "
            f"L{f(mx + top)},{f(peak)} Q{f(mx + bw * 0.16)},{f(base - (base - peak) * 0.35)} {f(mx + bw / 2)},{f(base)} Z")
    snow_y = peak + (base - peak) * 0.3
    zig = []
    n = 9
    for i in range(n + 1):
        t = i / n
        # follow the concave sides roughly at snow_y, then zigzag
        sx = mx - bw * 0.22 + bw * 0.44 * t
        zig.append((sx, snow_y + (14 if i % 2 else -4) * bw / 600))
    snow = f"M{f(mx - top)},{f(peak)} L{f(mx + top)},{f(peak)} L{f(zig[-1][0])},{f(zig[-1][1])} " + \
           " ".join(f"L{f(x)},{f(y)}" for x, y in reversed(zig)) + " Z"
    # the key block draws the two slopes only: the foot of the mountain sinks into mist or sea, never a ruled base
    return (f'<path d="{side}" fill="{body}"/>', f'<path d="{snow}" fill="{c["paper"]}"/>',
            f'<path d="{side[:-2]}" fill="none" stroke="{c["ink"]}" stroke-width="2" stroke-linecap="round"/>')


def _waves(r: random.Random, w: float, y0: float, h: float, bands: int, c: dict) -> tuple[str, str]:
    fills, keys = [], []
    cols = [c["prussian_pale"], c["prussian_mid"], c["prussian"]]
    for b in range(bands):
        by = y0 + (h - y0) * (b / bands) ** 0.9
        lam = w * (0.14 + r.random() * 0.08)
        amp = (14 + b * 9) * w / 1600
        x = -lam * r.random()
        d = f"M-10,{f(h + 10)} L-10,{f(by)} "
        crests = []
        while x < w + lam:
            cx = x + lam * 0.62
            d += (f"C{f(x + lam * 0.25)},{f(by)} {f(cx - lam * 0.12)},{f(by - amp * 1.1)} {f(cx)},{f(by - amp)} "
                  f"C{f(cx + lam * 0.05)},{f(by - amp * 0.7)} {f(cx + lam * 0.18)},{f(by)} {f(x + lam)},{f(by)} ")
            crests.append((cx, by - amp))
            x += lam
        d += f"L{f(w + 10)},{f(h + 10)} Z"
        col = cols[min(b, 2) if b < 3 else 2 - (b % 2)]
        fills.append(f'<path d="{d}" fill="{col}"/>')
        keys.append(f'<path d="{d}" fill="none" stroke="{c["ink"]}" stroke-width="{f(1.4 + b * 0.3)}"/>')
        for cx, cy in crests:
            for k in range(1, 4):
                keys.append(f'<path d="M{f(cx - lam * (0.32 - k * 0.04))},{f(cy + amp * (0.5 + k * 0.32))} Q{f(cx - lam * 0.05)},{f(cy + amp * (0.1 + k * 0.3))} '
                            f'{f(cx + lam * 0.06)},{f(cy + amp * (0.45 + k * 0.3))}" fill="none" stroke="{c["paper"]}" stroke-width="{f(1.2 + b * 0.25)}" stroke-linecap="round"/>')
            for _ in range(5):
                keys.append(f'<circle cx="{f(cx + (r.random() - 0.3) * lam * 0.2)}" cy="{f(cy - r.random() * amp * 0.8)}" r="{f(0.8 + r.random() * 1.6)}" fill="{c["paper"]}"/>')
    return "".join(fills), "".join(keys)


def print_scene(seed: str, c: dict, w: float = 1500, h: float = 1000, variant: str = "sea", cls: str = "art art--print") -> str:
    """A woodblock print: colour blocks printed in order, a little off register under the key block."""
    r = rng("hokusai", seed, variant, w, h)
    p = uid("hokusai", seed, variant, w, h)
    night = variant == "night"
    sky_top = c["prussian"] if night else c["prussian_mid"]
    sky = mix(c["prussian"], c["paper"], 0.25) if night else c["sky"]
    defs = (f'<linearGradient id="{p}bk" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{sky_top}"/>'
            f'<stop offset=".22" stop-color="{sky}"/><stop offset="1" stop-color="{c["mist"] if not night else sky}"/></linearGradient>'
            + noise(f"{p}n", r.randint(1, 900), 0.75, 0.32, 4)
            + f'<filter id="{p}r"><feTurbulence type="fractalNoise" baseFrequency=".02 .4" numOctaves="2" seed="{r.randint(1, 99)}"/>'
              f'<feDisplacementMap in="SourceGraphic" scale="3"/></filter>')
    blocks = [f'<rect width="{f(w)}" height="{f(h)}" fill="url(#{p}bk)"/>']
    grain = "".join(f'<line x1="{f(r.random() * w * 0.6)}" y1="{f(yy)}" x2="{f(w * (0.4 + r.random() * 0.6))}" y2="{f(yy)}" '
                    f'stroke="{c["prussian"]}" stroke-width="{f(0.6 + r.random())}" opacity=".07"/>'
                    for yy in (r.random() * h * 0.45 for _ in range(26)))
    blocks.append(f'<g filter="url(#{p}r)">{grain}</g>')
    key = []
    if night:
        mx, my, mr = w * (0.25 + r.random() * 0.5), h * 0.2, h * 0.07
        blocks.append(f'<circle cx="{f(mx)}" cy="{f(my)}" r="{f(mr)}" fill="{c["paper"]}"/>')
        key.append(f'<circle cx="{f(mx)}" cy="{f(my)}" r="{f(mr)}" fill="none" stroke="{c["ink"]}" stroke-width="1.6"/>')
    mbase = h * (0.62 if variant == "mountain" else 0.53)
    mw = w * (0.7 if variant == "mountain" else 0.36)
    mx = w * (0.64 if variant != "mountain" else 0.5) + (r.random() - 0.5) * w * 0.08
    peak = h * (0.16 if variant == "mountain" else 0.3)
    body, snow, outline = _mountain(mx, mbase, mw, peak, c, c["prussian_mid"] if not night else c["prussian"])
    blocks += [body, snow]
    key.append(outline)
    for _ in range(3 if variant == "mountain" else 2):
        by, bw = h * (0.3 + r.random() * 0.35), w * (0.25 + r.random() * 0.35)
        bx = r.random() * (w - bw)
        blocks.append(f'<rect x="{f(bx)}" y="{f(by)}" width="{f(bw)}" height="{f(h * 0.035)}" rx="{f(h * 0.0175)}" fill="{c["mist"]}" opacity=".92"/>')
    if variant == "mountain":
        blocks.append(f'<path d="M0,{f(mbase)} C{f(w * 0.3)},{f(mbase - h * 0.05)} {f(w * 0.6)},{f(mbase + h * 0.02)} {f(w)},{f(mbase - h * 0.03)} L{f(w)},{f(h)} L0,{f(h)} Z" fill="{c["green"]}"/>')
        key.append(f'<path d="M0,{f(mbase)} C{f(w * 0.3)},{f(mbase - h * 0.05)} {f(w * 0.6)},{f(mbase + h * 0.02)} {f(w)},{f(mbase - h * 0.03)}" fill="none" stroke="{c["ink"]}" stroke-width="2"/>')
        wf, wk = _waves(r, w, h * 0.8, h, 2, c)
    else:
        wf, wk = _waves(r, w, h * (0.52 if variant == "sea" else 0.62), h, 4 if variant == "sea" else 3, c)
    blocks.append(wf)
    key.append(wk)
    birds = "".join(f'<path d="M{f(bx)},{f(by)} q{f(5 * w / 1500)},-{f(4 * w / 1500)} {f(10 * w / 1500)},0 q{f(5 * w / 1500)},-{f(4 * w / 1500)} {f(10 * w / 1500)},0" '
                    f'fill="none" stroke="{c["ink"]}" stroke-width="1.4"/>'
                    for bx, by in ((w * (0.1 + r.random() * 0.35), h * (0.12 + r.random() * 0.15)) for _ in range(0 if night else 5)))
    key.append(birds)
    dx, dy = 1.5 + r.random(), 1 + r.random() * 0.8
    body = (f'<g class="hk-blocks" transform="translate({f(dx)} {f(dy)})">' + "".join(f'<g class="hk-b">{b}</g>' for b in blocks) + "</g>"
            f'<g class="hk-key">{"".join(key)}</g>' + grain_rect(f"{p}n", w, h, 0.6))
    return svg(w, h, body, defs, cls)


def mini_print(seed: str, c: dict, motif: int, size: float = 300) -> str:
    """A small square print with one subject: moon, pine, bridge, rain, boat or mountain."""
    r = rng("hokusai-mini", seed, motif)
    p = uid("hokusai-mini", seed, motif)
    s = size
    m = motif % 6
    sky = c["sky"] if m != 0 else mix(c["prussian"], c["paper"], 0.3)
    fills = [f'<rect width="{f(s)}" height="{f(s)}" fill="{sky}"/>',
             f'<rect width="{f(s)}" height="{f(s * 0.18)}" fill="url(#{p}bk)"/>']
    keys = []
    if m == 0:
        fills.append(f'<circle cx="{f(s * 0.62)}" cy="{f(s * 0.32)}" r="{f(s * 0.12)}" fill="{c["paper"]}"/>')
        for k in range(5):
            yy = s * (0.62 + k * 0.08)
            keys.append(f'<path d="M{f(s * 0.08)},{f(yy)} q{f(s * 0.21)},-{f(s * 0.03)} {f(s * 0.42)},0 t{f(s * 0.42)},0" fill="none" stroke="{c["paper"]}" stroke-width="1.6"/>')
        fills.append(f'<rect y="{f(s * 0.58)}" width="{f(s)}" height="{f(s * 0.42)}" fill="{c["prussian"]}"/>')
    elif m == 1:
        fills.append(f'<path d="M0,{f(s * 0.78)} Q{f(s * 0.4)},{f(s * 0.6)} {f(s)},{f(s * 0.72)} L{f(s)},{f(s)} L0,{f(s)} Z" fill="{c["green"]}"/>')
        trunk = f"M{f(s * 0.46)},{f(s * 0.74)} C{f(s * 0.44)},{f(s * 0.55)} {f(s * 0.56)},{f(s * 0.42)} {f(s * 0.5)},{f(s * 0.22)}"
        keys.append(f'<path d="{trunk}" fill="none" stroke="{c["ink"]}" stroke-width="{f(s * 0.025)}" stroke-linecap="round"/>')
        for k in range(4):
            cx, cy = s * (0.36 + r.random() * 0.28), s * (0.24 + k * 0.11)
            fills.append(f'<ellipse cx="{f(cx)}" cy="{f(cy)}" rx="{f(s * (0.13 - k * 0.012))}" ry="{f(s * 0.035)}" fill="{c["prussian"]}"/>')
    elif m == 2:
        fills.append(f'<rect y="{f(s * 0.66)}" width="{f(s)}" height="{f(s * 0.34)}" fill="{c["prussian_mid"]}"/>')
        keys.append(f'<path d="M{f(s * 0.08)},{f(s * 0.7)} Q{f(s * 0.5)},{f(s * 0.36)} {f(s * 0.92)},{f(s * 0.7)}" fill="none" stroke="{c["ink"]}" stroke-width="{f(s * 0.03)}"/>')
        for k in range(7):
            x = s * (0.16 + k * 0.11)
            yy = s * 0.7 - math.sin((x / s - 0.08) / 0.84 * math.pi) * s * 0.17
            keys.append(f'<line x1="{f(x)}" y1="{f(yy)}" x2="{f(x)}" y2="{f(yy - s * 0.07)}" stroke="{c["ink"]}" stroke-width="1.4"/>')
    elif m == 3:
        fills.append(f'<path d="M0,{f(s * 0.7)} Q{f(s * 0.3)},{f(s * 0.52)} {f(s * 0.6)},{f(s * 0.66)} T{f(s)},{f(s * 0.6)} L{f(s)},{f(s)} L0,{f(s)} Z" fill="{c["green"]}"/>')
        for _ in range(40):
            x, yy = r.random() * s * 1.2, r.random() * s
            keys.append(f'<line x1="{f(x)}" y1="{f(yy)}" x2="{f(x - s * 0.08)}" y2="{f(yy + s * 0.22)}" stroke="{c["ink"]}" stroke-width=".9" opacity=".75"/>')
    elif m == 4:
        fills.append(f'<rect y="{f(s * 0.6)}" width="{f(s)}" height="{f(s * 0.4)}" fill="{c["prussian_mid"]}"/>')
        keys.append(f'<path d="M{f(s * 0.3)},{f(s * 0.62)} Q{f(s * 0.5)},{f(s * 0.7)} {f(s * 0.72)},{f(s * 0.6)} Z" fill="{c["ink"]}"/>'
                    f'<line x1="{f(s * 0.5)}" y1="{f(s * 0.64)}" x2="{f(s * 0.5)}" y2="{f(s * 0.36)}" stroke="{c["ink"]}" stroke-width="2"/>'
                    f'<path d="M{f(s * 0.5)},{f(s * 0.38)} L{f(s * 0.66)},{f(s * 0.56)} L{f(s * 0.5)},{f(s * 0.56)} Z" fill="{c["paper"]}" stroke="{c["ink"]}" stroke-width="1.2"/>')
        for k in range(3):
            keys.append(f'<path d="M0,{f(s * (0.72 + k * 0.09))} q{f(s * 0.12)},-{f(s * 0.04)} {f(s * 0.25)},0 t{f(s * 0.25)},0 t{f(s * 0.25)},0 t{f(s * 0.25)},0" fill="none" stroke="{c["paper"]}" stroke-width="1.4"/>')
    else:
        body, snow, outline = _mountain(s * 0.5, s * 0.78, s * 0.8, s * 0.26, c, c["prussian_mid"])
        fills += [body, snow, f'<rect x="{f(s * 0.1)}" y="{f(s * 0.6)}" width="{f(s * 0.6)}" height="{f(s * 0.05)}" rx="{f(s * 0.025)}" fill="{c["mist"]}"/>']
        keys.append(outline)
    defs = (f'<linearGradient id="{p}bk" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{c["prussian"]}"/>'
            f'<stop offset="1" stop-color="{sky}" stop-opacity="0"/></linearGradient>' + noise(f"{p}n", 9 + motif, 0.8, 0.3))
    body = (f'<g transform="translate(1.2 .8)">{"".join(fills)}</g><g>{"".join(keys)}</g>'
            f'<rect x="1" y="1" width="{f(s - 2)}" height="{f(s - 2)}" fill="none" stroke="{c["ink"]}" stroke-width="2"/>'
            + grain_rect(f"{p}n", s, s, 0.55))
    return svg(s, s, body, defs, "art art--mini", fit="meet")


def seal(letter: str, c: dict, size: float = 64, font: str = "serif") -> str:
    p = uid("seal", letter, size)
    s = size
    return svg(s, s, f'<g filter="url(#{p}r)"><rect x="3" y="3" width="{f(s - 6)}" height="{f(s - 6)}" rx="{f(s * 0.08)}" fill="{c["seal"]}"/>'
                     f'<rect x="{f(s * 0.14)}" y="{f(s * 0.14)}" width="{f(s * 0.72)}" height="{f(s * 0.72)}" fill="none" stroke="{c["paper"]}" stroke-width="{f(s * 0.035)}"/>'
                     f'<text x="50%" y="52%" text-anchor="middle" dominant-baseline="middle" font-family="{escape(font)}" font-size="{f(s * 0.5)}" fill="{c["paper"]}">{escape(letter)}</text></g>',
               rough(f"{p}r", 4, 0.08, 2.4), "art art--seal", fit="meet")


# ------------------------------------------------------------------ toulouse-lautrec

def poster_scene(seed: str, c: dict, initial: str, font: str, w: float = 1500, h: float = 1000, cls: str = "art art--poster") -> str:
    """Flat stone colours, a steep floor diagonal, spatter, a gaslight globe and a cropped black initial."""
    r = rng("lautrec", seed, w, h)
    p = uid("lautrec", seed, w, h)
    portrait = h > w
    out = [f'<rect width="{f(w)}" height="{f(h)}" fill="{c["paper"]}"/>']
    out.append(f'<path d="{hand_poly([(0, 0), (w * 0.86, 0), (w * 0.7, h * 0.38), (0, h * 0.6)], r, 10, 4)}" fill="{c["yellow"]}" filter="url(#{p}r)"/>')
    fy0, fy1 = h * (0.66 if not portrait else 0.6), h * (0.3 if not portrait else 0.42)
    out.append(f'<path d="{hand_poly([(0, fy0), (w, fy1), (w, h), (0, h)], r, 8, 5)}" fill="{c["olive"]}" filter="url(#{p}r)"/>')
    for k in range(9):
        t = k / 9
        sx, sy = w * t, fy0 + (fy1 - fy0) * t
        ex, ey = sx - w * 0.55, h * 1.05
        wd = 1.2 + r.random() * 2.2
        out.append(f'<path d="M{f(sx)},{f(sy)} L{f(ex)},{f(ey)} L{f(ex + wd * 2.5)},{f(ey)} L{f(sx + wd)},{f(sy)} Z" fill="{mix(c["olive"], c["black"], 0.35)}" opacity=".55"/>')
    out.append(spatter(r, 0, h * 0.25, w * 0.8, h * 0.35, 900 if not portrait else 600, c["olive"], 0.6, 2.6, 2.2, 0.75))
    out.append(spatter(r, 0, fy1, w, h - fy1, 700 if not portrait else 500, c["yellow"], 0.5, 2.2, 1.4, 0.6))
    gx, gy, gr = w * (0.6 if not portrait else 0.8), h * (0.27 if not portrait else 0.06), min(w, h) * 0.07
    for k in range(4, 0, -1):
        out.append(f'<circle cx="{f(gx)}" cy="{f(gy)}" r="{f(gr * (1 + k * 0.45))}" fill="none" stroke="{c["vermilion"]}" stroke-width="{f(gr * 0.08)}" opacity="{f(0.15 + 0.12 * (4 - k))}"/>')
    out.append(f'<circle cx="{f(gx)}" cy="{f(gy)}" r="{f(gr)}" fill="{c["vermilion"]}" filter="url(#{p}r)"/>')
    size = h * (1.15 if not portrait else 0.8)
    ix, iy = w * (0.74 if not portrait else 0.62), h * (1.0 if not portrait else 1.02)
    letter = escape(initial)
    out.append(f'<text x="{f(ix - size * 0.03)}" y="{f(iy - size * 0.02)}" font-family="{escape(font)}" font-size="{f(size)}" fill="{c["vermilion"]}">{letter}</text>')
    out.append(f'<text class="lt-initial" x="{f(ix)}" y="{f(iy)}" font-family="{escape(font)}" font-size="{f(size)}" fill="{c["black"]}">{letter}</text>')
    stroke = f"M{f(w * 0.02)},{f(fy0 + 6)} C{f(w * 0.3)},{f(fy0 - (fy0 - fy1) * 0.28)} {f(w * 0.6)},{f(fy0 - (fy0 - fy1) * 0.62)} {f(w * 0.98)},{f(fy1 + 4)}"
    out.append(f'<path d="{stroke}" fill="none" stroke="{c["black"]}" stroke-width="{f(h * 0.008)}" stroke-linecap="round" filter="url(#{p}r)"/>')
    out.append(grain_rect(f"{p}n", w, h, 0.7))
    defs = rough(f"{p}r", r.randint(1, 99), 0.03, 7) + noise(f"{p}n", r.randint(1, 900), 1.4, 0.38, 2)
    return svg(w, h, "".join(out), defs, cls)


def bill(seed: str, c: dict, numeral: str, font: str, tone: int, w: float = 320, h: float = 220) -> str:
    """A small poster bill: a flat field, spatter, and a big hand-drawn numeral printed a little off register."""
    r = rng("lautrec-bill", seed, numeral)
    p = uid("lautrec-bill", seed, numeral)
    fields = [c["yellow"], c["olive"], c["flesh"], c["slate"]]
    field = fields[tone % len(fields)]
    out = [f'<rect width="{f(w)}" height="{f(h)}" fill="{c["paper"]}"/>',
           f'<path d="{hand_poly([(0, 0), (w, 0), (w, h * 0.7), (0, h)], r, 6, 3)}" fill="{field}" filter="url(#{p}r)"/>',
           spatter(r, 0, h * 0.4, w, h * 0.6, 220, c["olive"] if field != c["olive"] else c["yellow"], 0.5, 2, 1.8, 0.7),
           f'<text x="{f(w * 0.5 - 4)}" y="{f(h * 0.78 - 3)}" text-anchor="middle" font-family="{escape(font)}" font-size="{f(h * 0.7)}" fill="{c["vermilion"]}">{escape(numeral)}</text>',
           f'<text x="{f(w * 0.5)}" y="{f(h * 0.78)}" text-anchor="middle" font-family="{escape(font)}" font-size="{f(h * 0.7)}" fill="{c["black"]}">{escape(numeral)}</text>',
           grain_rect(f"{p}n", w, h, 0.6)]
    return svg(w, h, "".join(out), rough(f"{p}r", 3, 0.04, 5) + noise(f"{p}n", 21, 1.4, 0.36, 2), "art art--bill")


def spatter_field(seed: str, c: dict, colour: str, w: float = 1600, h: float = 600, count: int = 1200) -> str:
    r = rng("lautrec-field", seed, colour)
    return svg(w, h, spatter(r, 0, 0, w, h, count, colour, 0.5, 2.4, 1.0, 0.55), "", "art art--spatter")


# ------------------------------------------------------------------ aubrey beardsley

def ink_plate(seed: str, c: dict, w: float = 900, h: float = 1200, cls: str = "art art--plate") -> str:
    """A black mass against white paper, white hairlines inside the black, stippled outlines, a whiplash stem."""
    r = rng("beardsley", seed, w, h)
    p = uid("beardsley", seed, w, h)
    ink, paper = c["ink"], c["paper"]
    inset = w * 0.035
    edge = [(w * 0.97, h * 0.03), (w * (0.72 + r.random() * 0.06), h * 0.1), (w * (0.6 + r.random() * 0.08), h * 0.3),
            (w * (0.76 + r.random() * 0.06), h * 0.48), (w * (0.52 + r.random() * 0.08), h * 0.68), (w * 0.44, h * 0.97)]
    mass = smooth(edge, closed=False) + f" L{f(w * 0.97)},{f(h * 0.97)} Z"
    out = [f'<rect width="{f(w)}" height="{f(h)}" fill="{paper}"/>',
           f'<rect x="{f(inset)}" y="{f(inset)}" width="{f(w - 2 * inset)}" height="{f(h - 2 * inset)}" fill="none" stroke="{ink}" stroke-width="1.2"/>',
           f'<rect x="{f(inset * 1.5)}" y="{f(inset * 1.5)}" width="{f(w - 3 * inset)}" height="{f(h - 3 * inset)}" fill="none" stroke="{ink}" stroke-width=".7"/>',
           f'<g clip-path="url(#{p}c)">',
           f'<path class="bd-mass" d="{mass}" fill="{ink}"/>']
    for k in range(1, 6):
        off = [(x + k * w * 0.016, y) for x, y in edge]
        out.append(f'<path class="bd-line" pathLength="1" d="{smooth(off, closed=False)}" fill="none" stroke="{paper}" stroke-width="{f(0.7 if k % 2 else 1.1)}"/>')
    for i in range(1, len(edge) - 1):
        x, y = edge[i]
        ex, ey = x + w * 0.13, y + h * 0.02
        s = w * 0.035
        tilt = -35 + i * 12
        g = (f'<path d="M{f(ex)},{f(ey - s * 1.9)} C{f(ex + s * 1.5)},{f(ey - s * 0.8)} {f(ex + s * 1.1)},{f(ey + s * 1.3)} {f(ex)},{f(ey + s * 1.5)} '
             f'C{f(ex - s * 1.1)},{f(ey + s * 1.3)} {f(ex - s * 1.5)},{f(ey - s * 0.8)} {f(ex)},{f(ey - s * 1.9)} Z" fill="none" stroke="{paper}" stroke-width=".8"/>'
             f'<path d="M{f(ex)},{f(ey - s * 1.1)} C{f(ex + s * 0.9)},{f(ey - s * 0.4)} {f(ex + s * 0.7)},{f(ey + s * 0.85)} {f(ex)},{f(ey + s * 0.95)} '
             f'C{f(ex - s * 0.7)},{f(ey + s * 0.85)} {f(ex - s * 0.9)},{f(ey - s * 0.4)} {f(ex)},{f(ey - s * 1.1)} Z" fill="{paper}"/>'
             f'<path d="M{f(ex)},{f(ey - s * 0.3)} C{f(ex + s * 0.45)},{f(ey)} {f(ex + s * 0.3)},{f(ey + s * 0.55)} {f(ex)},{f(ey + s * 0.6)} '
             f'C{f(ex - s * 0.3)},{f(ey + s * 0.55)} {f(ex - s * 0.45)},{f(ey)} {f(ex)},{f(ey - s * 0.3)} Z" fill="{ink}"/>')
        for k in range(-5, 6):
            g += (f'<path d="M{f(ex + k * s * 0.22)},{f(ey + s * 1.6)} q{f(k * s * 0.08)},{f(s * 0.9)} {f(k * s * 0.3)},{f(s * 1.9)}" '
                  f'fill="none" stroke="{paper}" stroke-width=".5"/>')
        out.append(f'<g transform="rotate({tilt} {f(ex)} {f(ey)})">{g}</g>')
    stip = [(x - w * 0.03, y) for x, y in edge]
    out.append(f'<path class="bd-stip" d="{smooth(stip, closed=False)}" fill="none" stroke="{ink}" stroke-width="2.2" stroke-linecap="round" stroke-dasharray="0 7"/>')
    if w > h:
        stem = [(w * 0.1, h * 0.95), (w * 0.16, h * 0.9), (w * 0.26, h * 0.93), (w * 0.34, h * 0.88), (w * 0.4, h * 0.84)]
    else:
        stem = [(w * 0.16, h * 0.96), (w * 0.12, h * 0.78), (w * 0.24, h * 0.62), (w * 0.14, h * 0.48), (w * 0.22, h * 0.4)]
    out.append(f'<path class="bd-line" pathLength="1" d="{smooth(stem, closed=False)}" fill="none" stroke="{ink}" stroke-width="1.6"/>')
    bx, by = stem[-1]
    out.append(f'<path class="bd-line" pathLength="1" d="{spiral_path(bx, by - w * 0.02, min(w, h) * 0.04, 2.6, 0.5)}" fill="none" stroke="{ink}" stroke-width="1.3"/>')
    for (x, y), side in zip(stem[1:4], (1, -1, 1)):
        lx = x + side * w * 0.05
        out.append(f'<path d="M{f(x)},{f(y)} Q{f((x + lx) / 2)},{f(y - w * 0.04)} {f(lx)},{f(y - w * 0.01)} Q{f((x + lx) / 2)},{f(y + w * 0.01)} {f(x)},{f(y)} Z" fill="{ink}"/>')
    for k in range(18 if h >= w else 0):
        yy = h * 0.86 + k * h * 0.005
        out.append(f'<line x1="{f(inset * 2)}" y1="{f(yy)}" x2="{f(w * (0.3 + r.random() * 0.04))}" y2="{f(yy)}" stroke="{ink}" stroke-width=".55"/>')
    out.append("</g>")
    defs = f'<clipPath id="{p}c"><rect fill="none" x="{f(inset * 1.5)}" y="{f(inset * 1.5)}" width="{f(w - 3 * inset)}" height="{f(h - 3 * inset)}"/></clipPath>'
    return svg(w, h, "".join(out), defs, cls)


def initial_box(letter: str, c: dict, font: str, size: float = 120) -> str:
    s = size
    return svg(s, s, f'<rect width="{f(s)}" height="{f(s)}" fill="{c["ink"]}"/>'
                     f'<rect x="{f(s * 0.07)}" y="{f(s * 0.07)}" width="{f(s * 0.86)}" height="{f(s * 0.86)}" fill="none" stroke="{c["paper"]}" stroke-width=".9"/>'
                     + "".join(f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(s * 0.018)}" fill="{c["paper"]}"/>'
                               for x, y in ((s * 0.14, s * 0.14), (s * 0.86, s * 0.14), (s * 0.14, s * 0.86), (s * 0.86, s * 0.86)))
                     + f'<text x="50%" y="56%" text-anchor="middle" dominant-baseline="middle" font-family="{escape(font)}" font-size="{f(s * 0.66)}" fill="{c["paper"]}">{escape(letter)}</text>',
               "", "art art--initial", fit="meet")


def fleuron(c: dict, w: float = 160, h: float = 24) -> str:
    ink = c["ink"]
    return svg(w, h, f'<line x1="0" y1="{f(h / 2)}" x2="{f(w * 0.4)}" y2="{f(h / 2)}" stroke="{ink}" stroke-width=".7"/>'
                     f'<line x1="{f(w * 0.6)}" y1="{f(h / 2)}" x2="{f(w)}" y2="{f(h / 2)}" stroke="{ink}" stroke-width=".7"/>'
                     f'<path d="M{f(w * 0.42)},{f(h / 2)} Q{f(w * 0.46)},{f(h * 0.1)} {f(w * 0.5)},{f(h / 2)} Q{f(w * 0.54)},{f(h * 0.9)} {f(w * 0.58)},{f(h / 2)}" fill="none" stroke="{ink}" stroke-width="1"/>'
                     f'<circle cx="{f(w / 2)}" cy="{f(h / 2)}" r="2.4" fill="{ink}"/>', "", "art art--fleuron", fit="meet")


# ------------------------------------------------------------------ hilma af klint

def temple_disc(seed: str, c: dict, size: float = 800, variant: int = 0, letters: str = "", font: str = "serif",
                cls: str = "art art--disc") -> str:
    """A symmetrical diagram: rings, halves of meaningful colour, a spiral, petals, dots and small letters."""
    r = rng("klint", seed, variant)
    p = uid("klint", seed, variant, size)
    s, cx = size, size / 2
    v = variant % 6
    out = []
    rings = [(0.49, c["cream"]), (0.455, c["ground2"]), (0.43, c["salmon"]), (0.405, c["cream"])]
    for rr, col in rings:
        out.append(f'<circle cx="{f(cx)}" cy="{f(cx)}" r="{f(s * rr)}" fill="{col}" stroke="{c["ink"]}" stroke-width=".8"/>')
    out.append("".join(f'<circle cx="{f(cx + math.cos(a) * s * 0.468)}" cy="{f(cx + math.sin(a) * s * 0.468)}" r="{f(s * 0.0045)}" fill="{c["ink"]}"/>'
                       for a in (k / 72 * 2 * math.pi for k in range(72))))
    petals = 12 if v != 2 else 8
    for k in range(petals):
        a = k / petals * 360
        out.append(f'<ellipse cx="{f(cx)}" cy="{f(cx - s * 0.33)}" rx="{f(s * 0.045)}" ry="{f(s * 0.07)}" transform="rotate({f(a)} {f(cx)} {f(cx)})" '
                   f'fill="{c["salmon"] if k % 2 else c["cream"]}" stroke="{c["ink"]}" stroke-width=".8"/>')
    ri = s * 0.27
    if v == 0:
        out.append(f'<path d="M{f(cx)},{f(cx - ri)} A{f(ri)},{f(ri)} 0 0 0 {f(cx)},{f(cx + ri)} Z" fill="{c["yellow"]}"/>'
                   f'<path d="M{f(cx)},{f(cx - ri)} A{f(ri)},{f(ri)} 0 0 1 {f(cx)},{f(cx + ri)} Z" fill="{c["blue"]}"/>')
        out.append(f'<path class="kt-spiral" pathLength="1" d="{spiral_path(cx, cx, ri * 0.9, 3.4, r.random() * 6)}" fill="none" stroke="{c["deep"]}" stroke-width="{f(s * 0.007)}" stroke-linecap="round"/>')
    elif v == 1:
        out.append(f'<path d="M{f(cx - ri)},{f(cx)} A{f(ri)},{f(ri)} 0 0 1 {f(cx + ri)},{f(cx)} Z" fill="{c["blue"]}"/>'
                   f'<path d="M{f(cx - ri)},{f(cx)} A{f(ri)},{f(ri)} 0 0 0 {f(cx + ri)},{f(cx)} Z" fill="{c["yellow"]}"/>')
        out.append(f'<path class="kt-spiral" pathLength="1" d="{spiral_path(cx - ri * 0.45, cx, ri * 0.42, 2.4, 0, True)}" fill="none" stroke="{c["deep"]}" stroke-width="{f(s * 0.006)}"/>'
                   f'<path class="kt-spiral" pathLength="1" d="{spiral_path(cx + ri * 0.45, cx, ri * 0.42, 2.4, math.pi, False)}" fill="none" stroke="{c["deep"]}" stroke-width="{f(s * 0.006)}"/>')
    elif v == 2:
        for k, col in enumerate((c["yellow"], c["blue"], c["salmon"], c["green"])):
            a0, a1 = k * math.pi / 2 - math.pi / 2, (k + 1) * math.pi / 2 - math.pi / 2
            out.append(f'<path d="M{f(cx)},{f(cx)} L{f(cx + math.cos(a0) * ri)},{f(cx + math.sin(a0) * ri)} A{f(ri)},{f(ri)} 0 0 1 '
                       f'{f(cx + math.cos(a1) * ri)},{f(cx + math.sin(a1) * ri)} Z" fill="{col}"/>')
        out.append(f'<circle cx="{f(cx)}" cy="{f(cx)}" r="{f(ri * 0.38)}" fill="{c["cream"]}" stroke="{c["ink"]}" stroke-width=".8"/>')
    elif v == 3:
        out.append(f'<circle cx="{f(cx)}" cy="{f(cx)}" r="{f(ri)}" fill="{c["deep"]}"/>'
                   f'<circle cx="{f(cx - ri * 0.3)}" cy="{f(cx)}" r="{f(ri * 0.62)}" fill="{c["yellow"]}"/>'
                   f'<circle cx="{f(cx + ri * 0.3)}" cy="{f(cx)}" r="{f(ri * 0.62)}" fill="{c["blue"]}" style="mix-blend-mode:multiply"/>')
    elif v == 4:
        # concentric bands, mirrored: what is yellow on the left is blue on the right
        for k in range(5):
            rk = ri * (1 - k * 0.19)
            left, right = (c["yellow"], c["blue"]) if k % 2 == 0 else (c["blue"], c["yellow"])
            out.append(f'<path d="M{f(cx)},{f(cx - rk)} A{f(rk)},{f(rk)} 0 0 0 {f(cx)},{f(cx + rk)} Z" fill="{left}" stroke="{c["ink"]}" stroke-width=".6"/>'
                       f'<path d="M{f(cx)},{f(cx - rk)} A{f(rk)},{f(rk)} 0 0 1 {f(cx)},{f(cx + rk)} Z" fill="{right}" stroke="{c["ink"]}" stroke-width=".6"/>')
    else:
        # a small rosette inside a dotted ring, around one seed of colour
        out.append(f'<circle cx="{f(cx)}" cy="{f(cx)}" r="{f(ri)}" fill="{c["cream"]}" stroke="{c["ink"]}" stroke-width=".8"/>')
        out.append("".join(f'<circle cx="{f(cx + math.cos(a) * ri * 0.9)}" cy="{f(cx + math.sin(a) * ri * 0.9)}" r="{f(s * 0.004)}" fill="{c["ink"]}"/>'
                           for a in (k / 40 * 2 * math.pi for k in range(40))))
        for k in range(8):
            out.append(f'<ellipse cx="{f(cx)}" cy="{f(cx - ri * 0.45)}" rx="{f(ri * 0.16)}" ry="{f(ri * 0.3)}" transform="rotate({f(k * 45)} {f(cx)} {f(cx)})" '
                       f'fill="{c["yellow"] if k % 2 else c["blue"]}" stroke="{c["ink"]}" stroke-width=".6"/>')
        out.append(f'<circle cx="{f(cx)}" cy="{f(cx)}" r="{f(ri * 0.16)}" fill="{c["deep"]}"/>')
    out.append(f'<line x1="{f(cx)}" y1="{f(s * 0.01)}" x2="{f(cx)}" y2="{f(s * 0.99)}" stroke="{c["ink"]}" stroke-width=".6" opacity=".5"/>')
    if letters:
        out.append(f'<path id="{p}t" d="M{f(cx)},{f(cx + s * 0.37)} A{f(s * 0.37)},{f(s * 0.37)} 0 1 1 {f(cx + 0.01)},{f(cx + s * 0.37)}" fill="none"/>'
                   f'<text font-family="{escape(font)}" font-size="{f(s * 0.034)}" fill="{c["deep"]}" letter-spacing="{f(s * 0.02)}">'
                   f'<textPath href="#{p}t" startOffset="2%">{escape(letters)}</textPath></text>')
    return svg(s, s, "".join(out), "", cls, fit="meet")


# ------------------------------------------------------------------ alphonse mucha

def _leaf(x: float, y: float, ang: float, ln: float, wd: float) -> str:
    """An almond leaf from its base at (x, y), pointing along `ang` (radians)."""
    ca, sa = math.cos(ang), math.sin(ang)
    nx, ny = -sa * wd, ca * wd
    tx, ty = x + ca * ln, y + sa * ln
    mx, my = x + ca * ln * 0.45, y + sa * ln * 0.45
    return f"M{f(x)},{f(y)} Q{f(mx + nx)},{f(my + ny)} {f(tx)},{f(ty)} Q{f(mx - nx)},{f(my - ny)} {f(x)},{f(y)} Z"


def _bloom(x: float, y: float, s: float, c: dict, kind: int, line: str, sw: float) -> str:
    """One flower head in fine contour and flat pastel: rosette, star, cup, berry cluster or open daisy."""
    k = kind % 5
    out = []
    if k == 0:
        for i in range(8):
            a = i * 45
            out.append(f'<ellipse cx="{f(x)}" cy="{f(y - s * 0.55)}" rx="{f(s * 0.3)}" ry="{f(s * 0.5)}" transform="rotate({a} {f(x)} {f(y)})" '
                       f'fill="{c["rose"] if i % 2 else c["blush"]}" stroke="{line}" stroke-width="{f(sw)}"/>')
        out.append(f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(s * 0.32)}" fill="{c["honey"]}" stroke="{line}" stroke-width="{f(sw)}"/>')
    elif k == 1:
        for i in range(5):
            a = -math.pi / 2 + i * 2 * math.pi / 5
            out.append(f'<path d="{_leaf(x, y, a, s * 1.1, s * 0.32)}" fill="{c["blush"]}" stroke="{line}" stroke-width="{f(sw)}"/>')
        out.append(f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(s * 0.2)}" fill="{c["honey"]}" stroke="{line}" stroke-width="{f(sw)}"/>')
    elif k == 2:
        out.append(f'<path d="M{f(x - s * 0.7)},{f(y - s * 0.9)} Q{f(x - s * 0.8)},{f(y + s * 0.4)} {f(x)},{f(y + s * 0.45)} Q{f(x + s * 0.8)},{f(y + s * 0.4)} {f(x + s * 0.7)},{f(y - s * 0.9)} '
                   f'Q{f(x + s * 0.35)},{f(y - s * 0.45)} {f(x)},{f(y - s * 1.0)} Q{f(x - s * 0.35)},{f(y - s * 0.45)} {f(x - s * 0.7)},{f(y - s * 0.9)} Z" '
                   f'fill="{c["rose"]}" stroke="{line}" stroke-width="{f(sw)}"/>')
        out.append(f'<path d="M{f(x)},{f(y - s * 1.0)} Q{f(x - s * 0.1)},{f(y - s * 0.2)} {f(x)},{f(y + s * 0.4)}" fill="none" stroke="{line}" stroke-width="{f(sw)}"/>')
    elif k == 3:
        for i in range(7):
            a = i / 7 * 2 * math.pi
            rr = s * (0.42 if i else 0)
            out.append(f'<circle cx="{f(x + math.cos(a) * rr)}" cy="{f(y + math.sin(a) * rr)}" r="{f(s * 0.24)}" fill="{c["sage"] if i % 3 == 0 else c["rose"]}" stroke="{line}" stroke-width="{f(sw)}"/>')
    else:
        for i in range(14):
            a = i * 360 / 14
            out.append(f'<ellipse cx="{f(x)}" cy="{f(y - s * 0.62)}" rx="{f(s * 0.13)}" ry="{f(s * 0.42)}" transform="rotate({f(a)} {f(x)} {f(y)})" '
                       f'fill="{c["ground2"]}" stroke="{line}" stroke-width="{f(sw * 0.8)}"/>')
        out.append(f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(s * 0.26)}" fill="{c["honey"]}" stroke="{line}" stroke-width="{f(sw)}"/>')
    return "".join(out)


def _whiplash(r: random.Random, x0: float, y0: float, height: float, sway: float, curl: float, side: int) -> list[tuple[float, float]]:
    """A stem that rises with a slow S and ends in a tight curl: the whiplash line, as points."""
    pts = []
    phase = r.random() * 0.6
    for i in range(9):
        t = i / 8
        pts.append((x0 + side * sway * math.sin(phase + t * math.pi * 1.25) * (0.35 + 0.65 * t), y0 - height * t))
    cx, cy = pts[-1][0] - side * curl, pts[-1][1]
    for i in range(1, 11):
        t = i / 10
        a = (0 if side > 0 else math.pi) - side * t * math.pi * 1.6
        rr = curl * (1 - t * 0.7)
        pts.append((cx + math.cos(a) * rr, cy - math.sin(a) * rr * side * -1))
    return pts


def _stem_with_leaves(r: random.Random, c: dict, pts: list[tuple[float, float]], s: float, line: str, sw: float, kind: int) -> str:
    out = [f'<path d="{smooth(pts, False)}" fill="none" stroke="{line}" stroke-width="{f(sw * 2.2)}" stroke-linecap="round"/>',
           f'<path d="{smooth(pts, False)}" fill="none" stroke="{c["sage"]}" stroke-width="{f(sw * 1.1)}" stroke-linecap="round"/>']
    for i in range(1, 8, 2):
        (x1, y1), (x2, y2) = pts[i], pts[i + 1]
        a = math.atan2(y2 - y1, x2 - x1)
        for sgn in (-1, 1):
            if r.random() < 0.8:
                out.append(f'<path d="{_leaf(x1, y1, a + sgn * (0.9 + r.random() * 0.3), s * (0.9 + r.random() * 0.4), s * 0.22)}" '
                           f'fill="{c["sage"] if sgn > 0 else c["sage2"]}" stroke="{line}" stroke-width="{f(sw)}"/>')
    hx, hy = pts[8]
    out.append(_bloom(hx, hy, s * 0.8, c, kind, line, sw))
    return "".join(out)


def _mosaic_ring(cx: float, cy: float, r_in: float, r_out: float, c: dict, line: str, sw: float, seed_shift: int = 0) -> str:
    """Byzantine-style tiles: small squares laid in rings between two radii.

    Each ring is four dashed circles, one per colour, so a ring of a hundred tiles costs four elements."""
    out = []
    rings = max(1, int((r_out - r_in) / (r_out * 0.07)))
    cols = [c["honey"], c["ground2"], c["sky"], c["blush"]]
    for k in range(rings):
        rr = r_in + (k + 0.5) * (r_out - r_in) / rings
        tile = (r_out - r_in) / rings * 0.78
        n = max(8, int(2 * math.pi * rr / (tile * 1.18)) // 4 * 4)  # a multiple of four, so the colours close the ring
        dash = 4 * tile * n / (2 * math.pi * rr)  # one tile, in path units where each tile step is 4
        for j, col in enumerate(cols):
            off = -(((j + k + seed_shift) % 4) * 4 + (k % 2) * 2)
            out.append(f'<circle cx="{f(cx)}" cy="{f(cy)}" r="{f(rr)}" fill="none" stroke="{col}" stroke-width="{f(tile)}" '
                       f'pathLength="{n * 4}" stroke-dasharray="{dash:.2f} {16 - dash:.2f}" stroke-dashoffset="{off}"/>')
    out.append(f'<circle cx="{f(cx)}" cy="{f(cy)}" r="{f(r_out)}" fill="none" stroke="{line}" stroke-width="{f(sw)}"/>'
               f'<circle cx="{f(cx)}" cy="{f(cy)}" r="{f(r_in)}" fill="none" stroke="{line}" stroke-width="{f(sw)}"/>')
    return "".join(out)


def _rainbow(cx: float, cy: float, r: float, c: dict, line: str, sw: float, bands: int = 5) -> str:
    """The arch of pastel bands that sits behind the halo, like a rainbow over its top half."""
    cols = [c["blush"], c["honey"], c["sage"], c["sky"], c["lilac"]]
    out = []
    for i in range(bands):
        rr = r * (1 - i * 0.07)
        out.append(f'<path d="M{f(cx - rr)},{f(cy)} A{f(rr)},{f(rr)} 0 0 1 {f(cx + rr)},{f(cy)} Z" fill="{cols[i % len(cols)]}" stroke="{line}" stroke-width="{f(sw * 0.7)}"/>')
    return "".join(out)


def halo(seed: str, c: dict, size: float = 600, variant: int = 0, cls: str = "art art--halo", emblem: bool = True) -> str:
    """A halo: rainbow arch, a ring of mosaic tiles, a plain disc; a flower emblem in the disc when `emblem`."""
    r = rng("halo", seed, variant)
    s = size
    cx = cy = s / 2
    line, sw = c["line"], s * 0.004
    out = [_rainbow(cx, cy, s * 0.49, c, line, sw)]
    out.append(f'<circle cx="{f(cx)}" cy="{f(cy)}" r="{f(s * 0.36)}" fill="{c["panel"]}" stroke="{line}" stroke-width="{f(sw)}"/>')
    out.append(_mosaic_ring(cx, cy, s * 0.29, s * 0.355, c, line, sw, variant))
    out.append(f'<circle cx="{f(cx)}" cy="{f(cy)}" r="{f(s * 0.29)}" fill="{c["ground2"]}"/>')
    if emblem:
        stem = [(cx, cy + s * 0.27), (cx + (r.random() - 0.5) * s * 0.06, cy + s * 0.1), (cx, cy - s * 0.04)]
        out.append(f'<path d="{smooth(stem, False)}" fill="none" stroke="{line}" stroke-width="{f(sw * 2)}"/>')
        for sgn in (-1, 1):
            out.append(f'<path d="{_leaf(cx, cy + s * 0.16, -math.pi / 2 + sgn * 0.85, s * 0.15, s * 0.04)}" fill="{c["sage"]}" stroke="{line}" stroke-width="{f(sw)}"/>')
            out.append(f'<path d="{_leaf(cx, cy + s * 0.06, -math.pi / 2 + sgn * 1.15, s * 0.11, s * 0.03)}" fill="{c["sage2"]}" stroke="{line}" stroke-width="{f(sw)}"/>')
        out.append(_bloom(cx, cy - s * 0.06, s * 0.1, c, variant, line, sw))
    return svg(s, s, "".join(out), "", cls, fit="meet")


def mucha_panel(seed: str, c: dict, w: float = 500, h: float = 1300, variant: int = 0, cls: str = "art art--panel") -> str:
    """A tall decorative panel with an arched top: a halo high up, whiplash stems climbing to it, a band at the foot."""
    r = rng("mucha-panel", seed, variant)
    line, sw = c["line"], w * 0.004
    rad = w / 2
    arch = f"M0,{f(h)} L0,{f(rad)} A{f(rad)},{f(rad)} 0 0 1 {f(w)},{f(rad)} L{f(w)},{f(h)} Z"
    p = uid("mpanel", seed, variant, w, h)
    out = [f'<path d="{arch}" fill="{c["panel"]}"/>']
    hx, hy, hr = w / 2, rad * 1.05, w * 0.42
    out.append(_rainbow(hx, hy, hr * 1.12, c, line, sw))
    out.append(f'<circle cx="{f(hx)}" cy="{f(hy)}" r="{f(hr * 0.82)}" fill="{c["panel"]}" stroke="{line}" stroke-width="{f(sw)}"/>')
    out.append(_mosaic_ring(hx, hy, hr * 0.62, hr * 0.8, c, line, sw, variant))
    out.append(f'<circle cx="{f(hx)}" cy="{f(hy)}" r="{f(hr * 0.62)}" fill="{c["ground2"]}"/>')
    out.append(_bloom(hx, hy, hr * 0.3, c, variant + 2, line, sw * 1.2))
    s = w * 0.07
    for k, side in enumerate((-1, 1)):
        x0 = w / 2 + side * w * (0.18 + r.random() * 0.06)
        pts = _whiplash(r, x0, h * 0.9, h * (0.5 + r.random() * 0.06), w * 0.16, w * 0.06, side)  # tall enough to reach the halo
        out.append(_stem_with_leaves(r, c, pts, s, line, sw, variant + k))
    for k in range(3):
        x0 = w * (0.3 + k * 0.2)
        pts = _whiplash(r, x0, h * 0.9, h * (0.16 + r.random() * 0.1), w * 0.06, w * 0.035, 1 if k % 2 else -1)
        out.append(_stem_with_leaves(r, c, pts, s * 0.75, line, sw, variant + k + 1))
    out.append(f'<rect x="{f(w * 0.06)}" y="{f(h * 0.9)}" width="{f(w * 0.88)}" height="{f(h * 0.06)}" fill="{c["ground2"]}" stroke="{line}" stroke-width="{f(sw)}"/>')
    out.append(f'<rect x="{f(w * 0.06)}" y="{f(h * 0.905)}" width="{f(w * 0.88)}" height="{f(h * 0.004)}" fill="{line}" opacity=".5"/>')
    inner = f"M{f(w * 0.035)},{f(h * 0.985)} L{f(w * 0.035)},{f(rad)} A{f(rad - w * 0.035)},{f(rad - w * 0.035)} 0 0 1 {f(w * 0.965)},{f(rad)} L{f(w * 0.965)},{f(h * 0.985)} Z"
    out.append(f'<path d="{inner}" fill="none" stroke="{line}" stroke-width="{f(sw * 1.4)}"/>')
    out.append(f'<path d="{arch}" fill="none" stroke="{line}" stroke-width="{f(sw * 2.5)}"/>')
    # anchored at the top, so the arch is never cropped when the panel is shorter or wider than drawn
    return svg(w, h, f'<g clip-path="url(#{p}c)">' + "".join(out) + "</g>", f'<clipPath id="{p}c"><path d="{arch}"/></clipPath>', cls, fit="xMidYMin slice")


def sprig(seed: str, c: dict, w: float = 180, h: float = 40) -> str:
    """A small ornament for a heading: two rules running into a flower with a leaf on each side."""
    r = rng("sprig", seed)
    line, sw = c["line"], 1.1
    cx, cy = w / 2, h / 2
    body = (f'<path d="M4,{f(cy)} L{f(cx - h * 0.9)},{f(cy)} M{f(cx + h * 0.9)},{f(cy)} L{f(w - 4)},{f(cy)}" fill="none" stroke="{line}" stroke-width="{f(sw)}"/>'
            f'<path d="{_leaf(cx - h * 0.18, cy, math.pi + 0.35, h * 0.6, h * 0.15)}" fill="{c["sage"]}" stroke="{line}" stroke-width="{f(sw)}"/>'
            f'<path d="{_leaf(cx + h * 0.18, cy, -0.35, h * 0.6, h * 0.15)}" fill="{c["sage"]}" stroke="{line}" stroke-width="{f(sw)}"/>'
            + _bloom(cx, cy, h * 0.24, c, int(r.random() * 5), line, sw))
    return svg(w, h, body, "", "art art--sprig", fit="meet")


def mucha_frieze(seed: str, c: dict, w: float = 1600, h: float = 110, cls: str = "art art--frieze") -> str:
    """A horizontal band: one stem running in slow waves between two rules, leaves and flowers at the crests."""
    r = rng("frieze", seed, w, h)
    line, sw = c["line"], h * 0.012
    period = h * 2.4
    n = int(w / period) + 2
    pts = [(i * period / 4 - period, h / 2 + math.sin(i * math.pi / 2) * h * 0.22) for i in range(n * 4 + 1)]
    out = [f'<rect width="{f(w)}" height="{f(h)}" fill="{c["ground2"]}"/>',
           f'<rect y="{f(h * 0.06)}" width="{f(w)}" height="{f(sw * 1.5)}" fill="{line}"/>',
           f'<rect y="{f(h * 0.94 - sw * 1.5)}" width="{f(w)}" height="{f(sw * 1.5)}" fill="{line}"/>',
           f'<path d="{smooth(pts, False)}" fill="none" stroke="{line}" stroke-width="{f(sw * 2.2)}"/>',
           f'<path d="{smooth(pts, False)}" fill="none" stroke="{c["sage"]}" stroke-width="{f(sw)}"/>']
    for i in range(1, len(pts) - 1, 2):
        x, y = pts[i]
        up = y < h / 2
        for sgn in (-1, 1):
            out.append(f'<path d="{_leaf(x, y, (math.pi / 2 if up else -math.pi / 2) + sgn * 0.7, h * 0.24, h * 0.06)}" fill="{c["sage2"]}" stroke="{line}" stroke-width="{f(sw * 0.8)}"/>')
        out.append(_bloom(x, y + (-h * 0.02 if up else h * 0.02), h * 0.13, c, (i // 2 + int(r.random() * 3)) % 5, line, sw * 0.8))
    return svg(w, h, "".join(out), "", cls, fit="slice")


# ------------------------------------------------------------------ piet mondrian

def _subdivide(r: random.Random, x: float, y: float, w: float, h: float, depth: int, out: list, min_size: float) -> None:
    """Split a rectangle by one horizontal or vertical line at an unequal place, a few times over."""
    if depth <= 0 or (w < min_size * 2 and h < min_size * 2) or (depth < 3 and r.random() < 0.25):
        out.append((x, y, w, h))
        return
    vertical = w > h * (0.8 + r.random() * 0.4)
    t = r.choice((0.22, 0.3, 0.38, 0.62, 0.7, 0.78)) + (r.random() - 0.5) * 0.06
    if vertical and w >= min_size * 2:
        a = max(min_size, min(w - min_size, w * t))
        _subdivide(r, x, y, a, h, depth - 1, out, min_size)
        _subdivide(r, x + a, y, w - a, h, depth - 1, out, min_size)
    elif h >= min_size * 2:
        a = max(min_size, min(h - min_size, h * t))
        _subdivide(r, x, y, w, a, depth - 1, out, min_size)
        _subdivide(r, x, y + a, w, h - a, depth - 1, out, min_size)
    else:
        out.append((x, y, w, h))


def plane_colours(r: random.Random, cells: list, c: dict, colours: int = 2) -> list[str]:
    """Most planes white, a few grey, one to three primary: never two primaries of the same colour side by side."""
    fills = [c["white"]] * len(cells)
    order = sorted(range(len(cells)), key=lambda i: -cells[i][2] * cells[i][3])
    big = order[0] if order else None
    prim = [c["red"], c["blue"], c["yellow"]]
    r.shuffle(prim)
    picks = [i for i in order[1:] if r.random() < 0.7][:colours] or order[1:2]
    for k, i in enumerate(picks):
        fills[i] = prim[k % 3]
    for i in order[1:]:
        if fills[i] == c["white"] and r.random() < 0.18:
            fills[i] = c["grey"]
    if big is not None and r.random() < 0.15 and colours > 1:
        fills[big] = prim[2]
    return fills


def composition(seed: str, c: dict, w: float = 600, h: float = 600, depth: int = 4, colours: int = 2,
                cls: str = "art art--comp", lines: str | None = None) -> str:
    """A composition of unequal planes separated by black (or coloured) lines that run to the edges."""
    r = rng("comp", seed, w, h, depth)
    cells: list = []
    _subdivide(r, 0, 0, w, h, depth, cells, min(w, h) * 0.12)
    fills = plane_colours(r, cells, c, colours)
    t = min(w, h) * 0.035
    lc = lines or c["black"]
    out = [f'<rect width="{f(w)}" height="{f(h)}" fill="{lc}"/>']
    for (x, y, cw, ch), col in zip(cells, fills):
        x0, y0 = x + (t / 2 if x > 0 else 0), y + (t / 2 if y > 0 else 0)
        x1, y1 = x + cw - (t / 2 if x + cw < w - 0.5 else 0), y + ch - (t / 2 if y + ch < h - 0.5 else 0)
        out.append(f'<rect x="{f(x0)}" y="{f(y0)}" width="{f(max(0, x1 - x0))}" height="{f(max(0, y1 - y0))}" fill="{col}"/>')
    return svg(w, h, "".join(out), "", cls, fit="slice")


def boogie(seed: str, c: dict, w: float = 1600, h: float = 520, cls: str = "art art--boogie") -> str:
    """The late manner: coloured lines on white, broken into small blocks of red, blue and grey, with a few larger squares."""
    r = rng("boogie", seed, w, h)
    t = min(w, h) * 0.028
    out = [f'<rect width="{f(w)}" height="{f(h)}" fill="{c["white"]}"/>']
    xs = sorted({round(w * (0.04 + r.random() * 0.92) / t) * t for _ in range(int(w / (h * 0.32)))})
    ys = sorted({round(h * (0.06 + r.random() * 0.88) / t) * t for _ in range(4)})
    for y in ys:
        out.append(f'<rect x="0" y="{f(y)}" width="{f(w)}" height="{f(t)}" fill="{c["yellow"]}"/>')
    for x in xs:
        out.append(f'<rect x="{f(x)}" y="0" width="{f(t)}" height="{f(h)}" fill="{c["yellow"]}"/>')
    accents = [c["red"], c["blue"], c["grey"], c["red"]]
    for y in ys:
        x = r.random() * t * 4
        while x < w:
            if r.random() < 0.45:
                out.append(f'<rect x="{f(x)}" y="{f(y)}" width="{f(t)}" height="{f(t)}" fill="{r.choice(accents)}"/>')
            x += t * (1 + int(r.random() * 4))
    for x in xs:
        y = r.random() * t * 4
        while y < h:
            if r.random() < 0.4:
                out.append(f'<rect x="{f(x)}" y="{f(y)}" width="{f(t)}" height="{f(t)}" fill="{r.choice(accents)}"/>')
            y += t * (1 + int(r.random() * 4))
    for _ in range(3):
        bx, by = r.choice(xs) if xs else w / 2, r.choice(ys) if ys else h / 2
        bs = t * (3 + int(r.random() * 3))
        out.append(f'<rect x="{f(bx - bs / 2)}" y="{f(by - bs / 2)}" width="{f(bs)}" height="{f(bs)}" fill="{r.choice((c["red"], c["blue"]))}"/>'
                   f'<rect x="{f(bx - bs / 5)}" y="{f(by - bs / 5)}" width="{f(bs * 0.4)}" height="{f(bs * 0.4)}" fill="{r.choice((c["yellow"], c["white"], c["grey"]))}"/>')
    return svg(w, h, "".join(out), "", cls, fit="slice")


def lozenge(seed: str, c: dict, size: float = 64, cls: str = "mark") -> str:
    """A square turned 45 degrees with three lines crossing it and two planes of colour."""
    r = rng("lozenge", seed)
    s = size
    h = s / 2
    p = uid("loz", seed, s)
    t = s * 0.06
    a, b, d = s * (0.36 + r.random() * 0.08), s * (0.6 + r.random() * 0.08), s * (0.28 + r.random() * 0.1)
    body = (f'<rect width="{f(s)}" height="{f(s)}" fill="{c["white"]}"/>'
            f'<rect x="0" y="0" width="{f(a)}" height="{f(d)}" fill="{c["red"]}"/>'
            f'<rect x="{f(b)}" y="{f(d)}" width="{f(s - b)}" height="{f(s - d)}" fill="{c["yellow"]}"/>'
            f'<rect x="{f(a - t / 2)}" y="0" width="{f(t)}" height="{f(s)}" fill="{c["black"]}"/>'
            f'<rect x="{f(b - t / 2)}" y="0" width="{f(t)}" height="{f(s)}" fill="{c["black"]}"/>'
            f'<rect x="0" y="{f(d - t / 2)}" width="{f(s)}" height="{f(t)}" fill="{c["black"]}"/>')
    diamond = f"M{f(h)},{f(s * 0.02)} L{f(s * 0.98)},{f(h)} L{f(h)},{f(s * 0.98)} L{f(s * 0.02)},{f(h)} Z"
    return svg(s, s, f'<g clip-path="url(#{p}d)"><g transform="rotate(45 {f(h)} {f(h)}) translate({f(h)} {f(h)}) scale(.72) translate({f(-h)} {f(-h)})">{body}</g></g>'
               f'<path d="{diamond}" fill="none" stroke="{c["black"]}" stroke-width="{f(s * 0.02)}"/>',
               f'<clipPath id="{p}d"><path d="{diamond}"/></clipPath>', cls, fit="meet")


# ------------------------------------------------------------------ william morris

def _morris_motif(r: random.Random, c: dict, T: float, flower: int) -> str:
    """Half of a turnover repeat: an ogee stem, leaves with ribs, a large flower on the axis and buds at the joins."""
    line, sw = c["outline"], T * 0.006
    out = []
    # the back layer: fine scrolling foliage in a tone just off the ground, so no ground is left bare
    back = mix(c["ground"], c["leaf"], 0.36)
    for row in range(4):
        y0 = T * (0.125 + row * 0.25)
        pts = [(T * k * 0.1, y0 + math.sin(k * 1.3 + row * 1.7) * T * 0.045) for k in range(6)]
        out.append(f'<path d="{smooth(pts, False)}" fill="none" stroke="{back}" stroke-width="{f(sw * 1.5)}"/>')
        for k in range(1, 6):
            x, y = pts[k]
            a = -math.pi / 2 + (0.75 if (k + row) % 2 else -0.75) + (r.random() - 0.5) * 0.4
            if (k + row) % 2:
                a += math.pi
            out.append(f'<path d="{_leaf(x, y, a, T * 0.075, T * 0.024)}" fill="{back}"/>')
    # a rosette at the tile's corner: the mirror and the wrap make it whole at every corner
    for j in range(4):
        a = math.pi / 4 + j * math.pi / 2
        out.append(f'<path d="{_leaf(0, 0, a, T * 0.15, T * 0.045)}" fill="{c["leaf2"]}" stroke="{line}" stroke-width="{f(sw)}"/>')
    for j in range(8):
        out.append(f'<ellipse cx="0" cy="{f(-T * 0.045)}" rx="{f(T * 0.022)}" ry="{f(T * 0.04)}" transform="rotate({j * 45})" fill="{c["madder2"]}" stroke="{line}" stroke-width="{f(sw)}"/>')
    out.append(f'<circle r="{f(T * 0.024)}" fill="{c["weld"]}" stroke="{line}" stroke-width="{f(sw)}"/>')
    stem = [(T * 0.5, T), (T * 0.3, T * 0.8), (T * 0.14, T * 0.5), (T * 0.3, T * 0.2), (T * 0.5, 0)]
    d = smooth(stem, False)
    out.append(f'<path d="{d}" fill="none" stroke="{line}" stroke-width="{f(sw * 5)}" stroke-linecap="round"/>'
               f'<path d="{d}" fill="none" stroke="{c["leaf2"]}" stroke-width="{f(sw * 3)}" stroke-linecap="round"/>')
    for t_, ang, ln in ((0.32, -2.3, 0.2), (0.5, 3.0, 0.24), (0.68, 2.3, 0.2), (0.42, -0.5, 0.15), (0.6, 0.45, 0.15)):
        i = int(t_ * (len(stem) - 1))
        (x1, y1), (x2, y2) = stem[i], stem[min(i + 1, len(stem) - 1)]
        u = t_ * (len(stem) - 1) - i
        x, y = x1 + (x2 - x1) * u, y1 + (y2 - y1) * u
        a = ang + (r.random() - 0.5) * 0.3
        L = T * ln * (1.12 + r.random() * 0.2)
        leaf = _leaf(x, y, a, L, L * 0.3)
        tx, ty = x + math.cos(a) * L * 0.92, y + math.sin(a) * L * 0.92
        out.append(f'<path d="{leaf}" fill="{c["leaf"]}" stroke="{line}" stroke-width="{f(sw)}"/>'
                   f'<path d="M{f(x)},{f(y)} L{f(tx)},{f(ty)}" fill="none" stroke="{line}" stroke-width="{f(sw * 0.8)}"/>')
        for k in range(1, 4):
            bx, by = x + (tx - x) * k / 4, y + (ty - y) * k / 4
            for sgn in (-1, 1):
                aa = a + sgn * 0.9
                out.append(f'<path d="M{f(bx)},{f(by)} L{f(bx + math.cos(aa) * L * 0.09)},{f(by + math.sin(aa) * L * 0.09)}" fill="none" stroke="{line}" stroke-width="{f(sw * 0.6)}"/>')
    # the large flower sits on the axis, so the mirror closes it into one symmetrical head
    fx, fy, fs = T * 0.5, T * 0.5, T * 0.16
    for sgn in (-1, 1):  # two leaves sheathe the flower, above and below, and the mirror pairs them
        a = math.pi - 0.75 if sgn > 0 else -math.pi + 0.75  # down-left below the flower, up-left above it
        out.append(f'<path d="{_leaf(fx, fy + sgn * fs * 0.55, a, T * 0.2, T * 0.06)}" fill="{c["leaf2"]}" stroke="{line}" stroke-width="{f(sw)}"/>')
    k = flower % 3
    if k == 0:
        for j in range(3):
            rr = fs * (1 - j * 0.28)
            out.append(f'<path d="M{f(fx)},{f(fy - rr)} C{f(fx - rr * 1.3)},{f(fy - rr * 0.9)} {f(fx - rr * 1.2)},{f(fy + rr * 0.8)} {f(fx)},{f(fy + rr * 0.6)} Z" '
                       f'fill="{(c["madder"], c["madder2"], c["weld"])[j]}" stroke="{line}" stroke-width="{f(sw)}"/>')
    elif k == 1:
        out.append(f'<path d="M{f(fx)},{f(fy + fs * 0.7)} C{f(fx - fs * 1.2)},{f(fy + fs * 0.4)} {f(fx - fs * 1.1)},{f(fy - fs * 0.8)} {f(fx - fs * 0.55)},{f(fy - fs * 1.1)} '
                   f'C{f(fx - fs * 0.4)},{f(fy - fs * 0.5)} {f(fx - fs * 0.15)},{f(fy - fs * 0.6)} {f(fx)},{f(fy - fs * 1.0)} Z" fill="{c["madder"]}" stroke="{line}" stroke-width="{f(sw)}"/>'
                   f'<path d="M{f(fx)},{f(fy + fs * 0.5)} C{f(fx - fs * 0.5)},{f(fy + fs * 0.2)} {f(fx - fs * 0.5)},{f(fy - fs * 0.4)} {f(fx)},{f(fy - fs * 0.6)} Z" fill="{c["weld"]}" stroke="{line}" stroke-width="{f(sw)}"/>')
    else:
        for j in range(5):
            a = math.pi / 2 + j * math.pi / 4
            out.append(f'<ellipse cx="{f(fx + math.cos(a) * fs * 0.62)}" cy="{f(fy - math.sin(a) * fs * 0.62)}" rx="{f(fs * 0.36)}" ry="{f(fs * 0.5)}" '
                       f'transform="rotate({f(90 - math.degrees(a))} {f(fx + math.cos(a) * fs * 0.62)} {f(fy - math.sin(a) * fs * 0.62)})" fill="{c["madder2"]}" stroke="{line}" stroke-width="{f(sw)}"/>')
        out.append(f'<circle cx="{f(fx)}" cy="{f(fy)}" r="{f(fs * 0.36)}" fill="{c["weld"]}" stroke="{line}" stroke-width="{f(sw)}"/>')
    # buds where the stems meet the next repeat, and a scatter of small dots for richness of detail
    for bx, by in ((T * 0.5, 0), (T * 0.5, T)):
        out.append(f'<circle cx="{f(bx - T * 0.02)}" cy="{f(by)}" r="{f(T * 0.035)}" fill="{c["weld"]}" stroke="{line}" stroke-width="{f(sw)}"/>')
    for _ in range(14):
        x, y = T * (0.02 + r.random() * 0.4), T * r.random()
        if abs(x - T * 0.25) < T * 0.12 and abs(y - T * 0.5) < T * 0.3:
            continue
        out.append(f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(T * 0.006)}" fill="{c["outline"]}" opacity=".7"/>')
    return "".join(out)


def morris_pattern(seed: str, c: dict, w: float = 1600, h: float = 900, tile: float = 260, cls: str = "art art--pattern") -> str:
    """An all-over repeat with no empty ground: a turnover (mirrored) tile, wrapped so the pattern runs without seams."""
    r = rng("morris", seed)
    p = uid("morris", seed, w, h, tile)
    T = tile
    half = _morris_motif(r, c, T, int(r.random() * 3))
    motif = f'<g id="{p}h">{half}</g><use href="#{p}h" transform="translate({f(T)} 0) scale(-1 1)"/>'
    wrap = "".join(f'<use href="#{p}m" x="{f(dx * T)}" y="{f(dy * T)}"/>' for dx in (-1, 0, 1) for dy in (-1, 0, 1) if dx or dy)
    pat = (f'<pattern id="{p}p" width="{f(T)}" height="{f(T)}" patternUnits="userSpaceOnUse">'
           f'<rect width="{f(T)}" height="{f(T)}" fill="{c["ground"]}"/><g id="{p}m">{motif}</g>{wrap}</pattern>')
    return svg(w, h, f'<rect width="{f(w)}" height="{f(h)}" fill="url(#{p}p)"/>', pat, cls, fit="slice")


def woodcut_border(c: dict, cell: float = 60) -> str:
    """A 3 x 3 cell border for CSS border-image: dark ground, a pale vine along each edge, a rosette in each corner.

    Each edge cell holds exactly one wave of the vine, so `border-image-repeat: round` joins it without a break."""
    s = cell
    W = s * 3
    ink, pale = c["block"], c["paper"]
    out = [f'<rect width="{f(W)}" height="{f(W)}" fill="{ink}"/>', f'<rect x="{f(s)}" y="{f(s)}" width="{f(s)}" height="{f(s)}" fill="{pale}"/>']

    def vine(x0, y0, horizontal):
        pts = []
        for i in range(13):
            t = i / 12
            off = math.sin(t * 2 * math.pi) * s * 0.18
            pts.append((x0 + t * s, y0 + s / 2 + off) if horizontal else (x0 + s / 2 + off, y0 + t * s))
        d = smooth(pts, False)
        leaves = []
        for t, sgn in ((0.25, -1), (0.75, 1)):
            if horizontal:
                bx, by = x0 + t * s, y0 + s / 2 + math.sin(t * 2 * math.pi) * s * 0.18
                a = -math.pi / 2 * sgn * -1
            else:
                bx, by = x0 + s / 2 + math.sin(t * 2 * math.pi) * s * 0.18, y0 + t * s
                a = 0 if sgn < 0 else math.pi
            leaves.append(f'<path d="{_leaf(bx, by, a, s * 0.34, s * 0.11)}" fill="{pale}"/>')
        return f'<path d="{d}" fill="none" stroke="{pale}" stroke-width="{f(s * 0.065)}"/>' + "".join(leaves)

    out.append(vine(s, 0, True) + vine(s, 2 * s, True) + vine(0, s, False) + vine(2 * s, s, False))
    for cx, cy in ((s / 2, s / 2), (2.5 * s, s / 2), (s / 2, 2.5 * s), (2.5 * s, 2.5 * s)):
        out.append("".join(f'<ellipse cx="{f(cx)}" cy="{f(cy - s * 0.2)}" rx="{f(s * 0.09)}" ry="{f(s * 0.17)}" transform="rotate({k * 60} {f(cx)} {f(cy)})" fill="{pale}"/>'
                           for k in range(6)) + f'<circle cx="{f(cx)}" cy="{f(cy)}" r="{f(s * 0.08)}" fill="{ink}"/>')
    rule = s * 0.04
    out.append(f'<rect x="{f(s * 0.06)}" y="{f(s * 0.06)}" width="{f(W - s * 0.12)}" height="{f(W - s * 0.12)}" fill="none" stroke="{pale}" stroke-width="{f(rule)}"/>'
               f'<rect x="{f(s * 0.94)}" y="{f(s * 0.94)}" width="{f(s * 1.12)}" height="{f(s * 1.12)}" fill="none" stroke="{pale}" stroke-width="{f(rule)}"/>')
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {f(W)} {f(W)}" width="{f(W)}" height="{f(W)}">' + "".join(out) + "</svg>"


def flower_block(seed: str, c: dict, size: float = 240, kind: int = 0, cls: str = "art art--block") -> str:
    """A square woodcut block: one plant drawn symmetrically in pale line and colour on the dark ground."""
    r = rng("flower-block", seed, kind)
    s = size
    line, sw = c["outline"], s * 0.008
    cx = s / 2
    out = [f'<rect width="{f(s)}" height="{f(s)}" fill="{c["ground"]}"/>',
           f'<rect x="{f(s * 0.04)}" y="{f(s * 0.04)}" width="{f(s * 0.92)}" height="{f(s * 0.92)}" fill="none" stroke="{c["paper"]}" stroke-width="{f(sw * 1.6)}"/>']
    stem = [(cx, s * 0.92), (cx + (r.random() - 0.5) * s * 0.04, s * 0.6), (cx, s * 0.36)]
    out.append(f'<path d="{smooth(stem, False)}" fill="none" stroke="{c["leaf2"]}" stroke-width="{f(sw * 2.4)}"/>')
    for y, ln, ang in ((0.78, 0.26, 0.75), (0.6, 0.22, 1.05), (0.46, 0.15, 1.25)):
        for sgn in (-1, 1):
            a = -math.pi / 2 + sgn * ang
            out.append(f'<path d="{_leaf(cx, s * y, a, s * ln, s * ln * 0.3)}" fill="{c["leaf"]}" stroke="{line}" stroke-width="{f(sw)}"/>')
    k = kind % 4
    fx, fy, fs = cx, s * 0.3, s * 0.15
    if k == 0:
        out.append(f'<path d="M{f(fx)},{f(fy + fs)} C{f(fx - fs * 1.4)},{f(fy + fs * 0.6)} {f(fx - fs)},{f(fy - fs)} {f(fx - fs * 0.5)},{f(fy - fs * 1.2)} '
                   f'L{f(fx)},{f(fy - fs * 0.6)} L{f(fx + fs * 0.5)},{f(fy - fs * 1.2)} C{f(fx + fs)},{f(fy - fs)} {f(fx + fs * 1.4)},{f(fy + fs * 0.6)} {f(fx)},{f(fy + fs)} Z" '
                   f'fill="{c["madder"]}" stroke="{line}" stroke-width="{f(sw)}"/>')
    elif k == 1:
        for j in range(8):
            out.append(f'<ellipse cx="{f(fx)}" cy="{f(fy - fs * 0.6)}" rx="{f(fs * 0.32)}" ry="{f(fs * 0.55)}" transform="rotate({j * 45} {f(fx)} {f(fy)})" '
                       f'fill="{c["madder2"] if j % 2 else c["madder"]}" stroke="{line}" stroke-width="{f(sw)}"/>')
        out.append(f'<circle cx="{f(fx)}" cy="{f(fy)}" r="{f(fs * 0.35)}" fill="{c["weld"]}" stroke="{line}" stroke-width="{f(sw)}"/>')
    elif k == 2:
        for j in range(5):
            a = -math.pi / 2 + (j - 2) * 0.42
            out.append(f'<path d="M{f(fx)},{f(fy + fs * 0.4)} Q{f(fx + math.cos(a) * fs * 1.4 - fs * 0.25)},{f(fy + math.sin(a) * fs * 1.4)} {f(fx + math.cos(a) * fs * 1.6)},{f(fy + math.sin(a) * fs * 1.6)}" '
                       f'fill="none" stroke="{c["weld"]}" stroke-width="{f(sw * 3)}" stroke-linecap="round"/>'
                       f'<circle cx="{f(fx + math.cos(a) * fs * 1.6)}" cy="{f(fy + math.sin(a) * fs * 1.6)}" r="{f(fs * 0.14)}" fill="{c["madder"]}"/>')
    else:
        for j in range(9):
            a = j / 9 * 2 * math.pi
            out.append(f'<circle cx="{f(fx + math.cos(a) * fs * 0.6)}" cy="{f(fy + math.sin(a) * fs * 0.6)}" r="{f(fs * 0.32)}" fill="{c["madder"]}" stroke="{line}" stroke-width="{f(sw)}"/>')
        out.append(f'<circle cx="{f(fx)}" cy="{f(fy)}" r="{f(fs * 0.4)}" fill="{c["madder2"]}" stroke="{line}" stroke-width="{f(sw)}"/>')
    return svg(s, s, "".join(out), "", cls, fit="meet")


def woodcut_initial(letter: str, c: dict, font: str, size: float = 160, seed: str = "") -> str:
    """A decorated initial cut as a block: a pale scroll of stems around the letter on the dark ground."""
    r = rng("initial", letter, seed)
    s = size
    out = [f'<rect width="{f(s)}" height="{f(s)}" fill="{c["block"]}"/>',
           f'<rect x="{f(s * 0.05)}" y="{f(s * 0.05)}" width="{f(s * 0.9)}" height="{f(s * 0.9)}" fill="none" stroke="{c["paper"]}" stroke-width="{f(s * 0.012)}"/>']
    for k in range(4):
        cx, cy = s * (0.2 if k % 2 == 0 else 0.8), s * (0.2 if k < 2 else 0.8)
        a0 = r.random() * 6
        out.append(f'<path d="{spiral_path(cx, cy, s * 0.15, 1.6, a0, k % 2 == 0)}" fill="none" stroke="{c["paper"]}" stroke-width="{f(s * 0.014)}" opacity=".85"/>')
        out.append(f'<path d="{_leaf(cx, cy, a0 + 2, s * 0.12, s * 0.035)}" fill="{c["paper"]}" opacity=".85"/>')
    out.append(f'<rect x="{f(s * 0.24)}" y="{f(s * 0.2)}" width="{f(s * 0.52)}" height="{f(s * 0.6)}" fill="{c["block"]}"/>')
    if letter:  # without a letter the block is a ground for a CSS ::first-letter, which keeps the text real
        out.append(f'<text x="{f(s / 2)}" y="{f(s * 0.74)}" text-anchor="middle" font-family="{escape(font)}" font-size="{f(s * 0.62)}" fill="{c["paper"]}">{escape(letter)}</text>')
    return svg(s, s, "".join(out), "", "art art--initial", fit="meet")


# ------------------------------------------------------------------ logos and banners

def logo_mark(master: str, name: str, seed: str, c: dict, fonts: dict, size: float = 64) -> str:
    """A 64-unit mark in the master's own hand. Paths and one letter; the letter uses the page's display face."""
    s = size
    letter = (name.strip()[:1] or "B").upper()
    disp = fonts.get("display", "serif")
    p = uid("mark", master, seed, name)
    if master == "surrealist-dreamscape":
        body = (f'<rect width="{f(s)}" height="{f(s)}" rx="{f(s * 0.12)}" fill="{c["sky_top"]}"/>'
                f'<rect y="{f(s * 0.62)}" width="{f(s)}" height="{f(s * 0.38)}" fill="{c["plain_far"]}"/>'
                f'<path d="M{f(s * 0.3)},{f(s * 0.66)} L{f(s * 0.98)},{f(s * 0.76)} L{f(s * 0.98)},{f(s * 0.8)} L{f(s * 0.3)},{f(s * 0.7)} Z" fill="{c["shadow"]}" opacity=".7"/>'
                f'<circle cx="{f(s * 0.3)}" cy="{f(s * 0.56)}" r="{f(s * 0.1)}" fill="{c["stone"]}"/>'
                f'<circle cx="{f(s * 0.72)}" cy="{f(s * 0.24)}" r="{f(s * 0.07)}" fill="{c["glow"]}"/>'
                f'<circle cx="{f(s * 0.745)}" cy="{f(s * 0.225)}" r="{f(s * 0.062)}" fill="{c["sky_top"]}"/>')
        return svg(s, s, body, "", "mark", fit="meet")
    if master == "gustav-klimt":
        body = (f'<rect width="{f(s)}" height="{f(s)}" fill="url(#{p}g0)"/>'
                + "".join(f'<rect x="{f(s * 0.08 + i * s * 0.1)}" y="{f(s * 0.08)}" width="{f(s * 0.1)}" height="{f(s * 0.1)}" fill="{c["black"] if i % 2 else c["ivory"]}"/>' for i in range(3))
                + f'<path d="{spiral_path(s * 0.56, s * 0.58, s * 0.3, 2.6, 1)}" fill="none" stroke="{c["black"]}" stroke-width="{f(s * 0.05)}" stroke-linecap="round"/>')
        return svg(s, s, body, _gold_defs(p, c), "mark", fit="meet")
    if master == "katsushika-hokusai":
        return seal(letter, c, s, disp).replace('class="art art--seal"', 'class="mark"')
    if master == "henri-de-toulouse-lautrec":
        body = (f'<path d="M{f(s * 0.08)},{f(s * 0.14)} Q{f(s * 0.5)},{f(s * 0.02)} {f(s * 0.92)},{f(s * 0.12)} Q{f(s * 0.98)},{f(s * 0.5)} {f(s * 0.9)},{f(s * 0.88)} '
                f'Q{f(s * 0.5)},{f(s * 0.98)} {f(s * 0.1)},{f(s * 0.9)} Q{f(s * 0.02)},{f(s * 0.5)} {f(s * 0.08)},{f(s * 0.14)} Z" fill="{c["yellow"]}"/>'
                f'<text x="{f(s * 0.5 - 2)}" y="{f(s * 0.74 - 1.5)}" text-anchor="middle" font-family="{escape(disp)}" font-size="{f(s * 0.68)}" fill="{c["vermilion"]}">{escape(letter)}</text>'
                f'<text x="{f(s * 0.5)}" y="{f(s * 0.74)}" text-anchor="middle" font-family="{escape(disp)}" font-size="{f(s * 0.68)}" fill="{c["black"]}">{escape(letter)}</text>')
        return svg(s, s, body, "", "mark", fit="meet")
    if master == "aubrey-beardsley":
        return initial_box(letter, c, disp, s).replace('class="art art--initial"', 'class="mark"')
    if master == "alphonse-mucha":
        cx = s / 2
        line, sw = c["line"], s * 0.02
        body = (_rainbow(cx, cx, s * 0.49, c, line, sw * 0.6, 4)
                + f'<circle cx="{f(cx)}" cy="{f(cx)}" r="{f(s * 0.37)}" fill="{c["panel"]}" stroke="{line}" stroke-width="{f(sw)}"/>'
                + _mosaic_ring(cx, cx, s * 0.27, s * 0.36, c, line, sw * 0.6)
                + f'<circle cx="{f(cx)}" cy="{f(cx)}" r="{f(s * 0.27)}" fill="{c["ground2"]}"/>'
                f'<text x="{f(cx)}" y="{f(s * 0.64)}" text-anchor="middle" font-family="{escape(disp)}" font-size="{f(s * 0.36)}" fill="{c["line"]}">{escape(letter)}</text>')
        return svg(s, s, body, "", "mark", fit="meet")
    if master == "piet-mondrian":
        return lozenge(seed + name, c, s, "mark")
    if master == "william-morris":
        return flower_block(seed + name, c, s, 0, "mark")
    # hilma-af-klint
    ri = s * 0.42
    cx = s / 2
    body = (f'<circle cx="{f(cx)}" cy="{f(cx)}" r="{f(s * 0.48)}" fill="{c["cream"]}" stroke="{c["ink"]}" stroke-width="1"/>'
            f'<path d="M{f(cx)},{f(cx - ri)} A{f(ri)},{f(ri)} 0 0 0 {f(cx)},{f(cx + ri)} Z" fill="{c["yellow"]}"/>'
            f'<path d="M{f(cx)},{f(cx - ri)} A{f(ri)},{f(ri)} 0 0 1 {f(cx)},{f(cx + ri)} Z" fill="{c["blue"]}"/>'
            f'<path d="{spiral_path(cx, cx, ri * 0.85, 2.4, 0.3)}" fill="none" stroke="{c["deep"]}" stroke-width="{f(s * 0.045)}" stroke-linecap="round"/>')
    return svg(s, s, body, "", "mark", fit="meet")


def sized(svg_text: str, w: float, h: float) -> str:
    """Give a generated SVG an explicit size, so it can be nested in another SVG without filling it."""
    return svg_text.replace("<svg ", f'<svg width="{f(w)}" height="{f(h)}" ', 1)


def fit_size(text: str, avail: float, largest: float, em: float = 0.52) -> float:
    """The largest font size, up to `largest`, at which `text` fits `avail` units (estimated by average glyph width)."""
    return min(largest, avail / (max(len(text), 1) * em))


def banner(master: str, name: str, line: str, seed: str, c: dict, fonts: dict, w: float = 1200, h: float = 630) -> str:
    """A share banner (1200x630 by default): the master's scene with the name and one line set in it.

    Text uses the master's web fonts by name, so open the SVG in a browser that has them, or render it to PNG
    from a page that loads them (masterpage.write_brand adds an @import of the font CSS)."""
    disp, text = fonts.get("display", "serif"), fonts.get("text", "serif")
    nm, ln = escape(name), escape(line)
    it = ' font-style="italic"' if fonts.get("italic", True) else ""  # never a synthesised slant: only when the face has an italic
    if master == "surrealist-dreamscape":
        scene = dream_scene(seed, c, w, h, 0.64, "art")
        t = (f'<text x="50%" y="{f(h * 0.3)}" text-anchor="middle" font-family="{escape(disp)}" font-size="{f(fit_size(name, w * 0.8, h * 0.15, 0.62))}" fill="{c["paper"]}" letter-spacing="2">{nm}</text>'
             f'<text x="50%" y="{f(h * 0.42)}" text-anchor="middle" font-family="{escape(text)}"{it} font-size="{f(fit_size(line, w * 0.7, h * 0.05, 0.46))}" fill="{c["paper"]}">{ln}</text>')
    elif master == "gustav-klimt":
        scene = gold_field(seed, c, w, h, h / 7)
        bx, bw = w * 0.22, w * 0.56
        t = (f'<rect x="{f(bx)}" y="{f(h * 0.2)}" width="{f(bw)}" height="{f(h * 0.6)}" fill="{c["ground"]}"/>'
             f'<rect x="{f(bx + 8)}" y="{f(h * 0.2 + 8)}" width="{f(bw - 16)}" height="{f(h * 0.6 - 16)}" fill="none" stroke="{c["gold3"]}" stroke-width="1"/>'
             f'<text x="50%" y="{f(h * 0.48)}" text-anchor="middle" font-family="{escape(disp)}" font-size="{f(fit_size(name.upper(), bw * 0.8, h * 0.12, 0.95))}" fill="{c["gold3"]}" letter-spacing="6">{escape(name.upper())}</text>'
             f'<text x="50%" y="{f(h * 0.62)}" text-anchor="middle" font-family="{escape(text)}" font-size="{f(fit_size(line, bw * 0.84, h * 0.04))}" fill="{c["ivory"]}">{ln}</text>')
    elif master == "katsushika-hokusai":
        scene = print_scene(seed, c, w, h, "sea")
        cw = w * 0.42
        t = (f'<rect x="{f(w * 0.05)}" y="{f(h * 0.08)}" width="{f(cw)}" height="{f(h * 0.24)}" fill="{c["paper"]}" stroke="{c["ink"]}" stroke-width="2"/>'
             f'<rect x="{f(w * 0.05 + 7)}" y="{f(h * 0.08 + 7)}" width="{f(cw - 14)}" height="{f(h * 0.24 - 14)}" fill="none" stroke="{c["ink"]}" stroke-width=".8"/>'
             f'<text x="{f(w * 0.05 + cw / 2)}" y="{f(h * 0.2)}" text-anchor="middle" font-family="{escape(disp)}" font-size="{f(fit_size(name, cw * 0.8, h * 0.08, 0.6))}" fill="{c["ink"]}">{nm}</text>'
             f'<text x="{f(w * 0.05 + cw / 2)}" y="{f(h * 0.27)}" text-anchor="middle" font-family="{escape(text)}" font-size="{f(fit_size(line, cw * 0.88, h * 0.032))}" fill="{c["ink"]}">{ln}</text>')
    elif master == "henri-de-toulouse-lautrec":
        scene = poster_scene(seed, c, name[:1].upper(), disp, w, h)
        ls = fit_size(line, w * 0.5, h * 0.042)
        bw = min(w * 0.58, len(line) * ls * 0.52 + w * 0.05)
        t = (f'<text x="{f(w * 0.05)}" y="{f(h * 0.26)}" font-family="{escape(disp)}" font-size="{f(fit_size(name, w * 0.55, h * 0.17, 0.66))}" fill="{c["black"]}" transform="rotate(-4 {f(w * 0.05)} {f(h * 0.26)})">{nm}</text>'
             f'<rect x="{f(w * 0.05)}" y="{f(h * 0.33)}" width="{f(bw)}" height="{f(h * 0.1)}" fill="{c["black"]}" transform="rotate(-.6 {f(w * 0.05)} {f(h * 0.33)})"/>'
             f'<text x="{f(w * 0.075)}" y="{f(h * 0.395)}" font-family="{escape(text)}" font-size="{f(ls)}" fill="{c["paper"]}">{ln}</text>')
    elif master == "aubrey-beardsley":
        scene = ink_plate(seed, c, w, h)
        t = (f'<text x="{f(w * 0.08)}" y="{f(h * 0.36)}" font-family="{escape(disp)}" font-size="{f(fit_size(name, w * 0.4, h * 0.13, 0.7))}" fill="{c["ink"]}">{nm}</text>'
             f'<text x="{f(w * 0.08)}" y="{f(h * 0.45)}" font-family="{escape(text)}"{it} font-size="{f(fit_size(line, w * 0.42, h * 0.042, 0.46))}" fill="{c["ink"]}">{ln}</text>')
    elif master == "alphonse-mucha":
        pw = h * 0.42
        panel_l = sized(mucha_panel(seed, c, 500, 1300, 0), pw, h * 1.08)
        panel_r = sized(mucha_panel(seed, c, 500, 1300, 1), pw, h * 1.08)
        scene = svg(w, h, f'<rect width="{f(w)}" height="{f(h)}" fill="{c["ground"]}"/>', "", "art")
        bx, bw = w * 0.25, w * 0.5
        t = (f'<g transform="translate({f(w * 0.03)} {f(h * 0.04)})">{panel_l}</g><g transform="translate({f(w * 0.97 - pw)} {f(h * 0.04)})">{panel_r}</g>'
             f'<rect x="{f(bx)}" y="{f(h * 0.22)}" width="{f(bw)}" height="{f(h * 0.56)}" rx="{f(h * 0.02)}" fill="{c["panel"]}" stroke="{c["line"]}" stroke-width="2"/>'
             f'<rect x="{f(bx + 9)}" y="{f(h * 0.22 + 9)}" width="{f(bw - 18)}" height="{f(h * 0.56 - 18)}" rx="{f(h * 0.015)}" fill="none" stroke="{c["line"]}" stroke-width="1"/>'
             f'<text x="50%" y="{f(h * 0.47)}" text-anchor="middle" font-family="{escape(disp)}" font-size="{f(fit_size(name, bw * 0.84, h * 0.13, 0.58))}" fill="{c["line"]}">{nm}</text>'
             f'<text x="50%" y="{f(h * 0.62)}" text-anchor="middle" font-family="{escape(text)}"{it} font-size="{f(fit_size(line, bw * 0.86, h * 0.04, 0.46))}" fill="{c["ink"]}">{ln}</text>')
    elif master == "piet-mondrian":
        scene = composition(seed, c, w, h, 4, 3)
        bx, by, bw, bh = w * 0.18, h * 0.24, w * 0.58, h * 0.46
        t = (f'<rect x="{f(bx - 12)}" y="{f(by - 12)}" width="{f(bw + 24)}" height="{f(bh + 24)}" fill="{c["black"]}"/>'
             f'<rect x="{f(bx)}" y="{f(by)}" width="{f(bw)}" height="{f(bh)}" fill="{c["white"]}"/>'
             f'<text x="{f(bx + bw * 0.06)}" y="{f(by + bh * 0.48)}" font-family="{escape(disp)}" font-size="{f(fit_size(name, bw * 0.88, h * 0.1, 0.78))}" fill="{c["black"]}">{nm}</text>'
             f'<text x="{f(bx + bw * 0.06)}" y="{f(by + bh * 0.74)}" font-family="{escape(text)}" font-size="{f(fit_size(line, bw * 0.88, h * 0.038, 0.5))}" fill="{c["black"]}">{ln}</text>')
    elif master == "william-morris":
        scene = morris_pattern(seed, c, w, h, h * 0.42)
        bx, by, bw, bh = w * 0.14, h * 0.18, w * 0.6, h * 0.64
        t = (f'<rect x="{f(bx - 14)}" y="{f(by - 14)}" width="{f(bw + 28)}" height="{f(bh + 28)}" fill="{c["block"]}"/>'
             f'<rect x="{f(bx - 8)}" y="{f(by - 8)}" width="{f(bw + 16)}" height="{f(bh + 16)}" fill="none" stroke="{c["paper"]}" stroke-width="1.5"/>'
             f'<rect x="{f(bx)}" y="{f(by)}" width="{f(bw)}" height="{f(bh)}" fill="{c["paper"]}"/>'
             f'<text x="{f(bx + bw * 0.08)}" y="{f(by + bh * 0.46)}" font-family="{escape(disp)}" font-size="{f(fit_size(name, bw * 0.84, h * 0.12, 0.56))}" fill="{c["red"]}">{nm}</text>'
             f'<text x="{f(bx + bw * 0.08)}" y="{f(by + bh * 0.66)}" font-family="{escape(text)}" font-size="{f(fit_size(line, bw * 0.84, h * 0.036, 0.48))}" fill="{c["ink"]}">{ln}</text>')
    else:
        d = h * 0.78
        disc = sized(temple_disc(seed, c, d, 0), d, d)
        scene = svg(w, h, f'<rect width="{f(w)}" height="{f(h)}" fill="{c["ground"]}"/>'
                    f'<line x1="{f(w / 2)}" y1="0" x2="{f(w / 2)}" y2="{f(h)}" stroke="{c["deep"]}" stroke-opacity=".3"/>', "", "art")
        t = (f'<g transform="translate({f(w / 2 - d / 2)} {f(h * 0.04)})">{disc}</g>'
             f'<rect x="{f(w * 0.26)}" y="{f(h * 0.355)}" width="{f(w * 0.48)}" height="{f(h * 0.15)}" fill="{c["cream"]}" opacity=".95"/>'
             f'<text x="50%" y="{f(h * 0.455)}" text-anchor="middle" font-family="{escape(disp)}" font-size="{f(fit_size(name.upper(), w * 0.42, h * 0.075, 0.9))}" fill="{c["deep"]}" letter-spacing="8">{escape(name.upper())}</text>'
             f'<text x="50%" y="{f(h * 0.93)}" text-anchor="middle" font-family="{escape(text)}" font-size="{f(fit_size(line, w * 0.8, h * 0.036))}" fill="{c["ink"]}">{ln}</text>')
    inner = scene.replace('preserveAspectRatio="xMidYMid slice"', "").replace('preserveAspectRatio="xMidYMax slice"', "")
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {f(w)} {f(h)}" width="{f(w)}" height="{f(h)}" role="img" aria-label="{nm}: {ln}">'
            f'<svg width="{f(w)}" height="{f(h)}"' + inner[4:] + t + "</svg>")
