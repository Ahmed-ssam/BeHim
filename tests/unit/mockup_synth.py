"""A synthetic page mockup with known fonts and positions, for the opt-in round-trip test in test_mockup.py.

The browser paints a picture (a seeded, procedural dusk landscape: no outside art), sets known Google Fonts on top
of it, and takes two screenshots: the mockup (with the interface) and the clean copy (without it). The layout boxes
come from the page itself, so the test knows the truth it checks mockup.py against.
"""

from __future__ import annotations

import json
import unittest
from pathlib import Path

import mockup

TRUTH = {"serif": "Playfair Display", "sans": "Josefin Sans"}

PAGE = r"""<!doctype html><html lang="en"><head><meta charset="utf-8"><title>synthetic mockup</title>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Playfair+Display:ital,wght@0,400;1,400&family=Josefin+Sans:wght@400;600&display=swap">
<style>
html, body { margin: 0; width: 1536px; height: 1024px; overflow: hidden; background: #000; }
canvas { position: absolute; left: 0; top: 0; }
.t { position: absolute; white-space: nowrap; line-height: 1; color: #f6f1e7; }
.t > span { display: inline; }
.serif { font-family: "Playfair Display"; }
.sans { font-family: "Josefin Sans"; }
.btn { position: absolute; border-radius: 999px; background: #efe4cf; }
.btn .t { color: #1d1a16; }
.card { position: absolute; border-radius: 22px; background: rgba(12, 16, 26, 0.58); border: 1px solid rgba(255, 255, 255, 0.5); }
.card .thumb { position: absolute; border-radius: 4px; }
svg { position: absolute; }
body.clean .ui { visibility: hidden; }
</style></head><body>
<canvas id="art" width="1536" height="1024"></canvas>
<div class="ui">
  <div class="t sans" style="left:150px;top:28px;font-size:32px;font-weight:600"><span id="logo">Halden</span></div>
  <div class="t sans" style="left:604px;top:38px;font-size:21px"><span id="link0">Home</span></div>
  <div class="t sans" style="left:712px;top:38px;font-size:21px"><span id="link1">Rooms</span></div>
  <div class="t sans" style="left:828px;top:38px;font-size:21px"><span id="link2">Visit</span></div>
  <svg id="search" style="left:1262px;top:28px;width:34px;height:34px" viewBox="0 0 24 24"><circle cx="10.5" cy="10.5" r="6.6" fill="none" stroke="#f6f1e7" stroke-width="2.3"/><path d="m15.4 15.4 5.4 5.4" stroke="#f6f1e7" stroke-width="2.6" stroke-linecap="round"/></svg>
  <div class="btn" id="navbtn" style="left:1330px;top:22px;width:128px;height:46px"><div class="t sans" style="left:28px;top:14px;font-size:20px"><span id="navbtn-t">Book</span></div></div>
  <div class="t serif" style="left:160px;top:170px;font-size:76px"><span id="h1a">The Hidden</span></div>
  <div class="t serif" style="left:160px;top:282px;font-size:76px;font-style:italic"><span id="h1b">Harbour</span></div>
  <div class="t sans" style="left:164px;top:412px;font-size:22px"><span id="lead">A small hotel at the end of the bay.</span></div>
  <div class="btn" id="cta" style="left:164px;top:470px;width:236px;height:54px">
    <div class="t sans" style="left:30px;top:18px;font-size:21px"><span id="cta-t">Plan a stay</span></div>
    <svg id="cta-arrow" style="left:178px;top:16px;width:24px;height:22px" viewBox="0 0 24 24"><path d="M3 12h17M13.5 5.5 20 12l-6.5 6.5" fill="none" stroke="#1d1a16" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg>
  </div>
  <div class="card" id="card0" style="left:300px;top:872px;width:420px;height:98px"><canvas class="thumb" id="thumb0" width="104" height="66" style="left:28px;top:16px"></canvas>
    <div class="t serif" style="left:156px;top:34px;font-size:30px"><span id="card0-t">The Rooms</span></div></div>
  <div class="card" id="card1" style="left:816px;top:872px;width:420px;height:98px"><canvas class="thumb" id="thumb1" width="104" height="66" style="left:28px;top:16px"></canvas>
    <div class="t serif" style="left:156px;top:34px;font-size:30px"><span id="card1-t">The Harbour</span></div></div>
</div>
<script>
(() => {
  let s = 20261205; const rnd = () => { s |= 0; s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
  const c = document.getElementById('art'), g = c.getContext('2d'), W = 1536, H = 1024;
  const sky = g.createLinearGradient(0, 0, 0, 760);
  sky.addColorStop(0, '#0d1830'); sky.addColorStop(0.45, '#2b2747'); sky.addColorStop(0.8, '#8a4f4f'); sky.addColorStop(1, '#d08a52');
  g.fillStyle = sky; g.fillRect(0, 0, W, H);
  const sun = g.createRadialGradient(1120, 600, 10, 1120, 600, 260);
  sun.addColorStop(0, 'rgba(255,214,150,0.95)'); sun.addColorStop(0.25, 'rgba(255,170,100,0.5)'); sun.addColorStop(1, 'rgba(255,140,90,0)');
  g.fillStyle = sun; g.fillRect(800, 300, 640, 600);
  for (let i = 0; i < 90; i++) { g.fillStyle = 'rgba(255,255,255,' + (0.2 + rnd() * 0.5) + ')'; g.fillRect(560 + rnd() * 970, rnd() * 300, 1.5, 1.5); }
  const hills = [['#4a3346', 640, 50, 0.004], ['#2c2232', 700, 60, 0.006], ['#17141c', 780, 70, 0.009]];
  for (const [col, base, amp, f] of hills) { g.fillStyle = col; g.beginPath(); g.moveTo(0, H);
    for (let x = 0; x <= W; x += 8) g.lineTo(x, base + Math.sin(x * f + base) * amp + Math.sin(x * f * 3.1) * amp * 0.3); g.lineTo(W, H); g.fill(); }
  g.fillStyle = 'rgba(255,200,140,0.18)'; for (let i = 0; i < 40; i++) g.fillRect(900 + rnd() * 440, 800 + rnd() * 60, 30 + rnd() * 60, 1.5);
  const d = g.getImageData(0, 0, W, H), p = d.data; for (let i = 0; i < p.length; i += 4) { const n = (rnd() - 0.5) * 10; p[i] += n; p[i + 1] += n; p[i + 2] += n; } g.putImageData(d, 0, 0);
  [[0, 1000, 520], [1, 1180, 700]].forEach(([i, sx, sy]) => document.getElementById('thumb' + i).getContext('2d').drawImage(c, sx, sy, 208, 132, 0, 0, 104, 66));
})();
</script></body></html>
"""

BOXES_JS = r"""
(() => {
  const text = id => { const r = document.createRange(); r.selectNodeContents(document.getElementById(id)); const b = r.getBoundingClientRect(); return [b.left, b.top, b.right, b.bottom]; };
  const el = id => { const b = document.getElementById(id).getBoundingClientRect(); return [b.left, b.top, b.right, b.bottom]; };
  const out = {};
  for (const id of ['logo', 'link0', 'link1', 'link2', 'navbtn-t', 'h1a', 'h1b', 'lead', 'cta-t', 'card0-t', 'card1-t']) out[id] = text(id);
  for (const id of ['search', 'navbtn', 'cta', 'cta-arrow', 'card0', 'card1', 'thumb0', 'thumb1']) out[id] = el(id);
  out.loaded = [...document.fonts].filter(f => f.status === 'loaded').map(f => f.family.replace(/"/g, '') + (f.style === 'italic' ? ' italic' : ''));
  return out;
})()
"""


def _grow(b, dx, dy):
    return [round(b[0] - dx), round(b[1] - dy), round(b[2] + dx), round(b[3] + dy)]


def make_synthetic(folder: Path) -> tuple[Path, dict]:
    """Write mockup.png, clean.png and layout.json into folder. Returns (layout path, the true fonts)."""
    (folder / "synth.html").write_text(PAGE, encoding="utf-8")
    ses = mockup.Session(folder)
    try:
        ses.goto("synth.html", 1536, 1024)
        ses.js("document.fonts.ready.then(() => new Promise(r => setTimeout(r, 500)))")
        b = ses.js(BOXES_JS)
        need = {"Playfair Display", "Playfair Display italic", "Josefin Sans"}
        if not need <= set(b["loaded"]):
            raise unittest.SkipTest("Google Fonts did not load (offline?): " + ", ".join(b["loaded"]))
        ses.shot(folder / "mockup.png")
        ses.js("document.body.classList.add('clean'); new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)))")
        ses.shot(folder / "clean.png")
    finally:
        ses.close()
    t = lambda k, d=4: _grow(b[k], d, 3)  # noqa: E731 - a text box with a little room round the letters
    lay = {
        "schema": "behim.layout/1", "mockup": "mockup.png", "clean": "clean.png", "title": "Halden", "alt": "A dusk landscape over a bay.",
        "nav": {"font": "sans", "logo": {"text": "Halden", "box": t("logo"), "font": "sans"},
                "links": [{"text": "Home", "box": t("link0"), "href": "#top", "current": True},
                          {"text": "Rooms", "box": t("link1"), "href": "#rooms"}, {"text": "Visit", "box": t("link2"), "href": "#visit"}],
                "right": [{"kind": "icon", "icon": "search", "box": _grow(b["search"], 2, 2)},
                          {"kind": "button", "text": "Book", "box": _grow(b["navbtn"], 0, 0), "text_box": t("navbtn-t", 3), "href": "#visit"}]},
        "hero": [{"role": "h1", "font": "serif", "lines": [{"text": "The Hidden", "box": t("h1a", 6)}, {"text": "Harbour", "box": t("h1b", 6), "italic": True}]},
                 {"role": "lead", "font": "sans", "lines": [{"text": "A small hotel at the end of the bay.", "box": t("lead")}]},
                 {"role": "button", "text": "Plan a stay", "box": _grow(b["cta"], 0, 0), "text_box": t("cta-t", 3), "arrow_box": _grow(b["cta-arrow"], 1, 1), "href": "#visit"}],
        "card_font": "serif",
        "cards": [{"box": _grow(b["card0"], 0, 0), "thumb": _grow(b["thumb0"], 0, 0), "title": {"text": "The Rooms", "box": t("card0-t")}, "href": "#rooms"},
                  {"box": _grow(b["card1"], 0, 0), "thumb": _grow(b["thumb1"], 0, 0), "title": {"text": "The Harbour", "box": t("card1-t")}, "href": "#harbour"}],
    }
    path = folder / "layout.json"
    path.write_text(json.dumps(lay, indent=2), encoding="utf-8")
    return path, dict(TRUTH)
