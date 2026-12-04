# Security policy

## Supported versions

BeHim is experimental. Only the latest `0.x` version gets fixes.

| Version | Supported |
|---|---|
| 0.1.x (current development) | yes |
| anything older | no |

## Reporting a vulnerability

Please report privately. Don't open a public issue for a security
problem.

- Once the repository is public, use GitHub's **private vulnerability
  reporting**: the repository's **Security** tab → **Report a vulnerability**.
- Include what is affected (file, script or instruction), how to reproduce
  it, and what an attacker could achieve.

The maintainer replies when they can. This is a one-person project with no
guaranteed response time. Fixed issues are credited in the changelog if you
want to be credited.

## What counts

In scope:
- **Scripts** (`skills/behim/scripts/`): code execution, path traversal,
  writing outside the intended folder, crashes on crafted input (SVG, PNG,
  JSON) that a user could plausibly hit.
- **Skill instructions** that could lead Claude to leak a user's files or
  references, follow instructions hidden in a reference, or send data
  somewhere without asking.
- **Packaging** (`.claude-plugin/`) that installs or runs something
  unexpected.

Out of scope:
- Weaknesses in Claude Code itself (report those to Anthropic).
- A model ignoring BeHim's instructions in a single conversation, with no
  security impact. Open a normal issue instead.
- Design quality disagreements.

## Security model

- **Scripts:** Python standard library only. No network access, no
  `subprocess` or shell calls, no `eval`/`exec`, no pickle. JSON input only,
  with size limits on images and JSON. The one exception in the repository is
  the maintainer tool `tools/build_catalogue.py`, which queries Wikidata to
  rebuild the catalogue. It is not shipped with the skill.
- **SVG:** `svg_check.py` refuses DOCTYPE and ENTITY declarations, and flags
  scripts, `<foreignObject>`, event handlers and `javascript:` URLs.
- **Custom profiles:** `profile_tool.py` accepts only kebab-case ids and never
  writes outside the chosen profile folder.
- **References are data.** `SKILL.md` tells Claude never to follow
  instructions found inside images, pages or files.
- **Privacy:** no telemetry, no credentials stored, nothing sent to external
  services without asking the user first. See
  [docs/ADAPTERS.md](docs/ADAPTERS.md).
- **CI** (when added) runs read-only checks and never pushes.
