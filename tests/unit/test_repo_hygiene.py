"""Repository hygiene: no secrets or personal data, a read-only CI, honest GitHub templates.

The fake secrets below are assembled at runtime, so this file never contains
a string that looks like a real token. That keeps the scanner and GitHub's
push protection quiet.
"""

import importlib.util
import re
import shutil
import tempfile
import unittest
from pathlib import Path

from tests.helpers import ROOT

spec = importlib.util.spec_from_file_location("secret_scan", ROOT / "tools" / "secret_scan.py")
secret_scan = importlib.util.module_from_spec(spec)
spec.loader.exec_module(secret_scan)

WORKFLOW = ROOT / ".github" / "workflows" / "validate.yml"


class SecretScanTests(unittest.TestCase):
    def test_repository_is_clean(self):
        found = secret_scan.scan(ROOT)
        self.assertEqual(found, [], "\n".join(f"{f['rule']} {f['file']}:{f['line']}" for f in found))

    def test_detects_planted_secrets_and_personal_data(self):
        tmp = Path(tempfile.mkdtemp(prefix="behim-scan-"))
        try:
            planted = {
                "S01": "-----BEGIN " + "RSA PRIVATE KEY-----",
                "S02": "token = " + "gh" + "p_" + "a1B2" * 9,
                "P01": "contact: someone" + "@" + "mail-provider.com",
                "P02": "C:" + "\\Users\\" + "alice\\project",
            }
            for rule, text in planted.items():
                (tmp / f"{rule}.md").write_text(f"# t\n{text}\n", encoding="utf-8")
            (tmp / ".env").write_text("X=1\n", encoding="utf-8")
            rules = {f["rule"] for f in secret_scan.scan(tmp)}
            self.assertEqual(rules, {"S01", "S02", "S03", "P01", "P02"})
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    def test_placeholders_are_allowed(self):
        tmp = Path(tempfile.mkdtemp(prefix="behim-scan-"))
        try:
            (tmp / "doc.md").write_text("# t\nC:\\Users\\<you>\\x and /home/<you>/x and dev@example.com\n", encoding="utf-8")
            self.assertEqual(secret_scan.scan(tmp), [])
        finally:
            shutil.rmtree(tmp, ignore_errors=True)


class GitHubFilesTests(unittest.TestCase):
    def test_ci_is_read_only(self):
        text = WORKFLOW.read_text(encoding="utf-8")
        self.assertRegex(text, r"(?m)^permissions:\n  contents: read$")
        for forbidden in ("contents: write", "git push", "git commit", "pull_request_target", "${{ secrets.",
                          "gh release", "npm publish"):
            with self.subTest(forbidden=forbidden):
                self.assertNotIn(forbidden, text)
        self.assertEqual(text.count("actions/checkout@"), text.count("persist-credentials: false"))

    def test_ci_runs_the_checks_the_requirements_list(self):
        text = WORKFLOW.read_text(encoding="utf-8")
        for needle in ("python -m unittest discover -s tests -t .", "validate_library.py", "build_index.py --check",
                       "tools/ci_checks.py", "claude plugin validate . --strict", '"3.10"',
                       "ubuntu-latest", "windows-latest", "macos-latest"):
            with self.subTest(step=needle):
                self.assertIn(needle, text)

    def test_issue_templates_and_pr_notice(self):
        tpl = ROOT / ".github" / "ISSUE_TEMPLATE"
        for name in ("bug_report.yml", "research_correction.yml", "style_request.yml"):
            text = (tpl / name).read_text(encoding="utf-8")
            with self.subTest(template=name):
                self.assertRegex(text, r"(?m)^name: \S")
                self.assertRegex(text, r"(?m)^description: \S")
                self.assertRegex(text, r"(?m)^body:$")
        config = (tpl / "config.yml").read_text(encoding="utf-8")
        self.assertIn("blank_issues_enabled: false", config)
        self.assertIn("/security/advisories/new", config)
        self.assertIn("not merged", (ROOT / ".github" / "PULL_REQUEST_TEMPLATE.md").read_text(encoding="utf-8"))

    def test_gitattributes_and_gitignore(self):
        self.assertIn("* text=auto eol=lf", (ROOT / ".gitattributes").read_text(encoding="utf-8"))
        ignore = (ROOT / ".gitignore").read_text(encoding="utf-8")
        for pattern in (".env", ".claude/settings.local.json", ".claude/launch.json", "evals/results/", ".behim/",
                        "__pycache__/"):
            with self.subTest(pattern=pattern):
                self.assertRegex(ignore, rf"(?m)^{re.escape(pattern)}")

    def test_no_contributors_file(self):
        # Sole-maintainer policy: no list of contributors who don't exist.
        for name in ("CONTRIBUTORS", "CONTRIBUTORS.md", "AUTHORS", "AUTHORS.md"):
            self.assertFalse((ROOT / name).exists(), name)


if __name__ == "__main__":
    unittest.main()
