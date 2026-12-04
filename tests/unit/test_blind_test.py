"""The blind-test kit (tools/blind_test.py): it matches the benchmark protocol, keeps BeHim out of
conditions A and B, keeps the rating page blind, and scores correctly."""

import contextlib
import importlib.util
import io
import json
import re
import shutil
import tempfile
import unittest
from pathlib import Path

from tests.helpers import ROOT

spec = importlib.util.spec_from_file_location("blind_test", ROOT / "tools" / "blind_test.py")
bt = importlib.util.module_from_spec(spec)
spec.loader.exec_module(bt)

BRIEFS = [
    {"id": "web-one", "title": "Web brief", "deliverable": "index.html",
     "text": "Design a page for a fictional bakery. Deliver it as `index.html` in the current folder."},
    {"id": "logo-one", "title": "Logo brief", "deliverable": "logo.svg", "small_sizes": [16, 32],
     "text": "Design a logo for a fictional bakery. Deliver it as `logo.svg` in the current folder."},
]
PAGE = ('<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>T</title>'
        '<link rel="stylesheet" href="site.css"></head><body><main><h1>{label}</h1>{extra}</main></body></html>')
LOGO = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 10 10"><title>Logo</title><rect width="10" height="10"/></svg>'


def run(*argv):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = bt.main([str(a) for a in argv])
    return code, out.getvalue() + err.getvalue()


class ProtocolTests(unittest.TestCase):
    def test_b_text_is_the_benchmark_text_word_for_word(self):
        text = (ROOT / "docs" / "BENCHMARK.md").read_text(encoding="utf-8")
        quoted = re.search(r'\*\*B text \(verbatim\):\*\* "(.+?)"\n\n', text, flags=re.S).group(1)
        self.assertEqual(" ".join(quoted.replace(">", " ").split()), bt.B_TEXT)

    def test_criteria_are_the_benchmark_rating_sheet(self):
        text = (ROOT / "docs" / "BENCHMARK.md").read_text(encoding="utf-8")
        sheet = text.split("**Rating sheet**", 1)[1].split("**Reporting.**", 1)[0]
        rows = re.findall(r"^\| ((?!Criterion|---).+?) \| \| \| \| \|$", sheet, flags=re.M)
        self.assertEqual(rows, [label for _, label in bt.CRITERIA])

    def test_default_briefs_are_valid(self):
        bt.validate_briefs(bt.DEFAULT_BRIEFS)
        for brief in bt.DEFAULT_BRIEFS:
            with self.subTest(brief=brief["id"]):
                self.assertNotRegex(brief["text"], re.compile(r"behim|style dna|skill", re.I))

    def test_bad_briefs_are_refused(self):
        good = dict(BRIEFS[0])
        for change in ({"id": "Bad Id"}, {"deliverable": "../index.html"}, {"deliverable": "page.pdf"},
                       {"text": "No file named here."}, {"small_sizes": [2]}, {"extra": 1}):
            with self.subTest(change=change):
                with self.assertRaises(bt.KitError):
                    bt.validate_briefs([{**good, **change}])
        with self.assertRaises(bt.KitError):
            bt.validate_briefs([good, dict(good)])  # duplicate id

    def test_codes_never_look_like_a_condition(self):
        self.assertFalse(set(bt.CODE_ALPHABET) & set("ABC"))

    def test_redaction_catches_skill_specific_words(self):
        text, n = bt.redact("Made with the BeHim skill. Style DNA: see style-dna.json; ran critic_scan.py and "
                            "the Visual Critic. Loaded .claude/skills/behim/SKILL.md")
        self.assertGreaterEqual(n, 6)
        self.assertNotRegex(text, re.compile(r"behim|dna|critic|skill", re.I))


class KitTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="behim-blind-"))
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        self.home = self.tmp / "claude-home"
        self.home.mkdir()
        self.briefs = self.tmp / "briefs.json"
        self.briefs.write_text(json.dumps(BRIEFS), encoding="utf-8")
        self.kit = self.tmp / "kit"

    def prepare(self, *extra):
        return run("prepare", "--out", self.kit, "--briefs", self.briefs, "--claude-home", self.home, *extra)

    def fill_outputs(self, skip=()):
        for cond in "ABC":
            web = self.kit / "runs" / "web-one" / f"{cond}1"
            if f"web-one/{cond}" not in skip:
                extra = "<!-- built with BeHim -->" if cond == "C" else ""
                (web / "index.html").write_text(PAGE.format(label=f"Bakery {cond}", extra=extra), encoding="utf-8")
                (web / "site.css").write_text("body{margin:0}", encoding="utf-8")
            if cond == "C":
                (web / "REPLY.md").write_text("I used the BeHim skill and wrote a Style DNA.", encoding="utf-8")
            logo = self.kit / "runs" / "logo-one" / f"{cond}1"
            if f"logo-one/{cond}" not in skip:
                (logo / "logo.svg").write_text(LOGO, encoding="utf-8")

    def test_prepare_builds_the_sessions(self):
        code, out = self.prepare()
        self.assertEqual(code, 0, out)
        kit = json.loads((self.kit / "kit.json").read_text(encoding="utf-8"))
        self.assertEqual(kit["b_text"], bt.B_TEXT)
        for brief in BRIEFS:
            for cond in "ABC":
                folder = self.kit / "runs" / brief["id"] / f"{cond}1"
                prompt = (folder / "PROMPT.txt").read_text(encoding="utf-8")
                with self.subTest(brief=brief["id"], condition=cond):
                    self.assertTrue(prompt.startswith(brief["text"]))
                    self.assertEqual(bt.B_TEXT in prompt, cond == "B")
                    self.assertEqual((folder / ".claude" / "skills" / "behim" / "SKILL.md").is_file(), cond == "C")
                    if cond != "C":
                        self.assertFalse((folder / ".claude").exists(), "BeHim must load only in condition C")
        order = (self.kit / "RUN-ORDER.md").read_text(encoding="utf-8")
        self.assertIn(bt.STANDARD_REPLY, order)
        self.assertEqual(len(re.findall(r"^\| \d+ \| `runs/", order, flags=re.M)), 6)

    def test_prepare_refuses_unsafe_places_and_global_installs(self):
        code, out = run("prepare", "--out", ROOT / "blind-kit", "--claude-home", self.home)
        self.assertEqual(code, 2)
        self.assertIn("outside the BeHim repository", out)
        self.kit.mkdir()
        (self.kit / "keep.txt").write_text("mine", encoding="utf-8")
        code, out = self.prepare()
        self.assertEqual(code, 2)
        self.assertEqual((self.kit / "keep.txt").read_text(encoding="utf-8"), "mine")
        (self.kit / "keep.txt").unlink()
        (self.home / "skills" / "behim").mkdir(parents=True)
        (self.home / "skills" / "behim" / "SKILL.md").write_text("---\nname: behim\n---\n", encoding="utf-8")
        code, out = self.prepare()
        self.assertEqual(code, 1)
        self.assertIn("personal skill", out)
        self.assertFalse((self.kit / "kit.json").exists())

    def test_blind_waits_for_missing_outputs(self):
        self.prepare()
        self.fill_outputs(skip={"logo-one/B"})
        code, out = run("blind", "--out", self.kit)
        self.assertEqual(code, 1)
        self.assertIn("logo-one/B1", out)
        code, out = run("blind", "--out", self.kit, "--allow-missing", "--seed", 7)
        self.assertEqual(code, 0, out)
        key = json.loads((self.kit / "answer-key.json").read_text(encoding="utf-8"))
        self.assertEqual(len(key["outputs"]), 5)
        self.assertEqual(key["missing"], [{"brief": "logo-one", "condition": "B", "run": 1,
                                           "folder": "runs/logo-one/B1"}])
        code, out = run("blind", "--out", self.kit, "--allow-missing")
        self.assertEqual(code, 1, "blinding twice would change the codes")

    def test_rating_page_and_blind_copies_stay_blind(self):
        self.prepare()
        self.fill_outputs()
        code, out = run("blind", "--out", self.kit, "--seed", 3)
        self.assertEqual(code, 0, out)
        self.assertIn("Redacted", out)
        key = json.loads((self.kit / "answer-key.json").read_text(encoding="utf-8"))
        page = (self.kit / "rate.html").read_text(encoding="utf-8")
        self.assertNotRegex(page, re.compile(r"behim|style dna|condition", re.I))
        data = json.loads(re.search(r"const DATA = (\{.*?\});\n", page).group(1))
        cards = [o for g in data["groups"] for o in g["outputs"]]
        self.assertEqual(sorted(o["code"] for o in cards), sorted(key["outputs"]))
        for o in cards:
            with self.subTest(code=o["code"]):
                self.assertEqual(set(o) - {"reply", "content"}, {"code", "kind", "file", "small"})
                self.assertTrue((self.kit / o["file"]).is_file())
                self.assertEqual(o["small"], [16, 32] if o["kind"] == "svg" else [])
        for path in (self.kit / "blind").rglob("*"):
            if path.is_file():
                self.assertNotRegex(path.read_text(encoding="utf-8"), re.compile(r"behim", re.I))
        web_codes = [c for c, e in key["outputs"].items() if e["brief"] == "web-one"]
        for c in web_codes:
            self.assertTrue((self.kit / "blind" / c / "site.css").is_file(), "local stylesheet copied")
        # The originals are untouched.
        self.assertIn("BeHim", (self.kit / "runs" / "web-one" / "C1" / "index.html").read_text(encoding="utf-8"))
        # No script-closing text can escape the embedded data.
        self.assertEqual(page.count("</script>"), 1)

    def test_no_replies_option(self):
        self.prepare()
        self.fill_outputs()
        run("blind", "--out", self.kit, "--no-replies", "--seed", 1)
        page = (self.kit / "rate.html").read_text(encoding="utf-8")
        data = json.loads(re.search(r"const DATA = (\{.*?\});\n", page).group(1))
        self.assertFalse(any("reply" in o for g in data["groups"] for o in g["outputs"]))

    def write_ratings(self, scores, *, kit=None, drop=None):
        key = json.loads((self.kit / "answer-key.json").read_text(encoding="utf-8"))
        sheets = {}
        for code, entry in key["outputs"].items():
            sheets[code] = {crit: scores[entry["condition"]] for crit, _ in bt.CRITERIA}
            if entry["condition"] == "A" and entry["brief"] == "logo-one":
                sheets[code]["faithful"] = "n/a"
                sheets[code]["note"] = "Plain square | no idea"
        if drop:
            sheets[next(iter(sheets))].pop(drop)
        path = self.kit / "ratings.json"
        path.write_text(json.dumps({"format": 1, "kit": kit or key["kit"], "rater": "Tester", "ratings": sheets}),
                        encoding="utf-8")
        return key

    def test_score_unblinds_and_summarises(self):
        self.prepare()
        self.fill_outputs()
        run("blind", "--out", self.kit, "--seed", 5)
        key = self.write_ratings({"A": 1, "B": 2, "C": 3})
        code, out = run("score", "--out", self.kit)
        self.assertEqual(code, 0, out)
        self.assertIn("C (BeHim): mean 3.00", out)
        self.assertIn("highest (or tied) in 2 of 2", out)
        md = (self.kit / "results.md").read_text(encoding="utf-8")
        self.assertIn("| Distinctive | 1.00 (2·0·0) | 2.00 (0·2·0) | 3.00 (0·0·2) |", md)
        self.assertIn("| Faithful | 1.00 (1·0·0, n/a 1) |", md)
        self.assertIn("| **All criteria** | **1.00** | **2.00** | **3.00** |", md)
        self.assertIn("Plain square \\| no idea", md)
        self.assertIn("Indicative only", md)
        for code in key["outputs"]:
            self.assertIn(f"| {code} |", md)
        results = json.loads((self.kit / "results.json").read_text(encoding="utf-8"))
        checks = {r["kind"]: r["checks"] for r in results["outputs"]}
        self.assertEqual(checks["web"]["tool"], "critic_scan")
        self.assertEqual(checks["svg"]["tool"], "svg_check")
        self.assertNotIn("error", checks["web"])

    def test_score_refuses_incomplete_or_foreign_ratings(self):
        self.prepare()
        self.fill_outputs()
        run("blind", "--out", self.kit, "--seed", 9)
        self.write_ratings({"A": 1, "B": 2, "C": 3}, drop="honesty")
        code, out = run("score", "--out", self.kit)
        self.assertEqual(code, 1)
        self.assertIn("aren't fully rated", out)
        self.assertFalse((self.kit / "results.md").exists())
        self.assertEqual(run("score", "--out", self.kit, "--allow-incomplete")[0], 0)
        self.write_ratings({"A": 1, "B": 2, "C": 3}, kit="00000000")
        self.assertEqual(run("score", "--out", self.kit)[0], 2)
        self.write_ratings({"A": 1, "B": 2, "C": 4})
        self.assertEqual(run("score", "--out", self.kit)[0], 2)

    def test_briefs_export_round_trips(self):
        dest = self.tmp / "mine.json"
        self.assertEqual(run("briefs", "--export", dest)[0], 0)
        self.assertEqual(bt.validate_briefs(json.loads(dest.read_text(encoding="utf-8"))), bt.DEFAULT_BRIEFS)
        self.assertEqual(run("briefs", "--export", dest)[0], 2, "never overwrites a file")


if __name__ == "__main__":
    unittest.main()
