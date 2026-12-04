"""Run each script as a real subprocess (as Claude would), checking exit codes and output."""

import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from tests.helpers import DNA_FIX, SCRIPTS, copy_fixture_library


def cli(script, *args, cwd=None):
    proc = subprocess.run([sys.executable, str(SCRIPTS / script), *map(str, args)],
                          capture_output=True, text=True, encoding="utf-8", cwd=cwd, timeout=60)
    return proc.returncode, proc.stdout, proc.stderr


class CliTests(unittest.TestCase):
    def test_validate_dna_exit_codes(self):
        code, out, _ = cli("validate_dna.py", DNA_FIX / "valid-geometric.json")
        self.assertEqual(code, 0, out)
        self.assertIn("VALID", out)
        code, out, _ = cli("validate_dna.py", DNA_FIX / "invalid-bad-enum.json")
        self.assertEqual(code, 1)
        self.assertIn("INVALID", out)
        code, _, _ = cli("validate_dna.py", DNA_FIX / "nope.json")
        self.assertEqual(code, 2)

    def test_validate_dna_json_output(self):
        code, out, _ = cli("validate_dna.py", "--json", DNA_FIX / "valid-organic.json", DNA_FIX / "invalid-bad-hex.json")
        self.assertEqual(code, 1)
        data = json.loads(out)
        self.assertEqual([r["valid"] for r in data], [True, False])

    def test_build_validate_search_pipeline(self):
        lib = copy_fixture_library()
        try:
            code, out, _ = cli("validate_library.py", "--library", lib)
            self.assertEqual(code, 1)
            self.assertIn("index.json is missing", out)
            code, out, _ = cli("build_index.py", "--library", lib)
            self.assertEqual(code, 0, out)
            code, out, _ = cli("build_index.py", "--library", lib, "--check")
            self.assertEqual(code, 0, out)
            code, out, _ = cli("validate_library.py", "--library", lib)
            self.assertEqual(code, 0, out)
            code, out, _ = cli("search_library.py", "flowing ornament", "--index", lib / "index.json", "--json")
            self.assertEqual(code, 0)
            self.assertEqual(json.loads(out)[0]["id"], "fixture-organic")
        finally:
            shutil.rmtree(lib.parent, ignore_errors=True)

    def test_blend_cli(self):
        tmp = Path(tempfile.mkdtemp())
        try:
            req = tmp / "req.json"
            req.write_text(json.dumps({"id": "cli-blend", "name": "CLI Blend", "sources": [
                {"path": str(DNA_FIX / "valid-geometric.json"), "weight": 60},
                {"path": str(DNA_FIX / "valid-organic.json"), "weight": 40}]}), encoding="utf-8")
            code, out, err = cli("blend_styles.py", req, "--out", tmp / "out.json")
            self.assertEqual(code, 0, err)
            code, out, _ = cli("validate_dna.py", tmp / "out.json")
            self.assertEqual(code, 0, out)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    def test_scripts_have_docstrings_and_help(self):
        for script in sorted(SCRIPTS.glob("*.py")):
            if '__name__ == "__main__"' not in script.read_text(encoding="utf-8"):
                continue  # library module (behim_lib, image_io), not a CLI
            with self.subTest(script=script.name):
                text = script.read_text(encoding="utf-8")
                self.assertTrue(text.lstrip().startswith(("#!", '"""')))
                self.assertIn("Usage:", text)
                code, out, _ = cli(script.name, "--help")
                self.assertEqual(code, 0)
                self.assertIn("usage:", out.lower())


if __name__ == "__main__":
    unittest.main()
