"""Estimate how much context the BeHim skill adds, per workflow.

Maintainer tool. It is not shipped inside the skill.

The token figures are an ESTIMATE: characters / 4, a common rule of thumb for
English prose. JSON and code usually tokenize less efficiently, so treat the
numbers as a rough guide for comparing workflows and spotting growth, not as
measurements. For the Claude Code figure, cross-check with:

    claude --plugin-dir . plugin details behim

Each scenario lists the files that SKILL.md and the engine files tell the agent
to read for that workflow. Library profiles are fixed examples, so the result is
deterministic. Script output, the user's files and the conversation are not
counted.

Usage:
    python tools/context_cost.py            # Markdown table
    python tools/context_cost.py --json     # machine-readable
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILL = ROOT / "skills" / "behim"
CHARS_PER_TOKEN = 4

SKILL_MD = ["SKILL.md"]
ANALYSIS = ["core/style-analysis.md", "core/style-dna.md"]
CRITIC = ["core/execution.md", "core/critic.md", "templates/evaluation-report.md"]


def profile(path: str) -> list[str]:
    """A library profile is read as its research notes plus its DNA."""
    return [f"library/{path}.md", f"library/{path}.json"]


SCENARIOS: dict[str, dict] = {
    "analyze-one-style": {
        "what": "Analyze one library style and present its DNA (stages 1-5)",
        "files": SKILL_MD + ANALYSIS + profile("graphic-movements/swiss-international-style"),
    },
    "blend-two-styles": {
        "what": "Blend two library styles and present the direction (stages 1-5)",
        "files": SKILL_MD + ANALYSIS + ["core/blending.md"]
        + profile("movements/bauhaus") + profile("movements/art-nouveau"),
    },
    "web-build": {
        "what": "Approved style -> landing page, with critique and report (stages 6-9)",
        "files": SKILL_MD + ["core/style-dna.md"] + profile("digital-styles/neobrutalism")
        + ["engines/digital-experience/ENGINE.md", "engines/digital-experience/translation.md",
           "engines/digital-experience/checks.md", "references/motion.md",
           "references/accessibility.md", "references/typography.md"] + CRITIC,
    },
    "brand-logo": {
        "what": "Approved style -> logo, with critique and report (stages 6-9)",
        "files": SKILL_MD + ["core/style-dna.md"] + profile("movements/constructivism")
        + ["engines/brand-graphic/ENGINE.md", "engines/brand-graphic/translation.md",
           "engines/brand-graphic/checks.md", "references/typography.md",
           "references/accessibility.md", "references/color-harmony.md"] + CRITIC,
    },
    "master-web": {
        "what": "Dealt master -> page, logo and banner, with critique and report (all stages)",
        "files": SKILL_MD + ["core/originality-policy.md", "kit/masters/METHOD.md", "kit/masters/gustav-klimt.md"]
        + ["references/accessibility.md"] + CRITIC,
    },
    "art-direction": {
        "what": "Creator-inspired art-direction brief (all stages; real artist, so originality policy)",
        "files": SKILL_MD + ANALYSIS + ["core/originality-policy.md"] + profile("creators/alphonse-mucha")
        + ["engines/art-direction/ENGINE.md", "engines/art-direction/translation.md",
           "engines/art-direction/checks.md", "references/color-harmony.md",
           "references/visual-hierarchy.md"] + CRITIC,
    },
}


def tokens(chars: int) -> int:
    return round(chars / CHARS_PER_TOKEN)


def read(rel: str) -> str:
    return (SKILL / rel).read_text(encoding="utf-8")


def always_on() -> dict:
    """The skill listing: name plus description, loaded into every session."""
    text = read("SKILL.md").replace("\r\n", "\n")
    fm = re.match(r"^---\n(.*?)\n---\n", text, flags=re.S).group(1)
    desc, grab = [], False
    for line in fm.splitlines():
        if line.startswith("description:"):
            grab = True
            continue
        if grab:
            if line.startswith("  "):
                desc.append(line.strip())
            else:
                break
    chars = len("behim") + len(" ".join(desc))
    return {"chars": chars, "tokens_est": tokens(chars)}


def measure() -> dict:
    out = {"method": f"estimate: characters / {CHARS_PER_TOKEN}", "always_on": always_on(), "scenarios": {}}
    for name, spec in SCENARIOS.items():
        rows = []
        for rel in spec["files"]:
            chars = len(read(rel))
            rows.append({"file": rel, "chars": chars, "tokens_est": tokens(chars)})
        total = sum(r["chars"] for r in rows)
        out["scenarios"][name] = {"what": spec["what"], "files": rows,
                                  "chars": total, "tokens_est": tokens(total)}
    return out


def markdown(data: dict) -> str:
    lines = [f"Method: {data['method']} (not a tokenizer measurement).", "",
             f"Always on (skill listing): ~{data['always_on']['tokens_est']} tokens "
             f"({data['always_on']['chars']} characters)", "",
             "| Scenario | Files read | Characters | Tokens (est.) |", "|---|---|---|---|"]
    for name, s in data["scenarios"].items():
        lines.append(f"| `{name}`: {s['what']} | {len(s['files'])} | {s['chars']:,} | ~{s['tokens_est']:,} |")
    return "\n".join(lines)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--json", action="store_true", help="print JSON instead of a Markdown table")
    args = ap.parse_args(argv)
    data = measure()
    print(json.dumps(data, indent=2) if args.json else markdown(data))
    return 0


if __name__ == "__main__":
    sys.exit(main())
