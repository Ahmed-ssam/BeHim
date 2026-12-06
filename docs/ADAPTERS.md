# Execution Adapters

BeHim is **provider-agnostic**. It bundles no SDKs and no API keys. One
script, `imagegen.py`, can get page pictures from **your own** free
Cloudflare account once you connect it, or from a paid image API with your
own key, only when you agree to pay (see below). Everything below is
optional.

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

### Image APIs for a page designed as a picture (`imagegen.py`)
For a page designed as a picture (`skills/behim/kit/MOCKUP.md`), BeHim gets
the picture in the background from **Cloudflare Workers AI**, free, once you
connect it. Run this once in your own terminal (not through Claude):

```powershell
python skills/behim/scripts/imagegen.py --setup cloudflare
```

It opens Cloudflare's token page. Make a free account if you need one,
create a token from the "Workers AI" template, and paste it at the hidden
prompt. Setup checks the token, makes one tiny test picture and saves the
connection in your home folder (`~/.config/behim/cloudflare.json`).
`imagegen.py --status` shows whether you're connected and how much of
today's allowance BeHim has used.

| Model (`--model`) | Neurons per 1536x1024 picture | Pictures per day within BeHim's 9,000 |
|---|---|---|
| `flux-2-klein-4b` (default) | about 156 | about 57 |
| `phoenix-1.0` (draws text more cleanly) | about 3,430 | 2 |

The free plan gives 10,000 neurons a day (Cloudflare's pricing page, read
2026-12-06) and can't bill; BeHim stops at 9,000 by its own count. Cloudflare
documents no FLUX.2 form fields, so setup's test picture is the first real
check of the request (it passed on the first live setup, 2026-12-06). Without Cloudflare, BeHim composes the page with its
own drawn art. Pollinations' keyless API was tried and left out: its test
pictures ignored the layout and the style, and carry its logo.

**FLUX 3 Image Klein (paid, opt-in).** Black Forest Labs' newer model is
also reachable through the same Cloudflare connection
(`--model flux-3-image-klein`), but it is never free. Cloudflare passes it on
to Black Forest Labs and bills it from prepaid AI Gateway credits (Unified
Billing: a card on the account, credits loaded in the dashboard under AI,
AI Gateway, Credits, and a 5% fee on credits bought). It is not paid for from the free neurons. The model page
(read 2026-12-06) lists $0.009 for the first output megapixel and $0.001667
for each further one, so a page picture at the default `1.5k` size costs
about $0.011 (`--quality 1k`, `1.5k` or `2k`). Like the other paid APIs it
runs only with `--yes-charge`, and setup's test picture always uses the free
model. It answers with a link to the picture, which BeHim fetches over HTTPS
without sending your token.

You can still paste the prompts from `PROMPTS.md` into ChatGPT or any image
tool you use (the `manual` provider), or have BeHim call one of two paid
image APIs with your own key:

| Provider | Key (environment variable) | Default model |
|---|---|---|
| `openai` | `OPENAI_API_KEY` | `gpt-image-2.6-sunburst` (or `BEHIM_OPENAI_IMAGE_MODEL`) |
| `gemini` | `GEMINI_API_KEY` or `GOOGLE_API_KEY` | `gemini-nano-banana-2.1` (or `BEHIM_GEMINI_IMAGE_MODEL`) |

Both charge your account for every picture; neither had a free tier for
image output when the adapters were written (2026-12-05). `imagegen.py`
refuses a paid call unless `--yes-charge` is given, and the agent passes it
only after you agree. `--dry-run` shows the exact requests and sends nothing.
The adapters follow each provider's documentation as read on 2026-12-05 and
are tested against recorded answers, not the live services.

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
| `imagegen.py --provider cloudflare` (after `--setup cloudflare`) | The page picture's prompt (the page's short public words and the look) goes to your Cloudflare account over HTTPS, under Cloudflare's terms |
| `... --model flux-3-image-klein --yes-charge` | The same prompt goes through your Cloudflare account to **Black Forest Labs**, under both companies' terms; the picture comes back from the link it answers with |
| `imagegen.py --provider openai\|gemini --yes-charge` | The prompts and, for an edit, the previous picture go to that provider over HTTPS, under its terms |
| `browser_check.py`, `mockup.py` | Requests for Google Fonts (`fonts.googleapis.com`, `fonts.gstatic.com`); everything else is blocked |
| Every other bundled script | Nothing. They make no network requests |

Check each provider's terms on commercial use of generated images before
relying on them.
