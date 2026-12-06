"""Plugin and marketplace manifests agree with each other and with the skill.

`claude plugin validate . --strict` is the authority on the manifest format.
These tests cover what it doesn't: that name, version, license and author
stay in step across plugin.json, marketplace.json, SKILL.md and pyproject.toml.
They also check that no contact detail was invented.
"""

import json
import re
import unittest

from tests.helpers import ROOT, SKILL

PLUGIN = ROOT / ".claude-plugin" / "plugin.json"
MARKET = ROOT / ".claude-plugin" / "marketplace.json"
OWNER = "Ahmed Elmasry Essam"


def pep440(v: str) -> str:
    """'0.1.0-dev' and '0.1.0.dev0' are the same version."""
    v = v.strip().lower().replace("-", ".")
    return re.sub(r"\.dev$", ".dev0", v)


class PluginPackagingTests(unittest.TestCase):
    def setUp(self):
        self.plugin = json.loads(PLUGIN.read_text(encoding="utf-8"))
        self.market = json.loads(MARKET.read_text(encoding="utf-8"))
        self.skill_md = (SKILL / "SKILL.md").read_text(encoding="utf-8")
        self.pyproject = (ROOT / "pyproject.toml").read_text(encoding="utf-8")

    def test_names(self):
        self.assertEqual(self.plugin["name"], "behim")
        self.assertEqual(self.market["name"], "behim")
        entry = self.market["plugins"][0]
        self.assertEqual(entry["name"], self.plugin["name"])
        self.assertEqual(entry["source"], "./")
        self.assertTrue((ROOT / "skills" / "behim" / "SKILL.md").is_file(), "plugin root must hold skills/behim")

    def test_versions_agree(self):
        skill_v = re.search(r'^\s+version:\s*"?([^"\n]+)"?', self.skill_md, re.M).group(1)
        py_v = re.search(r'^version\s*=\s*"([^"]+)"', self.pyproject, re.M).group(1)
        versions = {pep440(v) for v in (self.plugin["version"], self.market["plugins"][0]["version"], skill_v, py_v)}
        self.assertEqual(len(versions), 1, versions)

    def test_license_and_author(self):
        self.assertEqual(self.plugin["license"], "Apache-2.0")
        self.assertIn("license: Apache-2.0", self.skill_md)
        self.assertEqual(self.plugin["author"], {"name": OWNER})
        self.assertEqual(self.market["owner"], {"name": OWNER})

    def test_no_invented_contact_details(self):
        # The owner has not supplied an email or URL. None may appear until they do.
        for path in (PLUGIN, MARKET):
            text = path.read_text(encoding="utf-8")
            with self.subTest(file=path.name):
                self.assertNotRegex(text, r"[\w.+-]+@[\w-]+\.[\w.]+", "no email addresses")
                self.assertNotIn('"email"', text)
                self.assertNotIn('"url"', text)
                self.assertNotIn('"homepage"', text)

    def test_description_matches_skill_scope(self):
        desc = self.plugin["description"].lower()
        for word in ("style dna", "web", "ui"):
            self.assertIn(word, desc)
        for word in ("brand", "art-direction", "print", "poster"):
            self.assertNotIn(word, desc)


if __name__ == "__main__":
    unittest.main()
