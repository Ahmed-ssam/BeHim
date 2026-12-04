"""Visual Critic helpers: critic_scan.py (static HTML/CSS scan), report_check.py (claims linter)
and the CSS colour parser they rely on. Fixtures here are synthetic and independent of
examples/critic/, so the scanner is not tuned on the exit-check page."""

import contextlib
import io
import json
import shutil
import tempfile
import unittest
from pathlib import Path

import tests.helpers  # noqa: F401  (puts skills/behim/scripts on sys.path)
import critic_scan
import report_check
from image_io import css_colours

GOOD_HTML = """<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1"><title>t</title>
<link rel="stylesheet" href="s.css"></head><body><main>
<h1>Title</h1><h2>Section</h2><p>Plain, specific copy.</p>
<img src="a.png" alt="A described image"><label for="e">Email</label><input id="e" type="email">
<a href="/about">About the library</a><button type="button">Save</button>
</main></body></html>"""
GOOD_CSS = """body { font-family: "Helvetica Neue", sans-serif; color: #111111; }
:focus-visible { outline: 3px solid #111111; }
.btn { transition: transform 120ms ease; }
@media (prefers-reduced-motion: reduce) { .btn { transition: none; } }
"""


def rules(findings):
    return {f["rule"] for f in findings}


class ScanCase(unittest.TestCase):
    def setUp(self):
        self.dir = Path(tempfile.mkdtemp(prefix="behim-critic-"))

    def tearDown(self):
        shutil.rmtree(self.dir, ignore_errors=True)

    def scan(self, html=GOOD_HTML, css=GOOD_CSS, dna=None):
        (self.dir / "index.html").write_text(html, encoding="utf-8")
        (self.dir / "s.css").write_text(css, encoding="utf-8")
        dna_path = None
        if dna is not None:
            dna_path = self.dir / "dna.json"
            dna_path.write_text(json.dumps(dna), encoding="utf-8")
        return critic_scan.scan([str(self.dir / "index.html")], str(dna_path) if dna_path else None)


class CriticScanTests(ScanCase):
    def test_good_page_has_no_findings(self):
        self.assertEqual(self.scan(), [])

    def test_markup_rules(self):
        html = ("<html><head><meta name='viewport' content='width=device-width, user-scalable=no'></head><body>"
                "<h1>A</h1><h1>B</h1><h4>skip</h4><img src='x.png'><input type='email' placeholder='Email'>"
                "<a href='#'><svg></svg></a><a href='/x'>click here</a><div tabindex='3'>x</div></body></html>")
        found = rules(self.scan(html=html))
        for r in ("A01", "A02", "A03", "A04", "A05", "A06", "A07", "A08", "A09", "A10"):
            self.assertIn(r, found, r)

    def test_svg_title_and_aria_label_count_as_names(self):
        html = GOOD_HTML.replace("</main>", "<a href='/t'><svg><title>Twitter</title></svg></a>"
                                            "<button aria-label='Close'><svg></svg></button></main>")
        self.assertNotIn("A06", rules(self.scan(html=html)))

    def test_focus_outline_removed_vs_restored(self):
        self.assertIn("C01", rules(self.scan(css="*:focus { outline: none; }")))
        self.assertNotIn("C01", rules(self.scan(css="*:focus { outline: none; } :focus-visible { outline: 2px solid #000; }")))

    def test_motion_requires_reduced_motion_query(self):
        self.assertIn("C02", rules(self.scan(css=".a { animation: spin 2s; } @keyframes spin { to { transform: rotate(1turn); } }")))
        self.assertNotIn("C02", rules(self.scan()))

    def test_transition_all_layout_and_infinite(self):
        css = GOOD_CSS + ".b { transition: all .3s; } .c { transition: width .2s; } .d { animation: x 1s infinite; }"
        found = self.scan(css=css)
        self.assertEqual(sum(1 for f in found if f["rule"] == "C03"), 2)
        self.assertIn("C09", rules(found))

    def test_font_family_count_justify_tiny_text(self):
        css = GOOD_CSS + "h1 { font-family: Georgia, serif; } .x { font-family: 'Comic Neue'; text-align: justify; font-size: 10px; }"
        self.assertTrue({"C04", "C05", "C08"} <= rules(self.scan(css=css)))

    def test_purple_blue_gradient_in_any_syntax(self):
        for grad in ("linear-gradient(90deg, #7c3aed, #3b82f6)", "linear-gradient(hsl(262 83% 58%), rgb(59 130 246))"):
            with self.subTest(grad=grad):
                self.assertIn("G01", rules(self.scan(css=GOOD_CSS + f".h {{ background: {grad}; }}")))
        self.assertNotIn("G01", rules(self.scan(css=GOOD_CSS + ".h { background: linear-gradient(#111111, #333333); }")))

    def test_generic_patterns(self):
        css = GOOD_CSS + (".a{border-radius:12px} .b{border-radius:12px} .c{border-radius:12px} .d{border-radius:12px}"
                          ".g{color:#6b7280} .k{backdrop-filter: blur(8px)} .t{-webkit-background-clip:text}"
                          ".blob{filter: blur(40px); border-radius: 50%}")
        self.assertTrue({"G02", "G04", "G05", "G06", "G08"} <= rules(self.scan(css=css)))

    def test_emoji_icons_cards_and_copy(self):
        cards = "".join(f"<div><div>🚀</div><h3>T{i}</h3><p>x</p></div>" for i in range(3))
        html = GOOD_HTML.replace("</main>", f"<section>{cards}</section><p>Supercharge your seamless workflow.</p>"
                                            "<p>Trusted by 5,000+ teams.</p><p>★★★★★</p><p>Lorem ipsum dolor sit amet.</p>"
                                            "<blockquote>Great tool. — Ana, CEO</blockquote></main>")
        self.assertTrue({"G03", "G07", "G09", "H01", "H02", "H03"} <= rules(self.scan(html=html)))

    def test_contrast_ratio_text_is_not_a_star_rating(self):
        html = GOOD_HTML.replace("</main>", "<p>Body text meets 4.5:1 on paper.</p></main>")
        self.assertNotIn("H02", rules(self.scan(html=html)))

    def test_product_claims_the_brief_does_not_make(self):
        # Regression: in the first visual pilot (2026-12-04) pages invented "No card needed" and
        # "pricing shared before your trial ends" for a brief that said neither.
        html = GOOD_HTML.replace("</main>", "<p>Free for 30 days. No card needed. Pricing shared before your trial "
                                            "ends.</p><p>Exports as CSV. Import your drawing list.</p>"
                                            "<p>Cancel anytime [confirm: cancellation terms].</p></main>")
        (self.dir / "index.html").write_text(html, encoding="utf-8")
        (self.dir / "s.css").write_text(GOOD_CSS, encoding="utf-8")
        page = str(self.dir / "index.html")
        claims = lambda found: sorted(f["message"].split('"')[1].lower() for f in found if f["rule"] == "H04")  # noqa: E731
        self.assertEqual(claims(critic_scan.scan([page])),
                         ["before your trial ends", "exports as", "import your", "no card"])
        brief = self.dir / "brief.txt"
        brief.write_text("A free 30-day trial, no card required. Data exports as CSV.", encoding="utf-8")
        found = critic_scan.scan([page], brief=str(brief))
        self.assertEqual(claims(found), ["before your trial ends", "import your"])
        self.assertTrue(all("not in the brief" in f["message"] for f in found if f["rule"] == "H04"))
        with contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(critic_scan.main([page, "--brief", str(self.dir / "missing.txt")]), 2)

    def test_exit_code_reflects_blocking(self):
        (self.dir / "index.html").write_text(GOOD_HTML.replace(' lang="en"', ""), encoding="utf-8")
        (self.dir / "s.css").write_text(GOOD_CSS, encoding="utf-8")
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(critic_scan.main([str(self.dir / "index.html")]), 1)
            (self.dir / "index.html").write_text(GOOD_HTML, encoding="utf-8")
            self.assertEqual(critic_scan.main([str(self.dir / "index.html")]), 0)

    def test_rejects_unsupported_input(self):
        (self.dir / "x.txt").write_text("hi", encoding="utf-8")
        with contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(critic_scan.main([str(self.dir / "x.txt")]), 2)


def mini_dna(**traits):
    vl = {}
    for path, value in traits.items():
        cat, name = path.split("__")
        vl.setdefault(cat, {})[name] = {"value": value, "evidence": {"kind": "inference", "confidence": "medium"}}
    vl.setdefault("color", {})["palette"] = {"swatches": [{"hex": "#111111", "role": "text"}, {"hex": "#FFFFFF", "role": "background"}]}
    return {"visual_language": vl}


class DnaFidelityTests(ScanCase):
    def test_off_palette_colour(self):
        found = self.scan(css=GOOD_CSS + ".x { color: rgb(200, 30, 30); }", dna=mini_dna())
        self.assertIn("D01", rules(found))

    def test_centred_text_against_flush_left_dna(self):
        css = GOOD_CSS + ".a{text-align:center} .b{text-align:center}"
        self.assertIn("D02", rules(self.scan(css=css, dna=mini_dna(composition__alignment="flush_left"))))
        self.assertNotIn("D02", rules(self.scan(css=css, dna=mini_dna(composition__alignment="centered"))))

    def test_script_face_against_grotesque_dna(self):
        css = GOOD_CSS + "h1 { font-family: 'Lobster', cursive; }"
        self.assertIn("D03", rules(self.scan(css=css, dna=mini_dna(typography__classification=["grotesque"]))))
        self.assertNotIn("D03", rules(self.scan(css=css, dna=mini_dna(typography__classification=["script"]))))

    def test_rounded_corners_against_low_curvature(self):
        css = GOOD_CSS + ".a{border-radius:12px} .b{border-radius:1rem} .c{border-radius:50%}"
        self.assertIn("D04", rules(self.scan(css=css, dna=mini_dna(geometry__curvature="very_low"))))
        self.assertNotIn("D04", rules(self.scan(css=css, dna=mini_dna(geometry__curvature="high"))))

    def test_looping_motion_against_low_motion_density(self):
        css = GOOD_CSS + ".a { animation: pulse 2s infinite; }"
        self.assertIn("D05", rules(self.scan(css=css, dna=mini_dna(motion__density="very_low"))))


GOOD_REPORT = """# Evaluation Report: Demo

- **Date:** 2026-12-04
- **Inspection tools used:** browser screenshots at 320 and 1280px; Python scripts
- **Visual verification:** yes (screenshots at 320 and 1280px)

## 1. Intended Style DNA
Flush-left grotesque type on a grid.

## 2. Principles → decisions
| DNA principle | Where |
|---|---|
| Grid | `.layout` uses 12 columns |

## 3. Checks
| Check | Sev. | Result | Method | Notes |
|---|---|---|---|---|
| Text contrast | B | pass | script (`contrast_check.py`) | Lowest 4.62:1 |
| Layout at 320px | B | pass | screenshot (320px) | No overflow |
| Reduced motion | B | pass (code review) | code review | — |

## 4. Issues found and refinements made
| ID | Sev. | Dimension | Location | Evidence | Method | Fix | Status |
|---|---|---|---|---|---|---|---|
| F1 | M | fidelity | `.hero` | centred | screenshot | flush left | fixed (round 1) |

## 5. Originality review
No resemblance found to the references compared; not a legal clearance.

## 6. Remaining limitations
- Not tested on real devices or with a screen reader.
"""


class ReportCheckTests(unittest.TestCase):
    def errs(self, text):
        return {e["rule"] for e in report_check.check(text)[0]}

    def test_good_report_passes(self):
        errors, warnings = report_check.check(GOOD_REPORT)
        self.assertEqual(errors, [])
        self.assertEqual(warnings, [])

    def test_absolute_claims(self):
        for claim in ("The page is WCAG compliant.", "Fully accessible.", "Pixel-perfect at all sizes.",
                      "The mark is trademark-safe.", "Production-ready."):
            with self.subTest(claim=claim):
                self.assertIn("R01", self.errs(GOOD_REPORT + claim + "\n"))

    def test_negated_claims_are_allowed(self):
        self.assertNotIn("R01", self.errs(GOOD_REPORT + "We do not claim it is fully accessible.\n"))

    def test_print_ready(self):
        self.assertIn("R02", self.errs(GOOD_REPORT + "The poster is print-ready.\n"))
        self.assertNotIn("R02", self.errs(GOOD_REPORT + "The poster is a draft, not print-ready.\n"))

    def test_visual_claim_without_visual_method(self):
        text = GOOD_REPORT.replace("| screenshot (320px) |", "| code review |").replace("| screenshot | flush left", "| code review | flush left")
        self.assertIn("R03", self.errs(text))

    def test_not_checked_row_naming_a_browser_is_not_a_visual_method(self):
        # Regression (found by tests/integration/test_end_to_end.py): "not checked (no browser)"
        # used to count as a visual method because it contains the word "browser".
        text = (GOOD_REPORT.replace("| screenshot (320px) |", "| not checked (no browser this session) |")
                .replace("| B | pass | not checked", "| B | not checked | not checked")
                .replace("| screenshot | flush left", "| code review | flush left"))
        self.assertIn("R03", self.errs(text))

    def test_honest_not_visually_verified_header_passes(self):
        # Regression: the template's own wording "**not visually verified**" was read as a claim.
        text = (GOOD_REPORT.replace("yes (screenshots at 320 and 1280px)", "**not visually verified** (no browser)")
                .replace("| B | pass | screenshot (320px) |", "| B | not checked | not checked (no browser) |")
                .replace("| screenshot | flush left", "| code review | flush left"))
        self.assertNotIn("R03", self.errs(text))
        self.assertNotIn("R03", self.errs(text + "It was not yet visually verified.\n"))
        self.assertIn("R03", self.errs(text + "No issues remain; visually verified at 320px.\n"))

    def test_pass_with_not_checked_and_missing_method(self):
        bad = GOOD_REPORT.replace("| Reduced motion | B | pass (code review) | code review | — |",
                                  "| Reduced motion | B | pass | not checked | — |\n| Targets | M | pass |  | — |")
        self.assertIn("R04", self.errs(bad))

    def test_numeric_scores_but_not_contrast_ratios(self):
        self.assertIn("R05", self.errs(GOOD_REPORT + "Overall: 9/10.\n"))
        self.assertIn("R05", self.errs(GOOD_REPORT + "Style fidelity 95% on-brand.\n"))
        self.assertNotIn("R05", self.errs(GOOD_REPORT + "Lowest pair 4.5:1.\n"))

    def test_template_placeholders_and_missing_sections(self):
        self.assertIn("R06", self.errs(GOOD_REPORT.replace("Flush-left grotesque type on a grid.", "<2–4 lines>")))
        self.assertIn("R06", self.errs(GOOD_REPORT.replace("## 5. Originality review", "## 5. Notes")))
        self.assertNotIn("R06", self.errs(GOOD_REPORT.replace("No resemblance", "The SVG has a <title>. No resemblance")))

    def test_empty_limitations(self):
        self.assertIn("R07", self.errs(GOOD_REPORT.replace("- Not tested on real devices or with a screen reader.\n", "")))

    def test_tested_on_device_warns(self):
        _, warnings = report_check.check(GOOD_REPORT + "Tested on iOS Safari.\n")
        self.assertIn("W01", {w["rule"] for w in warnings})

    def test_bare_pass_by_code_review_on_blocking_check_warns(self):
        text = GOOD_REPORT.replace("| Reduced motion | B | pass (code review) |", "| Reduced motion | B | pass |")
        self.assertIn("W02", {w["rule"] for w in report_check.check(text)[1]})


class CssColourParserTests(unittest.TestCase):
    def test_formats(self):
        got = css_colours("#abc #11223380 rgb(255, 0, 0) rgba(0 128 255 / 50%) hsl(120deg 100% 25%) #0000")
        self.assertEqual([c for c, _ in got], [(170, 187, 204), (17, 34, 51), (255, 0, 0), (0, 128, 255), (0, 128, 0), (0, 0, 0)])
        self.assertAlmostEqual(got[1][1], 128 / 255)
        self.assertEqual(got[3][1], 0.5)
        self.assertEqual(got[5][1], 0.0)

    def test_skips_fragments_vars_and_bad_lengths(self):
        self.assertEqual(css_colours('<a href="#feed">x</a> url(#fade) rgb(var(--x)) #12345'), [])


if __name__ == "__main__":
    unittest.main()
