"""Regression gate for the shipped library: every profile valid, index current,
no fabricated-looking evidence, generator output in sync with the committed JSON."""

import json
import re
import unittest

from tests.helpers import ROOT, SKILL
from behim_lib import INDEX_PATH, build_index, load_library, markdown_sections


class RealLibraryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.profiles, cls.errors, cls.warnings = load_library()

    def test_library_valid(self):
        self.assertEqual(self.errors, [])
        self.assertGreater(len(self.profiles), 0)

    def test_index_current(self):
        current = json.loads(INDEX_PATH.read_text(encoding="utf-8"))
        self.assertEqual(current, build_index(self.profiles), "run scripts/build_index.py")

    def test_every_reference_url_is_cited_in_markdown(self):
        for path, prof in self.profiles:
            md = path.with_suffix(".md").read_text(encoding="utf-8")
            refs = markdown_sections(md)["References"]
            for r in prof["dna"].get("references", []):
                if "url" in r:
                    with self.subTest(profile=prof["id"], ref=r["id"]):
                        self.assertIn(r["url"], refs)

    def test_markdown_labels_documented_vs_interpretation(self):
        for path, prof in self.profiles:
            md = path.with_suffix(".md").read_text(encoding="utf-8")
            with self.subTest(profile=prof["id"]):
                self.assertIn("[doc]", md)
                self.assertIn("[interp]", md)

    def test_no_numeric_confidence_anywhere(self):
        for path, prof in self.profiles:
            text = json.dumps(prof["dna"])
            with self.subTest(profile=prof["id"]):
                self.assertIsNone(re.search(r'"confidence":\s*[0-9]', text))

    def test_generator_in_sync(self):
        """Every generator's output equals the committed JSON, and every profile has a generator."""
        import importlib.util
        generated = set()
        for gen in sorted((ROOT / "tools" / "library_src").glob("batch*.py")):
            spec = importlib.util.spec_from_file_location(gen.stem, gen)
            mod = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(mod)
            for cat, prof in mod.PROFILES:
                generated.add(prof["id"])
                target = SKILL / "library" / cat / f"{prof['id']}.json"
                with self.subTest(generator=gen.name, profile=prof["id"]):
                    self.assertEqual(json.loads(target.read_text(encoding="utf-8")), prof)
        shipped = {prof["id"] for _, prof in self.profiles}
        self.assertEqual(shipped - generated, set(), "profiles with no generator (hand-edited JSON?)")


if __name__ == "__main__":
    unittest.main()
