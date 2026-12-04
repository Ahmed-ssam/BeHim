"""Custom profile management and YAML export."""

import io
import json
import os
import shutil
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest import mock

from tests.helpers import DNA_FIX, load
from behim_lib import InputError, custom_roots, require_slug, to_yaml
import profile_tool


def run(*argv):
    out, err = io.StringIO(), io.StringIO()
    with redirect_stdout(out), redirect_stderr(err):
        code = profile_tool.main(list(argv))
    return code, out.getvalue(), err.getvalue()


class ProfileToolTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="behim-proj-"))
        self.home = Path(tempfile.mkdtemp(prefix="behim-home-"))
        env = {k: v for k, v in os.environ.items() if k != "BEHIM_HOME"}
        self.env = mock.patch.dict(os.environ, env, clear=True)
        self.env.start()
        self.homepatch = mock.patch("pathlib.Path.home", return_value=self.home)
        self.homepatch.start()

    def tearDown(self):
        self.homepatch.stop()
        self.env.stop()
        shutil.rmtree(self.tmp, ignore_errors=True)
        shutil.rmtree(self.home, ignore_errors=True)

    def test_roots_order(self):
        labels = [l for l, _ in custom_roots(self.tmp)]
        self.assertEqual(labels, ["project", "personal"])
        with mock.patch.dict(os.environ, {"BEHIM_HOME": str(self.tmp / "h")}):
            self.assertEqual([l for l, _ in custom_roots(self.tmp)], ["env", "project", "personal"])

    def test_new_save_history_export(self):
        code, out, _ = run("--project-dir", str(self.tmp), "new", "my-style", "--name", "My Style")
        self.assertEqual(code, 0, out)
        target = self.tmp / ".behim" / "styles" / "my-style" / "profile.json"
        self.assertTrue(target.is_file())

        dna = load(DNA_FIX / "valid-geometric.json")
        dna["id"] = "my-style"
        src = self.tmp / "dna.json"
        src.write_text(json.dumps(dna), encoding="utf-8")
        code, out, _ = run("--project-dir", str(self.tmp), "save", str(src), "--note", "first analysis")
        self.assertEqual(code, 0, out)
        self.assertEqual(len(list((target.parent / "history").glob("*.json"))), 1)
        self.assertIn("first analysis", load(target)["notes"])

        code, out, _ = run("--project-dir", str(self.tmp), "export", "my-style", "--format", "yaml")
        self.assertEqual(code, 0)
        self.assertIn('schema_version: "1.0.0"', out)  # digit-leading strings are quoted
        self.assertIn("id: my-style", out)

        code, out, _ = run("--project-dir", str(self.tmp), "list")
        self.assertIn("my-style", out)

    def test_personal_scope(self):
        code, _, _ = run("--project-dir", str(self.tmp), "new", "p-style", "--name", "P Style", "--scope", "personal")
        self.assertEqual(code, 0)
        self.assertTrue((self.home / ".behim" / "styles" / "p-style" / "profile.json").is_file())

    def test_refuses_invalid_dna(self):
        src = DNA_FIX / "invalid-bad-enum.json"
        code, out, _ = run("--project-dir", str(self.tmp), "save", str(src))
        self.assertEqual(code, 1)
        self.assertIn("not saved", out)
        self.assertFalse((self.tmp / ".behim").exists())

    def test_refuses_path_traversal(self):
        code, _, err = run("--project-dir", str(self.tmp), "new", "../evil", "--name", "Evil")
        self.assertEqual(code, 2)
        self.assertIn("kebab-case", err)
        with self.assertRaises(InputError):
            require_slug("a/b")

    def test_new_does_not_overwrite(self):
        run("--project-dir", str(self.tmp), "new", "dup", "--name", "Dup")
        code, _, err = run("--project-dir", str(self.tmp), "new", "dup", "--name", "Dup")
        self.assertEqual(code, 2)
        self.assertIn("already exists", err)

    def test_env_scope_requires_variable(self):
        code, _, err = run("--project-dir", str(self.tmp), "new", "e", "--name", "Env", "--scope", "env")
        self.assertEqual(code, 2)
        self.assertIn("BEHIM_HOME", err)


class YamlTests(unittest.TestCase):
    def test_scalars_and_quoting(self):
        y = to_yaml({"a": "plain", "b": "yes", "c": "has: colon", "d": 1.5, "e": None, "f": True, "g": "#hex"})
        self.assertIn("a: plain\n", y)
        self.assertIn('b: "yes"\n', y)
        self.assertIn('c: "has: colon"\n', y)
        self.assertIn("d: 1.5\n", y)
        self.assertIn("e: null\n", y)
        self.assertIn("f: true\n", y)
        self.assertIn('g: "#hex"\n', y)

    def test_nested(self):
        y = to_yaml({"list": [{"k": 1, "j": [1, 2]}, "x"], "empty": [], "obj": {}})
        self.assertEqual(y, "list:\n  - k: 1\n    j:\n      - 1\n      - 2\n  - x\nempty: []\nobj: {}\n")

    def test_round_trip_with_pyyaml_if_available(self):
        try:
            import yaml  # type: ignore
        except ImportError:
            self.skipTest("PyYAML not installed (optional)")
        dna = load(DNA_FIX / "valid-organic.json")
        self.assertEqual(yaml.safe_load(to_yaml(dna)), dna)


if __name__ == "__main__":
    unittest.main()
