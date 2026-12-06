"""Masters (D-023): data files, profiles, painters, page architectures, brand files and dealing."""

from __future__ import annotations

import contextlib
import io
import json
import random
import re
import tempfile
import unittest
import xml.dom.minidom
from pathlib import Path

from tests.helpers import FIXTURES, SKILL

import compose
import deal
import masterpage
import painters

MASTERS = SKILL / "kit" / "masters"
CONTENT = json.loads((FIXTURES / "pages" / "plinth.json").read_text(encoding="utf-8"))
HERO_CLASS = {"plain": "dr-hero", "gilded": "kl-hero", "album": "hk-hero", "poster": "lt-hero", "book": "bd-hero", "temple": "kt-hero",
              "panel": "mu-hero", "composition": "pm-hero", "tapestry": "mo-hero"}
GF_FAMILIES = 1961  # families in the Google Fonts metadata read on 2026-12-04


def parses(svg_text: str) -> bool:
    xml.dom.minidom.parseString(svg_text)
    return True


class MasterDataTests(unittest.TestCase):
    def setUp(self):
        self.ids = masterpage.list_masters()

    def test_nine_masters(self):
        self.assertEqual(len(self.ids), 9)

    def test_each_master_has_all_its_files(self):
        for mid in self.ids:
            with self.subTest(master=mid):
                for ext in (".json", ".md", ".css"):
                    self.assertTrue((MASTERS / f"{mid}{ext}").is_file(), f"{mid}{ext} is missing")

    def test_master_json(self):
        for mid in self.ids:
            m = masterpage.load_master(mid)
            with self.subTest(master=mid):
                self.assertEqual(m["schema"], "behim.master/1")
                self.assertEqual(m["id"], mid)
                self.assertIn(m["architecture"], masterpage.ARCH)
                self.assertEqual(m["mode"], "homage_with_distance")
                self.assertGreaterEqual(len(m["palettes"]), 2)
                self.assertGreaterEqual(len(m["type"]), 2)
                self.assertTrue(m["devices"] and m["avoid"] and m["motion"] and m["basis"])
                self.assertEqual(set(m["kinds"]), set(deal.KINDS))
                for p in m["palettes"]:
                    for name, hexv in p["colours"].items():
                        self.assertRegex(hexv, r"^#[0-9a-f]{6}$", f"{p['id']}.{name}")

    def test_architectures_are_all_different(self):
        archs = [masterpage.load_master(mid)["architecture"] for mid in self.ids]
        self.assertEqual(len(archs), len(set(archs)))

    def test_fonts_are_rare_and_linked(self):
        # Rare means outside the 600 most used Google Fonts families.
        for mid in self.ids:
            for t in masterpage.load_master(mid)["type"]:
                for role in ("display", "text", "accent"):
                    if role not in t:
                        continue
                    fam, rank = t[role]["family"], t[role]["rank"]
                    with self.subTest(master=mid, font=fam):
                        self.assertIsInstance(rank, int)
                        self.assertGreater(rank, 600, f"{fam} is too common for a master")
                        self.assertLessEqual(rank, GF_FAMILIES)
                        self.assertIn("family=" + fam.replace(" ", "+"), t["href"])
                with self.subTest(master=mid, href=t["href"]):
                    self.assertTrue(t["href"].startswith("https://fonts.googleapis.com/css2?"))

    def test_protected_estates_are_not_named_as_masters(self):
        for mid in self.ids:
            name = masterpage.load_master(mid)["name"].lower()
            for protected in ("dal", "magritte", "chirico", "tanguy", "picasso"):
                with self.subTest(master=mid, name=protected):
                    self.assertNotIn(protected, name)


class MasterProfileTests(unittest.TestCase):
    REQUIRED = ("## The hand", "## Composition", "## Lettering", "## Devices", "## Never", "## Translation",
                "## Motion", "## Becoming checklist", "## Limits", "## References")

    def test_profiles_have_every_section(self):
        for mid in masterpage.list_masters():
            text = (MASTERS / f"{mid}.md").read_text(encoding="utf-8")
            for heading in self.REQUIRED:
                with self.subTest(master=mid, heading=heading):
                    self.assertIn(heading, text)

    def test_profiles_label_facts_and_cite_sources(self):
        for mid in masterpage.list_masters():
            text = (MASTERS / f"{mid}.md").read_text(encoding="utf-8")
            with self.subTest(master=mid):
                self.assertIn("**[doc]**", text)
                self.assertIn("**[interp]**", text)
                self.assertGreaterEqual(text.count("- [doc]"), 5)
                refs = text.split("## References", 1)[1]
                self.assertGreaterEqual(len(re.findall(r"https://\S+", refs)), 2)
                self.assertIn("Accessed 2026-12-04", refs)

    def test_profile_fonts_match_the_json(self):
        for mid in masterpage.list_masters():
            text = (MASTERS / f"{mid}.md").read_text(encoding="utf-8")
            for t in masterpage.load_master(mid)["type"]:
                for role in ("display", "text"):
                    with self.subTest(master=mid, font=t[role]["family"]):
                        self.assertIn(t[role]["family"], text)
                        self.assertIn(f"{t[role]['rank']:,}", text)

    def test_method_lists_every_master(self):
        text = (MASTERS / "METHOD.md").read_text(encoding="utf-8")
        for mid in masterpage.list_masters():
            with self.subTest(master=mid):
                self.assertIn(f"`{mid}`", text)


class PainterTests(unittest.TestCase):
    C = {**masterpage.load_master("surrealist-dreamscape")["palettes"][0]["colours"]}

    def palette(self, mid):
        return masterpage.load_master(mid)["palettes"][0]["colours"]

    def scenes(self, seed):
        k = self.palette("gustav-klimt")
        h = self.palette("katsushika-hokusai")
        lt = self.palette("henri-de-toulouse-lautrec")
        b = self.palette("aubrey-beardsley")
        a = self.palette("hilma-af-klint")
        mu = self.palette("alphonse-mucha")
        pm = self.palette("piet-mondrian")
        mo = self.palette("william-morris")
        return [
            painters.dream_scene(seed, self.C), painters.dream_dusk(seed, self.C), painters.dream_night(seed, self.C),
            painters.dream_vignette(seed, self.C, "sphere"),
            painters.gold_field(seed, k, 400, 400), painters.klimt_tile(seed, k, 1),
            painters.print_scene(seed, h), painters.print_scene(seed, h, variant="night"), painters.mini_print(seed, h, 2),
            painters.poster_scene(seed, lt, "P", "serif"), painters.bill(seed, lt, "II", "serif", 1),
            painters.ink_plate(seed, b), painters.temple_disc(seed, a, 400, 1, "abc"),
            painters.mucha_panel(seed, mu), painters.halo(seed, mu, 400, 2), painters.mucha_frieze(seed, mu),
            painters.composition(seed, pm), painters.boogie(seed, pm), painters.lozenge(seed, pm),
            painters.morris_pattern(seed, mo), painters.flower_block(seed, mo, 240, 1),
        ]

    def test_scenes_are_valid_svg(self):
        for i, s in enumerate(self.scenes("t1")):
            with self.subTest(scene=i):
                self.assertTrue(s.startswith("<svg"))
                self.assertTrue(parses(s))

    def test_scenes_are_deterministic_and_seeded(self):
        a, b, c = self.scenes("t1"), self.scenes("t1"), self.scenes("t2")
        self.assertEqual(a, b)
        self.assertGreater(sum(x != y for x, y in zip(a, c)), len(a) - 3)

    def test_no_scripts_or_external_files(self):
        for i, s in enumerate(self.scenes("t1")):
            with self.subTest(scene=i):
                self.assertNotIn("<script", s)
                self.assertNotRegex(s, r'(?:href|src)="(?:https?:)?//')

    def test_marks_and_banners_for_every_master(self):
        for mid in masterpage.list_masters():
            m = masterpage.load_master(mid)
            col, t = m["palettes"][0]["colours"], m["type"][0]
            fonts = {"display": t["display"]["family"], "text": t["text"]["family"]}
            with self.subTest(master=mid):
                self.assertTrue(parses(painters.logo_mark(mid, "Plinth", "s", col, fonts)))
                ban = painters.banner(mid, "Plinth & Co", "A line <with> marks", "s", col, fonts)
                self.assertTrue(parses(ban))
                self.assertIn('width="1200" height="630"', ban)

    def test_banner_never_slants_a_face_without_an_italic(self):
        m = masterpage.load_master("alphonse-mucha")
        col = m["palettes"][0]["colours"]
        with_it = painters.banner("alphonse-mucha", "Plinth", "A line", "s", col, {"display": "A", "text": "B", "italic": True})
        without = painters.banner("alphonse-mucha", "Plinth", "A line", "s", col, {"display": "A", "text": "B", "italic": False})
        self.assertIn('font-style="italic"', with_it)
        self.assertNotIn('font-style="italic"', without)

    def test_woodcut_initial_keeps_the_letter_out_of_the_block(self):
        c = masterpage.load_master("william-morris")["palettes"][0]["colours"]
        self.assertNotIn("<text", painters.woodcut_initial("", c, "serif"))
        self.assertTrue(parses(painters.woodcut_border(c)))

    def test_fit_size_shrinks_long_text(self):
        self.assertEqual(painters.fit_size("short", 1000, 40), 40)
        self.assertLess(painters.fit_size("x" * 200, 1000, 40), 40)

    def test_sized_sets_width_and_height_once(self):
        out = painters.sized(painters.svg(10, 10, ""), 64, 32)
        self.assertTrue(out.startswith('<svg width="64" height="32" '))


class ComposeMasterTests(unittest.TestCase):
    def test_every_master_composes(self):
        for mid in masterpage.list_masters():
            m = masterpage.load_master(mid)
            with self.subTest(master=mid):
                page = masterpage.compose_master(CONTENT, {"master": mid, "seed": "t1", "fonts": "web"}, compose.check_content)
                self.assertIn('id="hero-h"', page)
                h1 = re.search(r'<h1[^>]*id="hero-h"[^>]*>(.*?)</h1>', page, re.S).group(1)
                self.assertEqual(" ".join(re.sub(r"<[^>]+>", " ", h1).split()), CONTENT["hero"]["h1"])
                self.assertIn(f'class="{HERO_CLASS[m["architecture"]]}', page)
                self.assertIn('id="behim-deal"', page)
                self.assertIn("fonts.googleapis.com", page)
                self.assertNotIn("<script src", page)
                self.assertEqual(page.count("<h1"), 1)

    def test_system_fonts_make_no_external_request(self):
        page = masterpage.compose_master(CONTENT, {"master": "aubrey-beardsley", "seed": "t1", "fonts": "system"}, compose.check_content)
        self.assertNotIn("fonts.googleapis.com", page)
        self.assertNotIn("fonts.gstatic.com", page)

    def test_palette_and_type_choice_is_honoured(self):
        page = masterpage.compose_master(CONTENT, {"master": "gustav-klimt", "palette": "ivory-gold", "type": "bigelow-bona", "seed": "t1"},
                                         compose.check_content)
        meta = json.loads(re.search(r'<script type="application/json" id="behim-deal">(.*?)</script>', page, re.S).group(1))
        self.assertEqual((meta["palette"], meta["type"]), ("ivory-gold", "bigelow-bona"))
        self.assertIn("Bigelow Rules", meta["fonts"])

    def test_same_deal_same_page(self):
        d = {"master": "katsushika-hokusai", "seed": "t1"}
        self.assertEqual(masterpage.compose_master(CONTENT, d, compose.check_content),
                         masterpage.compose_master(CONTENT, d, compose.check_content))

    def test_grids_leave_no_card_alone_on_the_last_row(self):
        for n in range(4, 13):
            wide, mid = masterpage.grid_cols(n)
            with self.subTest(n=n):
                self.assertNotEqual(n % wide, 1)
                self.assertIn(mid, (2, 3))
        self.assertEqual(masterpage.grid_cols(3), (3, 3))
        self.assertEqual(masterpage.grid_cols(5, 4)[0], 3)

    def test_last_span_closes_a_short_row(self):
        self.assertIn("--cols:3;--cols-mid:3;--last-span:2;--last-span-mid:2", masterpage.cols_style(5, 4))
        self.assertIn("--last-span:1;", masterpage.cols_style(6, 4))

    def test_facts_are_balanced_like_features(self):
        out = masterpage.facts_html([{"label": f"L{i}", "value": "v"} for i in range(6)])
        self.assertIn('data-cols style="--cols:3;', out)

    def test_h1_size_respects_cap_and_length(self):
        short = masterpage.h1_size("Short words", 0.6, 800, 340, 90)
        long = masterpage.h1_size("A much longer headline that needs several lines to fit in", 0.6, 800, 340, 90)
        self.assertLessEqual(short[0], 90)
        self.assertLess(long[0], short[0])
        self.assertLessEqual(long[1], long[0])

    def test_brand_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            for mid in masterpage.list_masters():
                with self.subTest(master=mid):
                    out = Path(tmp) / mid
                    files = masterpage.write_brand(CONTENT, {"master": mid, "seed": "t1"}, out)
                    self.assertEqual(sorted(p.name for p in files), ["banner.svg", "logo.svg", "mark.svg"])
                    for p in files:
                        self.assertTrue(parses(p.read_text(encoding="utf-8")), p.name)
                    logo = (out / "logo.svg").read_text(encoding="utf-8")
                    self.assertIn('width="112" height="112"', logo)

    def test_banner_line_is_whole_when_the_headline_is_long(self):
        long_h1 = {**CONTENT, "hero": {**CONTENT["hero"], "h1": "x " * 40}}
        with tempfile.TemporaryDirectory() as tmp:
            masterpage.write_brand(long_h1, {"master": "piet-mondrian", "seed": "t1"}, Path(tmp))
            banner = (Path(tmp) / "banner.svg").read_text(encoding="utf-8")
        self.assertIn('aria-label="Plinth: Project management for small architecture studios"', banner)
        self.assertNotIn("…", banner)


class DealMasterTests(unittest.TestCase):
    def setUp(self):
        self.masters = deal.load_masters()

    def test_named_master(self):
        d = deal.deal_master(self.masters, [], random.Random(1), None, "hilma-af-klint", set(), "web", set())
        self.assertEqual(d["master"], "hilma-af-klint")
        self.assertEqual(d["profile"], "kit/masters/hilma-af-klint.md")
        self.assertIn(d["palette"], [p["id"] for p in self.masters["hilma-af-klint"]["palettes"]])

    def test_unknown_master(self):
        with self.assertRaises(deal.DealError):
            deal.deal_master(self.masters, [], random.Random(1), None, "salvador-dali", set(), "web", set())

    def test_recent_masters_are_avoided(self):
        history = [{"master": m} for m in ("gustav-klimt", "aubrey-beardsley", "hilma-af-klint")]
        for i in range(30):
            d = deal.deal_master(self.masters, history, random.Random(i), "culture", None, set(), "web", set())
            self.assertNotIn(d["master"], {"gustav-klimt", "aubrey-beardsley", "hilma-af-klint"})

    def test_cli_writes_a_master_deal_and_history(self):
        with tempfile.TemporaryDirectory() as tmp:
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(deal.main(["--kind", "service", "--seed", "x", "--dir", tmp]), 0)
            d = json.loads((Path(tmp) / ".behim" / "deal.json").read_text(encoding="utf-8"))
            h = json.loads((Path(tmp) / ".behim" / "history.json").read_text(encoding="utf-8"))
            self.assertIn(d["master"], self.masters)
            self.assertEqual(d["fonts"], "web")
            self.assertEqual(h["deals"][-1]["master"], d["master"])

    def test_cli_movements_still_deal_a_style(self):
        with tempfile.TemporaryDirectory() as tmp:
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(deal.main(["--movements", "--kind", "place", "--seed", "x", "--dir", tmp]), 0)
            d = json.loads((Path(tmp) / ".behim" / "deal.json").read_text(encoding="utf-8"))
            self.assertIn("style", d)
            self.assertNotIn("master", d)
            self.assertEqual(d["fonts"], "system")


if __name__ == "__main__":
    unittest.main()
