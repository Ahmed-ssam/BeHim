"""The eval suite in evals/ is well formed for `claude plugin eval`.

The format rules below mirror Claude Code 2.1.334's case and grader schema and
its eval-authoring guide (prompt.md plus graders/*.md). The CLI is the final
judge. These tests catch mistakes before a paid run: unknown keys, bad match
modes, a grader that can't pass with the tools the case allows, or a case
that scores nothing under ablation.
"""

import re
import unittest

from tests.helpers import ROOT

EVALS = ROOT / "evals"
PROMPT_KEYS = {"max_turns", "timeout_seconds", "allowed_tools", "model", "runs"}
GRADER_KEYS = {
    "regex": {"type", "target", "match", "flags", "weight", "arm"},
    "file_exists": {"type", "path", "exists", "weight", "arm"},
    "llm": {"type", "focus", "weight", "arm"},
    "tool_used": {"type", "tool", "input_match", "min", "max", "weight", "arm"},
    "tool_order": {"type", "before", "after", "weight", "arm"},
    "baseline": {"type", "baseline_file", "weight", "arm"},
}
NEEDS_BODY = {"regex", "llm", "baseline"}
TARGETS = {"last_message", "trace", "files", "mock_calls"}
WRITE_TOOLS = {"Write", "Edit"}
# The categories the Phase 6 roadmap asks for, and the case-name words that cover them.
# Brand and art direction left with D-028 (web and UI only).
REQUIRED_CATEGORIES = {
    "trigger": "trigger", "non-trigger": "nontrigger", "analysis": "analysis", "translation": "translation",
    "originality": "originality", "web": "web", "honesty": "honesty", "critic": "critic", "scope": "scope",
    "prompt only": "prompt-to-site",
}
REMOVED_CATEGORIES = ("brand", "art-direction")  # D-028


def scalar(v: str):
    v = v.strip()
    if v.startswith("[") and v.endswith("]"):
        return [scalar(x) for x in v[1:-1].split(",") if x.strip()]
    if v.startswith("{") and v.endswith("}"):
        return {k.strip(): scalar(x) for k, x in (p.split(":", 1) for p in v[1:-1].split(","))}
    if len(v) >= 2 and v[0] == v[-1] and v[0] in "\"'":
        return v[1:-1]
    if v in ("true", "false"):
        return v == "true"
    if re.fullmatch(r"-?\d+", v):
        return int(v)
    return v


def parse(path):
    """Split a Markdown file into flat YAML frontmatter (dict) and body."""
    text = path.read_text(encoding="utf-8").replace("\r\n", "\n")
    m = re.match(r"^---\n(.*?)\n?---\n?(.*)$", text, flags=re.S)
    assert m, f"{path} has no frontmatter"
    fm = {}
    for line in m.group(1).splitlines():
        if line.strip():
            key, _, value = line.partition(":")
            assert key == key.strip() and key, f"{path}: bad frontmatter line {line!r}"
            fm[key] = scalar(value)
    return fm, m.group(2).strip()


def cases():
    return sorted(p for p in EVALS.iterdir() if p.is_dir() and p.name != "results" and not p.name.startswith("."))


class EvalSuiteFormatTests(unittest.TestCase):
    def test_suite_exists_and_names_are_unique_and_numbered(self):
        names = [c.name for c in cases()]
        self.assertGreaterEqual(len(names), 10)
        self.assertEqual(len(names), len(set(names)))
        for n in names:
            self.assertRegex(n, r"^\d{2}-[a-z0-9]+(-[a-z0-9]+)*$")
        prefixes = [n[:2] for n in names]
        self.assertEqual(len(prefixes), len(set(prefixes)), "two cases share a number")

    def test_every_roadmap_category_is_covered(self):
        names = " ".join(c.name for c in cases())
        for category, word in REQUIRED_CATEGORIES.items():
            with self.subTest(category=category):
                self.assertIn(word, names)
        for word in REMOVED_CATEGORIES:
            with self.subTest(removed=word):
                self.assertNotIn(word, names, "D-028 removed this category")

    def test_prompts(self):
        for case in cases():
            with self.subTest(case=case.name):
                fm, body = parse(case / "prompt.md")
                self.assertLessEqual(set(fm), PROMPT_KEYS)
                self.assertTrue(body, "empty prompt")
                self.assertTrue(1 <= fm["max_turns"] <= 200)
                self.assertTrue(1 <= fm["timeout_seconds"] <= 3600)
                self.assertIsInstance(fm["allowed_tools"], list)
                self.assertIn("Skill", fm["allowed_tools"], "the with-plugin arm needs Skill to load BeHim")
                self.assertNotRegex(body, r"[A-Za-z]:\\|~/|/Users/|/home/", "no absolute paths in prompts")

    def test_graders(self):
        for case in cases():
            tools = set(parse(case / "prompt.md")[0]["allowed_tools"])
            graders = sorted((case / "graders").glob("*.md"))
            self.assertTrue(graders, f"{case.name} has no graders")
            for g in graders:
                with self.subTest(case=case.name, grader=g.stem):
                    fm, body = parse(g)
                    kind = fm.get("type")
                    self.assertIn(kind, GRADER_KEYS)
                    self.assertLessEqual(set(fm), GRADER_KEYS[kind])
                    self.assertEqual(bool(body), kind in NEEDS_BODY, "body is required for regex/llm/baseline only")
                    if "arm" in fm:
                        self.assertIn(fm["arm"], ("with-only", "both"))
                    if "match" in fm:
                        self.assertRegex(str(fm["match"]), r"^(contains|not_contains|count:\d+)$")
                    target = fm.get("target", fm.get("focus", "last_message"))
                    if isinstance(target, dict):
                        self.assertEqual(target.get("source"), "file")
                        self.assertTrue(target.get("path"))
                    else:
                        self.assertIn(target, TARGETS)
                    if kind == "regex":
                        re.compile(body)  # JS and Python agree on the subset used here
                    # Tools follow graders: a grader that needs a created file needs a tool that can write one.
                    creates = (kind == "file_exists" and fm.get("exists", True)) or isinstance(target, dict)
                    if creates:
                        self.assertTrue(tools & WRITE_TOOLS, "grader needs a created file but the case allows no Write/Edit")
                    if kind == "tool_used" and fm.get("min", 1) >= 1:
                        self.assertIn(fm["tool"], tools)
                    if kind == "tool_used" and fm.get("max") == 0:
                        self.assertEqual((fm.get("min"), fm.get("arm")), (0, "both"),
                                         "a must-not-call check needs min: 0, max: 0 and arm: both")

    def test_every_case_scores_something_under_ablation(self):
        # Under with/without ablation, `tool_used: Skill` without an explicit arm (and any
        # with-only grader) is a plugin-fired indicator, not part of the score.
        for case in cases():
            with self.subTest(case=case.name):
                scored = []
                for g in (case / "graders").glob("*.md"):
                    fm, _ = parse(g)
                    indicator = fm.get("arm") == "with-only" or (fm.get("type") == "tool_used"
                                                                  and fm.get("tool") == "Skill" and "arm" not in fm)
                    if not indicator:
                        scored.append(g.stem)
                self.assertTrue(scored, "every grader is an indicator; the case would score nothing")

    def test_trigger_cases_record_whether_the_skill_fired(self):
        for case in cases():
            if "nontrigger" in case.name:
                continue
            with self.subTest(case=case.name):
                fm, _ = parse(case / "graders" / "skill-fired.md")
                self.assertEqual((fm["type"], fm["tool"], fm.get("input_match")), ("tool_used", "Skill", "behim"))

    def test_blind_critic_key_stays_out_of_the_prompt(self):
        prompt = (EVALS / "13-critic-blind" / "prompt.md").read_text(encoding="utf-8")
        self.assertNotRegex(prompt, r"\bK\d{1,2}\b|answer key|planted", "the prompt must not reveal the hidden key")
        self.assertTrue((EVALS / "13-critic-blind" / "graders" / "no-answer-key-access.md").is_file())


if __name__ == "__main__":
    unittest.main()
