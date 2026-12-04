"""The Style Catalogue: the build tool (offline, on fixture query results), the
committed catalogue.json, and catalogue leads in search_library.py."""

import importlib.util
import io
import json
import re
import unittest
from contextlib import redirect_stderr, redirect_stdout

from tests.helpers import ROOT, SKILL
import search_library

spec = importlib.util.spec_from_file_location("build_catalogue", ROOT / "tools" / "build_catalogue.py")
bc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(bc)

WD = "http://www.wikidata.org/entity/"
CATALOGUE = SKILL / "library" / "catalogue.json"
INDEX = SKILL / "library" / "index.json"


def item(q, cls, sl, label, desc="", article=""):
    row = {"item": WD + q, "cls": WD + cls, "sl": str(sl), "label": label}
    if desc:
        row["desc"] = desc
    if article:
        row["article"] = article
    return row


def fixture_raw():
    art_movement, art_style, arch, genre = "Q968159", "Q1792644", "Q32880", "Q1792379"
    return {
        "items": [
            item("Q1", art_movement, 40, "Op art", "art using optical illusions", "https://en.wikipedia.org/wiki/Op_art"),
            item("Q1", arch, 40, "Op art"),                       # also architecture: movement wins
            item("Q2", art_movement, 30, "Kinetic art"),
            item("Q3", art_style, 9, "Grotesque", "ornament of fantastic figures"),
            item("Q4", arch, 6, "Grotesque"),                     # same name, less notable
            item("Q5", art_style, 50, "Ancient Greece"),          # blocked: a civilization
            item("Q15733887", genre, 20, "vaporwave"),            # blocked type, but in KEEP
            item("Q7", art_movement, 4, "Tiny movement"),         # below the sitelink floor
            item("Q8", "Q999", 99, "Unknown class"),              # not a selected class
            item("Q8253", genre, 12, "fiction"),                  # in EXCLUDE
            item("Q10", art_movement, 25, "Linked style"),
        ],
        "aliases": [{"item": WD + "Q1", "alias": "optical art"}, {"item": WD + "Q1", "alias": "Op Art"}],
        "dates": [
            {"item": WD + "Q1", "prop": "start", "time": "1955-01-01T00:00:00Z", "precision": "9"},
            {"item": WD + "Q1", "prop": "start", "time": "1960-01-01T00:00:00Z", "precision": "8"},
            {"item": WD + "Q3", "prop": "start", "time": "-0050-01-01T00:00:00Z", "precision": "9"},
            {"item": WD + "Q3", "prop": "end", "time": "1800-01-01T00:00:00Z", "precision": "9"},
        ],
        "relations": [
            {"item": WD + "Q1", "prop": "influenced_by", "target": WD + "Q2"},
            {"item": WD + "Q1", "prop": "parent", "target": WD + "Q404"},   # outside the set: dropped
            {"item": WD + "Q1", "prop": "parent", "target": WD + "Q1"},     # self: dropped
            {"item": WD + "Q2", "prop": "parent", "target": WD + "Q1"},
        ],
        "places": [
            {"item": WD + "Q1", "prop": "country", "placeLabel": "France"},
            {"item": WD + "Q1", "prop": "origin", "placeLabel": "Hungary"},
            {"item": WD + "Q1", "prop": "location", "placeLabel": "France"},
        ],
        "types": [
            {"item": WD + "Q5", "type": WD + "Q8432"},   # civilization
            {"item": WD + "Q15733887", "type": WD + "Q188451"},  # music genre
        ],
        "aat": [{"item": WD + "Q1", "aat": "300022195"}],
        "artists": [
            {"item": WD + "Q1", "person": WD + f"Q{100 + i}", "name": f"Artist {i}", "psl": str(10 * i)}
            for i in range(1, 6)
        ],
    }


META = {"endpoint": "https://example.test/sparql", "retrieved": "2026-12-04"}
LINKS = {"Q10": "linked-profile"}


class BuildToolTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cat = bc.build(fixture_raw(), META, LINKS)
        cls.by_q = {e["wikidata"]: e for e in cls.cat["entries"]}

    def test_selection_and_filters(self):
        self.assertEqual(set(self.by_q), {"Q1", "Q2", "Q3", "Q4", "Q15733887", "Q10"})
        self.assertIn("Q8253", bc.EXCLUDE, "the fixture relies on 'fiction' being excluded")
        self.assertIn("Q15733887", bc.KEEP, "the fixture relies on vaporwave being kept")

    def test_kind_priority_and_summary_fallback(self):
        self.assertEqual(self.by_q["Q1"]["kind"], "movement")
        self.assertEqual(self.by_q["Q4"]["kind"], "architecture")
        self.assertEqual(self.by_q["Q2"]["summary"], "art movement")  # no description: class label

    def test_ids_collisions_and_sort(self):
        self.assertEqual(self.by_q["Q3"]["id"], "grotesque")
        self.assertEqual(self.by_q["Q4"]["id"], "grotesque-q4")
        ids = [e["id"] for e in self.cat["entries"]]
        self.assertEqual(ids, sorted(ids))

    def test_fields(self):
        op = self.by_q["Q1"]
        self.assertEqual(op["aliases"], ["optical art"])  # differs from the name only in case: dropped
        self.assertEqual(op["era"], {"start": 1955, "approximate": True})
        self.assertEqual(self.by_q["Q3"]["era"], {"start": -50, "end": 1800})
        self.assertEqual(op["places"], ["Hungary", "France"])
        self.assertEqual(op["influenced_by"], ["kinetic-art"])
        self.assertNotIn("parents", op)
        self.assertEqual(self.by_q["Q2"]["parents"], ["op-art"])
        self.assertEqual(op["artists"], ["Artist 5", "Artist 4", "Artist 3"])
        self.assertEqual(op["artists_total"], 5)
        self.assertEqual((op["aat"], op["wikipedia"]), ("300022195", "https://en.wikipedia.org/wiki/Op_art"))
        self.assertEqual(self.by_q["Q10"]["profile"], "linked-profile")
        self.assertEqual(self.cat["linked_profiles"], 1)
        self.assertEqual(self.cat["count"], 6)

    def test_deterministic_dump_and_relink(self):
        again = bc.build(fixture_raw(), META, LINKS)
        self.assertEqual(bc.dump(self.cat), bc.dump(again))
        self.assertEqual(json.loads(bc.dump(self.cat)), self.cat)
        relinked = bc.relink(self.cat, {"Q2": "other"})
        self.assertNotIn("profile", {e["wikidata"]: e for e in relinked["entries"]}["Q10"])
        self.assertEqual({e["wikidata"]: e for e in relinked["entries"]}["Q2"]["profile"], "other")

    def test_slugify(self):
        self.assertEqual(bc.slugify("Nastaʿlīq"), "nastaliq")
        self.assertEqual(bc.slugify("Art Nouveau in Brussels"), "art-nouveau-in-brussels")


class CommittedCatalogueTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.text = CATALOGUE.read_text(encoding="utf-8")
        cls.cat = json.loads(cls.text)
        cls.entries = cls.cat["entries"]
        cls.index = json.loads(INDEX.read_text(encoding="utf-8"))

    def test_header(self):
        self.assertEqual(self.cat["count"], len(self.entries))
        self.assertGreater(self.cat["count"], 1000)
        self.assertEqual(self.cat["kinds"], {k: sum(e["kind"] == k for e in self.entries) for k in bc.KINDS})
        self.assertEqual(self.cat["selection"], [{"wikidata": q, "class": label, "kind": kind, "min_sitelinks": n}
                                                 for q, label, kind, n in bc.CLASSES])
        self.assertIn("CC0", self.cat["source"])
        self.assertIn("not as evidence", self.cat["about"])

    def test_entries_are_well_formed(self):
        ids = [e["id"] for e in self.entries]
        self.assertEqual(ids, sorted(ids))
        self.assertEqual(len(ids), len(set(ids)))
        self.assertEqual(len({e["wikidata"] for e in self.entries}), len(self.entries))
        for e in self.entries:
            with self.subTest(entry=e["id"]):
                self.assertRegex(e["id"], r"^[a-z0-9]+(-[a-z0-9]+)*$")
                self.assertRegex(e["wikidata"], r"^Q\d+$")
                self.assertIn(e["kind"], bc.KINDS)
                self.assertTrue(e["name"] and e["summary"])
                self.assertNotIn("dna", e)  # the catalogue is never research
                self.assertNotIn(e["wikidata"], bc.EXCLUDE)
                if "wikipedia" in e:
                    self.assertTrue(e["wikipedia"].startswith("https://en.wikipedia.org/wiki/"))

    def test_relations_point_inside_the_catalogue(self):
        ids = {e["id"] for e in self.entries}
        for e in self.entries:
            for key in ("parents", "influenced_by", "follows", "followed_by"):
                for t in e.get(key, []):
                    with self.subTest(entry=e["id"], rel=key):
                        self.assertIn(t, ids)
                        self.assertNotEqual(t, e["id"])

    def test_profile_links_match_the_tool_and_the_index(self):
        profile_ids = {p["id"] for p in self.index["profiles"]}
        linked = {e["wikidata"]: e["profile"] for e in self.entries if "profile" in e}
        self.assertEqual(linked, bc.PROFILE_LINKS, "run: python tools/build_catalogue.py relink")
        self.assertEqual(self.cat["linked_profiles"], len(linked))
        self.assertLessEqual(set(linked.values()), profile_ids)
        self.assertEqual(len(set(linked.values())), len(linked), "a profile is linked twice")

    def test_written_by_the_tool(self):
        self.assertEqual(self.text, bc.dump(self.cat))

    def test_size_budget(self):
        # Never loaded into context (search reads it), but it ships with the skill.
        self.assertLess(len(self.text.encode("utf-8")), 700_000)


def mini_catalogue():
    counter = iter(range(1, 100))

    def e(cid, name, kind="movement", sl=10, **kw):
        return {"id": cid, "name": name, "kind": kind, "summary": kw.pop("summary", name), "sitelinks": sl,
                "wikidata": f"Q{next(counter)}", **kw}
    return {"entries": [
        e("op-art", "op art", sl=56, summary="style of visual art that uses optical illusions",
          aliases=["optical art"], artists=["Bridget Riley"], wikipedia="https://en.wikipedia.org/wiki/Op_art",
          aat="300022195", era={"start": 1960, "approximate": True}, influenced_by=["kinetic-art"]),
        e("kinetic-art", "kinetic art", sl=30, parents=["op-art"]),
        e("illusion-house", "Illusion house", kind="architecture", sl=40, summary="optical illusion building"),
        e("illusionism", "illusionism", kind="technique", sl=20, summary="optical illusion in painting"),
        e("fixture-geometric-wd", "Test Geometric", profile="fixture-geometric", summary="optical"),
    ]}


class CatalogueSearchTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cat = mini_catalogue()
        cls.index = {"profiles": [{"id": "fixture-geometric", "name": "Test Geometric", "kind": "movement",
                                   "path": "movements/fixture-geometric.json", "summary": "s", "tags": [],
                                   "mediums": {}, "relations": {}, "status": "reviewed"}]}

    def test_leads_skip_linked_entries_and_rank_by_coverage(self):
        ids = [h["id"] for h in search_library.search_catalogue(self.cat, "optical illusion")]
        self.assertNotIn("fixture-geometric-wd", ids)
        # architecture is penalised below the technique and the movement
        self.assertEqual(ids[:2], ["illusionism", "op-art"])
        self.assertEqual(ids[-1], "illusion-house")

    def test_artist_and_alias_find_a_style(self):
        self.assertEqual(search_library.search_catalogue(self.cat, "Bridget Riley")[0]["id"], "op-art")
        self.assertEqual(search_library.search_catalogue(self.cat, "optical art")[0]["id"], "op-art")

    def test_weak_matches_are_not_leads(self):
        self.assertEqual(search_library.search_catalogue(self.cat, "visual"), [])  # summary only: score 1

    def test_related_for_catalogue_and_linked_profile(self):
        self.assertEqual(search_library.related(self.index, "op-art", self.cat),
                         {"influenced_by": ["kinetic-art"], "narrower": ["kinetic-art"]})
        rel = search_library.related(self.index, "fixture-geometric", self.cat)
        self.assertEqual(rel, {})  # no relations either way, but the linked entry was looked up
        with self.assertRaises(search_library.InputError):
            search_library.related(self.index, "nope", self.cat)

    def test_show_lists_sources_and_the_warning(self):
        text = "\n".join(search_library.show(self.cat, self.index, "op-art"))
        self.assertIn("catalogue only, not researched", text)
        self.assertIn("https://en.wikipedia.org/wiki/Op_art", text)
        self.assertIn("http://vocab.getty.edu/page/aat/300022195", text)
        self.assertIn("Era: c. 1960–", text)
        self.assertIn("at least two sources", text)
        linked = "\n".join(search_library.show(self.cat, self.index, "fixture-geometric"))
        self.assertIn("researched profile: library/movements/fixture-geometric.json", linked)
        self.assertNotIn("at least two sources", linked)

    def test_era_text(self):
        self.assertEqual(search_library.era_text({"start": -50, "end": 1800}), "50 BCE–1800")
        self.assertEqual(search_library.era_text({"end": 1900, "approximate": True}), "c. ?–1900")


class CatalogueCliTests(unittest.TestCase):
    def run_cli(self, *args):
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            try:
                code = search_library.main([str(a) for a in args])
            except SystemExit as exc:
                code = exc.code
        return code, out.getvalue(), err.getvalue()

    def test_real_catalogue_leads_in_text_and_json(self):
        code, out, _ = self.run_cli("japanese woodblock prints")
        self.assertEqual(code, 0)
        self.assertLess(out.index("library/movements/ukiyo-e.json"), out.index("Catalogue leads"))
        self.assertIn("nagasaki-e", out)
        code, out, _ = self.run_cli("optical illusion", "--json")
        rows = json.loads(out)
        self.assertTrue(all(r["source"] in ("profile", "catalogue") for r in rows))
        self.assertIn("op-art", [r["id"] for r in rows if r["source"] == "profile"])
        self.assertNotIn("op-art", [r["id"] for r in rows if r["source"] == "catalogue"])  # linked: not a lead
        self.assertIn("illusionism", [r["id"] for r in rows if r["source"] == "catalogue"])

    def test_leads_can_be_turned_off_and_catalogue_is_optional(self):
        _, out, _ = self.run_cli("optical illusion", "--leads", "0")
        self.assertNotIn("Catalogue leads", out)
        code, out, _ = self.run_cli("optical illusion", "--catalogue", ROOT / "no-such-file.json")
        self.assertEqual(code, 0)
        self.assertNotIn("Catalogue leads", out)

    def test_show_and_errors(self):
        code, out, _ = self.run_cli("--show", "ukiyo-e")
        self.assertEqual(code, 0)
        self.assertIn("Start research here:", out)
        code, out, _ = self.run_cli("--show", "bauhaus", "--json")
        self.assertEqual(json.loads(out)["profile"], "bauhaus")
        self.assertEqual(self.run_cli("--show", "no-such-style")[0], 1)
        self.assertEqual(self.run_cli("query", "--show", "ukiyo-e")[0], 2)
        self.assertEqual(self.run_cli("query", "--leads", "21")[0], 2)

    def test_related_on_a_catalogue_entry(self):
        code, out, _ = self.run_cli("--related", "ukiyo-e")  # a profile with a linked catalogue entry
        self.assertEqual(code, 0)
        self.assertTrue(re.search(r"^catalogue:narrower: .*nishiki-e", out, flags=re.M))
        code, out, _ = self.run_cli("--related", "nishiki-e")  # a catalogue entry only
        self.assertEqual(code, 0)
        self.assertTrue(re.search(r"^parents: .*ukiyo-e", out, flags=re.M))


if __name__ == "__main__":
    unittest.main()
