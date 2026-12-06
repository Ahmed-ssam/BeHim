#!/usr/bin/env python3
"""Rebuild a page that was designed as a picture (a mockup) as a real, working website.

Input: the mockup (the whole page as one picture, from mockup_brief.py + your image tool or imagegen.py), its clean
copy (the same picture with the interface removed; optional, otherwise BeHim paints the words out), an optional
phone painting, and layout.json: what each piece of the interface is and where it sits (written by the agent after
looking at the mockup; the format is in kit/MOCKUP.md). The words in layout.json are the page's real
words, never read off the picture: image models misspell.

What it does, all on this machine in headless Chrome or Edge:
1. the art: uses the clean copy if it really matches the mockup outside the interface; otherwise paints the
   interface out of the mockup (push-pull fill, with the painting's own texture mirrored under cards);
2. the fonts: fits free Google Fonts to every line by size and spacing and picks, per role (serif, sans, script,
   mono), the family whose letters overlap the mockup's best;
3. the colours: text, button fills, card borders and glass, sampled from the mockup;
4. the page: real HTML and CSS placed in the picture's own grid, so the words stay where the picture leaves room
   for them at every size; phones get a reflowed layout (and the phone painting, if there is one);
5. calibration: screenshots the page, measures every line's ink against the mockup's, and corrects size, spacing
   and position until they agree (reported in pixels);
6. checks: runs browser_check.py and saves screenshots and a side-by-side board with the mockup.

Usage:
    python mockup.py find  --mockup .behim/in/mockup.png --clean .behim/in/clean.png    # candidate boxes, to write layout.json
    python mockup.py build .behim/in/layout.json --out site/ [--content content.json]

Exit codes: 0 built (and the check passed), 1 built but the check found problems, 2 bad input, 3 browser error.
"""

from __future__ import annotations

import argparse
import base64
import hashlib
import html
import json
import math
import shutil
import subprocess
import sys
import tempfile
import urllib.parse
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import browser_check as bc  # noqa: E402
from behim_lib import InputError  # noqa: E402
from mockup_js import LIB  # noqa: E402

GRID = 1536  # every measurement is made in a 1536-pixel-wide copy of the mockup
FAMILIES = {
    "serif": ["Castoro", "Newsreader", "Libre Caslon Text", "Libre Baskerville", "Gelasio", "Besley", "Playfair Display", "Cormorant Garamond",
              "EB Garamond", "Fraunces", "Lora", "Literata", "Source Serif 4", "Crimson Pro", "Spectral", "PT Serif", "Petrona", "Bodoni Moda",
              "DM Serif Display", "Noto Serif Display", "Instrument Serif", "Gloock", "Young Serif", "Prata", "Marcellus", "Rufina", "Ovo",
              "Gilda Display", "Libre Caslon Display", "Alegreya", "Brygada 1918", "Cardo", "Amiri", "Tinos", "Cinzel", "Abril Fatface"],
    "sans": ["Red Hat Text", "Inter", "Hanken Grotesk", "Instrument Sans", "DM Sans", "Manrope", "Plus Jakarta Sans", "Albert Sans", "Figtree",
             "Outfit", "Jost", "Work Sans", "Public Sans", "Lato", "Source Sans 3", "Nunito Sans", "Mulish", "Montserrat", "Poppins", "Raleway",
             "Kumbh Sans", "Roboto", "Heebo", "Noto Sans", "Open Sans", "IBM Plex Sans", "Schibsted Grotesk", "Onest", "Golos Text", "Urbanist",
             "Sora", "Lexend", "Archivo", "Barlow", "Josefin Sans", "Wix Madefor Text", "Readex Pro", "Signika", "Radio Canada"],
    "script": ["Dancing Script", "Italianno", "Great Vibes", "Allura", "Parisienne", "Alex Brush", "Pinyon Script", "Sacramento", "Satisfy",
               "Yellowtail", "Damion", "Kaushan Script", "Ephesis", "Oooh Baby", "Carattere", "Marck Script", "Petit Formal Script",
               "Mrs Saint Delafield", "Allison", "Corinthia", "Birthstone", "Tangerine", "Rouge Script", "Cookie", "Norican", "Style Script",
               "Courgette", "Pacifico", "Lobster Two", "Meow Script"],
    "mono": ["JetBrains Mono", "IBM Plex Mono", "Space Mono", "DM Mono", "Fira Code", "Source Code Pro", "Roboto Mono", "Martian Mono"],
}
FALLBACK = {"serif": "Georgia, 'Times New Roman', serif", "sans": "system-ui, -apple-system, 'Segoe UI', sans-serif",
            "script": "'Brush Script MT', cursive", "mono": "ui-monospace, Consolas, monospace"}
ICONS = {
    "arrow": '<path d="M3 12h17M13.5 5.5 20 12l-6.5 6.5" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/>',
    "search": '<circle cx="10.5" cy="10.5" r="6.6" fill="none" stroke="currentColor" stroke-width="2.3"/><path d="m15.4 15.4 5.4 5.4" stroke="currentColor" stroke-width="2.6" stroke-linecap="round"/>',
    "menu": '<path d="M4 8h16M4 16h16" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/>',
    "cart": '<path d="M3 4h2.5l2.2 10.5h10.6L20.5 7H6.6" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linejoin="round"/><circle cx="9" cy="19" r="1.4" fill="currentColor"/><circle cx="17" cy="19" r="1.4" fill="currentColor"/>',
    "user": '<circle cx="12" cy="8.5" r="4" fill="none" stroke="currentColor" stroke-width="1.7"/><path d="M4.5 20c1.4-3.6 4.2-5.4 7.5-5.4s6.1 1.8 7.5 5.4" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round"/>',
    "heart": '<path d="M12 20s-7.5-4.4-7.5-10A4.3 4.3 0 0 1 12 7.4 4.3 4.3 0 0 1 19.5 10c0 5.6-7.5 10-7.5 10z" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linejoin="round"/>',
    "play": '<path d="M8 5.5v13l10.5-6.5z" fill="currentColor"/>',
    "close": '<path d="M6 6l12 12M18 6 6 18" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/>',
    "mail": '<rect x="3.5" y="6" width="17" height="12" rx="2" fill="none" stroke="currentColor" stroke-width="1.6"/><path d="m4 7 8 6 8-6" fill="none" stroke="currentColor" stroke-width="1.6"/>',
    "globe": '<circle cx="12" cy="12" r="8.2" fill="none" stroke="currentColor" stroke-width="1.6"/><path d="M3.8 12h16.4M12 3.8c2.4 2.3 3.6 5 3.6 8.2s-1.2 5.9-3.6 8.2c-2.4-2.3-3.6-5-3.6-8.2s1.2-5.9 3.6-8.2z" fill="none" stroke="currentColor" stroke-width="1.4"/>',
    "bag": '<path d="M5.5 8h13l-1 12h-11z" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linejoin="round"/><path d="M9 8V6.5a3 3 0 0 1 6 0V8" fill="none" stroke="currentColor" stroke-width="1.7"/>',
}
ROLES = ("eyebrow", "h1", "lead", "text", "button")


# ----------------------------------------------------------------------------- layout

def _box(v, where: str) -> list[float]:
    if not (isinstance(v, list) and len(v) == 4 and all(isinstance(n, (int, float)) for n in v) and v[2] > v[0] and v[3] > v[1]):
        raise InputError(f"{where}: a box is [x0, y0, x1, y1] in the mockup's pixels, with x1 > x0 and y1 > y0")
    return [float(n) for n in v]


def _text(v, where: str) -> str:
    if not isinstance(v, str) or not v.strip():
        raise InputError(f"{where}: needs its text (the page's real words)")
    return v.strip()


def load_layout(path: Path) -> dict:
    """Read and check layout.json; paths become absolute. Raises InputError with the first problem found."""
    try:
        lay = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as ex:
        raise InputError(f"cannot read {path}: {ex}") from None
    if lay.get("schema") != "behim.layout/1":
        raise InputError(f"{path}: not a BeHim layout (schema must be behim.layout/1)")
    base = path.parent
    for k in ("mockup", "clean", "phone", "content"):
        if lay.get(k):
            p = (base / lay[k]).resolve()
            if not p.is_file():
                raise InputError(f"{path}: {k} file not found: {p}")
            lay[k] = str(p)
    if not lay.get("mockup"):
        raise InputError(f"{path}: needs 'mockup', the picture of the page")
    nav = lay.setdefault("nav", {})
    if nav.get("logo"):
        nav["logo"]["text"] = _text(nav["logo"].get("text"), "nav.logo")
        nav["logo"]["box"] = _box(nav["logo"].get("box"), "nav.logo")
    for i, ln in enumerate(nav.setdefault("links", [])):
        # a link with no box is one the picture left out: BeHim places it in the menu like the others
        ln["text"] = _text(ln.get("text"), f"nav.links[{i}]")
        ln["box"] = _box(ln["box"], f"nav.links[{i}]") if ln.get("box") is not None else None
        ln.setdefault("href", "#")
    for i, it in enumerate(nav.setdefault("right", [])):
        it["box"] = _box(it.get("box"), f"nav.right[{i}]")
        if it.get("kind") == "icon":
            if it.get("icon") not in ICONS:
                raise InputError(f"nav.right[{i}]: icon must be one of {', '.join(sorted(ICONS))}")
        elif it.get("kind") == "button":
            it["text"] = _text(it.get("text"), f"nav.right[{i}]")
            it["text_box"] = _box(it.get("text_box") or it["box"], f"nav.right[{i}].text_box")
        else:
            raise InputError(f"nav.right[{i}]: kind is 'icon' or 'button'")
    hero = lay.setdefault("hero", [])
    if not any(h.get("role") == "h1" for h in hero):
        raise InputError(f"{path}: the hero needs one item with role 'h1'")
    for i, h in enumerate(hero):
        if h.get("role") not in ROLES:
            raise InputError(f"hero[{i}]: role must be one of {', '.join(ROLES)}")
        if h["role"] == "button":
            h["text"], h["box"] = _text(h.get("text"), f"hero[{i}]"), _box(h.get("box"), f"hero[{i}]")
            h["text_box"] = _box(h.get("text_box") or h["box"], f"hero[{i}].text_box")
            if h.get("arrow_box"):
                h["arrow_box"] = _box(h["arrow_box"], f"hero[{i}].arrow_box")
        else:
            if not h.get("lines"):
                raise InputError(f"hero[{i}]: give its lines, each with text and box")
            for j, ln in enumerate(h["lines"]):
                ln["text"], ln["box"] = _text(ln.get("text"), f"hero[{i}].lines[{j}]"), _box(ln.get("box"), f"hero[{i}].lines[{j}]")
    for i, c in enumerate(lay.setdefault("cards", [])):
        c["box"] = _box(c.get("box"), f"cards[{i}]")
        t = c.get("title") or {}
        # a title with no box is one the picture left out: it sits in its card the way the other titles sit in theirs
        c["title"] = {"text": _text(t.get("text"), f"cards[{i}].title"),
                      "box": _box(t["box"], f"cards[{i}].title") if t.get("box") is not None else None}
        for k in ("thumb", "arrow_box"):
            if c.get(k):
                c[k] = _box(c[k], f"cards[{i}].{k}")
        c.setdefault("href", "#")
    # Things the image model drew that the page doesn't use (a garbled extra line, an empty card): painted out of the
    # art and never rebuilt. A box is text (only its letters go); {"box", "shape": true, "radius"} removes the whole shape.
    erase = []
    for i, e in enumerate(lay.get("erase") or []):
        e = e if isinstance(e, dict) else {"box": e}
        erase.append({"box": _box(e.get("box"), f"erase[{i}]"), "shape": bool(e.get("shape")), "radius": float(e.get("radius", 0))})
    lay["erase"] = erase
    return lay


def text_lines(lay: dict) -> list[dict]:
    """Every line of text in the layout with its role, font group and how its ink is found."""
    out = []
    nav = lay["nav"]
    if nav.get("logo"):
        lg = nav["logo"]
        out.append({"id": "logo", "text": lg["text"], "box": lg["box"], "font": lg.get("font", "script"), "italic": bool(lg.get("italic")), "rule": "diff", "band": "nav"})
    for i, ln in enumerate(nav["links"]):
        out.append({"id": f"link{i}", "text": ln["text"], "box": ln["box"], "font": nav.get("font", "sans"), "italic": False, "rule": "diff", "band": "nav",
                    "added": ln["box"] is None})
    for i, it in enumerate(nav["right"]):
        if it["kind"] == "button":
            out.append({"id": f"navbtn{i}", "text": it["text"], "box": it["text_box"], "font": it.get("font", nav.get("font", "sans")), "italic": False, "rule": "median", "band": "nav"})
    for i, h in enumerate(lay["hero"]):
        if h["role"] == "button":
            out.append({"id": f"btn{i}", "text": h["text"], "box": h["text_box"], "font": h.get("font", "sans"), "italic": False, "rule": "median", "band": "hero"})
        else:
            dflt = "serif" if h["role"] == "h1" else "sans"
            for j, ln in enumerate(h["lines"]):
                out.append({"id": f"h{i}l{j}", "text": ln["text"], "box": ln["box"], "font": ln.get("font", h.get("font", dflt)),
                            "italic": bool(ln.get("italic")), "rule": "diff", "band": "hero"})
    for i, c in enumerate(lay["cards"]):
        out.append({"id": f"card{i}", "text": c["title"]["text"], "box": c["title"]["box"], "added": c["title"]["box"] is None,
                    "font": c.get("font", lay.get("card_font", "serif")),
                    "italic": False, "rule": "median", "band": "cards"})
    for ln in out:
        ln.setdefault("added", False)
        if ln["font"] not in FAMILIES:
            raise InputError(f"{ln['id']}: font must be one of {', '.join(FAMILIES)}")
    return out


def ui_rects(lay: dict) -> list[list[float]]:
    """Every interface rectangle (for the clean-copy check)."""
    r = [ln["box"] for ln in text_lines(lay) if ln["box"]]
    r += [it["box"] for it in lay["nav"]["right"]] + [h["box"] for h in lay["hero"] if h["role"] == "button"] + [c["box"] for c in lay["cards"]]
    return r + [e["box"] for e in lay.get("erase", [])]


def scaled(box: list[float], k: float) -> list[float]:
    return [round(v * k, 2) for v in box]


# ----------------------------------------------------------------------------- browser

class Session:
    def __init__(self, root: Path, fonts: bool = True):
        self.root = Path(root)
        exe = bc.find_browser(None)
        if not exe:
            raise bc.CheckError("no Chrome, Edge or Chromium found")
        self.httpd, self.port = bc.serve(self.root)
        self.prof = Path(tempfile.mkdtemp(prefix="behim-mockup-"))
        self.proc, dport = bc.launch(exe, self.prof)
        self.ws = bc.WebSocket(bc.page_ws_url(dport))
        self.ws.sock.settimeout(1800)
        self.dt = bc.DevTools(self.ws, False, bc.FONT_HOSTS if fonts else ())
        for m in ("Page.enable", "Runtime.enable", "Network.enable"):
            self.dt.call(m)
        # the page is rewritten several times a second while calibrating; the local server dates files to the second,
        # so a cached copy would be taken for current
        self.dt.call("Network.setCacheDisabled", {"cacheDisabled": True})
        self.dt.call("Fetch.enable", {"patterns": [{"urlPattern": "*"}]})

    def goto(self, rel: str, w: int, h: int, reduce: bool = True) -> None:
        self.dt.call("Emulation.setDeviceMetricsOverride", {"width": w, "height": h, "deviceScaleFactor": 1, "mobile": w < 600})
        self.dt.call("Emulation.setEmulatedMedia", {"features": [{"name": "prefers-reduced-motion", "value": "reduce" if reduce else "no-preference"}]})
        self.dt.events.clear()
        self.dt.call("Page.navigate", {"url": f"http://127.0.0.1:{self.port}/{rel}"})
        self.dt.wait_event("Page.loadEventFired", timeout=90)

    def js(self, expr: str, timeout: float = 900):
        r = self.dt.call("Runtime.evaluate", {"expression": expr, "awaitPromise": True, "returnByValue": True}, timeout=timeout)
        if "exceptionDetails" in r:
            raise bc.CheckError("in the page: " + json.dumps(r["exceptionDetails"])[:900])
        return r["result"].get("value")

    def call(self, fn: str, *args, timeout: float = 900):
        return self.js(f"BH.{fn}(" + ",".join(json.dumps(a) for a in args) + ")", timeout)

    def shot(self, path: Path, full: bool = False) -> bytes:
        p: dict = {"format": "png"}
        if full:
            m = self.dt.call("Page.getLayoutMetrics")
            size = m.get("cssContentSize", m.get("contentSize"))
            p.update(captureBeyondViewport=True, clip={"x": 0, "y": 0, "width": size["width"], "height": size["height"], "scale": 1})
        data = base64.b64decode(self.dt.call("Page.captureScreenshot", p, timeout=180)["data"])
        Path(path).write_bytes(data)
        return data

    def close(self) -> None:
        try:
            self.ws.close()
        finally:
            self.proc.terminate()
            try:
                self.proc.wait(timeout=15)
            except subprocess.TimeoutExpired:
                self.proc.kill()
            self.httpd.shutdown()
            self.httpd.server_close()
            shutil.rmtree(self.prof, ignore_errors=True)


def save_data_url(url: str, path: Path) -> None:
    path.write_bytes(base64.b64decode(url.split(",", 1)[1]))


# ----------------------------------------------------------------------------- the model

def hexc(rgb) -> str:
    return "#" + "".join(f"{max(0, min(255, int(round(v)))):02x}" for v in rgb[:3])


def lum(rgb) -> float:
    def ch(v):
        v = v / 255
        return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
    return 0.2126 * ch(rgb[0]) + 0.7152 * ch(rgb[1]) + 0.0722 * ch(rgb[2])


def contrast(a: float, b: float) -> float:
    hi, lo = max(a, b), min(a, b)
    return (hi + 0.05) / (lo + 0.05)


def legible(colour: str, bg: list[float], need: float) -> tuple[str, bool]:
    """The sampled text colour, made lighter (light text) or darker (dark text) just enough to read over the art behind
    it, never flipped to the other side and moved at most 70% of the way to white or black, so it keeps its character.
    bg is the art's luminance there (10th, 50th, 90th percentile). Aim: the median contrast reaches need * 1.1 and the
    worst tenth reaches need; failing that, the median alone. Returns (colour, reads): unchanged when it already reads."""
    rgb = _rgb(colour)
    towards, worst_bg = ([255, 255, 255], bg[2]) if lum(rgb) >= bg[1] else ([0, 0, 0], bg[0])
    mix = [[v + (w - v) * step / 20 for v, w in zip(rgb, towards)] for step in range(15)]  # up to 70%
    for rank in (0, 1):
        for c in mix:
            L = lum(c)
            if contrast(L, bg[1]) >= need * 1.1 and (rank == 1 or contrast(L, worst_bg) >= need):
                return (colour if c is mix[0] else hexc(c)), True
    return hexc(mix[-1]), False


CHANNELS = ("#ff0000", "#00ff00", "#0000ff")


def measure_region(t: list[float]) -> list[float]:
    """Where a line is looked for while calibrating: its target with generous room round it."""
    w, h = t[2] - t[0], t[3] - t[1]
    return [t[0] - 0.15 * w - 16, t[1] - 0.6 * h - 12, t[2] + 0.15 * w + 16, t[3] + 0.6 * h + 12]


def _overlap(a, b) -> bool:
    return a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]


def calibration_passes(lines: dict) -> list[dict]:
    """Group the lines into calibration renders, {line id: (channel, region)} each. Within one render, two lines of the
    same colour never share a region, so each line's pixels are its own."""
    passes: list[dict] = []
    for lid, ln in lines.items():
        reg = measure_region(ln["target"])
        for p in passes:
            ch = next((c for c in range(3) if not any(cc == c and _overlap(reg, rr) for cc, rr in p.values())), None)
            if ch is not None:
                p[lid] = (ch, reg)
                break
        else:
            passes.append({lid: (0, reg)})
    return passes


def calibration_model(m: dict, colours: dict) -> dict:
    """A copy of the model for measuring: the given lines in the given colours, every other line invisible; render()
    draws it on black with nothing else."""
    return {**m, "calibrate": True, "lines": {i: {**ln, "colour": colours.get(i, "transparent")} for i, ln in m["lines"].items()}}


def choose_families(fits: dict, lines: list[dict]) -> dict:
    """Per font group, the family with the best mean overlap over that group's lines (italic lines need an italic)."""
    chosen = {}
    for group in sorted({ln["font"] for ln in lines}):
        idx = [i for i, ln in enumerate(lines) if ln["font"] == group]
        best = None
        for fam, per in fits.items():
            if fam not in FAMILIES[group]:
                continue
            vals = [per[i] for i in idx]
            if any(v is None for v in vals) or any(v.get("noItalic") for v in vals):
                continue
            score = sum(v["iou"] for v in vals) / len(vals)
            if not best or score > best[0]:
                best = (score, fam)
        if best:
            chosen[group] = {"family": best[1], "score": round(best[0], 3),
                             "runners_up": [f for s, f in sorted(((sum(fits[f][i]["iou"] for i in idx if fits[f][i]) / len(idx), f)
                                                                  for f in fits if f in FAMILIES[group] and f != best[1]
                                                                  and all(fits[f][i] and not fits[f][i].get("noItalic") for i in idx)), reverse=True)[:3]]}
    return chosen


LS_MIN, LS_MAX = -0.03, 0.12  # letter spacing that still reads, in em; past it the size gives way instead


def readable(line: dict, width: float) -> None:
    """Keep a line's letter spacing where its words still read. When the picture draws a line narrower than the real
    words (a free model's misspelling, or a wider free font), matching its width by spacing alone would close the
    gaps between words: the letters get smaller at the tightest readable spacing instead. `width` is the line's
    width now. Lines that share one size (the menu) only have their spacing held in range."""
    lo, hi = LS_MIN * line["f"], LS_MAX * line["f"]
    if line["ls"] < lo and not line.get("shared"):
        n = max(1, len(line["text"]) - 1)
        s = max(0.6, min(1.0, width / max(1.0, width + (lo - line["ls"]) * n)))
        line["f"] *= s
        line["ls"] = LS_MIN * line["f"]
        line["fit_width"] = True
    else:
        line["ls"] = min(hi, max(lo, line["ls"]))


def place_added(lines: list[dict], left: float, right: float, cards: list[list[float]]) -> list[str]:
    """Targets for the menu links and card titles the picture left out, placed like the ones it shows.

    `lines` are every text line in order; those from the picture already have a target and a colour. When a link is
    added, the whole menu is spaced again, evenly, round the picture's menu centre and between `left` and `right`
    (the logo's right edge and the first item right of the menu). An added card title sits in its card (`cards`,
    the card boxes in order) the way the nearest shown title sits in its own: centred if that one is. Widths are
    estimated from the shown words' letters; calibration then sizes and spaces the words as usual. Each added line
    gets `like`, the shown line whose font fit and colour it takes. Returns notes for the log."""
    notes = []
    links = [ln for ln in lines if ln["id"].startswith("link")]
    if any(ln["added"] for ln in links):
        seen = [ln for ln in links if not ln["added"]]
        if not seen:
            raise InputError("the picture shows no menu link to place the others by: give at least one link's box")
        per = sum(ln["target"][2] - ln["target"][0] for ln in seen) / max(1, sum(len(ln["text"]) for ln in seen))
        tops, bots = sorted(ln["target"][1] for ln in seen), sorted(ln["target"][3] for ln in seen)
        top, bot = tops[len(tops) // 2], bots[len(bots) // 2]
        gaps = sorted(b["target"][0] - a["target"][2] for a, b in zip(links, links[1:]) if not a["added"] and not b["added"])
        gap = gaps[len(gaps) // 2] if gaps else 1.6 * (bot - top)
        widths = [per * len(ln["text"]) for ln in links]
        n = len(links)
        if sum(widths) + gap * (n - 1) > right - left:
            gap = max(0.5 * (bot - top), (right - left - sum(widths)) / max(1, n - 1))
        total = sum(widths) + gap * (n - 1)
        centre = (min(ln["target"][0] for ln in seen) + max(ln["target"][2] for ln in seen)) / 2
        x = max(left, min(centre - total / 2, right - total))
        if total > right - left:
            notes.append("warning: the menu is wider than the room between the logo and the right-hand items")
        for ln, w in zip(links, widths):
            y0, y1 = (top, bot) if ln["added"] else (ln["target"][1], ln["target"][3])
            if ln["added"]:
                ln["like"], ln["colour"] = seen[0]["id"], seen[0]["colour"]
            ln["target"], ln["placed"] = [round(x, 2), y0, round(x + w, 2), y1], True
            x += w + gap
        notes.append("added to the menu (not in the picture): " + ", ".join(ln["text"] for ln in links if ln["added"]) + "; menu spaced again")
    titles = [(i, ln) for i, ln in enumerate(ln for ln in lines if ln["id"].startswith("card"))]
    shown = [(i, ln) for i, ln in titles if not ln["added"]]
    for i, ln in titles:
        if not ln["added"]:
            continue
        if not shown:
            raise InputError("the picture shows no card title to place the others by: give at least one title's box")
        j, sib = min(shown, key=lambda p: abs(p[0] - i))
        sb, cb, nb = sib["target"], cards[j], cards[i]
        w = (sb[2] - sb[0]) / max(1, len(sib["text"])) * len(ln["text"])
        if abs(((sb[0] + sb[2]) / 2 - cb[0]) / max(1.0, cb[2] - cb[0]) - 0.5) < 0.08:
            x0 = (nb[0] + nb[2]) / 2 - w / 2  # centred titles stay centred
        else:
            x0 = nb[0] + (sb[0] - cb[0])  # left-set ones keep their inset
        y0 = nb[1] + (sb[1] - cb[1])
        ln["target"] = [round(x0, 2), round(y0, 2), round(x0 + w, 2), round(y0 + sb[3] - sb[1], 2)]
        ln["like"], ln["colour"] = sib["id"], sib["colour"]
        notes.append(f"added a card title (not in the picture): {ln['text']}")
    return notes


def close_gaps(hero: list[dict], lines: list[dict], erased: list[list[float]]) -> list[str]:
    """Where an erased line sat between two lines of one hero item (a garbled extra line the image model drew), the
    lines above it move down, so the item keeps the picture's own line rhythm without the hole. The lines below stay
    put, so the lead, the button and the cards keep their places. `erased` are the text boxes in `erase`, in the
    same pixels as the targets. Returns notes for the log."""
    by, notes = {ln["id"]: ln for ln in lines}, []
    for i, h in enumerate(hero):
        if h["role"] == "button":
            continue
        ids = [f"h{i}l{j}" for j in range(len(h["lines"]))]
        for j in range(len(ids) - 1, 0, -1):  # from the bottom up, so a line that moves carries the ones above it
            a, b = by[ids[j - 1]]["target"], by[ids[j]]["target"]
            n = sum(1 for e in erased if (a[1] + a[3]) / 2 < (e[1] + e[3]) / 2 < (b[1] + b[3]) / 2
                    and e[0] < max(a[2], b[2]) and e[2] > min(a[0], b[0]))
            if not n:
                continue
            dy = (b[1] - a[1]) * n / (n + 1)  # the n missing lines' share of the picture's pitch
            for lid in ids[:j]:
                t = by[lid]["target"]
                by[lid]["target"] = [t[0], round(t[1] + dy, 2), t[2], round(t[3] + dy, 2)]
            notes.append(f"closed the gap an erased line left in the {h['role']}: moved "
                         + ", ".join(repr(by[lid]["text"]) for lid in ids[:j]) + f" down {dy:.0f}px")
    return notes


def top_band(fill, W: float, H: float, below: float) -> float:
    """Where a solid band the image model painted across the top of the picture (its own menu bar) ends, or 0.
    `fill(box)` gives a box's median colour; `below` is the bottom of the menu's items. The band must be one even
    colour from left to right just under the menu, with a clear edge above the top 30% of the picture."""
    if below <= 0:
        return 0.0

    def far(a, b, limit):
        return sum(abs(x - y) for x, y in zip(a, b)) > limit
    ref = fill([0, below + 2, W, below + 12])
    if far(fill([0, below + 2, W / 2, below + 12]), fill([W / 2, below + 2, W, below + 12]), 36):
        return 0.0  # not one colour across: art behind the menu, not a bar
    y = below + 6
    while y < 0.3 * H:
        if far(fill([0, y, W, y + 10]), ref, 60):
            return float(y + 5)
        y += 4
    return 0.0


def calibrate_step(line: dict, page_bb, target) -> float:
    """Move and resize one line so its ink lands on the mockup's. Returns the largest remaining error in pixels."""
    if not page_bb or not target:
        return 0.0
    pw, ph = page_bb[2] - page_bb[0], page_bb[3] - page_bb[1]
    tw, th = target[2] - target[0], target[3] - target[1]
    err = max(abs(page_bb[i] - target[i]) for i in range(4))
    if line.get("script") or line.get("fit_width"):
        r = tw / max(1.0, pw)  # sized by width: a script, or a line held at the tightest readable spacing
        if abs(r - 1) > 0.006:
            line["f"] *= min(1.25, max(0.8, r))
            if line.get("fit_width"):
                line["ls"] = LS_MIN * line["f"]
    else:
        r = th / max(1.0, ph)
        if abs(r - 1) > 0.012 and not line.get("shared"):
            line["f"] *= min(1.25, max(0.8, r))
            pw *= r
        n = max(1, len(line["text"]) - 1)
        line["ls"] += (tw - pw) / n
        readable(line, tw)
    line["x"] += target[0] - page_bb[0]
    line["y"] += target[1] - page_bb[1]
    return err


# ----------------------------------------------------------------------------- the page

def _union(boxes):
    return [min(b[0] for b in boxes), min(b[1] for b in boxes), max(b[2] for b in boxes), max(b[3] for b in boxes)]


def _num(v) -> str:
    return f"{v:.2f}".rstrip("0").rstrip(".")


def _ln(m: dict, lid: str, ox: float, oy: float, tag: str = "span", extra: str = "", attrs: str = "") -> str:
    ln = m["lines"][lid]
    style = (f"--x:{_num(ln['x'] - ox)};--y:{_num(ln['y'] - oy)};--f:{_num(ln['f'])};--ls:{_num(ln['ls'])};--wt:{ln['wt']};--c:{ln['colour']};"
             f"--ff:var(--{ln['font']})" + (";--st:italic" if ln["italic"] else "") + extra)
    return f'<{tag} class="ln" style="{style}"{attrs}>{html.escape(ln["text"])}</{tag}>'


def _icon(name: str, box, ox, oy, colour: str, cls: str = "ic") -> str:
    x0, y0, x1, y1 = box
    return (f'<svg class="{cls}" style="--x:{_num(x0 - ox)};--y:{_num(y0 - oy)};--w:{_num(x1 - x0)};--h:{_num(y1 - y0)};--c:{colour}" '
            f'viewBox="0 0 24 24" aria-hidden="true">{ICONS[name]}</svg>')


def _group(cls: str, box, inner: str, tag: str = "div", attrs: str = "", style: str = "") -> str:
    x0, y0, x1, y1 = box
    return (f'<{tag} class="g {cls}" style="--gx:{_num(x0)};--gy:{_num(y0)};--gx1:{_num(x1)};--gw:{_num(x1 - x0)};--gh:{_num(y1 - y0)};'
            f'--gcx:{_num((x0 + x1) / 2)}{style}"{attrs}>{inner}</{tag}>')


def _button(m: dict, b: dict, ox: float, oy: float, cls: str) -> str:
    x0, y0, x1, y1 = b["box"]
    inner = _ln(m, b["line"], x0, y0)
    if b.get("arrow"):
        inner += _icon("arrow", b["arrow"]["box"], x0, y0, b["arrow"]["colour"], "ic arrow")
    style = (f"--x:{_num(x0 - ox)};--y:{_num(y0 - oy)};--w:{_num(x1 - x0)};--h:{_num(y1 - y0)};--r:{_num(b['radius'])};"
             f"--fill:{b['fill']};--fill-hi:{b['fill_hi']}")
    return f'<a class="btn {cls}" href="{html.escape(b["href"])}" style="{style}">{inner}</a>'


def render(m: dict, out: Path) -> None:
    """Write index.html and style.css from the model."""
    W, H = m["W"], m["H"]
    nav, parts = m["nav"], []
    # top bar: logo (left), links (pinned to the picture), right-hand tools
    if nav.get("logo"):
        lb = m["lines"]["logo"]["target"]
        box = [lb[0] - 4, lb[1] - 6, lb[2] + 4, lb[3] + 6]
        parts.append(_group("g-top nav-left", box, f'<a class="logo" href="#top" aria-label="{html.escape(m["meta"]["brand"])}, home">'
                            + _ln(m, "logo", box[0], box[1]) + "</a>"))
    if nav["links"]:
        boxes = [m["lines"][l["line"]]["target"] for l in nav["links"]] + [l["underline"] for l in nav["links"] if l.get("underline")]
        box = _union(boxes)
        box = [box[0] - 2, box[1] - 8, box[2] + 2, box[3] + 4]
        items = []
        for l in nav["links"]:
            cur = ' aria-current="page"' if l.get("current") else ""
            ul = ""
            if l.get("underline"):
                u = l["underline"]
                ul = f'<span class="ul" style="--x:{_num(u[0] - box[0])};--y:{_num(u[1] - box[1])};--w:{_num(u[2] - u[0])};--h:{_num(u[3] - u[1])};--c:{l["ucolour"]}"></span>'
            items.append("<li>" + _ln(m, l["line"], box[0], box[1], "a", "", f' href="{html.escape(l["href"])}"{cur}') + ul + "</li>")
        if m["contact_href"]:
            items.append(f'<li class="m-only"><a href="{html.escape(m["contact_href"])}">{html.escape(m["contact_label"])}</a></li>')
        parts.append('<nav aria-label="Main">' + _group("g-top nav-links", box, "".join(items), "ul", ' id="links"') + "</nav>")
    tools = []
    if nav["right"]:
        box = _union([it["box"] for it in nav["right"]])
        for it in nav["right"]:
            if it["kind"] == "icon":
                label = {"search": "Search"}.get(it["icon"], it["icon"].title())
                attrs = ' id="open-search" aria-haspopup="dialog"' if it["icon"] == "search" else ""
                x0, y0, x1, y1 = it["box"]
                tools.append(f'<button class="tool" type="button" aria-label="{label}"{attrs} style="--x:{_num(x0 - box[0])};--y:{_num(y0 - box[1])};'
                             f'--w:{_num(x1 - x0)};--h:{_num(y1 - y0)};--c:{it["colour"]}"><svg viewBox="0 0 24 24" aria-hidden="true">{ICONS[it["icon"]]}</svg></button>')
            else:
                tools.append(_button(m, it, box[0], box[1], "nav-btn"))
    else:
        box = [W - 120, 20, W - 64, 64]
    tools.append('<button class="menu" type="button" id="menu" aria-label="Menu" aria-expanded="false" aria-controls="links">'
                 f'<svg viewBox="0 0 24 24" aria-hidden="true">{ICONS["menu"]}</svg></button>')
    parts.append(_group("g-right nav-right", box, "".join(tools)))
    navhtml = '<header class="nav" id="nav">' + "".join(parts) + "</header>"
    # the words of the hero
    hboxes = []
    for h in m["hero"]:
        hboxes += [m["lines"][l]["target"] for l in h.get("lines", [])] + ([h["box"]] if h["role"] == "button" else [])
    hb = _union(hboxes)
    hb = [hb[0] - 6, hb[1] - 10, hb[2] + 6, hb[3] + 8]
    widest = {}
    for h in m["hero"]:
        if h["role"] != "button":
            t = [m["lines"][l]["target"] for l in h["lines"]]
            widest[h["role"]] = max(widest.get(h["role"], 0), max(b[2] for b in t) - min(b[0] for b in t))
    seq, btns = [], []
    for h in m["hero"]:
        if h["role"] == "button":
            btns.append(_button(m, h, hb[0], hb[1], "cta"))
            continue
        tag = {"h1": "h1", "eyebrow": "p", "lead": "p", "text": "p"}[h["role"]]
        t = [m["lines"][l]["target"] for l in h["lines"]]
        minx = min(b[0] for b in t)
        spans, pitches = [], []
        for k, l in enumerate(h["lines"]):
            ln = m["lines"][l]
            pitch = (m["lines"][h["lines"][k + 1]]["target"][1] - ln["target"][1]) if k + 1 < len(h["lines"]) else ln["f"]
            pitches.append(pitch)
            spans.append(_ln(m, l, hb[0], hb[1], "span", f";--pitch:{_num(pitch)};--indent:{_num(ln['target'][0] - minx)}"))
        # the block's own size and pitch, so its line count reads true on phones (each line is its own block there)
        size = max(m["lines"][l]["f"] for l in h["lines"])
        seq.append(f'<{tag} class="{h["role"]}" style="--pw:{_num(widest[h["role"]] * 1.08)};--hf:{_num(size)};--hp:{_num(sum(pitches) / len(pitches))}">'
                   + " ".join(spans) + f"</{tag}>")
    if btns:
        seq.append('<div class="actions">' + "".join(btns) + "</div>")
    intro = _group("g-img intro", hb, "".join(seq), "div", ' id="main"')
    # cards
    cards = ""
    if m["cards"]:
        cb = _union([c["box"] for c in m["cards"]])
        items = []
        for i, c in enumerate(m["cards"]):
            x0, y0, x1, y1 = c["box"]
            inner = ""
            if c.get("thumb"):
                t = c["thumb"]["box"]
                inner += (f'<img class="thumb" src="{c["thumb"]["file"]}" alt="" style="--x:{_num(t[0] - x0)};--y:{_num(t[1] - y0)};'
                          f'--w:{_num(t[2] - t[0])};--h:{_num(t[3] - t[1])}" width="{round(t[2] - t[0])}" height="{round(t[3] - t[1])}">')
            inner += _ln(m, c["line"], x0, y0)
            if c.get("arrow"):
                inner += _icon("arrow", c["arrow"]["box"], x0, y0, c["arrow"]["colour"], "ic arrow")
            top, bot = c["tint"]
            style = (f"--x:{_num(x0 - cb[0])};--y:{_num(y0 - cb[1])};--w:{_num(x1 - x0)};--h:{_num(y1 - y0)};--r:{_num(c['radius'])};"
                     f"--line:{c['border']};--t1:{top};--t2:{bot}")
            items.append(f'<li><a class="card" href="{html.escape(c["href"])}" style="{style}">{inner}</a></li>')
        cards = _group("g-bottom cards", cb, "".join(items), "ul", "", f";--gb:{_num(H - cb[3])}")
    hero = (f'<section class="hero" id="top"><picture>' + (f'<source media="(max-aspect-ratio: 28/25)" srcset="{m["phone_img"]}">' if m.get("phone_img") else "")
            + f'<img class="hero-art" src="{m["hero_img"]}" width="{m["img_w"]}" height="{m["img_h"]}" alt="{html.escape(m["meta"]["alt"])}" fetchpriority="high"></picture>'
            + f'<div class="grid">{navhtml}{intro}{cards}</div></section>')
    body = hero + sections_html(m) + footer_html(m) + search_html(m) + bar_html(m)
    font_links = "".join(f'<link rel="stylesheet" href="{html.escape(u)}">' for u in m.get("font_urls", []))
    meta = m["meta"]
    doc = f"""<!doctype html>
<html lang="{html.escape(meta['lang'])}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{html.escape(meta['title'])}</title>
<meta name="description" content="{html.escape(meta['description'])}">
<meta property="og:title" content="{html.escape(meta['title'])}">
<meta property="og:description" content="{html.escape(meta['description'])}">
<meta property="og:type" content="website">
<meta name="theme-color" content="{m['bg']}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
{font_links}
<link rel="preload" as="image" href="{m['hero_img']}" fetchpriority="high">
<link rel="stylesheet" href="style.css">
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
{body}
<script>{PAGE_JS}</script>
</body>
</html>
"""
    (out / "index.html").write_text(doc, encoding="utf-8")
    css = CSS + (CALIBRATION_CSS if m.get("calibrate") else "")
    if m.get("band"):  # the picture's own painted menu bar: on portrait screens the words start below it
        band = m["band"]
        css += "@container (aspect-ratio < 1.12) { .intro { top: max(96px, calc(100cqh * " + str(band) + " + 18px)); } }\n"
    for k, v in {"__W__": _num(W), "__H__": _num(H), "__W2__": _num(W / 2), "__BG__": m["bg"], "__BG2__": m["bg2"], "__INK__": m["ink"],
                 "__ACCENT__": m["accent"], "__FOCUS__": m["focus"], "__SCRIM__": m["scrim"],
                 "__SERIF__": _fam(m, "serif"), "__SANS__": _fam(m, "sans"), "__SCRIPT__": _fam(m, "script"), "__MONO__": _fam(m, "mono")}.items():
        css = css.replace(k, v)
    (out / "style.css").write_text(css, encoding="utf-8")


def _fam(m: dict, g: str) -> str:
    fam = m["fonts"].get(g)
    return (f'"{fam}", ' if fam else "") + FALLBACK[g]


def sections_html(m: dict) -> str:
    out = ["<main>"]
    for s in m["sections"]:
        kick = f'<p class="kicker">{html.escape(s["kicker"])}</p>' if s.get("kicker") else ""
        body = "".join(f"<p>{html.escape(p)}</p>" for p in s.get("paras", []))
        items = ""
        if s.get("items"):
            items = '<ul class="items">' + "".join(
                f'<li><h3>{html.escape(t)}</h3>' + (f"<p>{html.escape(x)}</p>" if x else "") + "</li>" for t, x in s["items"]) + "</ul>"
        action = ""
        if s.get("action"):
            action = f'<a class="text-link" href="{html.escape(s["action"][1])}">{html.escape(s["action"][0])} <svg class="arr" viewBox="0 0 24 24" aria-hidden="true">{ICONS["arrow"]}</svg></a>'
        out.append(f'<section class="band" id="{s["id"]}" aria-labelledby="h-{s["id"]}"><div class="wrap">{kick}'
                   f'<h2 id="h-{s["id"]}">{html.escape(s["heading"])}</h2>{body}{items}{action}</div></section>')
    out.append("</main>")
    return "".join(out)


def footer_html(m: dict) -> str:
    links = "".join(f'<a href="{html.escape(h)}">{html.escape(t)}</a>' for t, h in m["footer_links"])
    return (f'<footer><div class="wrap"><a class="logo-foot" href="#top">{html.escape(m["meta"]["brand"])}</a>'
            f'<nav aria-label="Footer">{links}</nav></div></footer>')


def search_html(m: dict) -> str:
    if not m["has_search"]:
        return ""
    return ('<div class="sheet" id="sheet" role="dialog" aria-modal="true" aria-label="Search the site" hidden><form id="search-form" role="search">'
            '<input id="q" type="search" placeholder="Search…" autocomplete="off" aria-label="Search"><button class="go" type="submit">Go</button></form>'
            '<ul id="results"></ul></div>')


def bar_html(m: dict) -> str:
    links = "".join(f'<a href="{html.escape(h)}" tabindex="-1">{html.escape(t)}</a>' for t, h in m["footer_links"][:5])
    return (f'<header class="bar" id="bar" aria-hidden="true"><a class="logo-foot" href="#top" tabindex="-1">{html.escape(m["meta"]["brand"])}</a>'
            f"<nav>{links}</nav></header>")


CSS = r"""/* Built by BeHim mockup.py from a page designed as a picture. Everything on the hero sits in the picture's own grid
   (__W__ x __H__): --s is one picture pixel in CSS pixels, so the words stay where the picture leaves room for them. */
@property --s  { syntax: "<length>"; inherits: true; initial-value: 1px; }
@property --u  { syntax: "<length>"; inherits: true; initial-value: 1px; }
@property --ox { syntax: "<length>"; inherits: true; initial-value: 0px; }
@property --oy { syntax: "<length>"; inherits: true; initial-value: 0px; }
:root { --bg: __BG__; --bg2: __BG2__; --ink: __INK__; --accent: __ACCENT__; --focus: __FOCUS__;
  --serif: __SERIF__; --sans: __SANS__; --script: __SCRIPT__; --mono: __MONO__; --fx: 0.28; --fy: 0.2; color-scheme: dark; }
* { box-sizing: border-box; }
html { scroll-behavior: smooth; background: var(--bg); }
body { margin: 0; font-family: var(--sans); color: var(--ink); background: var(--bg); -webkit-font-smoothing: antialiased; }
img { display: block; max-width: 100%; }
a { color: inherit; }
:focus-visible { outline: 2px solid var(--focus); outline-offset: 4px; border-radius: 6px; }
.skip { position: absolute; left: 12px; top: -60px; z-index: 50; padding: 10px 16px; border-radius: 999px; background: var(--ink); color: var(--bg); text-decoration: none; }
.skip:focus { top: 12px; }
.hero { position: relative; height: 100svh; min-height: 560px; container-type: size; overflow: hidden; background: var(--bg); isolation: isolate; }
.hero picture { position: absolute; inset: 0; z-index: -1; }
.hero-art { width: 100%; height: 100%; max-width: none; object-fit: cover; object-position: calc(var(--fx) * 100%) calc(var(--fy) * 100%); }
.grid { position: absolute; inset: 0;
  --s: max(calc(100cqw / __W__), calc(100cqh / __H__)); --u: clamp(0.66px, var(--s), 1.3px);
  --ox: calc((100cqw - __W__ * var(--s)) * var(--fx)); --oy: calc((100cqh - __H__ * var(--s)) * var(--fy)); --edge: clamp(20px, 4cqw, 48px); }
.g { position: absolute; margin: 0; padding: 0; list-style: none; --k: var(--u); width: calc(var(--gw) * var(--k)); height: calc(var(--gh) * var(--k)); }
.g-top { left: max(var(--edge), calc(var(--ox) + var(--gx) * var(--s))); top: calc(var(--gy) * var(--u)); z-index: 5; }
.g-right { left: auto; right: max(var(--edge), calc(100cqw - var(--ox) - var(--gx1) * var(--s))); top: calc(var(--gy) * var(--u)); z-index: 5; }
.g-img { --k: min(var(--u), calc((100cqw - 2 * var(--edge)) / var(--gw))); left: max(var(--edge), calc(var(--ox) + var(--gx) * var(--s)));
  top: max(calc(96 * var(--u)), calc(var(--oy) + var(--gy) * var(--s))); z-index: 2; }
.g-bottom { --k: min(var(--u), calc((100cqw - 2 * var(--edge)) / var(--gw))); left: calc(50% + (var(--gcx) - __W2__) * var(--k));
  bottom: calc(var(--gb) * var(--u)); transform: translateX(-50%); z-index: 2; }
.g li { margin: 0; padding: 0; }
.ln, .ic, .btn, .card, .thumb, .tool, .ul { position: absolute; left: calc(var(--x) * var(--k)); top: calc(var(--y) * var(--k)); }
.ln { font-family: var(--ff); font-size: calc(var(--f) * var(--k)); letter-spacing: calc(var(--ls) * var(--k)); font-weight: var(--wt);
  font-style: var(--st, normal); line-height: 0.8; white-space: nowrap; color: var(--c); text-decoration: none; margin: 0; }
.ic, .tool, .thumb, .btn, .card { width: calc(var(--w) * var(--k)); height: calc(var(--h) * var(--k)); }
.ic { color: var(--c); }
.intro h1, .intro p { margin: 0; font-size: inherit; font-weight: inherit; }
.intro h1 .ln { text-shadow: 0 2px 24px rgba(0, 0, 0, 0.22); }
.ul { width: calc(var(--w) * var(--k)); height: max(2px, calc(var(--h) * var(--k))); background: var(--c); border-radius: 2px; transform-origin: left; transition: transform .35s ease; }
.nav-links li:hover .ul, .nav-links a[aria-current] + .ul { transform: none; }
.nav-links .ul { transform: scaleX(0); }
.nav-links a:hover { opacity: .85; }
.tool { display: grid; place-items: center; border: 0; padding: 0; background: none; color: var(--c); cursor: pointer; border-radius: 50%; }
.tool svg { width: 100%; height: 100%; }
.tool:hover { background: rgba(255, 255, 255, 0.18); }
.btn { display: block; border-radius: calc(var(--r) * var(--k)); text-decoration: none; background: linear-gradient(180deg, var(--fill-hi), var(--fill) 70%);
  box-shadow: 0 1px 0 rgba(255, 255, 255, 0.3) inset, 0 6px 18px rgba(0, 0, 0, 0.18); transition: transform .25s ease, box-shadow .25s ease; }
.btn:hover { transform: translateY(-1px); box-shadow: 0 1px 0 rgba(255, 255, 255, 0.4) inset, 0 10px 24px rgba(0, 0, 0, 0.28); }
.btn .arrow, .card .arrow { transition: translate .25s ease; }
.btn:hover .arrow, .card:hover .arrow { translate: 4px 0; }
.card { display: block; border-radius: calc(var(--r) * var(--k)); text-decoration: none; overflow: hidden; border: 1px solid var(--line);
  background: linear-gradient(180deg, color-mix(in srgb, var(--t1) 62%, transparent), color-mix(in srgb, var(--t2) 46%, transparent));
  -webkit-backdrop-filter: blur(12px) saturate(1.1); backdrop-filter: blur(12px) saturate(1.1);
  box-shadow: 0 1px 0 rgba(255, 255, 255, 0.1) inset, 0 18px 40px rgba(0, 0, 0, 0.25); transition: transform .3s ease, border-color .3s ease; }
.card:hover { transform: translateY(-2px); border-color: color-mix(in srgb, var(--line) 50%, white); }
.thumb { object-fit: cover; border-radius: calc(4 * var(--k)); box-shadow: 0 2px 8px rgba(0, 0, 0, 0.35); }
.menu, .m-only { display: none; }
/* below the hero */
.band { padding: clamp(72px, 10vw, 136px) clamp(20px, 7vw, 120px); background: var(--bg); }
.band:nth-of-type(even) { background: var(--bg2); }
.band + .band { border-top: 1px solid color-mix(in srgb, var(--ink) 12%, transparent); }
.wrap { max-width: 1120px; margin: 0 auto; }
.kicker { font-size: 13px; letter-spacing: .18em; text-transform: uppercase; color: color-mix(in srgb, var(--ink) 72%, var(--bg)); margin: 0 0 16px; }
h2 { font-family: var(--serif); font-weight: 400; font-size: clamp(36px, 5vw, 60px); line-height: 1.04; margin: 0 0 22px; letter-spacing: -0.01em; }
.band p { font-size: 18px; line-height: 1.65; max-width: 36em; margin: 0 0 16px; color: color-mix(in srgb, var(--ink) 88%, var(--bg)); }
.items { list-style: none; margin: 40px 0 0; padding: 0; display: grid; grid-template-columns: repeat(auto-fit, minmax(240px, 1fr)); gap: 28px 36px; }
.items h3 { font-family: var(--serif); font-weight: 400; font-size: 24px; margin: 0 0 8px; }
.items p { font-size: 16px; margin: 0; }
.text-link { display: inline-flex; align-items: center; gap: 12px; min-height: 44px; margin-top: 8px; color: var(--accent); text-decoration: none; font-size: 17px; border-bottom: 1px solid color-mix(in srgb, var(--accent) 45%, transparent); }
.text-link .arr { width: 18px; height: 18px; }
footer { padding: 48px clamp(20px, 7vw, 120px) 56px; background: color-mix(in srgb, var(--bg) 80%, black); border-top: 1px solid color-mix(in srgb, var(--ink) 12%, transparent); }
footer .wrap { display: flex; flex-wrap: wrap; gap: 16px 40px; align-items: center; justify-content: space-between; }
.logo-foot { font-family: var(--script); font-size: 30px; text-decoration: none; min-height: 44px; display: inline-flex; align-items: center; }
footer nav { display: flex; flex-wrap: wrap; gap: 0 14px; }
footer nav a, .bar nav a { text-decoration: none; font-size: 16px; min-height: 44px; min-width: 44px; display: inline-flex; align-items: center; justify-content: center; padding: 0 6px; color: color-mix(in srgb, var(--ink) 82%, var(--bg)); }
footer nav a:hover, .bar nav a:hover { color: var(--ink); }
.bar { position: fixed; inset: 0 0 auto; z-index: 30; display: flex; align-items: center; justify-content: space-between; gap: 24px; height: 64px; padding: 0 clamp(20px, 4vw, 48px);
  background: color-mix(in srgb, var(--bg) 78%, transparent); -webkit-backdrop-filter: blur(14px); backdrop-filter: blur(14px);
  border-bottom: 1px solid color-mix(in srgb, var(--ink) 14%, transparent); transform: translateY(-100%); transition: transform .35s ease; }
.bar.on { transform: none; }
.bar nav { display: flex; gap: 8px; }
.sheet { position: fixed; inset: 0; z-index: 40; display: grid; place-items: start center; padding-top: 14vh; background: rgba(0, 0, 0, 0.55); -webkit-backdrop-filter: blur(6px); backdrop-filter: blur(6px); }
.sheet[hidden] { display: none; }
.sheet form { width: min(560px, calc(100vw - 32px)); display: flex; gap: 10px; padding: 8px; border-radius: 999px; background: color-mix(in srgb, var(--bg) 90%, transparent); border: 1px solid color-mix(in srgb, var(--ink) 30%, transparent); }
.sheet input { flex: 1; min-width: 0; border: 0; background: none; color: var(--ink); font: inherit; font-size: 18px; padding: 10px 16px; outline: none; }
.sheet .go { border: 0; cursor: pointer; padding: 0 22px; min-height: 44px; border-radius: 999px; background: var(--accent); color: var(--bg); font: inherit; }
.sheet ul { width: min(560px, calc(100vw - 32px)); margin: 14px 0 0; padding: 0; list-style: none; }
.sheet li a { display: block; padding: 12px 18px; text-decoration: none; border-radius: 12px; color: var(--ink); }
.sheet li a:hover, .sheet li a:focus-visible { background: color-mix(in srgb, var(--ink) 10%, transparent); }
/* portrait screens: the same picture (or the phone painting), the words reflowed */
@container (aspect-ratio < 1.12) {
  .hero::after { content: ""; position: absolute; inset: 0 0 auto; height: 72%; z-index: 0; pointer-events: none; background: linear-gradient(180deg, __SCRIM__, transparent); }
  .grid { z-index: 1; }
  .nav-links, .nav-btn { display: none; }
  .nav-left { left: var(--edge); top: 14px; width: auto; height: 48px; }
  .nav-left .logo { display: inline-flex; align-items: center; min-height: 44px; text-decoration: none; }
  .nav-left .logo .ln { position: static; display: inline-flex; align-items: center; min-height: 44px; font-size: clamp(26px, calc(var(--f) * 0.86px), 40px); letter-spacing: 0; }
  .nav-right { right: var(--edge); top: 14px; width: auto; height: 46px; display: flex; gap: 6px; }
  .nav-right .tool { position: static; width: 46px; height: 46px; color: var(--ink); }
  .menu { display: grid; place-items: center; width: 46px; height: 46px; border-radius: 50%; border: 1px solid color-mix(in srgb, var(--ink) 50%, transparent); background: rgba(0, 0, 0, 0.3); color: var(--ink); cursor: pointer; padding: 0; }
  .menu svg { width: 22px; height: 22px; }
  .intro { left: var(--edge); right: var(--edge); top: 96px; width: auto; height: auto; }
  .intro > * { position: static; }
  .intro .ln { position: static; letter-spacing: 0; }
  .intro h1 { --ph: min(1.05px, calc((100cqw - 2 * var(--edge)) / var(--pw))); font-size: calc(var(--hf) * var(--ph)); line-height: calc(var(--hp) * var(--ph)); }
  .intro h1 .ln { display: block; font-size: calc(var(--f) * var(--ph)); letter-spacing: calc(var(--ls) * var(--ph)); line-height: calc(var(--pitch) * var(--ph)); margin-left: calc(var(--indent) * var(--ph)); text-shadow: 0 2px 18px rgba(0, 0, 0, 0.5); }
  .intro p { margin-top: 16px; max-width: 24em; }
  .intro p .ln { display: block; white-space: normal; font-size: clamp(16px, calc(var(--f) * 0.92px), 21px); line-height: 1.5; text-shadow: 0 1px 12px rgba(0, 0, 0, 0.6); }
  .intro .eyebrow .ln { font-size: 14px; letter-spacing: .12em; }
  .actions { display: flex; flex-wrap: wrap; gap: 12px; margin-top: 24px; }
  .cta { position: static; display: inline-flex; align-items: center; gap: 14px; width: auto; height: 52px; padding: 0 26px; border-radius: 999px; }
  .cta .ln { position: static; font-size: 17px; }
  .cta .arrow { position: static; width: 20px; height: 20px; }
  .cards { left: var(--edge); right: var(--edge); bottom: max(16px, env(safe-area-inset-bottom)); top: auto; transform: none; width: auto; height: auto; max-width: 560px; display: grid; gap: 10px; }
  .card { position: static; display: flex; align-items: center; width: auto; height: 66px; padding: 0 18px 0 10px; border-radius: 16px; }
  .card .thumb { position: static; width: 82px; height: 48px; border-radius: 6px; }
  .card .ln { position: static; flex: 1; font-size: 21px; margin-left: 18px; letter-spacing: 0; }
  .card .arrow { position: static; width: 22px; height: 22px; }
  .nav.open .nav-links { display: flex; position: fixed; inset: 76px var(--edge) auto; width: auto; height: auto; flex-direction: column; padding: 8px; border-radius: 18px;
    background: color-mix(in srgb, var(--bg) 94%, transparent); border: 1px solid color-mix(in srgb, var(--ink) 25%, transparent); -webkit-backdrop-filter: blur(12px); backdrop-filter: blur(12px); }
  .nav.open .nav-links .ln { position: static; display: block; font-size: 19px; padding: 12px 16px; letter-spacing: 0; color: var(--ink); }
  .nav.open .nav-links .ul { display: none; }
  .nav.open .m-only { display: block; }
  .nav.open .m-only a { display: block; padding: 12px 16px; font-size: 19px; text-decoration: none; }
}
@container (aspect-ratio < 1.12) and (height < 700px) { .cards { display: none; } }
@media (max-width: 900px) { .bar nav { display: none; } }
@media (prefers-reduced-motion: reduce) { html { scroll-behavior: auto; } * { transition: none !important; } }
"""

CALIBRATION_CSS = """
/* calibration render (never shipped): only the words, in pure red, green or blue, on black */
html, body, .hero { background: #000 !important; }
.hero-art, .thumb, .ic, .tool, .ul, .menu, .hero::after { visibility: hidden !important; }
.btn, .card { background: none !important; border-color: transparent !important; box-shadow: none !important; -webkit-backdrop-filter: none !important; backdrop-filter: none !important; }
.ln { text-shadow: none !important; }
"""

FONTS_READY = "document.fonts.ready.then(() => new Promise(r => setTimeout(r, 300)))"

PAGE_JS = r"""
(() => {
  const nav = document.getElementById('nav'), menu = document.getElementById('menu');
  if (menu) { menu.addEventListener('click', () => { const open = nav.classList.toggle('open'); menu.setAttribute('aria-expanded', open); });
    document.querySelectorAll('#links a').forEach(a => a.addEventListener('click', () => { nav.classList.remove('open'); menu.setAttribute('aria-expanded', 'false'); })); }
  const bar = document.getElementById('bar');
  if (bar && 'IntersectionObserver' in window) new IntersectionObserver(([e]) => { bar.classList.toggle('on', !e.isIntersecting); bar.setAttribute('aria-hidden', e.isIntersecting);
    bar.querySelectorAll('a').forEach(a => a.tabIndex = e.isIntersecting ? -1 : 0); }, {threshold: 0.08}).observe(document.getElementById('top'));
  const sheet = document.getElementById('sheet'), opener = document.getElementById('open-search');
  if (!sheet || !opener) return;
  const q = document.getElementById('q'), out = document.getElementById('results');
  const index = [...document.querySelectorAll('main section')].flatMap(s => [{t: s.querySelector('h2').textContent, id: s.id}, ...[...s.querySelectorAll('h3')].map(h => ({t: h.textContent, id: s.id}))]);
  const close = () => { sheet.hidden = true; opener.focus(); };
  const show = v => out.replaceChildren(...index.filter(i => !v || i.t.toLowerCase().includes(v.toLowerCase())).slice(0, 6).map(i => {
    const li = document.createElement('li'), a = document.createElement('a'); a.href = '#' + i.id; a.textContent = i.t; a.addEventListener('click', close); li.append(a); return li; }));
  opener.addEventListener('click', () => { sheet.hidden = false; q.value = ''; show(''); q.focus(); });
  q.addEventListener('input', () => show(q.value));
  document.getElementById('search-form').addEventListener('submit', e => { e.preventDefault(); const a = out.querySelector('a'); if (a) { location.hash = a.getAttribute('href'); close(); } });
  sheet.addEventListener('click', e => { if (e.target === sheet) close(); });
  document.addEventListener('keydown', e => { if (e.key === 'Escape' && !sheet.hidden) close(); });
})();
"""


# ----------------------------------------------------------------------------- sections (from content.json)

def plan_sections(lay: dict, content: dict | None, log) -> tuple[list[dict], list[tuple[str, str]], str, str]:
    """Sections below the hero, footer links, and the contact link for the phone menu. Every '#id' the hero links to
    gets a section: from content.json when it has one, else a plainly marked placeholder (BeHim never invents facts)."""
    secs, seen = [], set()
    if content:
        for s in content.get("sections", []):
            sid = s.get("id") or "s-" + str(len(secs) + 1)
            items = []
            for key in ("items", "steps", "faqs", "facts"):
                for it in s.get(key, []) or []:
                    if isinstance(it, str):
                        items.append((it, ""))
                    elif isinstance(it, dict):
                        items.append((it.get("title") or it.get("q") or it.get("question") or it.get("name") or "",
                                      it.get("text") or it.get("a") or it.get("answer") or it.get("body") or ""))
            paras = [s["intro"]] if s.get("intro") else []
            paras += [p for p in (s.get("paragraphs") or []) if isinstance(p, str)]
            if s.get("text") and isinstance(s["text"], str):
                paras.append(s["text"])
            secs.append({"id": sid, "kicker": s.get("nav", ""), "heading": s.get("heading") or s.get("nav") or sid, "paras": paras,
                         "items": [i for i in items if i[0]]})
            seen.add(sid)
        cl = content.get("close")
        if cl:
            secs.append({"id": "contact", "kicker": "", "heading": cl["heading"], "paras": [cl["text"]] if cl.get("text") else [],
                         "action": (cl["primary"]["label"], cl["primary"]["href"])})
            seen.add("contact")
    hrefs = [(l["text"], l["href"]) for l in lay["nav"]["links"]] + [(c["title"]["text"], c["href"]) for c in lay["cards"]]
    hrefs += [(h["text"], h.get("href", "#")) for h in lay["hero"] if h["role"] == "button"]
    hrefs += [(it["text"], it.get("href", "#")) for it in lay["nav"]["right"] if it["kind"] == "button"]
    for text, href in hrefs:
        if href.startswith("#") and len(href) > 1 and href[1:] not in seen and href != "#top":
            secs.append({"id": href[1:], "kicker": "", "heading": text, "paras": ["[Write this section: no content was given for it.]"]})
            seen.add(href[1:])
            log(f"  note: nothing in the content for {href}; added a placeholder section to fill in")
    footer = [(l["text"], l["href"]) for l in lay["nav"]["links"]]
    contact = next(((it["text"], it.get("href", "#contact")) for it in lay["nav"]["right"] if it["kind"] == "button"), None)
    if contact:
        footer.append(contact)
    return secs, footer, (contact[1] if contact else ""), (contact[0] if contact else "")


# ----------------------------------------------------------------------------- build

def build(layout_path: Path, out: Path, content_path: Path | None = None, check: bool = True, trust_clean: bool = False,
          rounds: int = 4, log=None) -> dict:
    log = log or (lambda msg: print(msg, flush=True))
    lay = load_layout(layout_path)
    lines = text_lines(lay)
    content = None
    cp = content_path or (Path(lay["content"]) if lay.get("content") else None)
    if cp:
        content = json.loads(Path(cp).read_text(encoding="utf-8"))
    out.mkdir(parents=True, exist_ok=True)
    (out / "img").mkdir(exist_ok=True)
    work = Path(tempfile.mkdtemp(prefix="behim-mk-"))
    try:
        names = {}
        for k in ("mockup", "clean", "phone"):
            if lay.get(k):
                names[k] = k + Path(lay[k]).suffix.lower()
                shutil.copy(lay[k], work / names[k])
        (work / "blank.html").write_text('<!doctype html><meta charset="utf-8"><title>BeHim</title><body></body>', encoding="utf-8")
        ses = Session(work)
        try:
            return _build(ses, work, names, lay, lines, content, out, check, trust_clean, rounds, log)
        finally:
            ses.close()
    finally:
        shutil.rmtree(work, ignore_errors=True)


def _build(ses, work, names, lay, lines, content, out, check, trust_clean, rounds, log) -> dict:
    ses.goto("blank.html", 1200, 800)
    ses.js(LIB)
    info = ses.call("init", names["mockup"], names.get("clean"), GRID)
    W, H, k = info["W"], info["H"], GRID / info["nw"]
    log(f"mockup {info['nw']}x{info['nh']} (measured at {W}x{H})")
    for ln in lines:
        ln["box"] = scaled(ln["box"], k) if ln["box"] else None
        ln["script"] = ln["font"] == "script"
    # 1. the art
    used_clean = False
    if names.get("clean"):
        diff = ses.call("align", [scaled(r, k) for r in ui_rects(lay)])
        used_clean = diff <= 16 or trust_clean
        log(f"clean copy: differs from the mockup by {diff:.1f}/255 outside the interface: " + ("used" if used_clean else "redrawn too much; painting the words out instead"))
    if not used_clean:
        spec = {"lines": [{"box": ln["box"], "whole": ln["box"][3] - ln["box"][1] < 40} for ln in lines if ln["box"]], "shapes": []}
        for l in lay["nav"]["links"]:
            if l.get("underline_box"):
                spec["shapes"].append({"rect": scaled(l["underline_box"], k) + [0], "m": 3, "kind": "shape"})
        for it in lay["nav"]["right"]:
            spec["shapes"].append({"rect": scaled(it["box"], k) + [min(it["box"][3] - it["box"][1], it["box"][2] - it["box"][0]) * k / 2], "m": 4, "kind": "shape"})
        for h in lay["hero"]:
            if h["role"] == "button":
                spec["shapes"].append({"rect": scaled(h["box"], k) + [(h["box"][3] - h["box"][1]) * k / 2], "m": 4, "kind": "shape"})
        for c in lay["cards"]:
            spec["shapes"].append({"rect": scaled(c["box"], k) + [c.get("radius", 22) * k], "m": 4, "kind": "card"})
        for e in lay.get("erase", []):
            b = scaled(e["box"], k)
            if e["shape"]:
                spec["shapes"].append({"rect": b + [e["radius"] * k], "m": 4, "kind": "shape"})
            else:
                spec["lines"].append({"box": b, "whole": b[3] - b[1] < 40})
        r = ses.call("inpaint", spec)
        log(f"painted the interface out of the mockup ({r['masked']} pixels)")
    if used_clean and info["cw"] >= GRID:
        save_data_url(ses.js(f"(async () => {{ const i = await BH.load({json.dumps(names['clean'])}); const c = new OffscreenCanvas(i.naturalWidth, i.naturalHeight); "
                             "c.getContext('2d').drawImage(i, 0, 0); const b = await c.convertToBlob({type: 'image/webp', quality: 0.92}); "
                             "return await new Promise(r => { const f = new FileReader(); f.onload = () => r(f.result); f.readAsDataURL(b); }); })()"),
                      out / "img" / "hero.webp")
        img_w, img_h = info["cw"], info["ch"]
    else:
        save_data_url(ses.call("cleanURL", "image/webp", 0.93), out / "img" / "hero.webp")
        img_w, img_h = W, H
    # the art the page measures against, kept losslessly: opening the built page wipes the analysis page's state
    save_data_url(ses.call("cleanURL", "image/png", 1), work / "used-clean.png")

    def back() -> None:
        ses.goto("blank.html", 1200, 800)
        ses.js(LIB)
        ses.call("init", names["mockup"], "used-clean.png", GRID)

    phone_img = None
    if names.get("phone"):
        save_data_url(ses.js(f"(async () => {{ const i = await BH.load({json.dumps(names['phone'])}); const w = Math.min(1080, i.naturalWidth), h = Math.round(w * i.naturalHeight / i.naturalWidth); "
                             "const c = new OffscreenCanvas(w, h); c.getContext('2d').drawImage(i, 0, 0, w, h); const b = await c.convertToBlob({type: 'image/webp', quality: 0.9}); "
                             "return await new Promise(r => { const f = new FileReader(); f.onload = () => r(f.result); f.readAsDataURL(b); }); })()"),
                      out / "img" / "phone.webp")
        phone_img = "img/phone.webp"
    # 2. targets and colours
    pic = [ln for ln in lines if not ln["added"]]  # the lines the picture shows; the others are placed like them
    inks = ses.call("ink", [{"box": ln["box"], "rule": ln["rule"]} for ln in pic])
    missing = [ln["id"] for ln, ik in zip(pic, inks) if not ik]
    if missing:
        raise InputError("no letters found in the box of: " + ", ".join(missing) + " (check those boxes in layout.json, "
                         "or leave a box out for a menu link or card title the picture doesn't show)")
    for ln, ik in zip(pic, inks):
        ln["target"], ln["colour"] = ik["bbox"], hexc(ik["colour"])
    logo = next((ln["target"][2] for ln in pic if ln["id"] == "logo"), 0.0)
    right = min([scaled(it["box"], k)[0] for it in lay["nav"]["right"]] or [W])
    for note in place_added(lines, logo + 24, right - 24, [scaled(c["box"], k) for c in lay["cards"]]):
        log("  " + note)
    for note in close_gaps(lay["hero"], lines, [scaled(e["box"], k) for e in lay.get("erase", []) if not e["shape"]]):
        log("  " + note)
    nav_bottom = max([ln["target"][3] for ln in pic if ln["band"] == "nav"] + [scaled(it["box"], k)[3] for it in lay["nav"]["right"]] or [0])
    band = top_band(lambda b: ses.call("fill", b, []), W, H, nav_bottom)
    if band:
        log(f"  the picture paints its own menu bar (down to {band:.0f}px): on phones the words start below it")
    # 3. fonts
    groups = sorted({ln["font"] for ln in lines})
    fams = [f for g in groups for f in FAMILIES[g]]
    spec = [{"box": ln["box"], "rule": ln["rule"], "text": ln["text"], "italic": ln["italic"], "script": ln["script"]} for ln in pic]
    fit = fit_cached(Path(lay["mockup"]), spec, fams, ses, log)
    chosen = choose_families(fit["fits"], pic)
    at = {ln["id"]: j for j, ln in enumerate(pic)}
    for g in groups:
        if g not in chosen:
            raise InputError(f"no {g} font could be fitted (is Google Fonts reachable?)")
        log(f"  {g}: {chosen[g]['family']} (overlap {chosen[g]['score']}; next: {', '.join(chosen[g]['runners_up'])})")
    model_lines = {}
    for ln in lines:
        f = fit["fits"][chosen[ln["font"]]["family"]][at[ln.get("like") or ln["id"]]]  # an added line takes its sibling's fit
        t = ln["target"]
        model_lines[ln["id"]] = {"text": ln["text"], "font": ln["font"], "italic": ln["italic"], "script": ln["script"], "rule": ln["rule"],
                                 "f": f["size"], "ls": f["ls"], "wt": f["wt"], "colour": ln["colour"], "target": t,
                                 "x": t[0] - 0.02 * f["size"], "y": t[1] - 0.1 * f["size"], "box": ln["box"] or t, "added": ln["added"],
                                 "placed": bool(ln["added"] or ln.get("placed"))}
    # The menu links share one size: each link's height in the picture depends on its own letters (a misspelled word
    # without the real one's descender would come out smaller), and a menu set in mixed sizes reads as a mistake.
    links = [model_lines[f"link{i}"] for i in range(len(lay["nav"]["links"]))]
    if len(links) > 1:
        size = sorted(ml["f"] for ml in links)[len(links) // 2]
        weight = sorted(ml["wt"] for ml in links)[len(links) // 2]
        for ml in links:
            ml["ls"] *= size / ml["f"]
            ml["f"], ml["wt"], ml["shared"] = size, weight, True
    for ml in model_lines.values():
        if not ml["script"]:
            readable(ml, ml["target"][2] - ml["target"][0])
    # contrast: words over the art must read (3:1 for large type, 4.5:1 otherwise, at the smallest scale the page uses)
    over_art = [ln["id"] for ln in lines if ln["rule"] == "diff"]
    for lid, bgl in zip(over_art, ses.call("bgLum", [model_lines[i]["target"] for i in over_art])):
        ml = model_lines[lid]
        need = 3.0 if ml["f"] * 0.66 >= 24 or (ml["f"] * 0.66 >= 18.66 and ml["wt"] >= 700) else 4.5
        fixed, reads = legible(ml["colour"], bgl, need)
        if fixed != ml["colour"]:
            log(f"  contrast: {lid} ({ml['text'][:24]}) {ml['colour']} -> {fixed}, so it reads over the art")
            ml["colour"] = fixed
        if not reads:
            log(f"  warning: {lid} ({ml['text'][:24]}) still won't read well over the art there; a calmer picture there, or a shade under it, would fix it")
    # 4. controls and the model
    def holes_for(*boxes):
        return [list(b) for b in boxes if b]
    nav = {"logo": "logo" if lay["nav"].get("logo") else None, "links": [], "right": []}
    for i, l in enumerate(lay["nav"]["links"]):
        t = model_lines[f"link{i}"]["target"]
        ul = None
        if l.get("underline_box"):  # only where the mockup draws one
            ul = scaled(l["underline_box"], k)
        nav["links"].append({"line": f"link{i}", "href": l["href"], "current": bool(l.get("current")), "underline": ul, "ucolour": model_lines[f"link{i}"]["colour"]})
    has_search = False
    for i, it in enumerate(lay["nav"]["right"]):
        b = scaled(it["box"], k)
        if it["kind"] == "icon":
            ik = ses.call("ink", [{"box": b, "rule": "diff"}])[0]
            nav["right"].append({"kind": "icon", "icon": it["icon"], "box": b, "colour": hexc(ik["colour"]) if ik else model_lines.get("link0", {}).get("colour", "#ffffff")})
            has_search = has_search or it["icon"] == "search"
        else:
            nav["right"].append({"kind": "button", **_control(ses, b, f"navbtn{i}", model_lines, it, k)})
    hero = []
    for i, h in enumerate(lay["hero"]):
        if h["role"] == "button":
            hero.append({"role": "button", **_control(ses, scaled(h["box"], k), f"btn{i}", model_lines, h, k)})
        else:
            hero.append({"role": h["role"], "lines": [f"h{i}l{j}" for j in range(len(h["lines"]))]})
    cards = []
    for i, c in enumerate(lay["cards"]):
        b = scaled(c["box"], k)
        thumb = None
        if c.get("thumb"):
            tb = scaled(c["thumb"], k)
            inset = [tb[0] + 1, tb[1] + 1, tb[2] - 1, tb[3] - 1]
            save_data_url(ses.call("crop", "mockup", inset, 1, "image/webp", 0.95), out / "img" / f"thumb-{i + 1}.webp")
            thumb = {"box": tb, "file": f"img/thumb-{i + 1}.webp"}
        lt = model_lines[f"card{i}"]["target"]
        arrow = None
        if c.get("arrow") or c.get("arrow_box"):
            ab = scaled(c["arrow_box"], k) if c.get("arrow_box") else [b[2] - 0.075 * (b[2] - b[0]) - 13, (b[1] + b[3]) / 2 - 13, b[2] - 0.075 * (b[2] - b[0]) + 13, (b[1] + b[3]) / 2 + 13]
            arrow = {"box": ab, "colour": model_lines[f"card{i}"]["colour"]}
        tint = ses.call("glass", b, holes_for(thumb["box"] if thumb else None, lt, arrow["box"] if arrow else None))
        cards.append({"box": b, "line": f"card{i}", "href": c["href"], "thumb": thumb, "arrow": arrow, "radius": c.get("radius", 22) * k,
                      "border": hexc(ses.call("edge", b)), "tint": [hexc(tint[0]), hexc(tint[1])]})
    # page colours: a deep tone from the art for the sections, the headline's colour for text
    h1 = next(h for h in hero if h["role"] == "h1")
    h1c = model_lines[h1["lines"][0]]["colour"]
    deep = ses.js("(() => { const L = []; for (let i = 0; i < BH.C.length; i += 4 * 7) L.push([0.299*BH.C[i] + 0.587*BH.C[i+1] + 0.114*BH.C[i+2], BH.C[i], BH.C[i+1], BH.C[i+2]]); "
                  "L.sort((a, b) => a[0] - b[0]); const s = L.slice(0, Math.max(1, L.length / 12 | 0)); return [1, 2, 3].map(k => s.reduce((t, p) => t + p[k], 0) / s.length); })()")
    bg = [v * 0.55 for v in deep]
    bg2 = [v * 0.7 + 6 for v in deep]
    ink = h1c if lum(_rgb(h1c)) > 0.45 else "#f3eee4"
    accents = [model_lines[l]["colour"] for h in hero if h["role"] != "button" for l in h["lines"] if model_lines[l]["italic"]]
    accent = accents[0] if accents else (next((h["fill"] for h in hero if h["role"] == "button"), ink))
    while lum(_rgb(accent)) < 0.18 and accent != "#ffffff":  # links on the dark sections must read
        accent = hexc([min(255, v * 1.15 + 8) for v in _rgb(accent)])
    scrim = "rgba(0, 0, 0, 0.5)" if lum(_rgb(h1c)) > 0.4 else "rgba(255, 255, 255, 0.55)"
    sections, footer, contact_href, contact_label = plan_sections(lay, content, log)
    brand = (lay["nav"].get("logo") or {}).get("text") or (content or {}).get("brand") or "Home"
    meta = {"brand": brand, "lang": lay.get("lang") or (content or {}).get("lang") or "en",
            "title": lay.get("title") or (content or {}).get("title") or brand,
            "description": lay.get("description") or (content or {}).get("description") or "",
            "alt": lay.get("alt") or "The picture behind the page."}
    m = {"W": W, "H": H, "lines": model_lines, "nav": nav, "hero": hero, "cards": cards, "fonts": {g: chosen[g]["family"] for g in groups},
         "hero_img": "img/hero.webp", "img_w": img_w, "img_h": img_h, "phone_img": phone_img, "meta": meta, "sections": sections,
         "band": round(band / H, 4) if band and not phone_img else 0,
         "footer_links": footer, "contact_href": contact_href, "contact_label": contact_label, "has_search": has_search,
         "bg": hexc(bg), "bg2": hexc(bg2), "ink": ink, "accent": accent, "focus": ink, "scrim": scrim}
    m["font_urls"] = font_urls(m["fonts"], fit.get("faces", {}), model_lines)
    # 5. calibrate against the mockup. Each round renders the words alone on black, each line in pure red, green or blue,
    # so a line is measured with nothing else in the way (not the art, not a neighbouring line, not an underline).
    shutil.copytree(out, work / "site", dirs_exist_ok=True)

    passes = calibration_passes(model_lines)

    def measure_lines() -> dict:
        found = {}
        for p in passes:
            render(calibration_model(m, {i: CHANNELS[c] for i, (c, _) in p.items()}), work / "site")
            ses.goto("site/index.html", W, H)
            ses.js(FONTS_READY)
            shot = ses.shot(work / "shot.png")
            back()
            ids = list(p)
            found.update(zip(ids, ses.call("measureRGB", "data:image/png;base64," + base64.b64encode(shot).decode(),
                                           [{"ch": p[i][0], "box": p[i][1]} for i in ids])))
        return found

    report, best = [], None
    for rnd in range(rounds + 1):
        meas = measure_lines()
        errs = {i: (max(abs(meas[i][j] - ln["target"][j]) for j in range(4)) if meas[i] else None) for i, ln in model_lines.items()}
        # lines the picture left out have no letters there to match: they are placed, not measured against it
        worst = max((v for i, v in errs.items() if v is not None and not model_lines[i]["placed"]), default=0.0)
        report.append(round(worst, 1))
        if best is None or worst < best[0]:
            best = (worst, {i: (ln["x"], ln["y"], ln["f"], ln["ls"]) for i, ln in model_lines.items()}, errs)
        log(f"  calibration {'(start)' if rnd == 0 else 'round ' + str(rnd)}: worst line off by {worst:.1f}px")
        if worst <= 1.5 or rnd == rounds:
            break
        for i, ln in model_lines.items():
            calibrate_step(ln, meas[i], ln["target"])
    for i, (x, y, f, ls) in best[1].items():  # keep the best round, should a later one have overshot
        model_lines[i].update(x=x, y=y, f=f, ls=ls)
    final = best[2]
    lost = [i for i, v in final.items() if v is None]
    if lost:
        log("  warning: could not find these lines on the page to measure them: " + ", ".join(lost))
    render(m, out)
    shutil.copytree(out, work / "site", dirs_exist_ok=True)
    shots = out / "shots"
    shots.mkdir(exist_ok=True)
    for name, w, h in ((f"desktop-{W}x{H}", W, H), ("laptop-1366x768", 1366, 768), ("wide-1920x1080", 1920, 1080), ("tablet-768x1024", 768, 1024),
                       ("phone-390x844", 390, 844)):
        ses.goto("site/index.html", w, h)
        ses.js(FONTS_READY)
        ses.shot(shots / f"{name}.png")
    back()
    shutil.copy(shots / f"desktop-{W}x{H}.png", work / "page.png")
    save_data_url(ses.call("board", names["mockup"], "page.png", ["The mockup (a picture)", "The rebuilt page (real HTML)"], 0.5), shots / "board.png")
    res = {"fonts": chosen, "clean_copy_used": used_clean, "calibration": report,
           "final_error_px": {i: (round(v, 1) if v is not None else None) for i, v in final.items()},
           "worst_px": max((v for i, v in final.items() if v is not None and not model_lines[i]["placed"]), default=None),
           "added": [i for i, ml in model_lines.items() if ml["added"]],
           "placed": [i for i, ml in model_lines.items() if ml["placed"]], "out": str(out)}
    (out / "build-report.json").write_text(json.dumps(res, indent=2) + "\n", encoding="utf-8")
    placed = f"; {len(res['placed'])} line(s) placed by BeHim, not measured against it" if res["placed"] else ""
    log(f"built {out / 'index.html'}: every line from the picture within {res['worst_px']:.1f}px of the mockup at {W}x{H}{placed}"
        if res["worst_px"] is not None else f"built {out / 'index.html'}")
    if check:
        cmd = [sys.executable, str(Path(__file__).resolve().parent / "browser_check.py"), str(out / "index.html"), "--widths", f"{W},1366,1024,768,390", "--shots", ""]
        r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
        tail = "\n".join(r.stdout.strip().splitlines()[-25:])
        log(tail)
        res["check_passed"] = r.returncode == 0
    return res


def fit_cached(mockup: Path, spec: list, fams: list, ses, log) -> dict:
    """The font fit takes minutes, so its result is kept next to the mockup and reused while the mockup, the lines,
    the families and the fitting code are all unchanged."""
    fit_code = LIB.split("// ---- measuring")[0]  # everything the fit depends on, not the measuring code after it
    key = hashlib.sha256(mockup.read_bytes() + json.dumps([spec, fams], sort_keys=True).encode() + fit_code.encode()).hexdigest()
    cache = mockup.parent / ".behim-fit-cache.json"
    try:
        old = json.loads(cache.read_text(encoding="utf-8"))
        if old.get("key") == key:
            log("fonts: reusing the fit from the last build (same mockup, lines and families)")
            return old["fit"]
    except (OSError, ValueError, AttributeError):
        pass
    log(f"fitting {len(fams)} free font families to {len(spec)} lines (a few minutes)...")
    fit = ses.call("fit", spec, fams, timeout=3000)
    try:
        cache.write_text(json.dumps({"key": key, "fit": fit}), encoding="utf-8")
    except OSError:
        pass
    return fit


def _grow(b, d):
    return [b[0] - d, b[1] - d, b[2] + d, b[3] + d]


def _rgb(h: str) -> list[int]:
    h = h.lstrip("#")
    return [int(h[i:i + 2], 16) for i in (0, 2, 4)]


def _control(ses, b, line_id, model_lines, item, k) -> dict:
    """A button: its fill (sampled around the words), a lighter top for the gradient, radius, words and arrow."""
    lt = model_lines[line_id]["target"]
    arrow = None
    if item.get("arrow") or item.get("arrow_box"):
        ab = scaled(item["arrow_box"], k) if item.get("arrow_box") else [lt[2] + 0.75 * (lt[3] - lt[1]), (b[1] + b[3]) / 2 - 10, lt[2] + 0.75 * (lt[3] - lt[1]) + 20, (b[1] + b[3]) / 2 + 10]
        arrow = {"box": ab, "colour": model_lines[line_id]["colour"]}
    fill = ses.call("fill", b, [lt] + ([arrow["box"]] if arrow else []))
    hi = [min(255, v + 0.35 * (255 - v)) for v in fill]
    radius = item.get("radius", (b[3] - b[1]) / 2 / k) * k
    return {"box": b, "line": line_id, "href": item.get("href", "#"), "fill": hexc(fill), "fill_hi": hexc(hi), "radius": radius, "arrow": arrow}


def font_urls(fonts: dict, faces: dict, lines: dict) -> list[str]:
    """One Google Fonts link per family, asking only for styles the analysis saw it has (the API rejects a request for any other).
    The sections below the hero use the serif and sans at 400, so those weights are always asked for."""
    urls = []
    for group, fam in sorted(fonts.items()):
        have = set(faces.get(fam, {}).get("weights", ["400"]))
        used = {str(ln["wt"]) for ln in lines.values() if ln["font"] == group and not ln["italic"]} | {"400"}
        weights = sorted((w for w in used if w in have), key=int) or ["400"]
        italic = any(ln["italic"] for ln in lines.values() if ln["font"] == group) and faces.get(fam, {}).get("italic")
        q = urllib.parse.quote(fam).replace("%20", "+")
        spec = ("ital,wght@" + ";".join([f"0,{w}" for w in weights] + ["1,400"])) if italic else ("wght@" + ";".join(weights))
        urls.append(f"https://fonts.googleapis.com/css2?family={q}:{spec}&display=swap")
    return urls


# ----------------------------------------------------------------------------- find

FIND_JS = r"""
(() => { const W = BH.W, H = BH.H, N = W * H, m = new Uint8Array(N);
  for (let i = 0; i < N; i++) { const k = i * 4; m[i] = Math.abs(BH.M[k] - BH.C[k]) + Math.abs(BH.M[k+1] - BH.C[k+1]) + Math.abs(BH.M[k+2] - BH.C[k+2]) > 90 ? 1 : 0; }
  // join letters into words and lines: close small gaps sideways more than up and down
  const g = new Uint8Array(N); for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) { if (!m[y*W+x]) continue; for (let dy = -3; dy <= 3; dy++) for (let dx = -9; dx <= 9; dx++) { const X = x + dx, Y = y + dy; if (X >= 0 && Y >= 0 && X < W && Y < H) g[Y*W+X] = 1; } }
  const lab = new Int32Array(N), out = []; let n = 0;
  for (let i = 0; i < N; i++) { if (!g[i] || lab[i]) continue; n++; const st = [i]; lab[i] = n; let x0 = 1e9, y0 = 1e9, x1 = -1, y1 = -1, c = 0;
    while (st.length) { const j = st.pop(), x = j % W, y = (j / W) | 0; c++; if (x < x0) x0 = x; if (x > x1) x1 = x; if (y < y0) y0 = y; if (y > y1) y1 = y;
      for (const d of [1, -1, W, -W]) { const q = j + d; if (q >= 0 && q < N && g[q] && !lab[q] && Math.abs((q % W) - x) <= 1) { lab[q] = n; st.push(q); } } }
    if (c > 60 && (x1 - x0) > 6 && (y1 - y0) > 6) out.push([x0 + 6, y0 + 2, x1 - 5, y1 - 2]); }
  return out.sort((a, b) => a[1] - b[1] || a[0] - b[0]); })()
"""


def find(mockup: Path, clean: Path) -> list[list[int]]:
    work = Path(tempfile.mkdtemp(prefix="behim-mk-"))
    try:
        shutil.copy(mockup, work / ("mockup" + mockup.suffix.lower()))
        shutil.copy(clean, work / ("clean" + clean.suffix.lower()))
        (work / "blank.html").write_text('<!doctype html><meta charset="utf-8"><body></body>', encoding="utf-8")
        ses = Session(work, fonts=False)
        try:
            ses.goto("blank.html", 1200, 800)
            ses.js(LIB)
            info = ses.call("init", "mockup" + mockup.suffix.lower(), "clean" + clean.suffix.lower(), GRID)
            k = info["nw"] / GRID
            return [[round(v * k) for v in b] for b in ses.js(FIND_JS)]
        finally:
            ses.close()
    finally:
        shutil.rmtree(work, ignore_errors=True)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Rebuild a page designed as a picture as a real website.")
    sub = ap.add_subparsers(dest="cmd", required=True)
    f = sub.add_parser("find", help="list the boxes where the mockup differs from its clean copy (words and controls)")
    f.add_argument("--mockup", required=True)
    f.add_argument("--clean", required=True)
    b = sub.add_parser("build", help="build the site from layout.json")
    b.add_argument("layout")
    b.add_argument("--out", default="site")
    b.add_argument("--content", help="content.json for the sections below the hero (default: the layout's 'content')")
    b.add_argument("--trust-clean", action="store_true", help="use the clean copy even if it differs from the mockup outside the interface")
    b.add_argument("--no-check", action="store_true", help="skip browser_check.py")
    a = ap.parse_args(argv)
    try:
        if a.cmd == "find":
            for box in find(Path(a.mockup), Path(a.clean)):
                print(box)
            return 0
        res = build(Path(a.layout), Path(a.out), Path(a.content) if a.content else None, not a.no_check, a.trust_clean)
        return 0 if res.get("check_passed", True) else 1
    except InputError as ex:
        print(f"mockup: {ex}", file=sys.stderr)
        return 2
    except (bc.CheckError, OSError, TimeoutError) as ex:
        print(f"mockup: {ex}", file=sys.stderr)
        return 3


if __name__ == "__main__":
    sys.exit(main())
