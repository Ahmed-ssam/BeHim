#!/usr/bin/env python3
"""Read a painting so a page can be built around it.

The painting comes from the user's own image tool (see paint_brief.py). This script opens it
in the system's Chrome or Edge (which decodes PNG, JPEG and WebP), takes a small grid of its
pixels, and works out, in plain Python:

- the calm zone where the words can sit (left, right, top or centre), and the tone there;
- the text colour, and how strong a shade under the words must be so that all but the brightest
  (or darkest) 3% of the pixels there still give 4.5:1 contrast;
- the same for the strip under the menu and the strip under the bottom cards;
- the focal point, so narrow screens crop to the subject;
- up to four detail spots, used as thumbnail crops of the same painting;
- a palette of six colours with roles: deep, shade, mid, light, accent, and the share of each.

Usage:
    python art_read.py hero.png
    python art_read.py hero.webp --zone left --json > .behim/art.json

Nothing is installed and nothing leaves the machine; the browser is started headless with a
throwaway profile and only loads the image from a local server on 127.0.0.1.
"""

from __future__ import annotations

import argparse
import base64
import json
import math
import shutil
import sys
import tempfile
import urllib.parse
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import browser_check as bc  # noqa: E402

GRID_W = 160
ZONES = {  # x0, y0, x1, y1 as fractions of the picture: where the eyebrow, headline, lead, buttons and facts sit
    "left": (0.04, 0.14, 0.46, 0.78),
    "right": (0.54, 0.14, 0.96, 0.78),
    "top": (0.12, 0.08, 0.88, 0.46),
    "centre": (0.2, 0.3, 0.8, 0.7),
}
NAV_BAND = (0.0, 0.0, 1.0, 0.1)
CARD_BAND = (0.06, 0.8, 0.94, 0.97)
TARGET = 4.8  # a little above 4.5:1, so rounding and resampling never tip it under
WORDS_Q = 0.97  # the words' shade (and the menu strip's) holds for all but the worst 3% of pixels under them;
CARDS_Q = 0.99  # small panes can land on the one bright spot in the strip, so their glass holds for all but 1%

READ_JS = r"""
(async (src, W) => {
  const img = new Image(); img.src = src; await img.decode();
  const w = img.naturalWidth, h = img.naturalHeight;
  const H = Math.max(1, Math.round(W * h / w));
  const c = document.createElement('canvas'); c.width = W; c.height = H;
  const g = c.getContext('2d'); g.imageSmoothingEnabled = true; g.imageSmoothingQuality = 'high'; g.drawImage(img, 0, 0, W, H);
  const d = g.getImageData(0, 0, W, H).data;
  let s = ''; const CH = 0x8000;
  for (let i = 0; i < d.length; i += CH) s += String.fromCharCode.apply(null, d.subarray(i, i + CH));
  return {w, h, W, H, px: btoa(s)};
})
"""


# ----------------------------------------------------------------------------- colour

def hexc(rgb) -> str:
    return "#" + "".join(f"{max(0, min(255, round(v))):02x}" for v in rgb[:3])


def rgb_of(h: str) -> tuple[int, int, int]:
    return int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16)


def lum(rgb) -> float:
    def ch(v):
        v /= 255
        return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
    return 0.2126 * ch(rgb[0]) + 0.7152 * ch(rgb[1]) + 0.0722 * ch(rgb[2])


def contrast(a, b) -> float:
    la, lb = lum(a), lum(b)
    return (max(la, lb) + 0.05) / (min(la, lb) + 0.05)


def blend(top, bottom, alpha: float):
    return tuple(top[i] * alpha + bottom[i] * (1 - alpha) for i in range(3))


def mix(a, b, t: float):
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))


def sat(rgb) -> float:
    mx, mn = max(rgb) / 255, min(rgb) / 255
    return 0 if mx == 0 else (mx - mn) / mx


# ----------------------------------------------------------------------------- reading

def read_pixels(path: Path, exe: str | None = None, width: int = GRID_W) -> dict:
    """Decode the image in a headless browser and return {w, h, W, H, px: [(r, g, b), ...]}."""
    path = path.resolve()
    if not path.is_file():
        raise bc.CheckError(f"no such image: {path}")
    exe = bc.find_browser(exe)
    if not exe:
        raise bc.CheckError("no Chrome, Edge or Chromium found; set BEHIM_BROWSER, or pass --zone and --text to compose.py")
    httpd, port = bc.serve(path.parent)
    profile = Path(tempfile.mkdtemp(prefix="behim-art-"))
    proc = ws = None
    try:
        proc, dport = bc.launch(exe, profile)
        ws = bc.WebSocket(bc.page_ws_url(dport))
        dt = bc.DevTools(ws, False)  # no network: only 127.0.0.1 may load
        dt.call("Page.enable")
        dt.call("Fetch.enable", {"patterns": [{"urlPattern": "*"}]})
        dt.events.clear()
        dt.call("Page.navigate", {"url": f"http://127.0.0.1:{port}/"})
        dt.wait_event("Page.loadEventFired", timeout=30)
        src = urllib.parse.quote(path.name)
        res = dt.call("Runtime.evaluate", {"expression": f"({READ_JS})({json.dumps(src)}, {int(width)})", "awaitPromise": True,
                                           "returnByValue": True}, timeout=60)
        if "exceptionDetails" in res:
            raise bc.CheckError(f"the browser could not decode {path.name}: it may not be an image")
        v = res["result"]["value"]
        raw = base64.b64decode(v["px"])
        v["px"] = [(raw[i], raw[i + 1], raw[i + 2]) for i in range(0, len(raw), 4)]
        return v
    finally:
        if ws:
            ws.close()
        if proc:
            proc.terminate()
            try:
                proc.wait(timeout=5)
            except Exception:
                proc.kill()
        httpd.shutdown()
        httpd.server_close()
        shutil.rmtree(profile, ignore_errors=True)


# ----------------------------------------------------------------------------- analysis

def _cells(grid: dict, box) -> list[int]:
    W, H = grid["W"], grid["H"]
    x0, y0, x1, y1 = box
    xs = range(max(0, int(x0 * W)), max(int(x0 * W) + 1, min(W, math.ceil(x1 * W))))
    ys = range(max(0, int(y0 * H)), max(int(y0 * H) + 1, min(H, math.ceil(y1 * H))))
    return [y * W + x for y in ys for x in xs]


def detail_map(grid: dict) -> list[float]:
    """How busy each cell is: local luma gradient, smoothed over a 5 x 5 neighbourhood."""
    W, H, px = grid["W"], grid["H"], grid["px"]
    luma = [(0.299 * r + 0.587 * g + 0.114 * b) / 255 for r, g, b in px]
    grad = [0.0] * (W * H)
    for y in range(H):
        for x in range(W):
            i = y * W + x
            dx = luma[i + 1] - luma[i] if x + 1 < W else 0
            dy = luma[i + W] - luma[i] if y + 1 < H else 0
            grad[i] = abs(dx) + abs(dy)
    out = [0.0] * (W * H)
    for y in range(H):
        for x in range(W):
            s = n = 0
            for yy in range(max(0, y - 2), min(H, y + 3)):
                row = yy * W
                for xx in range(max(0, x - 2), min(W, x + 3)):
                    s += grad[row + xx]
                    n += 1
            out[y * W + x] = s / n
    return out


def percentile(values: list[float], q: float) -> float:
    s = sorted(values)
    if not s:
        return 0.0
    return s[min(len(s) - 1, max(0, int(round(q * (len(s) - 1)))))]


def zone_score(grid: dict, detail: list[float], box) -> float:
    idx = _cells(grid, box)
    busy = sum(detail[i] for i in idx) / len(idx)
    ls = [lum(grid["px"][i]) for i in idx]
    mean = sum(ls) / len(ls)
    spread = math.sqrt(sum((v - mean) ** 2 for v in ls) / len(ls))
    return busy + 0.6 * spread


def palette(grid: dict, k: int = 6, iters: int = 12) -> list[dict]:
    """k-means on the pixels, started from the darkest pixel and then the farthest ones (deterministic)."""
    pts = grid["px"][::2] or grid["px"]
    d2 = lambda a, b: (a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2 + (a[2] - b[2]) ** 2
    cents = [min(pts, key=lum)]
    while len(cents) < k:
        cents.append(max(pts, key=lambda p: min(d2(p, c) for c in cents)))
    cents = [tuple(map(float, c)) for c in cents]
    for _ in range(iters):
        sums = [[0.0, 0.0, 0.0, 0] for _ in cents]
        for p in pts:
            j = min(range(len(cents)), key=lambda c: d2(p, cents[c]))
            s = sums[j]
            s[0] += p[0]; s[1] += p[1]; s[2] += p[2]; s[3] += 1
        cents = [(s[0] / s[3], s[1] / s[3], s[2] / s[3]) if s[3] else cents[j] for j, s in enumerate(sums)]
    counts = [0] * len(cents)
    for p in pts:
        counts[min(range(len(cents)), key=lambda c: d2(p, cents[c]))] += 1
    total = sum(counts) or 1
    out = [{"hex": hexc(c), "share": round(n / total, 3), "lum": round(lum(c), 4), "sat": round(sat(c), 3)} for c, n in zip(cents, counts) if n]
    return sorted(out, key=lambda c: c["lum"])


def roles(pal: list[dict]) -> dict:
    deep, light = pal[0], pal[-1]
    rest = [c for c in pal[1:-1]]
    accent = max(rest or pal, key=lambda c: c["sat"] * (0.4 + math.sqrt(max(c["share"], 0.001))) * (0.5 + c["lum"] ** 0.5))
    mids = [c for c in rest if c is not accent] or rest or pal
    return {"deep": deep["hex"], "shade": (rest[0] if rest else deep)["hex"], "mid": max(mids, key=lambda c: c["share"])["hex"],
            "light": light["hex"], "accent": accent["hex"]}


def text_colours(rl: dict) -> tuple[str, str]:
    """A light text colour (the painting's lightest, lifted toward white) and a dark one (its darkest, toward black)."""
    light = rgb_of(rl["light"])
    while lum(light) < 0.78:
        light = mix(light, (255, 250, 240), 0.25)
    dark = rgb_of(rl["deep"])
    while lum(dark) > 0.02:
        dark = mix(dark, (12, 10, 8), 0.3)
    return hexc(light), hexc(dark)


def shade_needed(pixels: list[tuple], text: str, shade: str, q: float = 0.95, target: float = TARGET) -> tuple[float, float, float]:
    """How opaque a shade of colour `shade` must be over these pixels for `text` to reach `target` contrast
    on all but the worst (1 - q) of them. Returns (alpha, contrast before, contrast after)."""
    t, s = rgb_of(text), rgb_of(shade)
    worst_first = sorted(pixels, key=lambda p: contrast(t, p))
    pick = worst_first[min(len(worst_first) - 1, int((1 - q) * len(worst_first)))] if worst_first else s
    before = contrast(t, pick)
    if before >= target:
        return 0.0, round(before, 2), round(before, 2)
    lo, hi = 0.0, 1.0
    for _ in range(18):
        a = (lo + hi) / 2
        if contrast(t, blend(s, pick, a)) >= target:
            hi = a
        else:
            lo = a
    return round(hi, 3), round(before, 2), round(contrast(t, blend(s, pick, hi)), 2)


def band(grid: dict, box, light_text: str, dark_text: str, rl: dict, tone: str | None = None, q: float = 0.95) -> dict:
    """Text colour and shade for a strip: whichever tone needs the lighter shade, unless `tone` fixes it."""
    px = [grid["px"][i] for i in _cells(grid, box)]
    a_light = shade_needed(px, light_text, rl["deep"], q)
    a_dark = shade_needed(px, dark_text, rl["light"], q)
    if tone == "light-on-dark" or (tone is None and a_light[0] <= a_dark[0]):
        return {"text": light_text, "tone": "light-on-dark", "shade": rl["deep"], "alpha": a_light[0], "before": a_light[1], "after": a_light[2]}
    return {"text": dark_text, "tone": "dark-on-light", "shade": rl["light"], "alpha": a_dark[0], "before": a_dark[1], "after": a_dark[2]}


def hotspots(grid: dict, detail: list[float], avoid_box=None, n: int = 4) -> list[dict]:
    """Up to n detailed spots, spread apart, outside the text zone: crops for thumbnails."""
    W, H = grid["W"], grid["H"]
    mean = [sum(c[i] for c in grid["px"]) / len(grid["px"]) for i in range(3)]
    sal = [detail[i] * (1 + math.sqrt(sum((grid["px"][i][j] - mean[j]) ** 2 for j in range(3))) / 255) for i in range(W * H)]
    order = sorted(range(W * H), key=lambda i: -sal[i])
    picks: list[tuple[float, float]] = []
    for i in order:
        x, y = (i % W + 0.5) / W, (i // W + 0.5) / H
        if not (0.08 < x < 0.92 and 0.1 < y < 0.9):
            continue
        if avoid_box and avoid_box[0] <= x <= avoid_box[2] and avoid_box[1] <= y <= avoid_box[3]:
            continue
        if all(math.hypot(x - px_, (y - py_) * H / W) > 0.16 for px_, py_ in picks):
            picks.append((x, y))
        if len(picks) >= n:
            break
    return [{"x": round(x * 100, 1), "y": round(y * 100, 1)} for x, y in picks]


def focal(grid: dict, detail: list[float], avoid_box=None) -> dict:
    W, H = grid["W"], grid["H"]
    cells = [i for i in range(W * H)
             if not (avoid_box and avoid_box[0] <= (i % W + 0.5) / W <= avoid_box[2] and avoid_box[1] <= (i // W + 0.5) / H <= avoid_box[3])]
    cut = percentile([detail[i] for i in cells], 0.85)
    top = [i for i in cells if detail[i] >= cut] or cells
    wsum = sum(detail[i] for i in top) or 1
    fx = sum((i % W + 0.5) / W * detail[i] for i in top) / wsum
    fy = sum((i // W + 0.5) / H * detail[i] for i in top) / wsum
    return {"x": round(fx * 100, 1), "y": round(fy * 100, 1)}


def bars(grid: dict) -> dict:
    """Blank strips along the edges (letterboxing, a render cut short): rows or columns of one near-white or
    near-black colour. Returns {edge: percent of the picture}, for edges with a strip of at least 2%."""
    W, H, px = grid["W"], grid["H"], grid["px"]

    def line(i: int, vertical: bool) -> list[tuple]:
        return [px[y * W + i] for y in range(H)] if vertical else px[i * W:(i + 1) * W]

    def blank(cells: list[tuple]) -> bool:
        ls = [0.299 * r + 0.587 * g + 0.114 * b for r, g, b in cells]
        mean = sum(ls) / len(ls)
        spread = max(ls) - min(ls)
        return spread < 6 and (mean >= 245 or mean <= 10)

    out = {}
    for edge, n, vertical, order in (("top", H, False, range(H)), ("bottom", H, False, range(H - 1, -1, -1)),
                                      ("left", W, True, range(W)), ("right", W, True, range(W - 1, -1, -1))):
        k = 0
        for i in order:
            if not blank(line(i, vertical)):
                break
            k += 1
        if 0.02 <= k / n < 0.5:
            out[edge] = round(100 * k / n, 1)
    return out


def analyse(grid: dict, prefer: str | None = None) -> dict:
    """Everything compose.py needs, from a pixel grid {w, h, W, H, px}."""
    detail = detail_map(grid)
    pal = palette(grid)
    rl = roles(pal)
    light_text, dark_text = text_colours(rl)
    if prefer == "panel":
        zone = "panel"
        box = None
    else:
        scores = {z: zone_score(grid, detail, b) for z, b in ZONES.items() if z != "centre" or prefer == "centre"}
        best = min(scores, key=scores.get)
        zone = prefer if prefer in scores and scores[prefer] <= scores[best] * 1.3 else best
        box = ZONES[zone]
    words = band(grid, box, light_text, dark_text, rl, q=WORDS_Q) if box else {"text": dark_text, "tone": "panel", "shade": rl["light"], "alpha": 1.0}
    out = {
        "schema": "behim.art/1", "width": grid["w"], "height": grid["h"], "aspect": round(grid["w"] / grid["h"], 4),
        "zone": zone, "zone_box": [round(v * 100, 1) for v in box] if box else None,
        # words at the top share their shade with the menu, so the menu takes the same tone
        "words": words, "nav": band(grid, NAV_BAND, light_text, dark_text, rl, words["tone"] if zone == "top" else None, WORDS_Q),
        "cards": band(grid, CARD_BAND, light_text, dark_text, rl, q=CARDS_Q),
        "focal": focal(grid, detail, box), "spots": hotspots(grid, detail, box),
        "palette": pal, "roles": rl, "text_light": light_text, "text_dark": dark_text,
    }
    notes = []
    if prefer and prefer != zone:
        notes.append(f"the painting is busier at {prefer} than at {zone}, so the words go {zone}")
    strips = bars(grid)
    if strips:
        out["bars"] = strips
        notes.append("blank strip along the " + ", ".join(f"{k} ({v}%)" for k, v in strips.items())
                     + ": crop it off or paint again, or the page shows a band of empty colour")
    if notes:
        out["note"] = "; ".join(notes)
    return out


def read_art(path: Path, prefer: str | None = None, exe: str | None = None) -> dict:
    grid = read_pixels(path, exe)
    res = analyse(grid, prefer)
    res["file"] = path.name
    return res


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Read a painting: calm zone, text colour, shade, focal point and palette.")
    ap.add_argument("image")
    ap.add_argument("--zone", choices=["left", "right", "top", "centre", "panel"], help="preferred zone (kept unless clearly busier)")
    ap.add_argument("--browser", help="path to Chrome, Edge or Chromium")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    try:
        res = read_art(Path(a.image), a.zone, a.browser)
    except bc.CheckError as ex:
        print(f"art_read: {ex}", file=sys.stderr)
        return 2
    if a.json:
        print(json.dumps(res, indent=2))
        return 0
    w = res["words"]
    print(f"{res['file']}: {res['width']} x {res['height']}")
    print(f"  words: {res['zone']}, {w['tone']}, text {w['text']}, shade {w.get('shade')} at {w.get('alpha')} "
          f"(contrast {w.get('before')} -> {w.get('after')})")
    spots = ", ".join(f"{s['x']}% {s['y']}%" for s in res["spots"])
    print(f"  focal point {res['focal']['x']}% {res['focal']['y']}%; spots {spots}")
    print(f"  palette {' '.join(c['hex'] for c in res['palette'])}; accent {res['roles']['accent']}")
    if res.get("note"):
        print(f"  note: {res['note']}")
    return 0


if __name__ == "__main__":
    from behim_lib import utf8_output  # print UTF-8 on Windows too

    utf8_output()
    sys.exit(main())
