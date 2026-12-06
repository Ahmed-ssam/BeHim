"""Painted pages (D-024): the painting brief, reading a painting, the painted hero, the PNG reader and the pixel check.

The browser tests at the end run only with BEHIM_BROWSER_TESTS=1 (they start Chrome or Edge and take about a minute).
"""

from __future__ import annotations

import contextlib
import datetime as _dt
import io
import json
import os
import random
import re
import struct
import tempfile
import unittest
import zlib
from pathlib import Path

from tests.helpers import FIXTURES, SKILL

import art_read
import browser_check
import compose
import masterpage
import paint_brief
import pngread
from behim_lib import InputError
from contrast_check import contrast_ratio

CONTENT = json.loads((FIXTURES / "pages" / "plinth.json").read_text(encoding="utf-8"))
FORMATS = list(paint_brief.FORMATS)
HERO_CLASS = {"plain": "dr-hero", "gilded": "kl-hero", "album": "hk-hero", "poster": "lt-hero", "book": "bd-hero", "temple": "kt-hero",
              "panel": "mu-hero", "composition": "pm-hero", "tapestry": "mo-hero"}


# ----------------------------------------------------------------------------- helpers

def grid_of(W: int, H: int, fn) -> dict:
    """A pixel grid like art_read.read_pixels returns, from fn(x, y) -> (r, g, b)."""
    return {"w": W * 12, "h": H * 12, "W": W, "H": H, "px": [fn(x, y) for y in range(H) for x in range(W)]}


def noise(seed: int):
    r = random.Random(seed)
    return lambda: (r.randrange(256), r.randrange(256), r.randrange(256))


def calm_left(W=48, H=27, seed=1):
    """A dark, plain left half and a busy, bright right half."""
    n = noise(seed)
    return grid_of(W, H, lambda x, y: (30, 34, 48) if x < W * 0.5 else n())


def calm_top(W=48, H=27, seed=2):
    """A pale, plain upper half and a busy lower half."""
    n = noise(seed)
    return grid_of(W, H, lambda x, y: (236, 230, 218) if y < H * 0.5 else n())


def png_bytes(w: int, h: int, px: list[tuple], channels: int = 3, filters=(0,)) -> bytes:
    """A PNG written by hand, cycling through the given row filters, so the reader is tested on every one."""
    def paeth(a, b, c):
        p = a + b - c
        pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
        return a if pa <= pb and pa <= pc else b if pb <= pc else c

    raw_rows = []
    for y in range(h):
        row = []
        for x in range(w):
            p = px[y * w + x]
            row += [p[0]] if channels == 1 else list(p[:3]) + ([255] if channels == 4 else [])
        raw_rows.append(row)
    out, prev = bytearray(), [0] * (w * channels)
    for y, row in enumerate(raw_rows):
        f = filters[y % len(filters)]
        n = channels
        if f == 0:
            enc = row
        elif f == 1:
            enc = [(row[i] - (row[i - n] if i >= n else 0)) & 255 for i in range(len(row))]
        elif f == 2:
            enc = [(row[i] - prev[i]) & 255 for i in range(len(row))]
        elif f == 3:
            enc = [(row[i] - (((row[i - n] if i >= n else 0) + prev[i]) // 2)) & 255 for i in range(len(row))]
        else:
            enc = [(row[i] - paeth(row[i - n] if i >= n else 0, prev[i], prev[i - n] if i >= n else 0)) & 255 for i in range(len(row))]
        out += bytes([f] + enc)
        prev = row
    ctype = {1: 0, 3: 2, 4: 6}[channels]

    def chunk(kind: bytes, data: bytes) -> bytes:
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)

    return (pngread.SIGNATURE + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, ctype, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(bytes(out))) + chunk(b"IEND", b""))


def vars_of(page: str) -> dict:
    block = re.search(r"body\.m--painted \{(.*?)\n\}", page, re.S).group(1)
    return dict(re.findall(r"(--pt-[a-z0-9-]+): ([^;]+);", block))


def painted(master: str, art: dict, palette: str | None = None) -> str:
    art = dict(art, _src="page-art.png")
    return masterpage.compose_master(CONTENT, {"master": master, "palette": palette, "seed": "t"}, compose.check_content, art)


# ----------------------------------------------------------------------------- the painting brief

class PaintBriefTests(unittest.TestCase):
    def test_every_master_has_a_painting_block_and_a_brief_in_every_format(self):
        for mid in masterpage.list_masters():
            for fmt in FORMATS:
                with self.subTest(master=mid, format=fmt):
                    b = paint_brief.build(mid, "a pottery studio's kilns and drying shelves", fmt)
                    self.assertEqual(b["schema"], "behim.paint/1")
                    self.assertIn(b["texture"], masterpage.TEXTURES)
                    self.assertIn("Do not include:", b["prompt"])
                    self.assertIn("signature", b["prompt"])
                    self.assertIn("likeness of any real person", b["prompt"])
                    self.assertEqual(paint_brief.protected_names(b["prompt"]), [])
                    self.assertNotIn("A new, original a ", b["prompt"])

    def test_an_artist_is_named_only_a_hundred_years_after_death(self):
        limit = _dt.date.today().year - 100
        for mid in masterpage.list_masters():
            m = masterpage.load_master(mid)
            prompt = paint_brief.build(mid, "a bakery at dawn")["prompt"]
            years = [int(y) for y in re.findall(r"\b(\d{4})\b", m["years"])]
            surname = m["name"].split()[-1]
            with self.subTest(master=mid):
                if m["paint"].get("named"):
                    self.assertGreaterEqual(len(years), 2)
                    self.assertLessEqual(years[1], limit, f"{m['name']} died {years[1]}: too recent to name")
                    self.assertIn(f"in the manner of {m['paint']['named_as']}", prompt)
                else:
                    self.assertNotIn("in the manner of", prompt)
                    self.assertNotIn(surname, prompt)

    def test_a_protected_artist_in_the_subject_is_refused(self):
        for subject in ("a desert in the style of Salvador Dalí", "MAGRITTE's bowler hats over a bakery", "a pop poster like Warhol"):
            with self.subTest(subject=subject), self.assertRaises(InputError):
                paint_brief.build("surrealist-dreamscape", subject)

    def test_names_are_matched_as_words(self):
        self.assertEqual(paint_brief.protected_names("a border of dalias and dahlias by a hopperless mill"), [])
        self.assertEqual(paint_brief.protected_names("after Dalí"), ["dali"])

    def test_the_zone_follows_the_master_unless_given(self):
        self.assertEqual(paint_brief.build("william-morris", "hedgerow plants")["zone"], "panel")
        b = paint_brief.build("gustav-klimt", "a jeweller's bench", zone="right")
        self.assertEqual(b["zone"], "right")
        self.assertIn("Keep the right two-fifths", b["prompt"])
        self.assertIn("main subject left of centre", b["prompt"])

    def test_the_instructions_name_only_real_compose_flags(self):
        real = set(re.findall(r'add_argument\("(--[a-z-]+)"', (SKILL / "scripts" / "compose.py").read_text(encoding="utf-8")))
        for fmt in FORMATS:
            steps = paint_brief.as_markdown(paint_brief.build("gustav-klimt", "a jeweller's bench", fmt)).split("## Prompt")[0]
            with self.subTest(format=fmt):
                self.assertTrue(set(re.findall(r"(?<![\w-])--[a-z-]+", steps)) <= real, steps)
                self.assertEqual("--art " in steps, fmt == "hero")

    def test_cli_writes_json(self):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            code = paint_brief.main(["--master", "katsushika-hokusai", "--subject", "a harbour at first light", "--json"])
        self.assertEqual(code, 0)
        b = json.loads(buf.getvalue())
        self.assertEqual(b["master"], "katsushika-hokusai")
        self.assertIn("harbour at first light", b["prompt"])

    def test_cli_refuses_a_protected_subject(self):
        with contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(paint_brief.main(["--master", "gustav-klimt", "--subject", "a portrait by Kahlo"]), 2)


# ----------------------------------------------------------------------------- reading a painting

class ArtReadTests(unittest.TestCase):
    def test_the_words_go_where_the_painting_is_calm(self):
        a = art_read.analyse(calm_left())
        self.assertEqual(a["zone"], "left")
        self.assertEqual(a["words"]["tone"], "light-on-dark")
        self.assertGreaterEqual(a["words"]["after"], art_read.TARGET)
        self.assertGreater(a["focal"]["x"], 50)  # the subject is on the busy side
        b = art_read.analyse(calm_top())
        self.assertEqual(b["zone"], "top")
        self.assertEqual(b["words"]["tone"], "dark-on-light")

    def test_a_preferred_zone_gives_way_when_it_is_clearly_busier(self):
        a = art_read.analyse(calm_top(), prefer="left")
        self.assertEqual(a["zone"], "top")
        self.assertIn("busier at left", a["note"])
        self.assertEqual(art_read.analyse(calm_left(), prefer="left")["zone"], "left")

    def test_at_the_top_the_menu_takes_the_words_tone(self):
        a = art_read.analyse(calm_top())
        self.assertEqual(a["nav"]["tone"], a["words"]["tone"])

    def test_a_panel_painting_keeps_the_panel(self):
        a = art_read.analyse(calm_left(), prefer="panel")
        self.assertEqual(a["zone"], "panel")
        self.assertIsNone(a["zone_box"])

    def test_the_shade_is_solved_for_the_worst_pixels(self):
        alpha, before, after = art_read.shade_needed([(255, 255, 255)] * 40, "#ffffff", "#000000")
        self.assertGreater(alpha, 0.5)
        self.assertGreaterEqual(after, art_read.TARGET)
        self.assertLess(before, 1.1)
        self.assertEqual(art_read.shade_needed([(0, 0, 0)] * 40, "#ffffff", "#000000")[0], 0.0)
        # one bright pixel in a hundred is ignored at q=0.95, but not at q=0.995
        px = [(10, 10, 10)] * 99 + [(255, 255, 255)]
        self.assertEqual(art_read.shade_needed(px, "#ffffff", "#000000", q=0.95)[0], 0.0)
        self.assertGreater(art_read.shade_needed(px, "#ffffff", "#000000", q=0.995)[0], 0.5)

    def test_blank_strips_at_the_edges_are_reported(self):
        g = calm_left()
        W, H = g["W"], g["H"]
        g["px"] = [(255, 255, 255) if y >= H - 3 else p for y in range(H) for x, p in zip(range(W), g["px"][y * W:(y + 1) * W])]
        a = art_read.analyse(g)
        self.assertEqual(a["bars"], {"bottom": round(100 * 3 / H, 1)})
        self.assertIn("blank strip along the bottom", a["note"])
        self.assertNotIn("bars", art_read.analyse(calm_left()))

    def test_the_palette_is_stable_and_has_roles(self):
        g = calm_left()
        p1, p2 = art_read.palette(g), art_read.palette(g)
        self.assertEqual(p1, p2)
        self.assertAlmostEqual(sum(c["share"] for c in p1), 1.0, delta=0.01)
        self.assertEqual([c["lum"] for c in p1], sorted(c["lum"] for c in p1))
        rl = art_read.roles(p1)
        self.assertEqual(set(rl), {"deep", "shade", "mid", "light", "accent"})
        light, dark = art_read.text_colours(rl)
        self.assertGreaterEqual(art_read.lum(art_read.rgb_of(light)), 0.78)
        self.assertLessEqual(art_read.lum(art_read.rgb_of(dark)), 0.02)


# ----------------------------------------------------------------------------- the painted hero

class PaintedPageTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.left = art_read.analyse(calm_left())
        cls.top = art_read.analyse(calm_top())

    def test_every_master_takes_a_painting(self):
        for mid in masterpage.list_masters():
            with self.subTest(master=mid):
                page = painted(mid, self.left)
                tex = masterpage.load_master(mid)["paint"]["texture"]
                self.assertIn(f"m--painted pt-tex--{tex}", page)
                self.assertIn('class="pt-hero pt-hero--left"', page)
                self.assertIn('<img src="page-art.png" alt=""', page)
                self.assertEqual(page.count("<h1"), 1)
                self.assertIn('class="pt-band"', page)
                arch_hero = HERO_CLASS[masterpage.load_master(mid)["architecture"]]
                self.assertNotIn(f'<section class="{arch_hero}', page)  # the painting replaces the drawn hero

    def test_zones_reach_the_page(self):
        for zone, art in (("top", self.top), ("panel", art_read.analyse(calm_left(), prefer="panel"))):
            with self.subTest(zone=zone):
                self.assertIn(f'class="pt-hero pt-hero--{zone}"', painted("katsushika-hokusai", art))
        # at the top the facts share the buttons' row
        page = painted("katsushika-hokusai", self.top)
        self.assertRegex(page, r'<div class="m-actions pt-actions">.*?<ul class="pt-facts">.*?</ul></div>')

    def test_the_painting_colours_join_the_dealt_palette(self):
        page = painted("gustav-klimt", self.left)
        meta = json.loads(re.search(r'<script type="application/json" id="behim-deal">(.*?)</script>', page).group(1))
        for c in self.left["palette"]:
            self.assertIn(c["hex"], meta["colours"])
        self.assertEqual(meta["painted"]["zone"], "left")
        self.assertEqual(meta["painted"]["texture"], "gold")

    def test_panes_open_real_sections(self):
        page = painted("alphonse-mucha", self.left)
        hrefs = re.findall(r'<a class="pt-pane" href="#([^"]+)"', page)
        self.assertTrue(1 <= len(hrefs) <= 4)
        for h in hrefs:
            self.assertIn(f'id="{h}"', page)

    def test_colours_written_for_the_page_are_legible(self):
        for mid in ("surrealist-dreamscape", "gustav-klimt", "william-morris", "piet-mondrian"):
            for art in (self.left, self.top, art_read.analyse(calm_left(), prefer="panel")):
                with self.subTest(master=mid, zone=art["zone"]):
                    v = vars_of(painted(mid, art))
                    self.assertGreaterEqual(contrast_ratio(v["--pt-btn-text"], v["--pt-btn"]), 5.2)
                    self.assertGreaterEqual(contrast_ratio(v["--pt-ptext"], v["--pt-deep"]), 7)
                    if art["zone"] == "panel":
                        self.assertGreaterEqual(contrast_ratio(v["--pt-wtext"], v["--pt-leaf"]), 7)

    def test_the_palette_nearest_the_painting_is_chosen(self):
        m = masterpage.load_master("william-morris")
        second = m["palettes"][1]
        hexes = sorted(set(second["colours"].values()))
        fake = {"palette": [{"hex": h, "share": 1 / len(hexes)} for h in hexes]}
        self.assertEqual(masterpage.closest_palette(m, fake)["id"], second["id"])
        self.assertEqual(masterpage.closest_palette(m, fake, m["palettes"][0]["id"])["id"], m["palettes"][0]["id"])

    def test_legible_pushes_the_ground_away_from_the_text(self):
        bg, fg = masterpage.legible("#888888", ["#ffffff", "#111111"], 7)
        self.assertGreaterEqual(contrast_ratio(fg, bg), 7)

    def test_the_rough_edge_is_the_same_every_run(self):
        self.assertEqual(painted("william-morris", self.left), painted("william-morris", self.left))


class ComposeArtCliTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="behim-art-"))
        (self.tmp / "content.json").write_text(json.dumps(CONTENT), encoding="utf-8")
        g = calm_left(16, 9)
        (self.tmp / "hero.png").write_bytes(png_bytes(16, 9, g["px"]))
        (self.tmp / "art.json").write_text(json.dumps(art_read.analyse(g)), encoding="utf-8")

    def run_compose(self, *extra) -> tuple[int, str]:
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = compose.main([str(self.tmp / "content.json"), "--out", str(self.tmp / "site" / "index.html"), *extra])
        return code, out.getvalue() + err.getvalue()

    def test_the_painting_is_copied_next_to_the_page(self):
        (self.tmp / "site").mkdir()
        code, text = self.run_compose("--master", "william-morris", "--art", str(self.tmp / "hero.png"), "--art-read", str(self.tmp / "art.json"))
        self.assertEqual(code, 0, text)
        self.assertTrue((self.tmp / "site" / "index-art.png").is_file())
        page = (self.tmp / "site" / "index.html").read_text(encoding="utf-8")
        self.assertIn('<img src="index-art.png"', page)
        self.assertIn("painted hero", text)

    def test_art_needs_a_master(self):
        (self.tmp / "deal.json").write_text(json.dumps({"schema": "behim.deal/1", "style_name": "x"}), encoding="utf-8")
        code, text = self.run_compose("--deal", str(self.tmp / "deal.json"), "--art", str(self.tmp / "hero.png"))
        self.assertEqual(code, 2)
        self.assertIn("needs a master", text)

    def test_art_must_be_an_image(self):
        (self.tmp / "hero.gif").write_bytes(b"GIF89a")
        code, text = self.run_compose("--master", "gustav-klimt", "--art", str(self.tmp / "hero.gif"))
        self.assertEqual(code, 2)
        self.assertIn("PNG, JPEG or WebP", text)


# ----------------------------------------------------------------------------- the PNG reader

class PngReadTests(unittest.TestCase):
    def test_every_filter_and_colour_type_decodes(self):
        r = random.Random(7)
        w, h = 11, 10
        px = [(r.randrange(256), r.randrange(256), r.randrange(256)) for _ in range(w * h)]
        for channels in (3, 4):
            with self.subTest(channels=channels):
                self.assertEqual(pngread.decode(png_bytes(w, h, px, channels, (0, 1, 2, 3, 4))), (w, h, px))
        grey = [(v, v, v) for v, _, _ in px]
        self.assertEqual(pngread.decode(png_bytes(w, h, grey, 1, (4, 3, 2, 1, 0))), (w, h, grey))

    def test_not_a_png_is_refused(self):
        with self.assertRaises(ValueError):
            pngread.decode(b"GIF89a....")


# ----------------------------------------------------------------------------- in a real browser (opt-in)

@unittest.skipUnless(os.environ.get("BEHIM_BROWSER_TESTS") == "1" and browser_check.find_browser(None),
                     "set BEHIM_BROWSER_TESTS=1 (needs Chrome, Edge or Chromium)")
class PaintedInBrowserTests(unittest.TestCase):
    def test_a_painted_page_reads_and_passes_on_real_pixels(self):
        tmp = Path(tempfile.mkdtemp(prefix="behim-art-browser-"))
        g = calm_left(160, 90, seed=3)
        (tmp / "hero.png").write_bytes(png_bytes(160, 90, g["px"], 3, (0, 1, 2, 4)))
        art = compose.read_painting(tmp / "hero.png", tmp / "index.html", "gustav-klimt", "left")
        self.assertEqual(art["zone"], "left")
        page = masterpage.compose_master(CONTENT, {"master": "gustav-klimt", "seed": "t"}, compose.check_content, art)
        (tmp / "index.html").write_text(page, encoding="utf-8")
        res = browser_check.run(tmp / "index.html", [1440, 390], None, None, browser_check.find_browser(None))
        self.assertGreater(res.get("art_text", 0), 0)
        self.assertEqual([f for f in res["findings"] if f["check"] == "contrast-art" and f["level"] == "FAIL"], [])

    def test_unreadable_text_over_a_picture_fails(self):
        tmp = Path(tempfile.mkdtemp(prefix="behim-art-browser-"))
        (tmp / "bg.png").write_bytes(png_bytes(4, 4, [(245, 245, 240)] * 16))
        (tmp / "index.html").write_text(
            '<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">'
            '<title>t</title></head><body style="margin:0"><main><section style="position:relative;height:600px">'
            '<img src="bg.png" alt="" style="position:absolute;inset:0;width:100%;height:100%">'
            '<h1 style="position:relative;color:#f4f4f4;font-size:40px;margin:0;padding:80px">Pale words on a pale picture</h1>'
            '</section></main></body></html>', encoding="utf-8")
        res = browser_check.run(tmp / "index.html", [1440], None, None, browser_check.find_browser(None))
        self.assertTrue(any(f["check"] == "contrast-art" and f["level"] == "FAIL" for f in res["findings"]), res["findings"])


if __name__ == "__main__":
    unittest.main()
