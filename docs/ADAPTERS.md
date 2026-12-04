# Execution Adapters

BeHim is **provider-agnostic**. It ships **no** integrations with
image-generation services, and it has no API keys, SDKs or network calls in
its scripts. Everything below is optional.

## What works out of the box
| Capability | Requirement |
|---|---|
| Style analysis, Style DNA, blending, library search | Claude Code (scripts: Python 3.10+, standard library only) |
| Websites, UI, design tokens, CSS animation, SVG logos and graphics | Claude Code |
| Contrast checks, PNG palette analysis, palette drift, SVG lint | Python 3.10+ |
| Visual verification of pages and SVGs | A browser or preview tool in your Claude Code environment (the desktop app has a built-in browser pane) |

## Optional extras
### Pillow (JPEG and WebP palette analysis)
```powershell
python -m pip install Pillow
```
Without it, `analyze_palette.py` and `compare_palette.py` accept PNG only,
and say so clearly.

### Image generation or editing (Art Direction engine)
BeHim uses an image tool only if one is **connected to your Claude Code
session**, typically as an MCP server. To add one, follow the Claude Code
MCP documentation (https://code.claude.com/docs/en/mcp) and the provider's
own setup instructions.

When no image tool is connected, the Art Direction engine delivers a
direction brief, an SVG composition study and a provider-neutral prompt pack
you can use with any tool. See `examples/illustration/`.

## Credentials
- Configure provider credentials only through the provider's official
  mechanism: environment variables, a login command, or your OS keychain.
- **Never** put keys in this repository, in `.claude/` files you commit, or
  in prompts that get saved to files.
- `.gitignore` already excludes `.env` files and local Claude settings.

## Data leaving your machine
| Action | What leaves your machine |
|---|---|
| Normal BeHim use | Whatever Claude Code itself sends to Anthropic to run the conversation, per your Claude Code settings |
| Using a connected image tool | The prompt, and any references you let it send, go to **that provider**, under its terms. BeHim asks before sending user content to an external service |
| Bundled scripts | Nothing. They make no network requests |

Check each provider's terms on commercial use of generated images before
relying on them.
