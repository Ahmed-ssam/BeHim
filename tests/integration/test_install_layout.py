"""Install the skill folder the way docs/INSTALLATION.md describes, and run it from there.

Methods A, B and D all copy `skills/behim/` somewhere else. Method D goes
through a GitHub-style ZIP (`BeHim-main/...`). This test makes those copies
in a temp folder and runs the scripts from the copy, to show the skill is
self-contained: it needs nothing from the rest of the repository.
Method C (plugin) needs the Claude Code CLI. It is tested by hand, and the
result is recorded in docs/INSTALLATION.md.
"""

import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

from tests.helpers import SKILL

IGNORE = shutil.ignore_patterns("__pycache__", "*.pyc")


def run(skill_dir: Path, script: str, *args, cwd=None, env=None):
    proc = subprocess.run([sys.executable, str(skill_dir / "scripts" / script), *map(str, args)],
                          capture_output=True, text=True, encoding="utf-8", cwd=cwd, env=env, timeout=120)
    return proc.returncode, proc.stdout + proc.stderr


class InstallLayoutTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = Path(tempfile.mkdtemp(prefix="behim-install-"))
        index = json.loads((SKILL / "library" / "index.json").read_text(encoding="utf-8"))
        cls.profile_count = index["count"]

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def assert_skill_works(self, skill_dir: Path, workdir: Path):
        self.assertTrue((skill_dir / "SKILL.md").is_file())
        self.assertFalse((skill_dir / "behim").exists(), "nested copy (behim/behim)")

        # Every file SKILL.md points to exists inside the installed copy.
        text = (skill_dir / "SKILL.md").read_text(encoding="utf-8")
        for ref in re.findall(r"`((?:core|schemas|templates|scripts|library|engines|references)/[\w./-]+\.(?:md|json|py))`", text):
            self.assertTrue((skill_dir / ref).is_file(), ref)

        code, out = run(skill_dir, "validate_library.py", cwd=workdir)
        self.assertEqual(code, 0, out)
        self.assertIn(f"{self.profile_count} valid profile(s), 0 error(s)", out)

        code, out = run(skill_dir, "search_library.py", "geometric primary colours", "--limit", "3", "--json", cwd=workdir)
        self.assertEqual(code, 0, out)
        self.assertTrue(json.loads(out), "search returned nothing")

        req = workdir / "request.json"
        req.write_text(json.dumps({"id": "install-check", "name": "Install Check", "sources": [
            {"id": "bauhaus", "weight": 60}, {"id": "de-stijl", "weight": 40}]}), encoding="utf-8")
        code, out = run(skill_dir, "blend_styles.py", req, "--out", workdir / "blend.json", cwd=workdir)
        self.assertEqual(code, 0, out)
        code, out = run(skill_dir, "validate_dna.py", workdir / "blend.json", cwd=workdir)
        self.assertEqual(code, 0, out)

        # Custom profiles go to <project>/.behim/styles, outside the skill folder.
        env = {**os.environ, "HOME": str(workdir), "USERPROFILE": str(workdir)}
        env.pop("BEHIM_HOME", None)
        code, out = run(skill_dir, "profile_tool.py", "--project-dir", workdir, "save", workdir / "blend.json",
                        cwd=workdir, env=env)
        self.assertEqual(code, 0, out)
        self.assertTrue((workdir / ".behim" / "styles" / "install-check" / "profile.json").is_file())
        self.assertFalse(any(skill_dir.rglob("profile.json")), "a profile was written inside the skill")

    def test_method_a_personal(self):
        home = self.tmp / "a-home"
        dest = home / ".claude" / "skills" / "behim"
        shutil.copytree(SKILL, dest, ignore=IGNORE)
        work = self.tmp / "a-work"
        work.mkdir()
        self.assert_skill_works(dest, work)

    def test_method_b_project(self):
        project = self.tmp / "b-project"
        dest = project / ".claude" / "skills" / "behim"
        shutil.copytree(SKILL, dest, ignore=IGNORE)
        self.assert_skill_works(dest, project)

    def test_method_d_zip_download(self):
        archive = self.tmp / "BeHim-main.zip"
        with zipfile.ZipFile(archive, "w", zipfile.ZIP_DEFLATED) as z:
            for f in SKILL.rglob("*"):
                if f.is_file() and "__pycache__" not in f.parts:
                    z.write(f, Path("BeHim-main") / "skills" / "behim" / f.relative_to(SKILL))
        downloads = self.tmp / "d-downloads"
        with zipfile.ZipFile(archive) as z:
            z.extractall(downloads)
        dest = self.tmp / "d-home" / ".claude" / "skills" / "behim"
        shutil.copytree(downloads / "BeHim-main" / "skills" / "behim", dest, ignore=IGNORE)
        work = self.tmp / "d-work"
        work.mkdir()
        self.assert_skill_works(dest, work)


if __name__ == "__main__":
    unittest.main()
