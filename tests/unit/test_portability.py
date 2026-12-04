"""Static portability guarantees for the helper scripts.

These back three promises made in SKILL.md and DECISIONS.md (D-003):
  * scripts run on Python 3.10+ (checked against the 3.10 grammar, without needing 3.10 installed);
  * scripts import only the standard library (Pillow is allowed only as a guarded optional import);
  * text files are always opened with an explicit encoding, so behaviour does not change with the
    platform's locale (e.g. cp1252 on Windows).
"""

import ast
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


if __name__ == "__main__":
    unittest.main()
