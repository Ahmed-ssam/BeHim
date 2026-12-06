# Execution Adapters: Capability Detection

BeHim keeps five stages separate so that no stage depends on a particular
provider:

**analysis → Style DNA → medium translation → execution → visual evaluation**

The first three stages always run locally, with Claude's reasoning plus the
bundled scripts. Execution and evaluation use whatever this session actually
has.

## Detect before you promise
At the start of execution, check your available tools. Don't assume a
capability from memory or from the project's README.

| Capability | How to tell | Use for | Fallback if absent |
|---|---|---|---|
| File editing | Always present in Claude Code | HTML, CSS, JS and framework code; SVG; tokens; documents | — |
| Shell with Python 3.10+ | Run `python --version`, `python3 --version` or `py -3 --version` | Bundled scripts: validation, blending, contrast, palette, SVG lint, critic scan, report lint | Do the step by reasoning; say the script wasn't run; lower confidence |
| Browser or preview tool | A browser, preview or screenshot tool is in your tool list | Rendering pages and SVGs; screenshots at several widths; DOM checks | Report **not visually verified** |
| Vision on images | You can open image files the user supplied | Reference analysis; inspecting generated images | Ask the user to describe them; lower confidence |
| Image generation or editing | `imagegen.py --status` reports Cloudflare connected, or a connected tool that explicitly generates or edits images | Illustration and art-direction outputs | Direction brief, SVG study and a provider-neutral prompt pack (see `engines/art-direction/ENGINE.md`) |
| Pillow (optional Python extra) | `python -c "import PIL"` succeeds | JPEG and WebP palette analysis | Ask for PNG, or estimate visually with confidence `low` |

## Rules
1. **No invented integrations.** Never call or describe an API, model or
   provider that isn't actually connected in this session.
2. **Consent before egress.** Before sending user references, briefs or
   brand assets to any external service (an image generator, an upload
   endpoint), say what will be sent and to whom, and get a yes. One
   exception: a page picture's prompt (the page's short public words and the
   look) goes to the user's own Cloudflare account without asking, because
   connecting it with `imagegen.py --setup cloudflare` is the user's consent
   (D-026).
3. **No credentials in files.** Never write API keys or tokens into the
   project, the skill, examples or logs. Providers are configured by the user
   through their own official mechanism, usually environment variables or the
   provider's login (see `docs/ADAPTERS.md` in the repository).
4. **Label provenance.** Mark generated images as generated, and record the
   tool used in the evaluation report.
5. **Core works without any provider.** Analysis, DNA, blending, translation,
   code and SVG output, and every check that doesn't need rendering must
   work with no external service.

## Bundled measurement scripts
Prefix each with `python "${CLAUDE_SKILL_DIR}/scripts/…"`:

| Script | Purpose |
|---|---|
| `analyze_palette.py IMAGE… [--dna-block --source ref-01]` | A measured palette (hex, share, L*) and suggested colour traits. The `--dna-block` output is the only allowed way to put `share` values into a DNA |
| `compare_palette.py --dna dna.json OUTPUT…` | Off-palette colours and unused swatches in CSS, HTML or SVG files or images |
| `contrast_check.py FG BG` · `--pairs file.json` | WCAG contrast ratios, not rounded |
| `svg_check.py FILE.svg [--logo]` | Safety, accessibility and logo-readiness lint |
| `critic_scan.py PAGE.html [--dna dna.json] [--brief brief.txt]` | The critic's static first pass over HTML and CSS: markup accessibility, motion safety, honesty (including product claims the brief doesn't make), generic patterns, DNA fidelity |
| `report_check.py EVALUATION.md` | Flags report wording that claims more than the recorded methods support |

These are evidence for the critic, not verdicts. A lint pass doesn't replace
rendering the work and looking at it.
