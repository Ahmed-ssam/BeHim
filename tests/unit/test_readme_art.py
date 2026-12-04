"""README artwork: the SVGs in assets/ match their generator, are safe to show,
respect reduced motion, and everything the README points to exists."""

import importlib.util
import json
import re
import unittest
import xml.etree.ElementTree as ET

from tests.helpers import ROOT, SKILL

spec = importlib.util.spec_from_file_location("make_readme_art", ROOT / "tools" / "make_readme_art.py")
art = importlib.util.module_from_spec(spec)
spec.loader.exec_module(art)

ASSETS = ROOT / "assets"
SVG_NS = "{http://www.w3.org/2000/svg}"


class ReadmeArtTests(unittest.TestCase):
    def test_assets_match_the_generator(self):
        # If this fails, run: python tools/make_readme_art.py
        for name, text in art.render().items():
            with self.subTest(file=name):
                self.assertTrue((ASSETS / name).is_file(), f"assets/{name} is missing")
                self.assertEqual((ASSETS / name).read_bytes().decode("utf-8"), text, f"assets/{name} is out of date")

    def test_svgs_are_safe_and_accessible(self):
        for path in sorted(ASSETS.glob("*.svg")):
            raw = path.read_bytes().decode("utf-8")
            with self.subTest(file=path.name):
                root = ET.fromstring(raw)
                self.assertEqual(root.tag, f"{SVG_NS}svg")
                self.assertIsNotNone(root.get("viewBox"))
                self.assertTrue((root.findtext(f"{SVG_NS}title") or "").strip(), "missing <title>")
                for el in root.iter():
                    self.assertNotIn(el.tag, (f"{SVG_NS}script", f"{SVG_NS}foreignObject"))
                    for attr, value in el.attrib.items():
                        self.assertFalse(attr.lower().startswith("on"), f"event attribute {attr}")
                        if attr.endswith("href"):
                            self.assertTrue(value.startswith(("data:image/", "#")), f"external reference {value[:40]}")
                self.assertNotRegex(raw, r"url\((?!#)", "CSS may only reference things inside the file")
                if "@keyframes" in raw:
                    self.assertIn("prefers-reduced-motion: reduce", raw)

    def test_banner_embeds_the_logo(self):
        raw = (ASSETS / "banner.svg").read_text(encoding="utf-8")
        self.assertIn("data:image/webp;base64,", raw)
        self.assertTrue((ASSETS / "logo.webp").is_file())

    def test_readme_images_and_html_links_exist(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        targets = re.findall(r'(?:src|href)="([^"]+)"', readme)
        local = [t for t in targets if not re.match(r"[a-z]+:", t)]
        self.assertGreaterEqual(len(local), 8)
        for target in local:
            with self.subTest(target=target):
                self.assertTrue((ROOT / target.partition("#")[0]).exists(), f"missing {target}")

    def test_readme_badges_match_the_project(self):
        # The README has no badges since 2026-12-04. If library or version badges come back, they must match.
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        index = json.loads((SKILL / "library" / "index.json").read_text(encoding="utf-8"))
        plugin = json.loads((ROOT / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))
        catalogue = json.loads((SKILL / "library" / "catalogue.json").read_text(encoding="utf-8"))
        if "badge/library-" in readme:
            m = re.search(r"badge/library-(\d+)%20researched%20%2B%20([\d%C]+)%20catalogued", readme)
            self.assertIsNotNone(m, "library badge has an unexpected format")
            self.assertEqual(m.group(1), str(index["count"]))
            self.assertEqual(m.group(2).replace("%2C", ","), f"{catalogue['count']:,}")
        if "badge/version-" in readme:
            self.assertEqual(re.search(r"badge/version-([\d.]+)%20", readme).group(1), plugin["version"])


if __name__ == "__main__":
    unittest.main()
