"""Scan the repository for secrets and personal data before it is committed or pushed.

Maintainer tool, also run by CI (tools/ci_checks.py) and the test suite.

Finds:
  S01 private keys (PEM blocks)
  S02 provider tokens: Anthropic, OpenAI, GitHub, AWS, Google, Slack, Stripe
  S03 credential-like files: .env*, *.pem, *.key, id_rsa, *.p12, credentials.json
  P01 email addresses (the commit email belongs in Git metadata, never in files)
  P02 absolute paths into a personal home folder (C:\\Users\\<name>, /Users/<name>, /home/<name>)

Placeholders such as `C:\\Users\\<you>` are allowed.

Usage:
    python tools/secret_scan.py [ROOT] [--json]

Exit codes: 0 clean, 1 findings, 2 input error.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKIP_DIRS = {".git", ".claude", "__pycache__", "node_modules", ".venv", "venv", "results", ".behim", ".cache"}
SKIP_SUFFIXES = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".ico", ".zip", ".pdf", ".pyc"}
MAX_BYTES = 5 * 1024 * 1024

TOKEN_PATTERNS = {
    "Anthropic API key": r"sk-ant-[A-Za-z0-9_-]{20,}",
    "OpenAI API key": r"sk-(?:proj-)?[A-Za-z0-9]{32,}",
    "GitHub token": r"(?:ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{36}|github_pat_[A-Za-z0-9_]{60,}",
    "AWS access key id": r"\b(?:AKIA|ASIA)[0-9A-Z]{16}\b",
    "Google API key": r"\bAIza[0-9A-Za-z_-]{35}\b",
    "Slack token": r"\bxox[abposr]-[A-Za-z0-9-]{10,}",
    "Stripe live key": r"\b(?:sk|rk)_live_[A-Za-z0-9]{20,}",
}
PRIVATE_KEY = re.compile(r"-----BEGIN (?:[A-Z]+ )*PRIVATE KEY-----")
TOKENS = {name: re.compile(p) for name, p in TOKEN_PATTERNS.items()}
EMAIL = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}\b")
HOME_PATH = re.compile(r"\b[A-Za-z]:[\\/]+Users[\\/]+(?!<)[^\\/\s\"'<>`*]+|(?<![\w.])/(?:Users|home)/(?!<)[a-z][\w.-]*/")
CREDENTIAL_FILES = re.compile(r"^(?:\.env(?:\..*)?|.*\.pem|.*\.key|id_(?:rsa|dsa|ecdsa|ed25519)|.*\.p12|.*\.pfx|credentials\.json)$", re.I)
# Placeholder or documentation emails that may appear in files.
EMAIL_ALLOW = re.compile(r"@(?:example\.(?:com|org|net)|users\.noreply\.github\.com)$", re.I)


def files(root: Path):
    for p in sorted(root.rglob("*")):
        if any(part in SKIP_DIRS for part in p.relative_to(root).parts[:-1]) or p.name in SKIP_DIRS:
            continue
        if p.is_file():
            yield p


def scan(root: Path) -> list[dict]:
    out: list[dict] = []

    def add(rule, path, line, msg):
        out.append({"rule": rule, "file": path.relative_to(root).as_posix(), "line": line, "message": msg})

    for path in files(root):
        if CREDENTIAL_FILES.match(path.name) and path.name != ".env.example":
            add("S03", path, 0, "credential-like file; it must not be committed")
        if path.suffix.lower() in SKIP_SUFFIXES or path.stat().st_size > MAX_BYTES:
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue  # binary
        for n, line in enumerate(text.splitlines(), 1):
            if PRIVATE_KEY.search(line):
                add("S01", path, n, "private key block")
            for name, rx in TOKENS.items():
                if rx.search(line):
                    add("S02", path, n, f"looks like a {name}")
            for m in EMAIL.finditer(line):
                if not EMAIL_ALLOW.search(m.group(0)):
                    add("P01", path, n, "email address (keep emails in Git metadata, not in files)")
            if HOME_PATH.search(line):
                add("P02", path, n, "absolute path into a personal home folder")
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Scan for secrets and personal data.")
    ap.add_argument("root", nargs="?", default=str(ROOT))
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)
    root = Path(args.root).resolve()
    if not root.is_dir():
        print(f"error: {root} is not a directory", file=sys.stderr)
        return 2
    found = scan(root)
    if args.json:
        print(json.dumps(found, indent=2))
    else:
        for f in found:  # the matched text itself is never printed
            print(f"{f['rule']} {f['file']}:{f['line']}  {f['message']}")
        print(f"{'FAIL' if found else 'OK'}: {len(found)} finding(s)")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main())
