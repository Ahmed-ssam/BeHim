"""PNG decoding, palette extraction, palette comparison and SVG linting.

Fixtures are generated here with a minimal PNG encoder, so every filter type
and colour type is exercised against known pixel values.
"""

import json
import shutil
import struct
import tempfile
import unittest
import zlib
from pathlib import Path

from tests.helpers import ROOT
import analyze_palette
import compare_palette
import image_io
import svg_check


def _chunk(tag: bytes, data: bytes) -> bytes:
    return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)


def _paeth(a, b, c):
    p = a + b - c
    pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
    return a if pa <= pb and pa <= pc else (b if pb <= pc else c)


def write_png(path, width, height, rows, colour_type=2, filters=(0,), palette=None, trns=None):
    """rows: list of lists of channel tuples. Each row uses filters[y % len(filters)]."""
    channels = {0: 1, 2: 3, 3: 1, 4: 2, 6: 4}[colour_type]
    raw = bytearray()
    prev = bytes(width * channels)
    for y, row in enumerate(rows):
        line = bytes(v for px in row for v in px)
        f = filters[y % len(filters)]
        out = bytearray()
        for i, v in enumerate(line):
            left = line[i - channels] if i >= channels else 0
            up = prev[i]
            ul = prev[i - channels] if i >= channels else 0
            pred = {0: 0, 1: left, 2: up, 3: (left + up) >> 1, 4: _paeth(left, up, ul)}[f]
            out.append((v - pred) & 0xFF)
        raw += bytes([f]) + out
        prev = line
    data = b"\x89PNG\r\n\x1a\n" + _chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, colour_type, 0, 0, 0))
    if palette:
        data += _chunk(b"PLTE", bytes(v for c in palette for v in c))
    if trns:
        data += _chunk(b"tRNS", bytes(trns))
    data += _chunk(b"IDAT", zlib.compress(bytes(raw))) + _chunk(b"IEND", b"")
    Path(path).write_bytes(data)


class Tmp(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="behim-exec-"))

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)


class PngTests(Tmp):
    def _gradient_rows(self, w, h):
        return [[((x * 37 + y * 11) % 256, (x * 5 + y * 53) % 256, (x * y) % 256) for x in range(w)] for y in range(h)]

    def test_every_filter_type_roundtrips(self):
        rows = self._gradient_rows(9, 10)
        for filters in [(0,), (1,), (2,), (3,), (4,), (0, 1, 2, 3, 4)]:
            with self.subTest(filters=filters):
                p = self.tmp / f"f{''.join(map(str, filters))}.png"
                write_png(p, 9, 10, rows, 2, filters)
                w, h, px = image_io.read_png(p)
                self.assertEqual((w, h), (9, 10))
                self.assertEqual([q[:3] for q in px], [c for row in rows for c in row])
                self.assertTrue(all(q[3] == 255 for q in px))

    def test_rgba_grey_and_palette(self):
        p = self.tmp / "rgba.png"
        write_png(p, 2, 1, [[(10, 20, 30, 0), (40, 50, 60, 200)]], 6, (4,))
        self.assertEqual(image_io.read_png(p)[2], [(10, 20, 30, 0), (40, 50, 60, 200)])
        p = self.tmp / "grey.png"
        write_png(p, 2, 1, [[(7,), (250,)]], 0)
        self.assertEqual(image_io.read_png(p)[2], [(7, 7, 7, 255), (250, 250, 250, 255)])
        p = self.tmp / "pal.png"
        write_png(p, 3, 1, [[(0,), (1,), (2,)]], 3, palette=[(255, 0, 0), (0, 255, 0), (0, 0, 255)], trns=[255, 128])
        self.assertEqual(image_io.read_png(p)[2], [(255, 0, 0, 255), (0, 255, 0, 128), (0, 0, 255, 255)])

    def test_rejects_non_png_and_interlaced(self):
        p = self.tmp / "x.png"
        p.write_bytes(b"not a png")
        with self.assertRaises(image_io.InputError):
            image_io.read_png(p)
        data = b"\x89PNG\r\n\x1a\n" + _chunk(b"IHDR", struct.pack(">IIBBBBB", 1, 1, 8, 2, 0, 0, 1)) + _chunk(b"IEND", b"")
        p.write_bytes(data)
        with self.assertRaisesRegex(image_io.InputError, "interlaced"):
            image_io.read_png(p)

    def test_non_png_without_pillow_message(self):
        p = self.tmp / "x.jpg"
        p.write_bytes(b"\xff\xd8\xff")
        try:
            import PIL  # noqa: F401
            self.skipTest("Pillow installed; message path not exercised")
        except ImportError:
            pass
        with self.assertRaisesRegex(image_io.InputError, "Pillow"):
            image_io.read_image(p)


class ColourMathTests(unittest.TestCase):
    def test_hex_roundtrip(self):
        self.assertEqual(image_io.rgb_to_hex(image_io.hex_to_rgb("#abc")), "#AABBCC")

    def test_lab_reference_values(self):
        L, a, b = image_io.rgb_to_lab((255, 255, 255))
        self.assertAlmostEqual(L, 100, delta=0.05)
        self.assertAlmostEqual(a, 0, delta=0.05)
        self.assertAlmostEqual(image_io.rgb_to_lab((0, 0, 0))[0], 0, delta=0.01)
        self.assertAlmostEqual(image_io.delta_e((10, 20, 30), (10, 20, 30)), 0)
        self.assertGreater(image_io.delta_e((255, 0, 0), (0, 0, 255)), 100)


class AnalyzePaletteTests(Tmp):
    def _two_colour(self, name, a, b, ratio_a=3):
        rows = [[a if (x % (ratio_a + 1)) else b for x in range(40)] for _ in range(20)]
        p = self.tmp / name
        write_png(p, 40, 20, rows, 2, (0, 1, 4))
        return p

    def test_shares_and_hexes(self):
        p = self._two_colour("rb.png", (200, 30, 30), (30, 60, 200))
        r = analyze_palette.extract([str(p)], 4)
        hexes = {s["hex"]: s["share"] for s in r["swatches"]}
        self.assertEqual(set(hexes), {"#C81E1E", "#1E3CC8"})
        self.assertAlmostEqual(hexes["#C81E1E"], 0.75, places=2)
        self.assertEqual(r["swatches"][0]["role_hint"], "dominant")
        self.assertEqual(r["suggested"]["temperature"], "warm")

    def test_neutral_low_key(self):
        p = self._two_colour("dark.png", (20, 20, 22), (40, 40, 40))
        r = analyze_palette.extract([str(p)], 4)
        self.assertEqual(r["suggested"]["temperature"], "neutral")
        self.assertEqual(r["suggested"]["value_key"], "low_key")
        self.assertEqual(r["suggested"]["saturation"], "very_low")

    def test_deterministic(self):
        p = self._two_colour("d.png", (120, 200, 90), (250, 240, 200))
        self.assertEqual(analyze_palette.extract([str(p)], 6), analyze_palette.extract([str(p)], 6))

    def test_dna_block_validates(self):
        from behim_lib import validate_dna
        from tests.helpers import DNA_FIX, load
        p = self._two_colour("v.png", (200, 30, 30), (240, 235, 220))
        block = analyze_palette.dna_block(analyze_palette.extract([str(p)], 4), "ref-01")
        dna = load(DNA_FIX / "valid-geometric.json")
        dna["visual_language"]["color"] = block
        errors, _ = validate_dna(dna)
        self.assertEqual(errors, [])

    def test_crisp_accent_survives_antialiased_edges(self):
        # paper background, a 6x6 brand-red block, and a 1px ring of pink edge pixels
        paper, red = (244, 241, 234), (200, 32, 42)
        rows = []
        for y in range(30):
            row = []
            for x in range(30):
                if 12 <= x < 18 and 12 <= y < 18:
                    row.append(red)
                elif 11 <= x < 19 and 11 <= y < 19:
                    row.append(((x * 7 + y * 3) % 40 + 200, 120 + (x + y) % 30, 125))
                else:
                    row.append(paper)
            rows.append(row)
        p = self.tmp / "aa.png"
        write_png(p, 30, 30, rows, 2)
        hexes = [s["hex"] for s in analyze_palette.extract([str(p)])["swatches"]]
        self.assertEqual(hexes[0], "#F4F1EA")
        self.assertIn("#C8202A", hexes)  # exact brand colour, not an average with its edges

    def test_transparent_pixels_ignored(self):
        p = self.tmp / "t.png"
        write_png(p, 2, 1, [[(255, 0, 0, 255), (0, 0, 255, 0)]], 6)
        r = analyze_palette.extract([str(p)], 2)
        self.assertEqual([s["hex"] for s in r["swatches"]], ["#FF0000"])


class ComparePaletteTests(Tmp):
    def _dna(self):
        p = self.tmp / "dna.json"
        p.write_text(json.dumps({"visual_language": {"color": {"palette": {"swatches": [
            {"hex": "#F3EEE4", "role": "background"}, {"hex": "#1C1A17", "role": "text"}, {"hex": "#B8461B", "role": "accent"}]}}}}), encoding="utf-8")
        return p

    def test_css_on_and_off_palette(self):
        css = self.tmp / "s.css"
        css.write_text("body{color:#1c1a17;background:#F3EEE5}.x{color:#7c3aed}.y{border-color:#b8461b}", encoding="utf-8")
        r = compare_palette.compare(str(self._dna()), [str(css)])
        off = [o["colour"] for o in r["off_palette"]]
        self.assertEqual(off, ["#7C3AED"])  # generic purple flagged
        self.assertEqual(r["unused_dna_swatches"], [])

    def test_unused_swatch_and_exit_code(self):
        css = self.tmp / "s.css"
        css.write_text("a{color:#1C1A17}", encoding="utf-8")
        r = compare_palette.compare(str(self._dna()), [str(css)])
        self.assertEqual({u["hex"] for u in r["unused_dna_swatches"]}, {"#F3EEE4", "#B8461B"})
        import io
        from contextlib import redirect_stdout
        with redirect_stdout(io.StringIO()):
            self.assertEqual(compare_palette.main(["--dna", str(self._dna()), str(css), "--json"]), 0)

    def test_dna_without_palette(self):
        p = self.tmp / "nopal.json"
        p.write_text("{}", encoding="utf-8")
        with self.assertRaises(compare_palette.InputError):
            compare_palette.compare(str(p), [str(p)])


class SvgCheckTests(Tmp):
    def _svg(self, name, body):
        p = self.tmp / name
        p.write_text(body, encoding="utf-8")
        return p

    def test_clean_site_logo_passes_logo_mode(self):
        # A header logo for a site: flat shapes, a title, two inks (the former Halde example mark).
        p = self._svg("site-logo.svg", '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 120 120" role="img" '
                      'aria-labelledby="t"><title id="t">Site logo</title>'
                      '<rect x="12" y="12" width="22" height="96" fill="#111111"/>'
                      '<rect x="12" y="12" width="96" height="16" fill="#111111"/>'
                      '<rect x="94" y="12" width="14" height="58" fill="#111111"/>'
                      '<rect x="40" y="64" width="38" height="38" fill="#C8202A"/></svg>')
        r = svg_check.check(p, logo=True)
        self.assertEqual(r["errors"], [])
        self.assertEqual(r["warnings"], [])
        self.assertEqual(r["colours"], ["#111111", "#c8202a"])

    def test_script_and_handlers_rejected(self):
        p = self._svg("bad.svg", '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 10 10"><title>x</title><script>alert(1)</script><rect onclick="x()" width="1" height="1"/></svg>')
        r = svg_check.check(p)
        self.assertTrue(any("<script>" in e for e in r["errors"]))
        self.assertTrue(any("onclick" in e for e in r["errors"]))

    def test_doctype_refused(self):
        p = self._svg("ent.svg", '<?xml version="1.0"?><!DOCTYPE svg [<!ENTITY a "aaaa">]><svg xmlns="http://www.w3.org/2000/svg">&a;</svg>')
        r = svg_check.check(p)
        self.assertTrue(any("DOCTYPE" in e for e in r["errors"]))

    def test_logo_rules(self):
        p = self._svg("l.svg", '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 10 10"><text x="0" y="5">Hi</text><path d="M0 0 L10 10" stroke="#000" fill="none"/><linearGradient id="g"/></svg>')
        r = svg_check.check(p, logo=True)
        self.assertTrue(any("<text>" in e for e in r["errors"]))
        self.assertTrue(any("<title>" in e for e in r["errors"]))
        self.assertTrue(any("strokes" in w for w in r["warnings"]))
        self.assertTrue(any("gradients" in w for w in r["warnings"]))
        r2 = svg_check.check(p, logo=False)
        self.assertFalse(any("<text>" in e for e in r2["errors"]))

    def test_missing_viewbox_and_malformed(self):
        r = svg_check.check(self._svg("nv.svg", '<svg xmlns="http://www.w3.org/2000/svg" width="10"><title>t</title></svg>'))
        self.assertTrue(any("viewBox" in w for w in r["warnings"]))
        r = svg_check.check(self._svg("mal.svg", "<svg><rect></svg>"))
        self.assertTrue(any("well-formed" in e for e in r["errors"]))


if __name__ == "__main__":
    unittest.main()
