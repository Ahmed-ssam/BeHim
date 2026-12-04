"""Shared test helpers. Run the suite from the repo root with:

    python -m unittest discover -s tests -t .
"""

from __future__ import annotations

import json
import shutil
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILL = ROOT / "skills" / "behim"
SCRIPTS = SKILL / "scripts"
FIXTURES = Path(__file__).resolve().parent / "fixtures"
DNA_FIX = FIXTURES / "dna"

if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))


def load(path: Path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def copy_fixture_library() -> Path:
    """Copy the fixture library into a fresh temp dir and return its path."""
    tmp = Path(tempfile.mkdtemp(prefix="behim-lib-"))
    shutil.copytree(FIXTURES / "library", tmp / "library")
    return tmp / "library"
