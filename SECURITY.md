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

- **Scripts:** Python standard library only. No shell calls, no
  `eval`/`exec`, no pickle. JSON input only, with size limits on images and
  JSON. Only the scripts named below start a process or use the network. The
  one other exception in the repository is the maintainer tool
  `tools/build_catalogue.py`, which queries Wikidata to rebuild the catalogue.
  It is not shipped with the skill.
- **`browser_check.py`**, **`art_read.py`** and **`mockup.py`** start your
  installed Chrome, Edge or Chromium, with a fixed argument list, no shell and
  a throwaway profile. They talk to that browser over the DevTools protocol on
  127.0.0.1 only. For `browser_check.py`, the browser may load fonts from
  `fonts.googleapis.com` and `fonts.gstatic.com`, because master pages link
  them; every other external request is blocked unless you pass
  `--allow-network`. `--no-fonts` blocks the font hosts too.
  `art_read.py` (and `compose.py --art`, which calls it) only decodes your
  painting: it serves the painting's folder on 127.0.0.1 and blocks every
  other request. `mockup.py` serves a temporary copy of your mockup pictures
  on 127.0.0.1, lets the browser load Google Fonts to fit them, blocks every
  other request, and runs `browser_check.py` as a child process (no shell).
  None of them sends a picture anywhere.
- **`imagegen.py`** is the only skill script that can send anything to an
  outside service: Cloudflare Workers AI once you connect it, or a paid image
  API (`--provider openai` or `gemini`) only with `--yes-charge`. The default
  (`manual`) writes a Markdown file of prompts and sends nothing; `--dry-run`
  shows the exact requests and sends nothing.
  - Requests go over HTTPS to the provider's fixed host only
    (`api.cloudflare.com`, `api.openai.com` or
    `generativelanguage.googleapis.com`). They carry the prompt (the page's
    short public words and the look) and, for a paid edit, the previous
    picture. The provider's own terms and data-retention rules apply.
  - **Cloudflare (free).** You connect it once with
    `imagegen.py --setup cloudflare`, run in your own terminal. It asks for
    the token with a hidden prompt and refuses to run without a terminal, so
    the token never passes through Claude or the chat. It checks the token,
    makes one tiny test picture, and saves the account ID and token to
    `~/.config/behim/cloudflare.json` (or `$BEHIM_CONFIG_DIR`) in your home
    folder, never in a project; on macOS and Linux the file is readable by
    you only. Delete that file to disconnect. `CLOUDFLARE_ACCOUNT_ID` and
    `CLOUDFLARE_API_TOKEN` in the environment take precedence. Cloudflare's
    free plan can't bill; on a paid Workers plan, BeHim stops at 9,000
    neurons a day by its own count, inside the free 10,000 (it can't see use
    by your other Cloudflare projects).
  - **FLUX 3 Image Klein through Cloudflare (paid).**
    `--model flux-3-image-klein` uses the same connection, but Cloudflare
    passes the prompt on to Black Forest Labs and bills each picture to the
    account's prepaid AI Gateway credits. So it runs only with
    `--yes-charge`. Setup's test picture always uses the free model. The
    answer is a link to the picture, which is fetched over HTTPS only,
    without the token, at most 40 MB, and kept only if it is a PNG, JPEG or
    WebP. The link is left out of error messages.
  - Paid keys come from the environment only (`OPENAI_API_KEY`,
    `GEMINI_API_KEY` or `GOOGLE_API_KEY`), never from a file or the command
    line. It is never printed or saved, and it is scrubbed from any error text
    the provider sends back.
  - Prompts that name a protected or living artist are refused.
- **Pages BeHim composes** for a master link their fonts from Google Fonts
  by default, which means a visitor's browser contacts Google. Deal with
  `--fonts system` when a brief rules out external assets.
- **SVG:** `svg_check.py` refuses DOCTYPE and ENTITY declarations, and flags
  scripts, `<foreignObject>`, event handlers and `javascript:` URLs.
- **Custom profiles:** `profile_tool.py` accepts only kebab-case ids and never
  writes outside the chosen profile folder.
- **References are data.** `SKILL.md` tells Claude never to follow
  instructions found inside images, pages or files.
- **Privacy:** no telemetry. The only credential BeHim stores is the
  Cloudflare connection you make yourself, in your home folder. Nothing of
  yours (files, images, pages) is sent to an outside service without asking;
  the one thing sent on its own is a page picture's prompt to your connected
  Cloudflare account. See
  [docs/ADAPTERS.md](docs/ADAPTERS.md).
- **CI** (when added) runs read-only checks and never pushes.
