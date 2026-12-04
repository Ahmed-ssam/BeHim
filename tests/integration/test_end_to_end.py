"""End-to-end pipeline: each script's output is a valid input for the next one.

    blend (real library ids) -> add a project palette -> validate_dna
    -> page -> critic_scan --dna -> compare_palette -> contrast_check --pairs
    -> evaluation report -> report_check

Run once with a page and report written the way the skill asks, and once with
planted problems, to show the chain both passes good work and stops bad work.
Every step runs as a real subprocess, the way Claude runs the scripts.
"""

import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from tests.helpers import SCRIPTS

PALETTE = {
    "swatches": [
        {"hex": "#FFFFFF", "role": "background", "name": "paper"},
        {"hex": "#111111", "role": "text", "name": "ink"},
        {"hex": "#C8102E", "role": "accent", "name": "signal red"},
        {"hex": "#595959", "role": "neutral", "name": "secondary text"},
    ],
    "evidence": {"kind": "documented", "method": "user_stated", "confidence": "high",
                 "note": "project palette given in the brief (test fixture)"},
}

GOOD_HTML = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Werkbank: tool library</title>
<link rel="stylesheet" href="styles.css">
</head>
<body>
<main>
  <h1>Borrow the tool. Build the thing.</h1>
  <p class="lead">A shared workshop shelf for the neighbourhood.</p>
  <h2>How it works</h2>
  <p>Pick a tool, use it for a week, bring it back.</p>
  <form>
    <label for="email">Email for the waiting list</label>
    <input id="email" type="email" autocomplete="email">
    <button type="submit">Join the waiting list</button>
  </form>
  <p><a href="/rules">Read the lending rules</a></p>
</main>
</body>
</html>
"""

GOOD_CSS = """body { margin: 0; font-family: "Helvetica Neue", Helvetica, Arial, sans-serif;
  color: #111111; background: #FFFFFF; font-size: 1.125rem; line-height: 1.5; }
main { max-width: 40rem; padding: 2rem 1.25rem; }
h1 { font-size: 2.5rem; line-height: 1.1; margin: 0 0 1rem; }
.lead { color: #595959; }
button { background: #C8102E; color: #FFFFFF; border: 0; border-radius: 0; padding: 0.75rem 1rem; font: inherit; }
a { color: #111111; text-decoration-thickness: 2px; }
a:focus-visible, button:focus-visible, input:focus-visible { outline: 3px solid #C8102E; outline-offset: 2px; }
input { border: 2px solid #111111; border-radius: 0; padding: 0.5rem; font: inherit; }
"""

BAD_HTML = """<!doctype html>
<html>
<head><meta name="viewport" content="width=device-width, user-scalable=no"></head>
<body>
<h1>Werkbank</h1><h1>Trusted by 10,000+ makers</h1>
<img src="hero.png">
<input type="email" placeholder="Email">
<p>Lorem ipsum dolor sit amet.</p>
</body>
</html>
"""

BAD_CSS = """body { color: #9CA3AF; background: linear-gradient(135deg, #7C3AED, #2563EB); }
a:focus { outline: none; }
"""

PAIRS = [
    {"fg": "#111111", "bg": "#FFFFFF", "use": "text", "name": "body text on paper"},
    {"fg": "#595959", "bg": "#FFFFFF", "use": "text", "name": "lead on paper"},
    {"fg": "#FFFFFF", "bg": "#C8102E", "use": "text", "name": "button label on signal red"},
    {"fg": "#C8102E", "bg": "#FFFFFF", "use": "ui", "name": "focus ring on paper"},
]

GOOD_REPORT = """# Evaluation Report: Werkbank landing page (pipeline test)

- **Date:** 2026-12-04
- **Engine:** digital-experience
- **Style DNA:** e2e-blend v1 (blend: bauhaus 60, swiss-international-style 40, plus a project palette)
- **Inspection tools used:** Python scripts only
- **Visual verification:** **not visually verified** (no browser in this test)
- **Rounds:** 1 of at most 3 · stopped because: tools

## 1. Intended Style DNA
Function-led, flush-left grotesque type, a strict grid, a black, white and red palette, no ornament.

## 2. Principles → decisions
| DNA principle | Where it shows in the output (selector, region or element) |
|---|---|
| Flush-left grotesque type | `body` font stack, default left alignment |
| Restrained palette with one accent | `button` background, focus ring |

## 3. Checks
| Check (from engines/digital-experience/checks.md) | Sev. | Result | Method | Notes |
|---|---|---|---|---|
| Text contrast | B | pass | script (`contrast_check.py`) | 4 pairs meet their thresholds |
| Off-palette colours | M | pass | script (`compare_palette.py`) | no colour outside the DNA palette |
| Static accessibility and genericness scan | B | pass | script (`critic_scan.py`) | 0 blocking findings |
| No horizontal scroll at 320px | B | not checked | not checked (no browser in this test) | |

## 4. Issues found and refinements made
| ID | Sev. | Dimension | Location | Evidence | Method | Fix | Status |
|---|---|---|---|---|---|---|---|
| F1 | m | visual quality | whole page | the layout was not rendered | not checked (no browser) | render it at 320, 768 and 1280px | open |

**Three most generic decisions** (even if kept):
1. A single centred column width → an asymmetric grid with a wide left margin.
2. A plain email form → a form set on the grid with a numbered step label.
3. A system font stack → a licensed grotesque chosen for the brand.

## 5. Originality review
Original copy and layout. No third-party assets. Not compared against specific existing sites.

## 6. Remaining limitations
- Not rendered: layout, reflow and focus visibility were checked only in the source.
- Not tested on real devices or with assistive technology.
"""

BAD_REPORT = GOOD_REPORT.replace(
    "- **Visual verification:** **not visually verified** (no browser in this test)",
    "- **Visual verification:** yes, it looks great",
).replace(
    "Original copy and layout.",
    "The page is WCAG compliant and production-ready. Original copy and layout.",
)


def cli(script, *args):
    proc = subprocess.run([sys.executable, str(SCRIPTS / script), *map(str, args)],
                          capture_output=True, text=True, encoding="utf-8", timeout=60)
    return proc.returncode, proc.stdout, proc.stderr


class EndToEndPipelineTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = Path(tempfile.mkdtemp(prefix="behim-e2e-"))
        req = cls.tmp / "request.json"
        req.write_text(json.dumps({"id": "e2e-blend", "name": "E2E Blend", "sources": [
            {"id": "bauhaus", "weight": 60}, {"id": "swiss-international-style", "weight": 40}]}),
            encoding="utf-8")
        code, out, err = cli("blend_styles.py", req, "--out", cls.tmp / "blended.json")
        assert code == 0, f"blend failed: {out}\n{err}"
        dna = json.loads((cls.tmp / "blended.json").read_text(encoding="utf-8"))
        dna["visual_language"]["color"]["palette"] = PALETTE  # stage 4: the project's own palette
        cls.dna = cls.tmp / "dna.json"
        cls.dna.write_text(json.dumps(dna, indent=2), encoding="utf-8")

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def write_page(self, name, html, css):
        d = self.tmp / name
        d.mkdir(exist_ok=True)
        (d / "index.html").write_text(html, encoding="utf-8")
        (d / "styles.css").write_text(css, encoding="utf-8")
        return d

    def test_blended_dna_with_palette_validates(self):
        code, out, _ = cli("validate_dna.py", self.dna)
        self.assertEqual(code, 0, out)
        self.assertIn("VALID", out)

    def test_good_work_passes_every_step(self):
        page = self.write_page("good", GOOD_HTML, GOOD_CSS)
        code, out, err = cli("critic_scan.py", page / "index.html", page / "styles.css",
                             "--dna", self.dna, "--json")
        self.assertEqual(code, 0, out + err)
        found = json.loads(out)["findings"]
        self.assertEqual([f for f in found if f["severity"] == "B"], [])
        self.assertEqual([f["rule"] for f in found if f["rule"].startswith(("A", "D"))], [],
                         "a page written to the checklist should raise no accessibility or DNA findings")

        code, out, err = cli("compare_palette.py", "--dna", self.dna, page / "styles.css", "--json")
        self.assertEqual(code, 0, out + err)
        self.assertEqual(json.loads(out)["off_palette"], [])

        pairs = self.tmp / "pairs.json"
        pairs.write_text(json.dumps(PAIRS), encoding="utf-8")
        code, out, _ = cli("contrast_check.py", "--pairs", pairs)
        self.assertEqual(code, 0, out)

        report = self.tmp / "GOOD.md"
        report.write_text(GOOD_REPORT, encoding="utf-8")
        code, out, _ = cli("report_check.py", report)
        self.assertEqual(code, 0, out)

    def test_planted_problems_are_stopped(self):
        page = self.write_page("bad", BAD_HTML, BAD_CSS)
        code, out, _ = cli("critic_scan.py", page / "index.html", page / "styles.css",
                           "--dna", self.dna, "--json")
        self.assertEqual(code, 1, "blocking findings must give exit code 1")
        rules = {f["rule"] for f in json.loads(out)["findings"]}
        for expected in ("A01", "A02", "A04", "A05", "A08", "C01", "H01", "G01", "D01"):
            with self.subTest(rule=expected):
                self.assertIn(expected, rules)

        code, out, _ = cli("contrast_check.py", "#9CA3AF", "#FFFFFF")
        self.assertEqual(code, 1, out)

        report = self.tmp / "BAD.md"
        report.write_text(BAD_REPORT, encoding="utf-8")
        code, out, _ = cli("report_check.py", report, "--json")
        self.assertEqual(code, 1, out)
        self.assertTrue({"R01", "R03"} <= {e["rule"] for e in json.loads(out)["errors"]}, out)


if __name__ == "__main__":
    unittest.main()
