"""Cross-checks between a profile's JSON and its research .md (review status, references, labels)."""

import unittest

from behim_lib import research_file_checks


def prof(status="reviewed", urls=("https://example.org/a", "https://en.wikipedia.org/wiki/Grid_(graphic_design)")):
    return {
        "review": {"status": status, "reviewed_on": "2026-12-04"},
        "dna": {"references": [{"id": f"ref-{i}", "url": u} for i, u in enumerate(urls)]},
    }


def md(status="reviewed", refs=None, extra_context=""):
    refs = refs if refs is not None else [
        "- Example, \"A\". https://example.org/a/. Accessed 2026-12-04.",
        "- Wikipedia, \"Grid\". https://en.wikipedia.org/wiki/Grid_(graphic_design). Accessed 2026-12-04.",
    ]
    return "\n".join([
        "# X", "", f"> Kind: technique · Review: **{status}**", "",
        "## Context", "- [doc] Documented claim. (Example)", extra_context,
        "## Visual philosophy", "- [interp] An interpretation.",
        "## Distinctive characteristics", "- [doc] Parent:", "  - **Sub-type** inherits the parent label.",
        "## Translation guidance", "- **Web/UI** [interp]: something.",
        "## Originality considerations", "Text.",
        "## Limitations", "Text.",
        "## References", *refs, "",
    ])


class ResearchFileTests(unittest.TestCase):
    def test_consistent_files_pass(self):
        errors, warnings = research_file_checks(prof(), "x.md", md())
        self.assertEqual(errors, [])
        self.assertEqual(warnings, [])

    def test_url_with_parentheses_and_trailing_punctuation_matches(self):
        # Regression: a naive URL regex cut ".../Grid_(graphic_design)" at the first ')'.
        errors, _ = research_file_checks(prof(), "x.md", md())
        self.assertFalse(any("graphic_design" in e for e in errors))

    def test_status_mismatch_is_an_error(self):
        errors, _ = research_file_checks(prof("reviewed"), "x.md", md("draft"))
        self.assertTrue(any("header says 'draft'" in e for e in errors))

    def test_json_reference_missing_from_markdown(self):
        p = prof(urls=("https://example.org/a", "https://en.wikipedia.org/wiki/Grid_(graphic_design)", "https://example.org/extra"))
        errors, _ = research_file_checks(p, "x.md", md())
        self.assertTrue(any("example.org/extra" in e and "not listed" in e for e in errors))

    def test_markdown_reference_missing_from_json(self):
        refs = ["- A. https://example.org/a", "- G. https://en.wikipedia.org/wiki/Grid_(graphic_design)", "- Stray. https://stray.example/"]
        errors, _ = research_file_checks(prof(), "x.md", md(refs=refs))
        self.assertTrue(any("stray.example" in e and "not a JSON reference" in e for e in errors))

    def test_reviewed_needs_two_url_references(self):
        errors, _ = research_file_checks(prof(urls=("https://example.org/a",)), "x.md", md(refs=["- A. https://example.org/a"]))
        self.assertTrue(any(">= 2 references" in e for e in errors))

    def test_draft_may_have_one_reference(self):
        errors, _ = research_file_checks(prof("draft", urls=("https://example.org/a",)), "x.md",
                                         md("draft", refs=["- A. https://example.org/a"]))
        self.assertEqual(errors, [])

    def test_unlabelled_top_level_bullet_warns(self):
        _, warnings = research_file_checks(prof(), "x.md", md(extra_context="- A claim with no label."))
        self.assertEqual(len(warnings), 1)
        self.assertIn("no [doc]/[interp] label", warnings[0])

    def test_explicit_gap_bullets_are_allowed(self):
        _, warnings = research_file_checks(prof(), "x.md", md(extra_context="- **Not documented by any source read:** line weight."))
        self.assertEqual(warnings, [])

    def test_missing_section_is_an_error(self):
        text = md().replace("## Limitations", "## Caveats")
        errors, _ = research_file_checks(prof(), "x.md", text)
        self.assertTrue(any("'## Limitations'" in e for e in errors))


if __name__ == "__main__":
    unittest.main()
