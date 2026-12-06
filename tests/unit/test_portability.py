"""Static portability guarantees for the helper scripts.

These back three promises made in SKILL.md and DECISIONS.md (D-003):
  * scripts run on Python 3.10+ (checked against the 3.10 grammar, without needing 3.10 installed);
  * scripts import only the standard library (Pillow is allowed only as a guarded optional import);
  * text files are always opened with an explicit encoding, so behaviour does not change with the
    platform's locale (e.g. cp1252 on Windows);
  * scripts print UTF-8 even where the locale says otherwise (Windows before Python 3.15).
"""

import ast
import json
import os
import subprocess
import sys
import unittest

from tests.helpers import ROOT, SCRIPTS

OPTIONAL_IMPORTS = {"PIL"}  # must sit inside try/except ImportError
CODE_DIRS = [SCRIPTS, ROOT / "tools" / "library_src"]


def py_files():
    files = []
    for d in CODE_DIRS:
        files += sorted(d.glob("*.py"))
    return files


def parents(tree):
    out = {}
    for node in ast.walk(tree):
        for child in ast.iter_child_nodes(node):
            out[child] = node
    return out


def inside_try(node, parent_map):
    while node in parent_map:
        node = parent_map[node]
        if isinstance(node, ast.Try):
            return True
    return False


class PortabilityTests(unittest.TestCase):
    def test_scripts_parse_with_python_310_grammar(self):
        files = py_files()
        self.assertGreater(len(files), 10)
        for path in files:
            with self.subTest(path=path.name):
                ast.parse(path.read_text(encoding="utf-8"), filename=str(path), feature_version=(3, 10))

    def test_scripts_import_only_stdlib_or_siblings(self):
        local = {p.stem for d in CODE_DIRS for p in d.glob("*.py")}
        stdlib = set(sys.stdlib_module_names) | {"__future__"}
        for path in sorted(SCRIPTS.glob("*.py")):
            tree = ast.parse(path.read_text(encoding="utf-8"))
            pmap = parents(tree)
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    names = [a.name.split(".")[0] for a in node.names]
                elif isinstance(node, ast.ImportFrom) and node.level == 0:
                    names = [node.module.split(".")[0]]
                else:
                    continue
                for name in names:
                    with self.subTest(script=path.name, module=name):
                        if name in OPTIONAL_IMPORTS:
                            self.assertTrue(inside_try(node, pmap), f"{name} must be a guarded optional import")
                        else:
                            self.assertIn(name, stdlib | local, f"{path.name} imports non-stdlib module {name}")

    def test_text_io_always_names_an_encoding(self):
        checked = 0
        for path in py_files():
            tree = ast.parse(path.read_text(encoding="utf-8"))
            for node in ast.walk(tree):
                if not isinstance(node, ast.Call):
                    continue
                f = node.func
                kw = {k.arg for k in node.keywords}
                consts = [a.value for a in node.args if isinstance(a, ast.Constant) and isinstance(a.value, str)]
                consts += [k.value.value for k in node.keywords
                           if k.arg == "mode" and isinstance(k.value, ast.Constant) and isinstance(k.value.value, str)]
                binary = any("b" in m for m in consts if len(m) <= 3)
                if isinstance(f, ast.Name) and f.id == "open":
                    name = "open"                      # builtin open(path, mode)
                elif isinstance(f, ast.Attribute) and f.attr in ("read_text", "write_text"):
                    name = f.attr                      # Path.read_text / Path.write_text
                elif isinstance(f, ast.Attribute) and f.attr == "open" and node.args \
                        and isinstance(node.args[0], ast.Constant) and isinstance(node.args[0].value, str):
                    name = "Path.open"                 # Path.open("w", ...); Image.open(path) is not text IO
                else:
                    continue                           # e.g. behim_lib.write_text(), which sets UTF-8 itself
                if binary:
                    continue
                checked += 1
                with self.subTest(file=path.name, line=node.lineno):
                    self.assertIn("encoding", kw, f"{path.name}:{node.lineno} {name}() without encoding=")
        self.assertGreater(checked, 5)

    def test_runnable_scripts_print_utf8(self):
        # A script with a command line either imports behim_lib (which switches the output to UTF-8)
        # or calls behim_lib.utf8_output() itself.
        runnable = 0
        for path in sorted(SCRIPTS.glob("*.py")):
            text = path.read_text(encoding="utf-8")
            if path.name == "behim_lib.py" or '__name__ == "__main__"' not in text:
                continue
            runnable += 1
            tree = ast.parse(text)
            uses_lib = any(
                (isinstance(n, ast.ImportFrom) and n.module == "behim_lib")
                or (isinstance(n, ast.Import) and any(a.name == "behim_lib" for a in n.names))
                for n in ast.walk(tree))
            with self.subTest(script=path.name):
                self.assertTrue(uses_lib, f"{path.name} prints in the locale's encoding: import behim_lib "
                                          "or call behim_lib.utf8_output()")
        self.assertGreater(runnable, 10)


class Utf8OutputTests(unittest.TestCase):
    """Windows before Python 3.15 writes piped output in cp1252. Agents and tests read UTF-8."""

    def run_cp1252(self, args):
        env = {**os.environ, "PYTHONIOENCODING": "cp1252", "PYTHONUTF8": "0"}
        proc = subprocess.run([sys.executable, *args], capture_output=True, env=env, timeout=120)
        return proc.returncode, proc.stdout.decode("utf-8"), proc.stderr.decode("utf-8", "replace")

    def test_behim_lib_switches_output_to_utf8(self):
        words = "900–700 BCE, café, 北斎"  # en dash, accent, and characters cp1252 lacks
        code = ("import sys; sys.path.insert(0, sys.argv[1]); import behim_lib; "
                "print(sys.argv[2]); print(sys.argv[2], file=sys.stderr)")
        returncode, out, err = self.run_cp1252(["-c", code, str(SCRIPTS), words])
        self.assertEqual(returncode, 0, err)
        self.assertEqual(out.strip(), words)
        self.assertEqual(err.strip(), words)

    def test_search_output_is_utf8_json(self):
        # The library has non-ASCII text (e.g. "900–700 BCE"); in cp1252 it broke the install tests.
        code, out, err = self.run_cp1252([str(SCRIPTS / "search_library.py"), "geometric primary colours",
                                          "--limit", "3", "--json"])
        self.assertEqual(code, 0, err)
        self.assertTrue(json.loads(out))


if __name__ == "__main__":
    unittest.main()
