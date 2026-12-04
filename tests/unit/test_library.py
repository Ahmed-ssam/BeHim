"""Library validation, index building and search."""

import json
import shutil
import unittest

from tests.helpers import copy_fixture_library, load
from behim_lib import build_index, load_library, markdown_sections, validate_profile
import search_library


class LibraryTests(unittest.TestCase):
    def setUp(self):
        self.lib = copy_fixture_library()

    def tearDown(self):
        shutil.rmtree(self.lib.parent, ignore_errors=True)

    def test_fixture_library_is_valid(self):
        profiles, errors, _ = load_library(self.lib)
        self.assertEqual(errors, [])
        self.assertEqual(len(profiles), 2)

    def test_index_is_deterministic_and_sorted(self):
        profiles, _, _ = load_library(self.lib)
        a = build_index(profiles, self.lib)
        b = build_index(list(reversed(profiles)), self.lib)
        self.assertEqual(a, b)
        self.assertEqual([e["id"] for e in a["profiles"]], ["fixture-geometric", "fixture-organic"])
        self.assertEqual(a["profiles"][0]["path"], "movements/fixture-geometric.json")

    def test_dangling_relation_detected(self):
        p = self.lib / "movements" / "fixture-geometric.json"
        prof = load(p)
        prof["relations"]["influenced"] = ["does-not-exist"]
        p.write_text(json.dumps(prof), encoding="utf-8")
        _, errors, _ = load_library(self.lib)
        self.assertTrue(any("does-not-exist" in e for e in errors))

    def test_missing_markdown_section_detected(self):
        md = self.lib / "techniques" / "fixture-organic.md"
        md.write_text(md.read_text(encoding="utf-8").replace("## Limitations", "## Other"), encoding="utf-8")
        _, errors, _ = validate_profile(self.lib / "techniques" / "fixture-organic.json")
        self.assertTrue(any("Limitations" in e for e in errors))

    def test_reviewed_profile_needs_two_references(self):
        md = self.lib / "techniques" / "fixture-organic.md"
        text = md.read_text(encoding="utf-8").replace("- Example reference two — https://example.org/two\n", "")
        md.write_text(text, encoding="utf-8")
        _, errors, _ = validate_profile(self.lib / "techniques" / "fixture-organic.json")
        self.assertTrue(any(">= 2 references" in e for e in errors))

    def test_id_must_match_filename(self):
        src = self.lib / "techniques" / "fixture-organic.json"
        dst = self.lib / "techniques" / "renamed.json"
        src.rename(dst)
        (self.lib / "techniques" / "fixture-organic.md").rename(self.lib / "techniques" / "renamed.md")
        _, errors, _ = validate_profile(dst)
        self.assertTrue(any("must match the file name" in e for e in errors))

    def test_living_creator_must_be_principle_only(self):
        p = self.lib / "techniques" / "fixture-organic.json"
        prof = load(p)
        prof["kind"] = "creator"
        prof["creator"] = {"living": True}
        p.write_text(json.dumps(prof), encoding="utf-8")
        _, errors, _ = validate_profile(p)
        self.assertTrue(any("principle_only" in e for e in errors))

    def test_markdown_sections_parser(self):
        s = markdown_sections("# T\n## A\nx\n## B\ny\nz\n")
        self.assertEqual(s, {"A": "x", "B": "y\nz"})


class SearchTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        lib = copy_fixture_library()
        cls.tmp = lib.parent
        profiles, _, _ = load_library(lib)
        cls.index = build_index(profiles, lib)

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def test_ranks_relevant_first(self):
        hits = search_library.search(self.index, "organic ornament flowing")
        self.assertEqual(hits[0]["id"], "fixture-organic")

    def test_alias_phrase(self):
        hits = search_library.search(self.index, "Test Grid Modernism")
        self.assertEqual(hits[0]["id"], "fixture-geometric")

    def test_stem_match(self):
        self.assertTrue(search_library._match("geometry", "geometric"))
        self.assertFalse(search_library._match("art", "artistic"))

    def test_british_spelling(self):
        self.assertEqual(search_library.tokens("Colours grey centre"), ["colors", "gray", "center"])
        hits = search_library.search(self.index, "primary colours")
        self.assertEqual(hits[0]["id"], "fixture-geometric")

    def test_medium_filter(self):
        hits = search_library.search(self.index, "organic", medium="web")
        self.assertEqual(hits, [])  # organic fixture is 'limited' for web

    def test_kind_filter_and_no_match(self):
        self.assertEqual(search_library.search(self.index, "geometric", kind="technique"), [])
        self.assertEqual(search_library.search(self.index, "zzzz"), [])

    def test_related_includes_reverse_edges(self):
        rel = search_library.related(self.index, "fixture-geometric")
        self.assertEqual(rel["contrasts_with"], ["fixture-organic"])
        self.assertEqual(rel["referenced_by:contrasts_with"], ["fixture-organic"])


if __name__ == "__main__":
    unittest.main()
