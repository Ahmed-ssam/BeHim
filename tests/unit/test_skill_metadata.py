"""SKILL.md structure: portable frontmatter, size budgets, and every referenced file exists."""

import re
import unittest

from tests.helpers import SKILL

PORTABLE_KEYS = {"name", "description", "license", "compatibility", "metadata", "allowed-tools"}
MAX_DESCRIPTION = 1536  # Claude Code skill-listing cap (description + when_to_use)
MAX_LINES = 250         # project budget; official guidance is < 500


def frontmatter(text):
    m = re.match(r"^---\n(.*?)\n---\n", text, flags=re.S)
    assert m, "SKILL.md must start with YAML frontmatter"
    return m.group(1)


def top_level_keys(fm):
    return [m.group(1) for m in re.finditer(r"^([A-Za-z][\w-]*):", fm, flags=re.M)]


def folded_value(fm, key):
    """Value of a `key: >-` folded block or a plain scalar."""
    lines = fm.splitlines()
    for i, line in enumerate(lines):
        if line.startswith(f"{key}:"):
            rest = line.split(":", 1)[1].strip()
            if rest in (">-", ">", "|", "|-"):
                body = []
                for nxt in lines[i + 1:]:
                    if nxt.startswith("  "):
                        body.append(nxt.strip())
                    else:
                        break
                return " ".join(body)
            return rest
    return None


class SkillMetadataTests(unittest.TestCase):
    def setUp(self):
        self.text = (SKILL / "SKILL.md").read_text(encoding="utf-8").replace("\r\n", "\n")
        self.fm = frontmatter(self.text)

    def test_keys_are_portable(self):
        keys = set(top_level_keys(self.fm))
        self.assertLessEqual(keys, PORTABLE_KEYS, f"non-portable keys: {keys - PORTABLE_KEYS}")
        self.assertIn("name", keys)
        self.assertIn("description", keys)

    def test_name_matches_directory(self):
        self.assertEqual(folded_value(self.fm, "name"), SKILL.name)
        self.assertRegex(SKILL.name, r"^[a-z0-9-]+$")

    def test_description_budget(self):
        desc = folded_value(self.fm, "description")
        self.assertTrue(desc and len(desc) >= 100)
        self.assertLessEqual(len(desc), MAX_DESCRIPTION)
        self.assertNotIn("<", desc)
        self.assertNotIn(">", desc.replace(">-", ""))

    def test_line_budget(self):
        self.assertLessEqual(len(self.text.splitlines()), MAX_LINES)

    def test_referenced_files_exist(self):
        refs = set(re.findall(r"`((?:core|schemas|templates|scripts|library|engines|references)/[\w./-]+\.(?:md|json|py))`", self.text))
        self.assertTrue(refs)
        for ref in sorted(refs):
            with self.subTest(ref=ref):
                self.assertTrue((SKILL / ref).is_file(), f"SKILL.md references missing file {ref}")

    def test_core_cross_references_exist(self):
        for md in sorted((SKILL / "core").glob("*.md")):
            text = md.read_text(encoding="utf-8")
            for ref in re.findall(r"`((?:core|schemas|templates|scripts|engines|references|library)/[\w./-]+\.(?:md|json|py))`", text):
                with self.subTest(file=md.name, ref=ref):
                    self.assertTrue((SKILL / ref).is_file(), f"{md.name} references missing {ref}")
            for ref in re.findall(r"`([\w-]+\.md)`", text):
                with self.subTest(file=md.name, ref=ref):
                    self.assertTrue((SKILL / "core" / ref).is_file() or (SKILL / ref).is_file(), f"{md.name} references missing {ref}")

    def test_engine_and_reference_cross_references_exist(self):
        files = sorted((SKILL / "engines").rglob("*.md")) + sorted((SKILL / "references").glob("*.md"))
        self.assertEqual(len(list((SKILL / "engines").glob("*/ENGINE.md"))), 1)  # web and UI only (D-028)
        checked = 0
        for md in files:
            text = md.read_text(encoding="utf-8")
            for ref in re.findall(r"`((?:core|schemas|templates|scripts|engines|references|library)/[\w./-]+\.(?:md|json|py))`", text):
                checked += 1
                with self.subTest(file=md.relative_to(SKILL).as_posix(), ref=ref):
                    self.assertTrue((SKILL / ref).is_file(), f"{md.name} references missing {ref}")
        self.assertGreater(checked, 20, "regex matched too few references; the check may be broken")

    def test_engines_have_three_parts(self):
        self.assertEqual(sorted(p.name for p in (SKILL / "engines").iterdir() if p.is_dir()), ["digital-experience"])
        for engine in ("digital-experience",):
            for part in ("ENGINE.md", "translation.md", "checks.md"):
                with self.subTest(engine=engine, part=part):
                    self.assertTrue((SKILL / "engines" / engine / part).is_file())

    def test_no_absolute_paths_in_skill(self):
        for f in SKILL.rglob("*"):
            if f.suffix in (".md", ".py", ".json") and f.is_file():
                text = f.read_text(encoding="utf-8")
                with self.subTest(file=f.name):
                    self.assertNotRegex(text, r"[A-Za-z]:\\\\Users|/Users/[a-z]|/home/[a-z]")


if __name__ == "__main__":
    unittest.main()
