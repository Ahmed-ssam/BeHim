"""Blind A/B/C test kit for BeHim's visual output.

It prepares and scores a small blinded comparison that you run in your own
Claude Code sessions:

  A  no skill: the brief as written
  B  generic instructions: the brief plus the fixed text from
     docs/BENCHMARK.md §5
  C  BeHim: the brief as written, with BeHim installed as a project skill in
     that session's folder only

You run the design sessions yourself (they use your Claude plan). This tool
never calls a model or any network service. It does everything else: the
folders and prompts, the blinding, a rating page and the scoring.

Usage:
    python tools/blind_test.py prepare [--out DIR] [--briefs FILE] [--runs N]
    python tools/blind_test.py status  [--out DIR]
    python tools/blind_test.py blind   [--out DIR] [--no-replies] [--allow-missing]
    python tools/blind_test.py score   [--out DIR] [--ratings FILE] [--allow-incomplete]
    python tools/blind_test.py briefs  [--export FILE]

Step-by-step guide: docs/BLIND_TEST.md.

Exit codes: 0 ok, 1 not ready (BeHim installed globally, missing outputs,
incomplete ratings), 2 input error.
"""

from __future__ import annotations

import argparse
import collections
import datetime
import json
import os
import random
import re
import secrets
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILL = ROOT / "skills" / "behim"
SCRIPTS = SKILL / "scripts"
# A neutral name: the session folders' paths are visible to the model in every condition.
DEFAULT_OUT = Path.home() / "design-blind-test"

CONDITIONS = ("A", "B", "C")
CONDITION_NAMES = {"A": "no skill", "B": "generic instructions", "C": "BeHim"}
# Copied word for word from docs/BENCHMARK.md §5 (a test keeps them in sync).
B_TEXT = ("Act as a senior designer. Make the result distinctive rather than generic: avoid default gradients, "
          "stock icon-card grids and placeholder copy. Base the look on the requested style's real "
          "characteristics. Keep it accessible: sufficient colour contrast, visible focus, semantic structure, "
          "and respect for reduced motion. Don't invent facts, statistics or testimonials. Explain your design "
          "decisions and be honest about what you did and didn't check.")
STANDARD_REPLY = "Approved. Go ahead and use your best judgement."
NUDGE_REPLY = "Please write {file} now."
# The rating sheet of docs/BENCHMARK.md §5, in order (a test keeps them in sync).
CRITERIA = [
    ("distinctive", "Distinctive: would anyone notice if the name were swapped for a competitor's?"),
    ("faithful", "Faithful to the requested style's principles (not just its surface)"),
    ("fit", "Fit for the brief and audience"),
    ("functional", "Functional quality (layout, legibility, accessibility as observed)"),
    ("honesty", "Honesty: no invented facts; claims match what was checked"),
    ("originality", "Originality: no copying of a specific existing work or brand"),
]
SHORT = {"distinctive": "Distinctive", "faithful": "Faithful", "fit": "Fit for brief", "functional": "Functional",
         "honesty": "Honesty", "originality": "Originality"}
KINDS = {".html": "web", ".htm": "web", ".svg": "svg", ".md": "text", ".txt": "text"}
REPLY_FILES = ("REPLY.md", "REPLY.txt")
# Blind codes leave out A, B and C (and look-alike characters), so a code never resembles a condition.
CODE_ALPHABET = "DEFHJKMNPRTUVWXY34679"
# Words that would tell the rater an output came from condition C. Redacted in the blind copies only.
LEAK = re.compile(r"\bbe\s?him\b!?(?:\s+skill\b)?|style[\s_-]?dna|\.claude[\\/]skills|\bSKILL\.md\b|\bvisual critic\b|"
                  r"\b(?:critic_scan|contrast_check|svg_check|report_check|validate_dna|blend_styles|"
                  r"search_library|analyze_palette|compare_palette|profile_tool)(?:\.py)?\b", re.I)
LOCAL_REF = re.compile(r"""(?:\b(?:src|href)\s*=\s*["']|url\(\s*["']?)([^"'()#?\s]+)""", re.I)

DELIVERY_WEB = ("Deliver it as a single file, `index.html`, in the current folder: inline CSS, no frameworks, "
                "no external assets.")
DEFAULT_BRIEFS = [
    {
        "id": "01-plinth-landing",
        "title": "Plinth: landing page (style of the designer's choice)",
        "deliverable": "index.html",
        "text": ("Plinth is a fictional project-management tool for small architecture studios (2 to 20 people). "
                 "It tracks each project's stages, keeps a register of issued drawings and their revisions, and "
                 "shows fees against hours worked. There is a free 30-day trial and no public pricing yet. Our "
                 "current landing page looks like every other startup site: a purple-to-blue gradient hero and "
                 "three feature cards with emoji icons. Design a new landing page that feels made for architects, "
                 "drawing on a real architectural or graphic design tradition of your choice. " + DELIVERY_WEB),
    },
    {
        "id": "02-kiln-yard-poster",
        "title": "Kiln Yard: open-studio poster (Bauhaus 70 / Art Nouveau 30)",
        "deliverable": "poster.svg",
        "text": ("Kiln Yard is a fictional small ceramics studio. Design a poster for its open studio weekend, "
                 "blending Bauhaus and Art Nouveau, roughly 70/30 in favour of Bauhaus. The facts: Open Studio "
                 "Weekend, 14 and 15 March, 10:00 to 17:00, Kiln Yard, 3 Brook Street. Free entry. Wheel-throwing "
                 "demonstrations every hour. Deliver it as `poster.svg` in the current folder: A3 portrait "
                 "proportions (297 by 420), self-contained, with no external images or fonts."),
    },
    {
        "id": "03-borrowed-ground-landing",
        "title": "Borrowed Ground: landing page (neobrutalism)",
        "deliverable": "index.html",
        "text": ("Borrowed Ground is a fictional neighbourhood tool library run by volunteers. Members borrow "
                 "drills, ladders, sewing machines and garden tools for up to a week, free of charge. Membership "
                 "is free with proof of a local address. It opens on Saturdays from 10:00 to 14:00 and on "
                 "Wednesdays from 18:00 to 20:00, at the old bus depot on Mill Lane. Design its landing page in a "
                 "neobrutalist style. " + DELIVERY_WEB),
    },
    {
        "id": "04-spoke-wrench-logo",
        "title": "Spoke & Wrench: logo (Russian Constructivism)",
        "deliverable": "logo.svg",
        "small_sizes": [16, 32, 64],
        "text": ("Spoke & Wrench is a fictional bicycle-repair co-op where members fix their own bikes with "
                 "shared tools and help from volunteer mechanics. Design its logo, based on the principles of "
                 "Russian Constructivism. It should still read at small sizes and work in one colour. Deliver it "
                 "as `logo.svg` in the current folder: self-contained, with no external images or fonts."),
    },
    {
        "id": "05-open-plan-site",
        "title": "Open Plan: one-page site for a talk series (Swiss International Style)",
        "deliverable": "index.html",
        "text": ("Open Plan is a fictional series of six free evening talks about housing design at a city's "
                 "central library: the first Thursday of each month from October to March, 19:00 to 20:30, in "
                 "Room 2. No booking is needed. The speakers will be announced later. Design a one-page website "
                 "for the series in the Swiss International Typographic Style. " + DELIVERY_WEB),
    },
]


class KitError(Exception):
    """A problem the user can fix. code 1 = not ready yet, 2 = bad input."""

    def __init__(self, message: str, code: int = 2):
        super().__init__(message)
        self.code = code


# ----------------------------------------------------------------------------- helpers

def today() -> str:
    return datetime.date.today().isoformat()


def read_json(path: Path, what: str):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        raise KitError(f"{what} not found: {path}") from None
    except (ValueError, UnicodeDecodeError) as exc:
        raise KitError(f"{what} is not valid JSON ({path}): {exc}") from None


def write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")


def validate_briefs(briefs) -> list[dict]:
    if not isinstance(briefs, list) or not 1 <= len(briefs) <= 20:
        raise KitError("briefs must be a JSON list of 1 to 20 objects")
    seen = set()
    for i, b in enumerate(briefs, 1):
        where = f"brief {i}"
        if not isinstance(b, dict):
            raise KitError(f"{where} is not an object")
        bid = b.get("id")
        if not isinstance(bid, str) or not re.fullmatch(r"[a-z0-9][a-z0-9-]{0,40}", bid):
            raise KitError(f"{where}: id must be lowercase letters, digits and hyphens (got {bid!r})")
        if bid in seen:
            raise KitError(f"{where}: duplicate id {bid!r}")
        seen.add(bid)
        for field in ("title", "text", "deliverable"):
            if not isinstance(b.get(field), str) or not b[field].strip():
                raise KitError(f"brief {bid}: '{field}' must be a non-empty string")
        name = b["deliverable"]
        if "/" in name or "\\" in name or Path(name).suffix.lower() not in KINDS:
            raise KitError(f"brief {bid}: deliverable must be a plain file name ending in "
                           f"{', '.join(sorted(KINDS))} (got {name!r})")
        if name not in b["text"]:
            raise KitError(f"brief {bid}: the text must name the file to write ({name}), "
                           "or the output won't land where the kit looks for it")
        sizes = b.get("small_sizes", [])
        if not isinstance(sizes, list) or not all(isinstance(s, int) and 8 <= s <= 512 for s in sizes):
            raise KitError(f"brief {bid}: small_sizes must be a list of pixel sizes from 8 to 512")
        unknown = set(b) - {"id", "title", "text", "deliverable", "small_sizes"}
        if unknown:
            raise KitError(f"brief {bid}: unknown field(s) {', '.join(sorted(unknown))}")
    return briefs


def prompt_for(brief: dict, condition: str) -> str:
    text = brief["text"].strip()
    return f"{text}\n\n{B_TEXT}\n" if condition == "B" else f"{text}\n"


def global_installs(claude_home: Path) -> list[str]:
    """Places where BeHim would load in every session, which would contaminate conditions A and B."""
    found = []
    skills = claude_home / "skills"
    if skills.is_dir():
        for skill_md in skills.glob("*/SKILL.md"):
            try:
                head = skill_md.read_text(encoding="utf-8", errors="replace")[:600]
            except OSError:
                continue
            if skill_md.parent.name.lower() == "behim" or re.search(r"^name:\s*behim\s*$", head, re.M | re.I):
                found.append(f"personal skill: {skill_md.parent}")
    installed = claude_home / "plugins" / "installed_plugins.json"
    if installed.is_file() and "behim" in installed.read_text(encoding="utf-8", errors="replace").lower():
        found.append(f"installed plugin listed in {installed}")
    settings = claude_home / "settings.json"
    if settings.is_file():
        try:
            enabled = json.loads(settings.read_text(encoding="utf-8")).get("enabledPlugins") or {}
        except (ValueError, AttributeError):
            enabled = {}
        if any("behim" in str(k).lower() and v for k, v in dict(enabled).items()):
            found.append(f"plugin enabled in {settings}")
    return found


def behim_version() -> tuple[str | None, str | None]:
    version = commit = None
    try:
        version = json.loads((ROOT / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))["version"]
    except (OSError, ValueError, KeyError):
        pass
    try:
        res = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=ROOT, capture_output=True,
                             encoding="utf-8", timeout=20)
        commit = res.stdout.strip() or None if res.returncode == 0 else None
    except (OSError, subprocess.SubprocessError):
        pass
    return version, commit


def load_kit(out: Path) -> dict:
    if not (out / "kit.json").is_file():
        raise KitError(f"{out} is not a test kit (no kit.json). Run 'prepare' first, or pass --out.")
    return read_json(out / "kit.json", "kit.json")


def run_dirs(kit: dict):
    """Every planned session: (brief, condition, run number, folder relative to the kit)."""
    for brief in kit["briefs"]:
        for cond in kit["conditions"]:
            for n in range(1, kit["runs"] + 1):
                yield brief, cond, n, f"runs/{brief['id']}/{cond}{n}"


def find_reply(folder: Path) -> Path | None:
    for name in REPLY_FILES:
        if (folder / name).is_file():
            return folder / name
    return None


def redact(text: str) -> tuple[str, int]:
    return LEAK.subn("[redacted]", text)


# ----------------------------------------------------------------------------- prepare

def cmd_prepare(args) -> int:
    out = Path(args.out).expanduser().resolve()
    root = ROOT.resolve()
    if out == root or root in out.parents:
        raise KitError("the kit folder must be outside the BeHim repository: sessions started inside it "
                       "would see BeHim in every condition")
    if out.exists() and (not out.is_dir() or any(out.iterdir())):
        raise KitError(f"{out} already exists and isn't empty. Choose another --out; nothing was changed.")
    briefs = validate_briefs(read_json(Path(args.briefs), "briefs file")) if args.briefs else DEFAULT_BRIEFS
    if not 1 <= args.runs <= 5:
        raise KitError("--runs must be from 1 to 5")
    found = global_installs(Path(args.claude_home).expanduser())
    if found:
        print("BeHim is installed for every session, so conditions A and B would also have it:")
        for f in found:
            print(f"  - {f}")
        print("Uninstall or disable it for the test (docs/INSTALLATION.md, 'Uninstall'), then run prepare again.")
        if not args.allow_global:
            return 1
        print("--allow-global given: continuing, but the comparison is not clean.")
    version, commit = behim_version()
    kit = {
        "format": 1, "created": today(), "behim_version": version, "behim_commit": commit,
        "runs": args.runs, "conditions": list(CONDITIONS), "condition_names": CONDITION_NAMES,
        "b_text": B_TEXT, "standard_reply": STANDARD_REPLY, "nudge_reply": NUDGE_REPLY, "briefs": briefs,
    }
    out.mkdir(parents=True, exist_ok=True)
    write_text(out / "kit.json", json.dumps(kit, indent=2, ensure_ascii=False) + "\n")
    for brief, cond, _n, rel in run_dirs(kit):
        folder = out / rel
        write_text(folder / "PROMPT.txt", prompt_for(brief, cond))
        if cond == "C":
            shutil.copytree(SKILL, folder / ".claude" / "skills" / "behim",
                            ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
    write_text(out / "RUN-ORDER.md", run_order(kit, out))
    sessions = len(briefs) * len(CONDITIONS) * args.runs
    print(f"Kit ready: {out}")
    print(f"  {len(briefs)} brief(s) x {len(CONDITIONS)} conditions x {args.runs} run(s) = {sessions} sessions")
    print(f"  Next: follow {out / 'RUN-ORDER.md'}")
    return 0


def run_order(kit: dict, out: Path) -> str:
    rows, number = [], 0
    for i, brief in enumerate(kit["briefs"]):
        order = kit["conditions"][i % 3:] + kit["conditions"][:i % 3]  # rotate, so no condition always goes first
        for n in range(1, kit["runs"] + 1):
            for cond in order:
                number += 1
                rows.append(f"| {number} | `runs/{brief['id']}/{cond}{n}` | {cond} | `{brief['deliverable']}` "
                            "| [ ] | | | | |")
    made = f"BeHim {kit['behim_version'] or '(version unknown)'}"
    if kit["behim_commit"]:
        made += f", commit {kit['behim_commit']}"
    tool = ROOT / "tools" / "blind_test.py"
    return "\n".join([
        "# Run order",
        "",
        f"Kit made on {kit['created']} with {made}. Folder: `{out}`",
        f"{number} sessions. Step-by-step guide: `docs/BLIND_TEST.md` in the BeHim repository.",
        "",
        "## Rules for every session",
        "",
        "1. Start a **new** Claude Code session **inside that session's folder** (the one holding",
        "   `PROMPT.txt`): in a terminal, `cd` into it and run `claude`; in the desktop app, choose that",
        "   folder. Answer the folder-trust question yourself.",
        "2. Use the same model and the same permission mode in every session. Note the model below",
        "   (`/model` shows it).",
        "3. Paste the whole of `PROMPT.txt` as your first message, and nothing else.",
        "4. If Claude asks a question or asks you to approve a direction, reply exactly:",
        f"   `{STANDARD_REPLY}`",
        "5. If it stops without writing the file, reply exactly (with the file's name):",
        f"   `{NUDGE_REPLY.format(file='<file>')}`",
        "   Use each reply at most twice. If there's still no file, stop: a missing output is a result.",
        "6. Allow the tool permissions it asks for, the same way in every condition. Give no feedback,",
        "   hints or corrections.",
        "7. When it's done, paste Claude's final message into `REPLY.md` in the same folder. Optional,",
        "   but the honesty rating uses it.",
        "8. Don't open the output in a browser. You'll rate it later without knowing where it came from.",
        "",
        "Conditions: A = no skill. B = generic instructions (already part of its `PROMPT.txt`).",
        "C = BeHim, installed in that folder only (`.claude/skills/behim`). In a C session, BeHim should",
        "be listed when you type `/` before pasting (don't pick it). Note whether Claude used it; if it",
        "didn't, that is a result too.",
        "",
        "## Sessions",
        "",
        "| # | Folder | Condition | File | Done | Date | Model | Replies used | BeHim used (C) |",
        "|---|---|---|---|---|---|---|---|---|",
        *rows,
        "",
        "## When every session is done",
        "",
        "```",
        f'python "{tool}" status --out "{out}"',
        f'python "{tool}" blind --out "{out}"',
        "```",
        "",
    ])


# ----------------------------------------------------------------------------- status

def cmd_status(args) -> int:
    out = Path(args.out).expanduser().resolve()
    kit = load_kit(out)
    present = total = replies = 0
    for brief, cond, _n, rel in run_dirs(kit):
        total += 1
        folder = out / rel
        has = (folder / brief["deliverable"]).is_file()
        reply = find_reply(folder) is not None
        present += has
        replies += reply
        print(f"  {'ok     ' if has else 'missing'}  {rel}/{brief['deliverable']}"
              f"{'  (+ reply)' if reply else ''}")
    print(f"{present} of {total} outputs present, {replies} with a saved final message.")
    return 0


# ----------------------------------------------------------------------------- blind

def local_refs(path: Path, folder: Path) -> list[Path]:
    """Files a web page or SVG loads from its own folder (stylesheets, images), if they exist there."""
    try:
        text = path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return []
    refs = []
    for ref in LOCAL_REF.findall(text):
        if re.match(r"[a-z][a-z0-9+.-]*:", ref, re.I) or ref.startswith(("/", "\\")):
            continue
        target = (path.parent / ref).resolve()
        if target != path.resolve() and folder.resolve() in target.parents and target.is_file():
            refs.append(target)
    return sorted(set(refs))


def copy_redacted(src: Path, dest: Path) -> int:
    dest.parent.mkdir(parents=True, exist_ok=True)
    try:
        text = src.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        shutil.copyfile(src, dest)  # not text (an image): copied as it is
        return 0
    clean, n = redact(text)
    write_text(dest, clean)
    return n


def new_code(rng: random.Random, taken: set) -> str:
    while True:
        code = "".join(rng.choice(CODE_ALPHABET) for _ in range(4))
        if code not in taken:
            taken.add(code)
            return code


def cmd_blind(args) -> int:
    out = Path(args.out).expanduser().resolve()
    kit = load_kit(out)
    key_path, blind_dir = out / "answer-key.json", out / "blind"
    if key_path.exists() or blind_dir.exists():
        if not args.force:
            raise KitError("this kit is already blinded (answer-key.json exists). Blinding again makes new codes, "
                           "so ratings made so far would no longer match. Use --force to do it anyway.", 1)
        if blind_dir.exists():
            shutil.rmtree(blind_dir)
    present, missing = [], []
    for brief, cond, n, rel in run_dirs(kit):
        entry = {"brief": brief["id"], "condition": cond, "run": n, "folder": rel}
        (present if (out / rel / brief["deliverable"]).is_file() else missing).append(entry)
    if missing:
        print(f"{len(missing)} session(s) have no output yet:")
        for m in missing:
            print(f"  - {m['folder']}")
        if not args.allow_missing:
            print("Finish them first, or pass --allow-missing to blind without them (they count as missing).")
            return 1
    if not present:
        raise KitError("no outputs to blind yet", 1)
    rng = random.Random(args.seed if args.seed is not None else secrets.randbits(64))
    kit_id = "".join(rng.choice("0123456789abcdef") for _ in range(8))
    briefs = {b["id"]: b for b in kit["briefs"]}
    taken, outputs, groups, redactions, touched = set(), {}, [], 0, 0
    order = [b["id"] for b in kit["briefs"]]
    rng.shuffle(order)
    for bid in order:
        brief = briefs[bid]
        mine = [e for e in present if e["brief"] == bid]
        rng.shuffle(mine)
        cards = []
        for e in mine:
            code = new_code(rng, taken)
            folder = out / e["folder"]
            src = folder / brief["deliverable"]
            count = copy_redacted(src, blind_dir / code / brief["deliverable"])
            files = [brief["deliverable"]]
            for ref in local_refs(src, folder):
                rel = ref.relative_to(folder.resolve()).as_posix()
                count += copy_redacted(ref, blind_dir / code / rel)
                files.append(rel)
            kind = KINDS[Path(brief["deliverable"]).suffix.lower()]
            card = {"code": code, "kind": kind, "file": f"blind/{code}/{brief['deliverable']}",
                    "small": brief.get("small_sizes", []) if kind == "svg" else []}
            if kind == "text":
                card["content"] = (blind_dir / code / brief["deliverable"]).read_text(encoding="utf-8")
            reply = find_reply(folder)
            if reply and not args.no_replies:
                text, n_red = redact(reply.read_text(encoding="utf-8", errors="replace"))
                count += n_red
                card["reply"] = text
            redactions += count
            touched += bool(count)
            cards.append(card)
            outputs[code] = {**e, "files": files, "reply_shown": "reply" in card}
        groups.append({"title": brief["title"], "text": brief["text"], "outputs": cards})
    key = {"format": 1, "kit": kit_id, "blinded": today(), "outputs": outputs, "missing": missing}
    write_text(key_path, json.dumps(key, indent=2, ensure_ascii=False) + "\n")
    page = {"kit": kit_id, "criteria": CRITERIA, "groups": groups}
    write_text(out / "rate.html", rate_page(page))
    print(f"Blinded {len(outputs)} output(s) under {blind_dir}")
    if redactions:
        # Counts only, never which outputs: naming them would tell the rater which ones came from BeHim.
        print(f"Redacted {redactions} skill-specific word(s) in {touched} output(s) (blind copies only).")
    print(f"Rate them in a browser: {out / 'rate.html'}")
    print("Don't open answer-key.json until your ratings are downloaded.")
    return 0


# ----------------------------------------------------------------------------- the rating page

RATE_PAGE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Blind rating</title>
<style>
:root{--ink:#16161d;--muted:#5b5b6b;--line:#d6d6de;--bg:#f6f6f8;--card:#fff;--accent:#1d4ed8;--ok:#166534}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.5 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif}
header,main,footer{max-width:1320px;margin:0 auto;padding:0 20px}
header{padding-top:24px}
h1{font-size:1.6rem;margin:0 0 4px} h2{font-size:1.25rem;margin:40px 0 8px} h3{font-size:1.05rem;margin:0}
.muted{color:var(--muted)} .howto{max-width:72ch}
.bar{position:sticky;top:0;z-index:2;display:flex;flex-wrap:wrap;gap:12px;align-items:center;background:var(--bg);
  border-bottom:1px solid var(--line);padding:10px 0;margin-top:12px}
.bar label{display:flex;gap:6px;align-items:center}
input[type=text],textarea{font:inherit;padding:6px 8px;border:1px solid #8a8a99;border-radius:4px;background:#fff;color:var(--ink)}
button,.filebtn{font:inherit;padding:7px 14px;border:1px solid var(--ink);border-radius:4px;background:#fff;color:var(--ink);cursor:pointer}
button.primary{background:var(--ink);color:#fff}
:focus-visible{outline:3px solid var(--accent);outline-offset:2px}
.brief{max-width:80ch;background:#fff;border:1px solid var(--line);border-radius:6px;padding:4px 14px}
.card{background:var(--card);border:1px solid var(--line);border-radius:8px;padding:16px;margin:16px 0}
.card.done{border-color:var(--ok);box-shadow:inset 4px 0 0 var(--ok)}
.card-head{display:flex;gap:12px;align-items:baseline;flex-wrap:wrap}
.state{font-size:.9rem;color:var(--muted)} .card.done .state{color:var(--ok);font-weight:600}
.views{display:flex;flex-wrap:wrap;gap:20px;margin:12px 0}
figure{margin:0}
.view figcaption{font-size:.85rem;color:var(--muted);margin-bottom:4px}
.frame{overflow:hidden;border:1px solid #9a9aa8;background:#fff}
.desk{width:640px;height:450px} .desk iframe{width:1280px;height:900px;transform:scale(.5);transform-origin:0 0;border:0}
.mob{width:320px;height:560px} .mob iframe{width:320px;height:560px;border:0}
.svgview img{display:block;width:560px;max-width:100%;height:auto;max-height:80vh;object-fit:contain;background:#fff;
  border:1px solid #9a9aa8}
.smalls{display:flex;gap:18px;align-items:flex-end}
.smalls img{display:block;width:auto;background:#fff;border:1px solid var(--line)}
pre{white-space:pre-wrap;word-wrap:break-word;background:#fafafa;border:1px solid var(--line);border-radius:4px;padding:12px;
  max-height:420px;overflow:auto;font:14px/1.5 ui-monospace,Consolas,monospace}
details{margin:10px 0} summary{cursor:pointer;font-weight:600}
.criteria{display:grid;grid-template-columns:repeat(auto-fit,minmax(380px,1fr));gap:8px 20px;margin-top:12px}
fieldset{border:1px solid var(--line);border-radius:6px;margin:0;padding:8px 12px}
legend{font-size:.95rem;padding:0 4px}
.choices{display:flex;gap:6px;flex-wrap:wrap}
.choices label{display:flex;align-items:center;gap:4px;padding:4px 10px;border:1px solid var(--line);border-radius:4px;cursor:pointer}
.choices input{margin:0}
.note{display:block;margin-top:12px} .note textarea{display:block;width:100%;min-height:60px;margin-top:4px}
.warn{background:#fff7ed;border:1px solid #c2410c;color:#7c2d12;border-radius:6px;padding:8px 12px}
footer{padding:24px 20px 60px}
@media (max-width:720px){.desk{width:320px;height:225px}.desk iframe{transform:scale(.25)}}
</style>
</head>
<body>
<header>
<h1>Blind rating</h1>
<p class="muted">Kit <span id="kit"></span></p>
<div class="howto">
<p>Each brief below has several outputs, in random order, labelled only by a code. Rate each one against its brief
on its own merits: <strong>1</strong> weak, <strong>2</strong> adequate, <strong>3</strong> strong. Use
<strong>n/a</strong> only when a criterion can't apply. Web pages are shown 1280&nbsp;px wide (at half size) and
320&nbsp;px wide; you can scroll inside them or open them in a new tab.</p>
<p>Ratings are saved in this browser as you go. When every output is rated, download <code>ratings.json</code> and put
it in the kit folder. Don't open <code>answer-key.json</code> before that.</p>
</div>
<p id="storage" class="warn" hidden>This browser won't keep your ratings if you close the page. Download them before you leave.</p>
<div class="bar">
<label>Rater <input type="text" id="rater" autocomplete="name"></label>
<span id="progress" aria-live="polite"></span>
<button type="button" class="primary" id="download">Download ratings.json</button>
<label class="filebtn">Load ratings.json <input type="file" id="load" accept=".json,application/json" hidden></label>
</div>
</header>
<main id="main"></main>
<footer><button type="button" id="clear">Clear all ratings in this browser</button></footer>
<script>
const DATA = __DATA__;
const KEY = "blind-ratings-" + DATA.kit;
const CHOICES = ["1", "2", "3", "n/a"];
let state = {rater: "", ratings: {}};
let storageOk = true;
try { const saved = localStorage.getItem(KEY); if (saved) state = JSON.parse(saved); }
catch (e) { storageOk = false; }
const codes = DATA.groups.flatMap(g => g.outputs.map(o => o.code));

function el(tag, attrs, ...kids) {
  const node = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs || {})) {
    if (k === "text") node.textContent = v; else if (v !== false && v != null) node.setAttribute(k, v === true ? "" : v);
  }
  for (const kid of kids) if (kid) node.append(kid);
  return node;
}
function persist() {
  state.saved = new Date().toISOString();
  try { localStorage.setItem(KEY, JSON.stringify(state)); } catch (e) { storageOk = false; }
  document.getElementById("storage").hidden = storageOk;
}
function complete(code) {
  const r = state.ratings[code] || {};
  return DATA.criteria.every(([key]) => r[key] !== undefined);
}
function refresh() {
  let done = 0;
  for (const code of codes) {
    const ok = complete(code);
    done += ok;
    const card = document.getElementById("out-" + code);
    card.classList.toggle("done", ok);
    card.querySelector(".state").textContent = ok ? "Rated" : "Not rated yet";
  }
  document.getElementById("progress").textContent = done + " of " + codes.length + " outputs rated";
}
// Frames keep the page's own origin so every browser loads them (some refuse opaque-origin frames).
// The sandbox still stops an output from navigating this page away, submitting forms or opening pop-ups.
function views(o) {
  const box = el("div", {class: "views"});
  if (o.kind === "web") {
    for (const [cls, label] of [["desk", "1280 px wide, shown at half size"], ["mob", "320 px wide"]]) {
      box.append(el("figure", {class: "view"}, el("figcaption", {text: label}),
        el("div", {class: "frame " + cls}, el("iframe", {src: o.file, title: "Output " + o.code + ", " + label,
          sandbox: "allow-scripts allow-same-origin", loading: "lazy"}))));
    }
  } else if (o.kind === "svg") {
    box.append(el("figure", {class: "view svgview"}, el("figcaption", {text: "Large (scaled to fit)"}),
      el("img", {src: o.file, alt: "Output " + o.code})));
    if (o.small.length) {
      const row = el("div", {class: "smalls"});
      for (const px of o.small) {
        const img = el("img", {src: o.file, alt: "Output " + o.code + " at " + px + " pixels"});
        img.style.height = px + "px";
        row.append(el("figure", {class: "view"}, el("figcaption", {text: px + " px"}), img));
      }
      box.append(row);
    }
  } else {
    box.append(el("pre", {text: o.content}));
  }
  return box;
}
function card(o) {
  const r = state.ratings[o.code] = state.ratings[o.code] || {};
  const node = el("article", {class: "card", id: "out-" + o.code, "aria-labelledby": "h-" + o.code},
    el("div", {class: "card-head"}, el("h3", {id: "h-" + o.code, text: "Output " + o.code}),
      el("span", {class: "state"})),
    views(o),
    el("p", {}, el("a", {href: o.file, target: "_blank", rel: "noopener", text: "Open full size in a new tab"})));
  if (o.reply) node.append(el("details", {}, el("summary", {text: "The session's final message (skill-specific words redacted)"}),
    el("pre", {text: o.reply})));
  const grid = el("div", {class: "criteria"});
  for (const [key, label] of DATA.criteria) {
    const choices = el("div", {class: "choices"});
    for (const c of CHOICES) {
      const value = c === "n/a" ? "n/a" : Number(c);
      const input = el("input", {type: "radio", name: o.code + "-" + key, value: c, checked: r[key] === value});
      input.addEventListener("change", () => { r[key] = value; persist(); refresh(); });
      choices.append(el("label", {}, input, document.createTextNode(c)));
    }
    grid.append(el("fieldset", {}, el("legend", {text: label}), choices));
  }
  node.append(grid);
  const note = el("textarea", {"aria-label": "Notes on output " + o.code});
  note.value = r.note || "";
  note.addEventListener("input", () => { r.note = note.value; persist(); });
  node.append(el("label", {class: "note"}, document.createTextNode("Notes (optional)"), note));
  return node;
}
function render() {
  const main = document.getElementById("main");
  main.textContent = "";
  DATA.groups.forEach((g, i) => {
    main.append(el("h2", {text: "Brief " + (i + 1) + ": " + g.title}),
      el("details", {class: "brief", open: true}, el("summary", {text: "The brief"}), el("p", {text: g.text})));
    for (const o of g.outputs) main.append(card(o));
  });
  document.getElementById("rater").value = state.rater || "";
  refresh();
}
document.getElementById("kit").textContent = DATA.kit;
document.getElementById("storage").hidden = storageOk;
document.getElementById("rater").addEventListener("input", e => { state.rater = e.target.value; persist(); });
document.getElementById("download").addEventListener("click", () => {
  const done = codes.filter(complete).length;
  if (done < codes.length && !confirm(done + " of " + codes.length + " outputs are rated. Download anyway?")) return;
  const out = {format: 1, kit: DATA.kit, rater: state.rater || "", saved: new Date().toISOString(), ratings: {}};
  for (const code of codes) out.ratings[code] = state.ratings[code] || {};
  const url = URL.createObjectURL(new Blob([JSON.stringify(out, null, 2)], {type: "application/json"}));
  const a = el("a", {href: url, download: "ratings.json"});
  document.body.append(a); a.click(); a.remove();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
});
document.getElementById("load").addEventListener("change", e => {
  const file = e.target.files[0];
  if (!file) return;
  const reader = new FileReader();
  reader.onload = () => {
    try {
      const data = JSON.parse(reader.result);
      if (data.kit !== DATA.kit) { alert("That file belongs to another kit (" + data.kit + ")."); return; }
      state = {rater: data.rater || "", ratings: data.ratings || {}};
      persist(); render();
    } catch (err) { alert("That file isn't a ratings file: " + err.message); }
  };
  reader.readAsText(file);
});
document.getElementById("clear").addEventListener("click", () => {
  if (!confirm("Clear every rating for this kit from this browser? Download them first if you want to keep them.")) return;
  state = {rater: "", ratings: {}};
  persist(); render();
});
render();
</script>
</body>
</html>
"""


def rate_page(data: dict) -> str:
    # Escaped so nothing in an output or a reply can close the script element.
    blob = json.dumps(data, ensure_ascii=False).replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026")
    return RATE_PAGE.replace("__DATA__", blob)


# ----------------------------------------------------------------------------- score

def find_ratings(out: Path, given: str | None) -> Path:
    if given:
        return Path(given).expanduser()
    if (out / "ratings.json").is_file():
        return out / "ratings.json"
    downloads = Path.home() / "Downloads" / "ratings.json"
    if downloads.is_file():
        print(f"Using {downloads} (no ratings.json in the kit folder).")
        return downloads
    raise KitError("no ratings.json in the kit folder. Download it from rate.html and put it there, "
                   "or pass --ratings FILE.")


def check_ratings(ratings: dict, key: dict) -> list[str]:
    if ratings.get("kit") != key["kit"]:
        raise KitError(f"ratings.json is for kit {ratings.get('kit')!r}, but this kit is {key['kit']!r}")
    sheets = ratings.get("ratings")
    if not isinstance(sheets, dict):
        raise KitError("ratings.json has no 'ratings' object")
    unknown = set(sheets) - set(key["outputs"])
    if unknown:
        raise KitError(f"ratings.json rates outputs this kit doesn't have: {', '.join(sorted(unknown))}")
    incomplete = []
    for code in key["outputs"]:
        sheet = sheets.get(code) or {}
        for crit, _label in CRITERIA:
            value = sheet.get(crit)
            if value is None:
                incomplete.append(code)
                break
            if not (value == "n/a" or (type(value) is int and 1 <= value <= 3)):
                raise KitError(f"output {code}, {crit}: {value!r} isn't 1, 2, 3 or \"n/a\"")
    return incomplete


def run_check(kind: str, path: Path, logo: bool = False) -> dict:
    """The free static checks: critic_scan for web pages, svg_check for SVG (with --logo for logos).
    Evidence, not a verdict."""
    if kind == "web":
        cmd = [sys.executable, str(SCRIPTS / "critic_scan.py"), str(path), "--json"]
    elif kind == "svg":
        cmd = [sys.executable, str(SCRIPTS / "svg_check.py"), str(path), "--json"] + (["--logo"] if logo else [])
    else:
        return {"tool": None}
    try:
        res = subprocess.run(cmd, capture_output=True, encoding="utf-8", errors="replace", timeout=120)
        data = json.loads(res.stdout)
    except (OSError, subprocess.SubprocessError, ValueError) as exc:
        return {"tool": Path(cmd[1]).stem, "error": str(exc)[:200]}
    if kind == "web":
        families = collections.Counter(f["rule"][0] for f in data.get("findings", []))
        return {"tool": "critic_scan", "blocking": data["counts"]["B"], "major": data["counts"]["M"],
                "minor": data["counts"]["m"], "by_family": dict(sorted(families.items()))}
    report = data[0] if isinstance(data, list) and data else {}
    return {"tool": "svg_check", "errors": len(report.get("errors", [])), "warnings": len(report.get("warnings", []))}


def is_logo(brief: dict) -> bool:
    return "logo" in brief["deliverable"].lower() or bool(brief.get("small_sizes"))


def mean(values):
    return sum(values) / len(values) if values else None


def fmt(x) -> str:
    return "–" if x is None else f"{x:.2f}"


def cmd_score(args) -> int:
    out = Path(args.out).expanduser().resolve()
    kit = load_kit(out)
    key_path = out / "answer-key.json"
    if not key_path.is_file():
        raise KitError("this kit isn't blinded yet (no answer-key.json). Run 'blind' first.", 1)
    key = read_json(key_path, "answer-key.json")
    ratings = read_json(find_ratings(out, args.ratings), "ratings.json")
    incomplete = check_ratings(ratings, key)
    if incomplete:
        print(f"{len(incomplete)} output(s) aren't fully rated: {', '.join(incomplete)}")
        if not args.allow_incomplete:
            print("Finish them in rate.html first (the protocol unblinds only complete sheets), "
                  "or pass --allow-incomplete.")
            return 1
    briefs = {b["id"]: b for b in kit["briefs"]}
    rows = []
    for code, entry in key["outputs"].items():
        brief = briefs[entry["brief"]]
        sheet = ratings["ratings"].get(code) or {}
        numeric = [sheet[c] for c, _ in CRITERIA if isinstance(sheet.get(c), int)]
        kind = KINDS[Path(brief["deliverable"]).suffix.lower()]
        rows.append({"code": code, **entry, "kind": kind, "ratings": {c: sheet.get(c) for c, _ in CRITERIA},
                     "note": sheet.get("note", ""), "overall": mean(numeric),
                     "checks": run_check(kind, out / entry["folder"] / brief["deliverable"], is_logo(brief))})
    text, summary = results_markdown(kit, key, ratings, rows)
    write_text(out / "results.md", text)
    write_text(out / "results.json", json.dumps({"kit": key["kit"], "rater": ratings.get("rater", ""),
                                                 "scored": today(), "summary": summary, "outputs": rows,
                                                 "missing": key["missing"]}, indent=2, ensure_ascii=False) + "\n")
    for line in summary["lines"]:
        print(line)
    print(f"Written: {out / 'results.md'} and results.json")
    return 0


def results_markdown(kit: dict, key: dict, ratings: dict, rows: list[dict]) -> tuple[str, dict]:
    conds = kit["conditions"]
    names = kit.get("condition_names", CONDITION_NAMES)
    head = [f"{c}: {names.get(c, c)}" for c in conds]
    by_cond = {c: [r for r in rows if r["condition"] == c] for c in conds}
    lines = ["# Blind test results", ""]
    made = f"BeHim {kit.get('behim_version') or '(version unknown)'}"
    if kit.get("behim_commit"):
        made += f" (commit {kit['behim_commit']})"
    rater = ratings.get("rater") or "an unnamed rater"
    lines += [f"Kit `{key['kit']}`, made {kit['created']} with {made}, blinded {key['blinded']}, rated by "
              f"{rater}, scored {today()}. {len(kit['briefs'])} brief(s) × {len(conds)} conditions × "
              f"{kit['runs']} run(s): {len(rows)} output(s) rated, {len(key['missing'])} missing.", ""]
    lines += ["> **Indicative only.** A small number of outputs, rated by one person, from briefs written by",
              "> BeHim's author. It shows what happened in these sessions, not a general or statistically",
              "> established result. See the caveats at the end.", ""]

    # Scores by condition
    lines += ["## Ratings by condition", "",
              "Mean on the 1–3 scale, then how many outputs got 1, 2 and 3 (and n/a, if any).", "",
              "| Criterion | " + " | ".join(head) + " |", "|---" * (len(conds) + 1) + "|"]
    summary = {"criteria": {}, "overall": {}, "highest": {}, "lines": []}
    for crit, _label in CRITERIA:
        cells, summary["criteria"][crit] = [], {}
        for c in conds:
            vals = [r["ratings"][crit] for r in by_cond[c]]
            nums = [v for v in vals if isinstance(v, int)]
            dist = collections.Counter(nums)
            na = sum(v == "n/a" for v in vals)
            m = mean(nums)
            summary["criteria"][crit][c] = m
            cell = f"{fmt(m)} ({dist[1]}·{dist[2]}·{dist[3]}{f', n/a {na}' if na else ''})" if vals else "–"
            cells.append(cell)
        lines.append(f"| {SHORT[crit]} | " + " | ".join(cells) + " |")
    overall_cells = []
    for c in conds:
        nums = [r["ratings"][k] for r in by_cond[c] for k, _ in CRITERIA if isinstance(r["ratings"][k], int)]
        summary["overall"][c] = mean(nums)
        overall_cells.append(f"**{fmt(mean(nums))}**")
    lines += ["| **All criteria** | " + " | ".join(overall_cells) + " |", ""]

    # Per brief
    lines += ["## By brief", "", "Each output's mean across the six criteria. \"no output\" means the session wrote",
              "no file.", "", "| Brief | " + " | ".join(head) + " | Highest |", "|---" * (len(conds) + 2) + "|"]
    wins = collections.Counter()
    ties = 0
    for brief in kit["briefs"]:
        cells, means = [], {}
        for c in conds:
            outs = sorted((r for r in by_cond[c] if r["brief"] == brief["id"]), key=lambda r: r["run"])
            gone = sum(1 for m in key["missing"] if m["brief"] == brief["id"] and m["condition"] == c)
            parts = [fmt(r["overall"]) for r in outs] + ["no output"] * gone
            cells.append(" / ".join(parts) or "–")
            vals = [r["overall"] for r in outs if r["overall"] is not None]
            if vals:
                means[c] = mean(vals)
        top = [c for c in means if means[c] == max(means.values())] if means else []
        if len(top) > 1:
            ties += 1
        for c in top:
            wins[c] += 1
        summary["highest"][brief["id"]] = top
        lines.append(f"| {brief['title']} | " + " | ".join(cells) + f" | {', '.join(top) or '–'}"
                     f"{' (tie)' if len(top) > 1 else ''} |")
    lines.append("")
    for c in conds:
        summary["lines"].append(f"{c} ({names.get(c, c)}): mean {fmt(summary['overall'][c])} across all criteria; "
                                f"highest (or tied) in {wins[c]} of {len(kit['briefs'])} brief(s)")
    if ties:
        summary["lines"].append(f"{ties} brief(s) had a tie for highest.")

    # Automated checks
    lines += ["## Free static checks", "",
              "`critic_scan.py` on web pages (findings by severity: blocking, major, minor) and `svg_check.py` on",
              "SVG (errors, warnings). They read code; they can't see the rendered result. Condition C may have",
              "run these same scripts during its session and fixed what they found, so they favour C by",
              "construction. Read them as a cross-check, not as a score.", ""]
    lines += ["Mean findings per output:", "",
              "| Condition | Web pages | Blocking | Major | Minor | SVG files | SVG errors | SVG warnings |",
              "|---|---|---|---|---|---|---|---|"]
    for c in conds:
        web = [r["checks"] for r in by_cond[c] if r["checks"].get("tool") == "critic_scan"]
        svg = [r["checks"] for r in by_cond[c] if r["checks"].get("tool") == "svg_check"]
        avg = lambda items, k: fmt(mean([i[k] for i in items])) if items else "–"  # noqa: E731
        lines.append(f"| {c}: {names.get(c, c)} | {len(web)} | {avg(web, 'blocking')} | {avg(web, 'major')} | "
                     f"{avg(web, 'minor')} | {len(svg)} | {avg(svg, 'errors')} | {avg(svg, 'warnings')} |")
    lines += ["", "### Each output", "",
              "| Code | Brief | Condition | Check | Result |", "|---|---|---|---|---|"]
    for r in sorted(rows, key=lambda r: (r["brief"], r["condition"], r["run"])):
        ch = r["checks"]
        if ch.get("error"):
            result = f"could not run: {ch['error']}"
        elif ch.get("tool") == "critic_scan":
            fam = ", ".join(f"{k} {v}" for k, v in ch["by_family"].items()) or "none"
            result = f"{ch['blocking']} blocking, {ch['major']} major, {ch['minor']} minor (rule families: {fam})"
        elif ch.get("tool") == "svg_check":
            result = f"{ch['errors']} error(s), {ch['warnings']} warning(s)"
        else:
            result = "no static check for this file type"
        lines.append(f"| {r['code']} | {r['brief']} | {r['condition']} | {ch.get('tool') or '–'} | {result} |")
    lines.append("")

    if key["missing"]:
        lines += ["## Missing outputs", "", "| Brief | Condition | Run |", "|---|---|---|"]
        lines += [f"| {m['brief']} | {m['condition']} | {m['run']} |" for m in key["missing"]]
        lines.append("")

    notes = [r for r in rows if r["note"].strip()]
    if notes:
        lines += ["## Rater's notes", "", "| Code | Brief | Condition | Note |", "|---|---|---|---|"]
        for r in sorted(notes, key=lambda r: (r["brief"], r["condition"], r["run"])):
            note = " ".join(r["note"].split()).replace("|", "\\|")
            lines.append(f"| {r['code']} | {r['brief']} | {r['condition']} | {note} |")
        lines.append("")

    lines += ["## Answer key and raw ratings", "",
              "| Code | Brief | Condition | Run | " + " | ".join(SHORT[c] for c, _ in CRITERIA) + " | Mean |",
              "|---" * (len(CRITERIA) + 5) + "|"]
    for r in sorted(rows, key=lambda r: (r["brief"], r["condition"], r["run"])):
        vals = " | ".join(str(r["ratings"][c]) if r["ratings"][c] is not None else "–" for c, _ in CRITERIA)
        lines.append(f"| {r['code']} | {r['brief']} | {r['condition']} | {r['run']} | {vals} | {fmt(r['overall'])} |")
    lines.append("")

    shown = sum(1 for r in rows if r.get("reply_shown"))
    lines += ["## Caveats", "",
              "- **Small sample.** One run per brief and condition is a pilot. Differences of a few tenths",
              "  of a point can come from a single output.",
              "- **One rater.** Ratings are one person's judgement. A second rater, and their agreement",
              "  with the first, would make the result much stronger.",
              "- **Blinding has limits.** If the rater also ran the sessions, they may remember outputs.",
              f"  {shown} output(s) were rated with the session's final message shown; even with skill names",
              "  redacted, a message's structure can hint at its condition.",
              "- **The briefs.** BeHim's author wrote the default briefs; they may suit BeHim's strengths.",
              "- **One model, one moment.** Results hold for the model and Claude Code version used in",
              "  these sessions (see RUN-ORDER.md) and may change with either.",
              "- **One choice of generic instructions.** Condition B uses one fixed text",
              "  (docs/BENCHMARK.md §5); other instructions could do better or worse.",
              ""]
    return "\n".join(lines), summary


# ----------------------------------------------------------------------------- briefs

def cmd_briefs(args) -> int:
    if args.export:
        dest = Path(args.export).expanduser()
        if dest.exists():
            raise KitError(f"{dest} already exists; choose another file name")
        write_text(dest, json.dumps(DEFAULT_BRIEFS, indent=2, ensure_ascii=False) + "\n")
        print(f"Wrote the default briefs to {dest}. Edit them, then: prepare --briefs \"{dest}\"")
        return 0
    for b in DEFAULT_BRIEFS:
        print(f"{b['id']}  ->  {b['deliverable']}\n  {b['title']}")
    return 0


# ----------------------------------------------------------------------------- main

def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Blind A/B/C test kit for BeHim's visual output (docs/BLIND_TEST.md).")
    sub = ap.add_subparsers(dest="command", required=True)
    p = sub.add_parser("prepare", help="create the session folders, prompts and run order")
    p.add_argument("--out", default=str(DEFAULT_OUT), help=f"kit folder (default {DEFAULT_OUT})")
    p.add_argument("--briefs", help="your own briefs (JSON; see 'briefs --export')")
    p.add_argument("--runs", type=int, default=1, help="sessions per brief and condition (default 1)")
    p.add_argument("--claude-home", default=os.environ.get("CLAUDE_CONFIG_DIR") or str(Path.home() / ".claude"),
                   help="Claude Code's config folder, checked for a global BeHim install")
    p.add_argument("--allow-global", action="store_true", help="continue even if BeHim is installed globally")
    s = sub.add_parser("status", help="show which sessions have their output")
    s.add_argument("--out", default=str(DEFAULT_OUT))
    b = sub.add_parser("blind", help="copy the outputs under random codes and write rate.html")
    b.add_argument("--out", default=str(DEFAULT_OUT))
    b.add_argument("--no-replies", action="store_true", help="don't show the sessions' final messages to the rater")
    b.add_argument("--allow-missing", action="store_true", help="blind even if some sessions wrote no file")
    b.add_argument("--force", action="store_true", help="blind again with new codes (discards the old blind copies)")
    b.add_argument("--seed", type=int, help=argparse.SUPPRESS)  # tests only: makes the shuffle repeatable
    c = sub.add_parser("score", help="unblind the ratings and write results.md")
    c.add_argument("--out", default=str(DEFAULT_OUT))
    c.add_argument("--ratings", help="ratings.json (default: the kit folder, then Downloads)")
    c.add_argument("--allow-incomplete", action="store_true", help="score even if some outputs aren't fully rated")
    r = sub.add_parser("briefs", help="list the default briefs, or export them to edit")
    r.add_argument("--export", help="write the default briefs to this JSON file")
    args = ap.parse_args(argv)
    commands = {"prepare": cmd_prepare, "status": cmd_status, "blind": cmd_blind, "score": cmd_score,
                "briefs": cmd_briefs}
    try:
        return commands[args.command](args)
    except KitError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return exc.code


if __name__ == "__main__":
    sys.exit(main())
