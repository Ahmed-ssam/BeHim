#!/usr/bin/env python3
"""Draw a style's visual grammar as an original, seeded SVG motif.

Each web-ready style has a grammar: the shapes, arrangements and colour roles its
research describes (Bauhaus primary shapes on a grid, De Stijl rectangles with black
bars, Op Art stripe fields ...). This script turns that grammar plus a seed into a new
picture, so every page gets artwork no other page has, without stock files, network
access or licences. The same style, seed and size always give the same SVG.

Colours are CSS classes, never hex values, so the page's palette tokens colour the
motif: f1-f4 (motif colours), fi (ink), fb (background), fs (surface), and the stroke
classes si (ink), sa (first motif colour), sb (background).

Usage:
    python motifs.py --style bauhaus --seed plinth-3 [--kind hero|band|tile|mark] [--size 800x640]
    python motifs.py --list

Standard library only. No network.
"""

from __future__ import annotations

import argparse
import hashlib
import math
import random
import sys
from typing import Callable

KINDS = {"hero": (800, 640), "band": (1200, 360), "tile": (480, 480), "mark": (64, 64)}


def rng_for(style: str, seed: str, kind: str = "hero") -> random.Random:
    digest = hashlib.sha256(f"{style}|{seed}|{kind}".encode("utf-8")).hexdigest()
    return random.Random(int(digest[:16], 16))


def n(v: float) -> str:
    """Compact number formatting for SVG."""
    s = f"{v:.1f}"
    return s[:-2] if s.endswith(".0") else s


class Canvas:
    def __init__(self, w: int, h: int):
        self.w, self.h = w, h
        self.defs: list[str] = []
        self.els: list[str] = []
        self.i = 0

    def add(self, tag: str, cls: str, animate: bool = True, **attrs) -> None:
        a = "".join(f' {k.rstrip("_").replace("_", "-")}="{v}"' for k, v in attrs.items() if v is not None)
        if animate:
            # A CSS transform animation would replace an SVG transform attribute, so rotated shapes only fade.
            cls = f"{cls} mo{' mo-fade' if attrs.get('transform') else ''}".strip()
            a += f' style="--i:{self.i}"'
            self.i += 1
        self.els.append(f'<{tag} class="{cls}"{a}/>')

    def raw(self, text: str) -> None:
        self.els.append(text)

    def rect(self, x, y, w, h, cls, rx=None, animate=True, transform=None):
        self.add("rect", cls, animate, x=n(x), y=n(y), width=n(max(w, 0)), height=n(max(h, 0)),
                 rx=None if rx is None else n(rx), transform=transform)

    def circle(self, cx, cy, r, cls, animate=True):
        self.add("circle", cls, animate, cx=n(cx), cy=n(cy), r=n(max(r, 0)))

    def path(self, d, cls, animate=True, transform=None, sw=None):
        self.add("path", cls, animate, d=d, transform=transform, stroke_width=None if sw is None else n(sw))

    def poly(self, pts, cls, animate=True, transform=None):
        self.add("polygon", cls, animate, points=" ".join(f"{n(x)},{n(y)}" for x, y in pts), transform=transform)

    def line(self, x1, y1, x2, y2, cls, sw, animate=False):
        self.add("line", cls, animate, x1=n(x1), y1=n(y1), x2=n(x2), y2=n(y2), stroke_width=n(sw))

    def svg(self, style: str, kind: str, aspect: str = "xMidYMid slice") -> str:
        defs = f"<defs>{''.join(self.defs)}</defs>" if self.defs else ""
        return (f'<svg class="motif motif--{style} motif--{kind}" viewBox="0 0 {self.w} {self.h}" '
                f'preserveAspectRatio="{aspect}" aria-hidden="true" focusable="false" '
                f'xmlns="http://www.w3.org/2000/svg">{defs}{"".join(self.els)}</svg>')


def arc_path(cx, cy, r, a0, a1, wedge=True) -> str:
    """Circle segment from angle a0 to a1 (degrees, 0 = east, clockwise)."""
    x0, y0 = cx + r * math.cos(math.radians(a0)), cy + r * math.sin(math.radians(a0))
    x1, y1 = cx + r * math.cos(math.radians(a1)), cy + r * math.sin(math.radians(a1))
    large = 1 if (a1 - a0) % 360 > 180 else 0
    start = f"M{n(cx)},{n(cy)} L{n(x0)},{n(y0)}" if wedge else f"M{n(x0)},{n(y0)}"
    return f"{start} A{n(r)},{n(r)} 0 {large} 1 {n(x1)},{n(y1)}" + (" Z" if wedge else "")


def ridge(r: random.Random, w: float, base: float, amp: float, steps: int = 7) -> list[tuple[float, float]]:
    """A hill line by midpoint displacement, left to right."""
    pts = [(0.0, base + r.uniform(-amp, amp) * 0.5), (w, base + r.uniform(-amp, amp) * 0.5)]
    a = amp
    for _ in range(steps):
        nxt = [pts[0]]
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            nxt.append(((x0 + x1) / 2, (y0 + y1) / 2 + r.uniform(-a, a)))
            nxt.append((x1, y1))
        pts, a = nxt, a * 0.55
    return pts


def smooth(pts: list[tuple[float, float]]) -> str:
    d = f"M{n(pts[0][0])},{n(pts[0][1])}"
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        d += f" Q{n(x0)},{n(y0)} {n((x0 + x1) / 2)},{n((y0 + y1) / 2)}"
    return d + f" L{n(pts[-1][0])},{n(pts[-1][1])}"


# --------------------------------------------------------------------------- grammars

def swiss(c: Canvas, r: random.Random) -> None:
    """Modular grid poster: one large circle on a grid point, flush-left bars, rules."""
    cols, rows = r.choice([(6, 5), (8, 6), (6, 6), (5, 4)])
    cw, ch = c.w / cols, c.h / rows
    if r.random() < 0.6:
        for i in range(1, cols):
            c.line(i * cw, 0, i * cw, c.h, "si grid", 1)
        for j in range(1, rows):
            c.line(0, j * ch, c.w, j * ch, "si grid", 1)
    gx, gy = r.randint(cols // 2, cols - 1), r.randint(1, rows - 2)
    c.circle(gx * cw, gy * ch, r.choice([1.6, 2.0, 2.4]) * min(cw, ch), "f1")
    c0 = r.randint(0, 1)
    top = r.randint(rows // 2, rows - 2)
    bar_h = ch * r.choice([0.16, 0.22, 0.3])
    for k in range(r.randint(3, 5)):
        span = r.randint(2, cols - c0 - (1 if k else 0))
        c.rect(c0 * cw, (top + k * 0.5) * ch, span * cw, bar_h, "fi")
    c.rect(r.randint(0, cols - 1) * cw, r.randint(0, 1) * ch, cw, cw * 0.2 if cw < ch else ch * 0.2, "f2")
    if r.random() < 0.5:
        c.rect((cols - 1) * cw, (rows - 1) * ch, cw, ch, "f2")


def bauhaus(c: Canvas, r: random.Random) -> None:
    """Primary shapes, one per grid cell: discs, halves, quarters, triangles, bars, rings."""
    cols, rows = r.choice([(4, 3), (5, 4), (4, 4), (3, 3), (6, 5)])
    s = min(c.w / cols, c.h / rows)
    ox, oy = (c.w - cols * s) / 2, (c.h - rows * s) / 2
    if ox > 1 or oy > 1:
        c.rect(0, 0, c.w, c.h, "fs", animate=False)
    colours = ["f1", "f2", "f3", "fi", "fb"]
    for j in range(rows):
        for i in range(cols):
            x, y = ox + i * s, oy + j * s
            bg = r.choice(colours)
            fg = r.choice([k for k in colours if k != bg])
            c.rect(x, y, s, s, bg, animate=False)
            kind = r.choice(["disc", "half", "quarter", "tri", "bars", "ring", "half", "quarter"])
            cx, cy = x + s / 2, y + s / 2
            if kind == "disc":
                c.circle(cx, cy, s * 0.42, fg)
            elif kind == "ring":
                c.circle(cx, cy, s * 0.42, fg)
                c.circle(cx, cy, s * 0.2, bg)
            elif kind == "half":
                rot = r.choice([0, 90, 180, 270])
                c.path(arc_path(cx, cy, s / 2, rot, rot + 180), fg)
            elif kind == "quarter":
                corner = r.choice([(x, y, 0), (x + s, y, 90), (x + s, y + s, 180), (x, y + s, 270)])
                c.path(arc_path(corner[0], corner[1], s, corner[2], corner[2] + 90), fg)
            elif kind == "tri":
                pts = r.choice([[(x, y + s), (x + s / 2, y), (x + s, y + s)],
                                [(x, y), (x + s, y), (x, y + s)],
                                [(x + s, y), (x + s, y + s), (x, y + s)]])
                c.poly(pts, fg)
            else:
                for k in range(3):
                    c.rect(x + s * 0.12, y + s * (0.18 + k * 0.25), s * 0.76, s * 0.12, fg)


def de_stijl(c: Canvas, r: random.Random) -> None:
    """Rectangles from recursive horizontal and vertical splits, black bars, a few primaries."""
    rects = [(0.0, 0.0, float(c.w), float(c.h))]
    for _ in range(r.randint(6, 9)):
        rects.sort(key=lambda q: q[2] * q[3], reverse=True)
        x, y, w, h = rects.pop(0)
        t = r.choice([0.25, 0.375, 0.5, 0.625, 0.75])
        if (w > h and r.random() < 0.8) or r.random() < 0.2:
            rects += [(x, y, w * t, h), (x + w * t, y, w * (1 - t), h)]
        else:
            rects += [(x, y, w, h * t), (x, y + h * t, w, h * (1 - t))]
    lw = c.w * 0.016
    fills = ["f1", "f2", "f3", "fi"]
    r.shuffle(rects)
    for k, (x, y, w, h) in enumerate(rects):
        cls = fills[k] if k < r.randint(3, 4) else ("fs" if r.random() < 0.25 else "fb")
        c.add("rect", f"{cls} si", True, x=n(x), y=n(y), width=n(w), height=n(h), stroke_width=n(lw))


def art_deco(c: Canvas, r: random.Random) -> None:
    """A symmetrical sunburst with stepped arches and a fan of rules."""
    cx, cy = c.w / 2, c.h * r.choice([0.92, 1.0, 0.85])
    rays = r.choice([14, 18, 22, 26])
    rad = max(c.w, c.h) * 1.1
    for k in range(rays):
        a0 = 180 + k * 180 / rays
        if k % 2 == 0:
            c.path(arc_path(cx, cy, rad, a0, a0 + 180 / rays), "f2 soft")
    steps = r.randint(3, 5)
    top = c.h * r.uniform(0.18, 0.3)
    for k in range(steps):
        rr = (cy - top) * (1 - k / (steps + 0.6))
        c.path(arc_path(cx, cy, rr, 180, 360, wedge=False) + f" L{n(cx + rr)},{n(cy)}",
               "sa nofill", sw=c.w * 0.006)
    c.circle(cx, cy, (cy - top) * 0.32, "f1")
    for side in (-1, 1):
        x = cx + side * c.w * 0.36
        for k in range(r.randint(3, 4)):
            ww = c.w * (0.1 - k * 0.02)
            hh = c.h * (0.18 + k * 0.12)
            c.rect(x - ww / 2, c.h - hh, ww, hh, "f1 soft" if k % 2 else "f3")


def art_nouveau(c: Canvas, r: random.Random) -> None:
    """Whiplash tendrils rising from the foot, with leaves and buds, inside an arched frame."""
    m = c.w * 0.06
    c.path(f"M{n(m)},{n(c.h)} L{n(m)},{n(c.h * 0.35)} Q{n(m)},{n(m)} {n(c.w / 2)},{n(m)} "
           f"Q{n(c.w - m)},{n(m)} {n(c.w - m)},{n(c.h * 0.35)} L{n(c.w - m)},{n(c.h)}",
           "sa nofill", sw=c.w * 0.006, animate=False)
    for t in range(r.randint(3, 5)):
        x0 = c.w * r.uniform(0.15, 0.85)
        pts = [(x0, c.h)]
        x, y = x0, c.h
        for _ in range(3):
            x += r.uniform(-c.w * 0.22, c.w * 0.22)
            y -= c.h * r.uniform(0.18, 0.3)
            pts.append((min(max(x, m * 2), c.w - m * 2), max(y, m * 2.5)))
        d = f"M{n(pts[0][0])},{n(pts[0][1])}"
        for (xa, ya), (xb, yb) in zip(pts, pts[1:]):
            bend = r.uniform(0.3, 0.6) * (1 if r.random() < 0.5 else -1) * c.w * 0.25
            d += f" C{n(xa + bend)},{n(ya - (ya - yb) * 0.3)} {n(xb - bend)},{n(yb + (ya - yb) * 0.3)} {n(xb)},{n(yb)}"
        c.path(d, "si nofill stem", sw=c.w * 0.007)
        for (xa, ya) in pts[1:-1]:
            ang = r.uniform(-60, 60)
            lw, lh = c.w * 0.07, c.w * 0.025
            c.path(f"M{n(xa)},{n(ya)} q{n(lw / 2)},{n(-lh)} {n(lw)},0 q{n(-lw / 2)},{n(lh)} {n(-lw)},0 Z",
                   "f2 si", transform=f"rotate({n(ang)} {n(xa)} {n(ya)})", sw=1.5)
        bx, by = pts[-1]
        c.circle(bx, by, c.w * r.uniform(0.022, 0.04), "f1 si")


def memphis(c: Canvas, r: random.Random) -> None:
    """Scattered squiggles, triangles, rings, dot grids and confetti in loud flat colour."""
    placed: list[tuple[float, float, float]] = []
    unit = min(c.w, c.h)
    for _ in range(200):
        if len(placed) >= r.randint(14, 20):
            break
        s = unit * r.uniform(0.07, 0.16)
        x, y = r.uniform(s, c.w - s), r.uniform(s, c.h - s)
        if any(math.hypot(x - a, y - b) < (s + q) * 0.9 for a, b, q in placed):
            continue
        placed.append((x, y, s))
        col = r.choice(["f1", "f2", "f3", "f4"])
        kind = r.choice(["squiggle", "tri", "ring", "dots", "zig", "half", "bar", "squiggle"])
        rot = n(r.uniform(-40, 40))
        tf = f"rotate({rot} {n(x)} {n(y)})"
        if kind == "squiggle":
            d = f"M{n(x - s)},{n(y)}" + "".join(f" q{n(s / 4)},{n(-s / 2.5 if k % 2 == 0 else s / 2.5)} {n(s / 2)},0" for k in range(4))
            c.path(d, "si nofill round", transform=tf, sw=unit * 0.014)
        elif kind == "tri":
            c.poly([(x - s, y + s * 0.7), (x, y - s * 0.8), (x + s, y + s * 0.7)], f"{col} si", transform=tf)
        elif kind == "ring":
            c.add("circle", f"sa nofill", True, cx=n(x), cy=n(y), r=n(s * 0.7), stroke_width=n(unit * 0.02))
        elif kind == "dots":
            for a in range(3):
                for b in range(3):
                    c.circle(x - s * 0.6 + a * s * 0.6, y - s * 0.6 + b * s * 0.6, unit * 0.009, "fi")
        elif kind == "zig":
            d = f"M{n(x - s)},{n(y)}" + "".join(f" l{n(s / 3)},{n(-s / 3 if k % 2 == 0 else s / 3)}" for k in range(6))
            c.path(d, f"sa nofill", transform=tf, sw=unit * 0.016)
        elif kind == "half":
            c.path(arc_path(x, y, s * 0.8, 180, 360), f"{col}", transform=tf)
        else:
            c.rect(x - s, y - s * 0.18, s * 2, s * 0.36, f"{col} si", transform=tf)


def constructivism(c: Canvas, r: random.Random) -> None:
    """A diagonal build: heavy bars on one slant, a red disc, a wedge and a long thin line."""
    ang = r.uniform(-30, -14)
    cx, cy = c.w * r.uniform(0.55, 0.72), c.h * r.uniform(0.32, 0.5)
    c.circle(cx, cy, min(c.w, c.h) * r.uniform(0.2, 0.3), "f1")
    for k in range(r.randint(2, 4)):
        length = c.w * r.uniform(0.5, 0.95)
        th = c.h * r.uniform(0.04, 0.1)
        x = c.w * r.uniform(-0.1, 0.3)
        y = c.h * (0.45 + k * 0.14)
        c.rect(x, y, length, th, "fi" if k != 1 else "f2", transform=f"rotate({n(ang)} {n(x)} {n(y)})")
    c.line(0, c.h * r.uniform(0.75, 0.95), c.w, c.h * r.uniform(0.05, 0.25), "si", c.w * 0.004)
    wx, wy = c.w * r.uniform(0.1, 0.3), c.h * r.uniform(0.1, 0.3)
    c.poly([(wx, wy), (wx + c.w * 0.28, wy + c.h * 0.07), (wx + c.w * 0.05, wy + c.h * 0.2)], "f1")
    c.rect(c.w * 0.82, c.h * 0.78, c.w * 0.1, c.w * 0.1, "fi")


def neobrutalism(c: Canvas, r: random.Random) -> None:
    """Stickers: chunky shapes with thick ink outlines and hard offset shadows."""
    unit = min(c.w, c.h)
    off = unit * 0.022
    sw = unit * 0.008
    spots = [(0.28, 0.3), (0.7, 0.26), (0.35, 0.72), (0.72, 0.68), (0.52, 0.5)]
    r.shuffle(spots)
    for k, (fx, fy) in enumerate(spots[: r.randint(4, 5)]):
        x, y = c.w * fx, c.h * fy
        col = ["f1", "f2", "f3", "f4"][k % 4]
        rot = n(r.uniform(-9, 9))
        kind = r.choice(["card", "star", "disc", "arrow", "card"])
        tf = f"rotate({rot} {n(x)} {n(y)})"
        if kind == "card":
            w, h = unit * r.uniform(0.3, 0.42), unit * r.uniform(0.18, 0.26)
            c.rect(x - w / 2 + off, y - h / 2 + off, w, h, "fi", rx=unit * 0.02, transform=tf)
            c.add("rect", f"{col} si", True, x=n(x - w / 2), y=n(y - h / 2), width=n(w), height=n(h),
                  rx=n(unit * 0.02), transform=tf, stroke_width=n(sw))
        elif kind == "star":
            pts = []
            spikes = r.choice([5, 6, 8])
            for i in range(spikes * 2):
                rad = unit * (0.15 if i % 2 == 0 else 0.07)
                a = math.pi * i / spikes - math.pi / 2
                pts.append((x + rad * math.cos(a), y + rad * math.sin(a)))
            c.poly([(px + off, py + off) for px, py in pts], "fi", transform=tf)
            c.add("polygon", f"{col} si", True, points=" ".join(f"{n(px)},{n(py)}" for px, py in pts),
                  transform=tf, stroke_width=n(sw))
        elif kind == "disc":
            c.circle(x + off, y + off, unit * 0.12, "fi")
            c.add("circle", f"{col} si", True, cx=n(x), cy=n(y), r=n(unit * 0.12), stroke_width=n(sw))
        else:
            a = unit * 0.16
            pts = [(x - a, y - a * 0.25), (x + a * 0.2, y - a * 0.25), (x + a * 0.2, y - a * 0.6),
                   (x + a, y), (x + a * 0.2, y + a * 0.6), (x + a * 0.2, y + a * 0.25), (x - a, y + a * 0.25)]
            c.poly([(px + off, py + off) for px, py in pts], "fi", transform=tf)
            c.add("polygon", f"{col} si", True, points=" ".join(f"{n(px)},{n(py)}" for px, py in pts),
                  transform=tf, stroke_width=n(sw))


def minimalism(c: Canvas, r: random.Random) -> None:
    """One form in a lot of space."""
    kind = r.choice(["disc", "field", "line", "disc"])
    phi = 0.618
    if kind == "disc":
        c.circle(c.w * r.choice([phi, 1 - phi]), c.h * r.choice([0.42, 0.5]), min(c.w, c.h) * r.uniform(0.16, 0.26), "f1")
    elif kind == "field":
        c.rect(c.w * phi, 0, c.w * (1 - phi), c.h, "fs", animate=False)
        c.circle(c.w * phi, c.h * phi, min(c.w, c.h) * 0.035, "f1")
    else:
        y = c.h * r.choice([phi, 1 - phi])
        c.line(c.w * 0.12, y, c.w * 0.88, y, "si", max(1.5, c.w * 0.003))
        c.rect(c.w * phi - 8, y - 8, 16, 16, "f1")


def ukiyo_e(c: Canvas, r: random.Random) -> None:
    """Layered hills in flat colour with strong outlines, a disc, and bands of mist."""
    c.rect(0, 0, c.w, c.h, "fs", animate=False)
    c.circle(c.w * r.uniform(0.6, 0.82), c.h * r.uniform(0.18, 0.3), min(c.w, c.h) * r.uniform(0.08, 0.12), "f1 si", animate=True)
    layers = r.randint(3, 4)
    fills = ["f4", "f3", "f2", "fi"]
    for k in range(layers):
        base = c.h * (0.42 + k * 0.15)
        pts = ridge(r, c.w, base, c.h * (0.12 - k * 0.02), steps=5)
        d = smooth(pts) + f" L{n(c.w)},{n(c.h)} L0,{n(c.h)} Z"
        c.add("path", f"{fills[k]} si", True, d=d, stroke_width=n(c.w * 0.004), style=None)
        if k < layers - 1 and r.random() < 0.7:
            my = base + c.h * r.uniform(0.02, 0.06)
            mx = c.w * r.uniform(-0.1, 0.4)
            c.rect(mx, my, c.w * r.uniform(0.4, 0.7), c.h * 0.035, "fb", rx=c.h * 0.0175)


def arts_and_crafts(c: Canvas, r: random.Random) -> None:
    """A repeating botanical tile: a mirrored stem with leaves and a flower, flat and outlined."""
    t = r.choice([160, 200, 240])
    pid = f"ac{r.randint(1000, 9999)}"
    leaf = lambda x, y, a, s: (f'<path class="f2 si" stroke-width="1.5" transform="rotate({n(a)} {n(x)} {n(y)})" '
                               f'd="M{n(x)},{n(y)} q{n(s / 2)},{n(-s / 2.6)} {n(s)},0 q{n(-s / 2)},{n(s / 2.6)} {n(-s)},0 Z"/>')
    parts = [f'<rect class="fs" width="{t}" height="{t}"/>',
             f'<path class="si nofill" stroke-width="2.5" d="M{t / 2},{t} C{t * 0.3},{t * 0.7} {t * 0.7},{t * 0.4} {t / 2},{t * 0.22}"/>']
    for k, (fy, a) in enumerate([(0.8, -35), (0.62, 30), (0.46, -25)]):
        x = t / 2 + (t * 0.04 if k % 2 else -t * 0.04)
        parts.append(leaf(x, t * fy, a + 180, t * 0.3))
        parts.append(leaf(x, t * fy, -a, t * 0.3))
    petals = r.choice([5, 6, 8])
    for i in range(petals):
        a = 360 * i / petals
        parts.append(f'<ellipse class="f1 si" stroke-width="1.5" cx="{n(t / 2)}" cy="{n(t * 0.22 - t * 0.07)}" '
                     f'rx="{n(t * 0.035)}" ry="{n(t * 0.07)}" transform="rotate({n(a)} {n(t / 2)} {n(t * 0.22)})"/>')
    parts.append(f'<circle class="f3 si" stroke-width="1.5" cx="{n(t / 2)}" cy="{n(t * 0.22)}" r="{n(t * 0.035)}"/>')
    for (x, y) in [(0, 0), (t, 0), (0, t), (t, t)]:
        parts.append(f'<circle class="f1" cx="{x}" cy="{y}" r="{n(t * 0.05)}"/>')
    c.defs.append(f'<pattern id="{pid}" width="{t}" height="{t}" patternUnits="userSpaceOnUse">{"".join(parts)}</pattern>')
    c.add("rect", "", True, x=0, y=0, width=c.w, height=c.h, fill=f"url(#{pid})")


def op_art(c: Canvas, r: random.Random) -> None:
    """A black-and-white field that seems to swell: warped stripes, offset rings or a bulging check."""
    kind = r.choice(["stripes", "rings", "check"])
    c.rect(0, 0, c.w, c.h, "fb", animate=False)
    cx, cy = c.w * r.uniform(0.35, 0.65), c.h * r.uniform(0.35, 0.65)
    if kind == "stripes":
        count = r.choice([22, 28, 34])
        amp, sig = c.w * r.uniform(0.04, 0.08), min(c.w, c.h) * r.uniform(0.22, 0.32)
        def xs(x0: float, y: float) -> float:
            return x0 + amp * math.exp(-((y - cy) ** 2 + (x0 - cx) ** 2) / (2 * sig * sig)) * (1 if x0 > cx else -1)
        step = c.w / count
        for i in range(0, count, 2):
            left = [(xs(i * step, y), y) for y in range(0, c.h + 1, 16)]
            right = [(xs((i + 1) * step, y), y) for y in range(c.h, -1, -16)]
            c.poly(left + right, "fi", animate=False)
    elif kind == "rings":
        k = r.choice([12, 16, 20])
        big = math.hypot(c.w, c.h)
        for i in range(k, 0, -1):
            f = i / k
            c.circle(cx + (c.w / 2 - cx) * (1 - f) * 0.8, cy + (c.h / 2 - cy) * (1 - f) * 0.8, big * 0.6 * f,
                     "fi" if i % 2 else "fb", animate=False)
    else:
        cells = r.choice([10, 12, 14])
        def warp(u: float) -> float:
            return 0.5 + math.copysign(abs(2 * u - 1) ** 1.6, 2 * u - 1) / 2
        for j in range(cells):
            for i in range(cells):
                if (i + j) % 2:
                    continue
                x0, x1 = warp(i / cells) * c.w, warp((i + 1) / cells) * c.w
                y0, y1 = warp(j / cells) * c.h, warp((j + 1) / cells) * c.h
                c.rect(x0, y0, x1 - x0, y1 - y0, "fi", animate=False)
    c.circle(cx, cy, min(c.w, c.h) * 0.06, "f1")


def pop_art(c: Canvas, r: random.Random) -> None:
    """A halftone field, a spiky burst with a heavy outline, and a dotted disc."""
    c.rect(0, 0, c.w, c.h, "f2", animate=False)
    step = min(c.w, c.h) / r.choice([18, 22, 26])
    ang = r.uniform(0, math.pi)
    for j in range(int(c.h / step) + 2):
        for i in range(int(c.w / step) + 2):
            x = i * step + (step / 2 if j % 2 else 0)
            y = j * step
            t = ((x * math.cos(ang) + y * math.sin(ang)) / (c.w + c.h)) % 1
            rad = step * 0.48 * t
            if rad > 0.8:
                c.circle(x, y, rad, "f1", animate=False)
    bx, by = c.w * r.uniform(0.38, 0.62), c.h * r.uniform(0.4, 0.6)
    spikes = r.randint(12, 18)
    pts = []
    for i in range(spikes * 2):
        rad = min(c.w, c.h) * (r.uniform(0.3, 0.38) if i % 2 == 0 else r.uniform(0.17, 0.22))
        a = math.pi * i / spikes
        pts.append((bx + rad * math.cos(a), by + rad * math.sin(a)))
    c.add("polygon", "f3 si", True, points=" ".join(f"{n(x)},{n(y)}" for x, y in pts), stroke_width=n(min(c.w, c.h) * 0.014))
    c.add("circle", "fb si", True, cx=n(bx), cy=n(by), r=n(min(c.w, c.h) * 0.12), stroke_width=n(min(c.w, c.h) * 0.012))
    for k in range(7):
        a = 2 * math.pi * k / 7
        c.circle(bx + math.cos(a) * min(c.w, c.h) * 0.06, by + math.sin(a) * min(c.w, c.h) * 0.06,
                 min(c.w, c.h) * 0.012, "f1")


GRAMMARS: dict[str, Callable[[Canvas, random.Random], None]] = {
    "swiss-international-style": swiss,
    "bauhaus": bauhaus,
    "de-stijl": de_stijl,
    "art-deco": art_deco,
    "art-nouveau": art_nouveau,
    "memphis-design": memphis,
    "constructivism": constructivism,
    "neobrutalism": neobrutalism,
    "minimalism": minimalism,
    "ukiyo-e": ukiyo_e,
    "arts-and-crafts": arts_and_crafts,
    "op-art": op_art,
    "pop-art": pop_art,
}


def mark(style: str, seed: str) -> str:
    """A small logo mark from the style's grammar: a few shapes, legible at 32px."""
    r = rng_for(style, seed, "mark")
    c = Canvas(64, 64)
    geometric = r.choice(["ring", "half", "quarter", "bars", "split", "diamond"])
    if style in ("art-nouveau", "arts-and-crafts"):
        c.path("M32,58 C14,44 50,30 32,10", "sa nofill round", animate=False, sw=5)
        c.circle(32, 12, 7, "f1", animate=False)
        c.path("M30,40 q10,-8 20,0 q-10,8 -20,0 Z", "f2", animate=False)
    elif style == "ukiyo-e":
        c.circle(42, 20, 11, "f1", animate=False)
        c.path("M2,54 Q18,30 32,42 T62,36 L62,62 L2,62 Z", "f3", animate=False)
    elif style == "de-stijl":
        c.rect(2, 2, 36, 36, "f1", animate=False)
        c.rect(42, 2, 20, 36, "fb", animate=False)
        c.rect(2, 42, 36, 20, "f3", animate=False)
        c.rect(42, 42, 20, 20, "f2", animate=False)
    elif style == "op-art":
        for k, rad in enumerate([30, 24, 18, 12, 6]):
            c.circle(32 + k, 32, rad, "fi" if k % 2 == 0 else "fb", animate=False)
    elif geometric == "ring":
        c.circle(32, 32, 28, "f1", animate=False)
        c.circle(32, 32, 12, "fb", animate=False)
    elif geometric == "half":
        c.path(arc_path(32, 36, 28, 180, 360), "f1", animate=False)
        c.rect(4, 44, 56, 12, "fi", animate=False)
    elif geometric == "quarter":
        c.path(arc_path(4, 60, 56, 270, 360), "f1", animate=False)
        c.circle(48, 16, 10, "fi", animate=False)
    elif geometric == "bars":
        for k in range(3):
            c.rect(4, 8 + k * 18, 56 - k * 14, 12, "fi" if k else "f1", animate=False)
    elif geometric == "split":
        c.rect(4, 4, 28, 56, "f1", animate=False)
        c.circle(46, 32, 14, "fi", animate=False)
    else:
        c.poly([(32, 2), (62, 32), (32, 62), (2, 32)], "f1", animate=False)
        c.rect(24, 24, 16, 16, "fb", animate=False)
    return c.svg(style, "mark", aspect="xMidYMid meet").replace('aria-hidden="true" ', 'aria-hidden="true" width="32" height="32" ')


def draw(style: str, seed: str, kind: str = "hero", size: tuple[int, int] | None = None) -> str:
    if style not in GRAMMARS:
        raise KeyError(f"no motif grammar for '{style}'")
    if kind == "mark":
        return mark(style, seed)
    w, h = size or KINDS[kind]
    c = Canvas(w, h)
    GRAMMARS[style](c, rng_for(style, seed, kind))
    return c.svg(style, kind)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Draw a style's grammar as a seeded SVG motif.")
    ap.add_argument("--style", help="style id (see --list)")
    ap.add_argument("--seed", default="behim", help="any text; the same seed gives the same picture")
    ap.add_argument("--kind", choices=sorted(KINDS), default="hero")
    ap.add_argument("--size", help="WxH in viewBox units, e.g. 1200x400")
    ap.add_argument("--list", action="store_true", help="list the styles that have a grammar")
    a = ap.parse_args(argv)
    if a.list:
        print("\n".join(sorted(GRAMMARS)))
        return 0
    if not a.style:
        ap.error("--style is required (or --list)")
    size = None
    if a.size:
        try:
            w, h = (int(v) for v in a.size.lower().split("x"))
            size = (w, h)
        except ValueError:
            ap.error("--size must look like 1200x400")
    try:
        sys.stdout.write(draw(a.style, a.seed, a.kind, size) + "\n")
    except KeyError as e:
        print(f"error: {e.args[0]}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    from behim_lib import utf8_output  # print UTF-8 on Windows too

    utf8_output()
    sys.exit(main())
