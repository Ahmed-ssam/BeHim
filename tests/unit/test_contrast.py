"""WCAG contrast checker against known reference values."""

import io
import json
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

from tests import helpers  # noqa: F401
import contrast_check as cc


class ContrastTests(unittest.TestCase):
    def test_black_white_is_21(self):
        self.assertAlmostEqual(cc.contrast_ratio("#000", "#ffffff"), 21.0, places=6)

    def test_same_colour_is_1(self):
        self.assertAlmostEqual(cc.contrast_ratio("#777777", "#777777"), 1.0, places=6)

    def test_order_independent(self):
        self.assertEqual(cc.contrast_ratio("#123456", "#fedcba"), cc.contrast_ratio("#fedcba", "#123456"))

    def test_767676_on_white_passes_aa(self):
        # #767676 is the commonly cited lightest grey passing 4.5:1 on white (~4.54)
        r = cc.contrast_ratio("#767676", "#ffffff")
        self.assertGreater(r, 4.5)
        self.assertLess(r, 4.6)

    def test_777777_on_white_fails_aa_no_rounding(self):
        r = cc.contrast_ratio("#777777", "#ffffff")
        self.assertLess(r, 4.5)  # ~4.48 must fail; thresholds are not rounded
        self.assertFalse(cc.assess("#777777", "#ffffff")["pass"])

    def test_thresholds_by_use(self):
        a = cc.assess("#777777", "#ffffff", "large-text")
        self.assertTrue(a["pass"])
        self.assertEqual(a["required"], 3.0)

    def test_bad_hex(self):
        with self.assertRaises(cc.InputError):
            cc.parse_hex("#12345")
        with self.assertRaises(cc.InputError):
            cc.assess("#000", "#fff", "huge")

    def test_pairs_file_and_exit_code(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "pairs.json"
            p.write_text(json.dumps([{"name": "ok", "fg": "#000", "bg": "#fff"},
                                     {"name": "bad", "fg": "#777", "bg": "#fff"}]), encoding="utf-8")
            out = io.StringIO()
            with redirect_stdout(out):
                code = cc.main(["--pairs", str(p)])
            self.assertEqual(code, 1)
            self.assertIn("FAIL", out.getvalue())


if __name__ == "__main__":
    unittest.main()
