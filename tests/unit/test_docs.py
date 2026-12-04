"""Documentation: required files exist, links resolve, and facts stay in sync with the code.

These tests keep the README and guides honest as the project changes:
library counts, the script list and the quoted DNA example are checked against
the real files. No invented contact details or repository URLs may appear.
"""

import collections
import json
import re
import unittest

from tests.helpers import ROOT, SKILL

import report_check  # noqa: E402  (scripts dir is on sys.path via tests.helpers)

GITHUB_OWNER = "Ahmed-ssam"  # confirmed by the owner on 2026-12-04
ROOT_FILES = ["README.md", "LICENSE", "NOTICE", "CHANGELOG.md", "SECURITY.md", "CODE_OF_CONDUCT.md", "DECISIONS.md"]
DOCS = ["INSTALLATION", "USAGE", "ENGINES", "EVALUATION", "BENCHMARK", "RIGHTS", "FAQ", "CONTRIBUTING",
        "ARCHITECTURE", "STYLE_DNA_SPECIFICATION", "STYLE_LIBRARY_GUIDE", "ADAPTERS", "IMPLEMENTATION_ROADMAP", "RELEASE",
        "BLIND_TEST"]
# README topics and a heading or phrase that covers each. The project requirements (16.2) also listed
# limitations, privacy, roadmap, licence and maintainer; the owner removed those sections from the README
# on 2026-12-04, and they live in docs/, SECURITY.md, LICENSE and CONTRIBUTING.md.
README_TOPICS = {
    # The name is the README's level-1 heading: the banner image, whose alt text starts with it.
    "name": r'^<h1 align="center"><img src="assets/banner\.svg" alt="BeHim! Universal Style Intelligence Engine\.',
    "tagline": r"Understand the Style\. Master Its Language\. Create Something Original\.",
    "overview": r"open-source \*\*Agent Skill", "problem": r"^## The problem", "philosophy": r"^## Core philosophy",
    "disciplines": r"^## What it covers", "architecture": r"^## How it works", "features": r"^## Features",
    "library": r"^## The Style Library", "dna": r"^## Style DNA", "installation": r"^## Installation",
    "usage": r"^## Usage", "configuration": r"^## Configuration",
}
KIND_LABEL = {"movement": "Art movements", "graphic_movement": "Graphic movements", "digital_style": "Digital styles",
              "technique": "Techniques", "creator": "Creators"}
PLUGIN_SUBCOMMANDS = {"install", "list", "details", "update", "disable", "enable", "uninstall", "validate", "eval",
                      "marketplace add", "marketplace update", "marketplace remove", "marketplace list"}


def md_files():
    files = [ROOT / f for f in ROOT_FILES if f.endswith(".md")]
    files += sorted((ROOT / "docs").glob("*.md")) + sorted((ROOT / "examples").rglob("*.md"))
    files += [ROOT / "evals" / "README.md"]
    return files


def slug(heading: str) -> str:
    """GitHub-style heading anchor."""
    s = re.sub(r"[`*_]", "", heading.strip().lower())
    s = re.sub(r"[^\w\- ]", "", s)
    return s.replace(" ", "-")


def strip_code_blocks(text: str) -> str:
    return re.sub(r"```.*?```", "", text, flags=re.S)


class DocsTests(unittest.TestCase):
    def test_required_files_exist(self):
        for f in ROOT_FILES:
            with self.subTest(file=f):
                self.assertTrue((ROOT / f).is_file())
        for d in DOCS:
            with self.subTest(doc=d):
                self.assertTrue((ROOT / "docs" / f"{d}.md").is_file())

    def test_no_tabs_or_control_characters(self):
        # Regression: a Python escape once turned "C:\path\to" into "C:\path<TAB>o" in INSTALLATION.md.
        for md in md_files():
            text = md.read_text(encoding="utf-8")
            with self.subTest(file=md.relative_to(ROOT).as_posix()):
                self.assertIsNone(re.search(r"[\x00-\x08\x09\x0b-\x1f]", text), "tab or control character")

    def test_license_is_apache_2(self):
        text = (ROOT / "LICENSE").read_text(encoding="utf-8")
        for needle in ("Apache License", "Version 2.0, January 2004", "TERMS AND CONDITIONS FOR USE, REPRODUCTION, AND DISTRIBUTION",
                       "END OF TERMS AND CONDITIONS"):
            self.assertIn(needle, text)
        self.assertIn("Copyright 2026 Ahmed Elmasry Essam", (ROOT / "NOTICE").read_text(encoding="utf-8"))

    def test_readme_covers_required_topics(self):
        text = (ROOT / "README.md").read_text(encoding="utf-8")
        for topic, pattern in README_TOPICS.items():
            with self.subTest(topic=topic):
                self.assertRegex(text, re.compile(pattern, re.M))

    def test_internal_links_resolve(self):
        checked = 0
        for md in md_files():
            text = strip_code_blocks(md.read_text(encoding="utf-8"))
            anchors = {slug(h) for h in re.findall(r"^#{1,6}\s+(.+?)\s*$", text, flags=re.M)}
            for target in re.findall(r"\]\(([^)\s]+)\)", text):
                if re.match(r"[a-z]+:", target):
                    continue  # http(s), mailto
                path, _, anchor = target.partition("#")
                with self.subTest(file=md.relative_to(ROOT).as_posix(), link=target):
                    checked += 1
                    if path:
                        dest = (md.parent / path).resolve()
                        self.assertTrue(dest.exists(), f"broken link {target}")
                        if anchor and dest.suffix == ".md":
                            dest_text = strip_code_blocks(dest.read_text(encoding="utf-8"))
                            self.assertIn(anchor, {slug(h) for h in re.findall(r"^#{1,6}\s+(.+?)\s*$", dest_text, flags=re.M)})
                    else:
                        self.assertIn(anchor, anchors, f"missing anchor #{anchor}")
        self.assertGreater(checked, 40, "too few links checked; the link regex may be broken")

    def test_readme_library_facts_match_the_index(self):
        index = json.loads((SKILL / "library" / "index.json").read_text(encoding="utf-8"))
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        counts = collections.Counter(p["kind"] for p in index["profiles"])
        self.assertIn(f"{index['count']} researched style profiles", readme)
        self.assertIn(f"{index['count']} profiles. Each one", readme)
        for kind, label in KIND_LABEL.items():
            with self.subTest(kind=kind):
                self.assertIn(f"| {label} ({counts[kind]}) |", readme)
        rows = re.findall(r"^\| (?:Art movements|Graphic movements|Digital styles|Techniques|Creators) \(\d+\) \| (.+?) \|$",
                          readme, flags=re.M)
        listed = {n.strip().lower() for row in rows for n in row.split(",")}
        for p in index["profiles"]:
            with self.subTest(profile=p["id"]):
                self.assertIn(p["name"].lower(), listed, f"README library table is missing {p['name']}")

    def test_readme_catalogue_count_matches_the_file(self):
        catalogue = json.loads((SKILL / "library" / "catalogue.json").read_text(encoding="utf-8"))
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        count = f"{catalogue['count']:,}"
        self.assertIn(f"catalogue of {count} more", readme)
        self.assertIn(f"lists {count} more visual styles", readme)

    def test_readme_lists_every_script(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        for script in sorted((SKILL / "scripts").glob("*.py")):
            if '__name__ == "__main__"' in script.read_text(encoding="utf-8"):
                with self.subTest(script=script.name):
                    self.assertIn(f"`{script.name}`", readme)

    def test_readme_dna_example_is_copied_from_the_profile(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        block = re.search(r'```json\n("primitives": \{.*?\n\})\n```', readme, flags=re.S).group(1)
        quoted = json.loads("{" + block + "}")["primitives"]
        profile = json.loads((SKILL / "library" / "movements" / "bauhaus.json").read_text(encoding="utf-8"))
        self.assertEqual(quoted, profile["dna"]["visual_language"]["geometry"]["primitives"])

    def test_install_docs_use_real_commands_and_ids(self):
        text = (ROOT / "docs" / "INSTALLATION.md").read_text(encoding="utf-8")
        market = json.loads((ROOT / ".claude-plugin" / "marketplace.json").read_text(encoding="utf-8"))
        plugin_id = f"{market['plugins'][0]['name']}@{market['name']}"
        self.assertIn(plugin_id, text)
        for ident in re.findall(r"\b(\w+@\w[\w-]*)\b", text):
            if ident != "behim@skills-dir":
                self.assertEqual(ident, plugin_id)
        for cmd in re.findall(r"claude plugin ((?:marketplace )?[a-z]+)", text):
            with self.subTest(cmd=cmd):
                self.assertIn(cmd, PLUGIN_SUBCOMMANDS)
        for method in ("Method A", "Method B", "Method C", "Method D"):
            self.assertIn(f"## {method}", text)
        for platform in ("Windows (PowerShell)", "macOS and Linux"):
            self.assertIn(platform, text)

    def test_no_invented_contacts_or_repository_urls(self):
        files = md_files() + [ROOT / "NOTICE"]
        for f in files:
            text = f.read_text(encoding="utf-8")
            with self.subTest(file=f.relative_to(ROOT).as_posix()):
                self.assertNotRegex(text, r"[\w.+-]+@[\w-]+\.(com|org|net|io|dev)\b", "no email addresses")
                for owner in re.findall(r"github\.com/([^/\s)]+)/BeHim", text, flags=re.I):
                    self.assertEqual(owner, GITHUB_OWNER, "only the owner's confirmed GitHub account may appear")

    def test_user_facing_docs_make_no_absolute_claims(self):
        for name in ("README.md", "CHANGELOG.md", "docs/USAGE.md", "docs/INSTALLATION.md", "docs/FAQ.md",
                     "docs/ENGINES.md", "docs/EVALUATION.md"):
            text = strip_code_blocks((ROOT / name).read_text(encoding="utf-8"))
            for n, line in enumerate(text.splitlines(), 1):
                for m in report_check.ABSOLUTE.finditer(line):
                    with self.subTest(file=name, line=n):
                        prefix = line[:m.start()]
                        self.assertTrue(report_check.NEGATED.search(prefix) or prefix.rstrip().endswith(('"', "“")),
                                        f'unqualified claim "{m.group(0)}": {line.strip()[:90]}')

    def test_changelog_version_matches_the_plugin(self):
        plugin = json.loads((ROOT / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))
        self.assertIn(f"## [{plugin['version']}] — ", (ROOT / "CHANGELOG.md").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
