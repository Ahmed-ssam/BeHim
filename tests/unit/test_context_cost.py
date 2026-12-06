"""Context-cost budgets, so the skill doesn't grow unnoticed.

The budgets are in estimated tokens (characters / 4; see tools/context_cost.py).
They sit about 20% above the 2026-12-04 measurement. Raising one is allowed,
but it should be a decision recorded in docs/BENCHMARK.md, not an accident.
"""

import importlib.util
import unittest

from tests.helpers import ROOT

spec = importlib.util.spec_from_file_location("context_cost", ROOT / "tools" / "context_cost.py")
context_cost = importlib.util.module_from_spec(spec)
spec.loader.exec_module(context_cost)

BUDGET = {  # estimated tokens
    "always_on": 200,
    "analyze-one-style": 9000,
    "blend-two-styles": 12500,
    "web-build": 19500,
    "brand-logo": 17000,
    "master-web": 14000,
    "art-direction": 19000,
}


class ContextCostTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = context_cost.measure()

    def test_every_scenario_file_exists_and_is_counted(self):
        for name, s in self.data["scenarios"].items():
            with self.subTest(scenario=name):
                self.assertTrue(s["files"])
                self.assertTrue(all(r["chars"] > 0 for r in s["files"]))
                self.assertEqual(len({r["file"] for r in s["files"]}), len(s["files"]), "a file is listed twice")

    def test_budgets(self):
        self.assertLessEqual(self.data["always_on"]["tokens_est"], BUDGET["always_on"])
        self.assertEqual(set(self.data["scenarios"]), set(BUDGET) - {"always_on"})
        for name, s in self.data["scenarios"].items():
            with self.subTest(scenario=name):
                self.assertLessEqual(s["tokens_est"], BUDGET[name])

    def test_skill_md_is_loaded_in_every_scenario(self):
        for name, s in self.data["scenarios"].items():
            with self.subTest(scenario=name):
                self.assertEqual(s["files"][0]["file"], "SKILL.md")

    def test_scenarios_follow_progressive_disclosure(self):
        # A medium workflow loads exactly one engine, and nobody loads the whole library.
        for name, s in self.data["scenarios"].items():
            files = [r["file"] for r in s["files"]]
            with self.subTest(scenario=name):
                engines = {f.split("/")[1] for f in files if f.startswith("engines/")}
                self.assertLessEqual(len(engines), 1)
                self.assertLessEqual(sum(f.startswith("library/") for f in files), 4)


if __name__ == "__main__":
    unittest.main()
