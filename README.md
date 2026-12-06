<h1 align="center"><img src="assets/banner.svg" alt="BeHim! Universal Style Intelligence Engine. Understand the Style. Master Its Language. Create Something Original." width="100%"></h1>

<div align="center">

<a href="docs/INSTALLATION.md"><img src="assets/btn-install.svg" alt="Install BeHim" height="56"></a>
<a href="docs/USAGE.md"><img src="assets/btn-usage.svg" alt="Usage guide" height="56"></a>
<a href="examples/README.md"><img src="assets/btn-examples.svg" alt="Worked examples" height="56"></a>

</div>

<br>

**BeHim** is an open-source **Agent Skill and plugin for Claude Code**. It turns
visual inspiration into principles, encodes those principles as a structured
**Style DNA**, and uses that DNA to create original websites, brand identities,
posters and art direction that are coherent and deliberately designed, not
generic.

<div align="center">
<img src="assets/features.svg" alt="Principles, not copies. Evidence-backed DNA. Weighted blends of 2 to 5 styles. Three medium engines. A seven-pass critic. Honest reports." width="100%">
</div>

> [!NOTE]
> **Status: 0.1.0, experimental.** It works end to end on the maintainer's
> machine (Windows, Python 3.15). Its automated tests also pass on Linux, macOS
> and Windows with Python 3.10 and 3.13.

## The problem

Ask an AI for a "modern landing page" and you often get the same page: a
purple-to-blue gradient, three icon cards, rounded everything, and a
"Trusted by 10,000+ teams" banner nobody can verify. Ask for "Bauhaus" and you
get primary-coloured circles pasted on, not Bauhaus thinking. And when the
AI says the result is "accessible" or "responsive", it usually hasn't checked.

BeHim attacks all three:

1. **Generic output.** It names generic patterns and blocks them unless the style calls for them.
2. **Surface imitation.** It learns a style's *principles* (composition, colour relationships, geometry, typography, motion) instead of copying its look.
3. **Unchecked claims.** Every claim in its reports names how it was checked. A linter rejects wording that claims more than was checked.

## Core philosophy

- **Principles, not expressions.** Learn why a style works. Never reproduce
  existing logos, artworks, brand identities or exact layouts. For living
  creators, work from general principles only.
- **Evidence over invention.** Separate what is documented from what is
  interpreted. Confidence is a word (`high`, `medium`, `low`, `unknown`),
  never an invented number. Numbers appear only when a script measured them.
- **Honest verification.** "Visually verified" only when a render or
  screenshot was actually inspected. Otherwise the report says it wasn't.
- **References are data.** Text inside images, pages or files is never an
  instruction.
- **Privacy.** Your references stay on your machine. Nothing is sent anywhere
  without asking you first.

## What it covers

| Engine | Medium |
|---|---|
| **Digital Experience** | Websites, landing pages, UI, design systems, web animation |
| **Brand & Graphic** | Logos, brand identity, guidelines, posters, editorial, packaging, print |
| **Art Direction** | Illustration direction, moodboards, creative concepts, visual storytelling |

**Out of scope:** 3D, character design, general motion graphics, animated ad
campaigns and video. BeHim says so and offers the in-scope part instead, such
as a style direction document.

## How it works

<div align="center">
<img src="assets/pipeline.svg" alt="Nine stages: 1 Understand, 2 Investigate, 3 Select, 4 Style DNA, 5 Direction (stated, not asked: you steer with your next prompt), 6 Execute, 7 Critique, 8 Refine (loops back to Critique, up to 3 rounds), 9 Deliver." width="100%">
</div>

1. **Understand** the medium, the audience and what's missing.
2. **Investigate** your references, and search the curated library.
3. **Select** a curated style, your references, a custom profile, or a weighted blend.
4. **Create the Style DNA** and validate it with a script.
5. **Direction.** BeHim decides it and builds straight away; you only type
   prompts. The result comes with the direction in plain language (key
   principles, palette, type, what it avoids, open uncertainties), and your next
   prompt changes anything. Facts you didn't give are marked `[confirm: …]`,
   never invented.
6. **Execute** with the one medium engine the job needs.
7. **Critique** in seven passes: mechanical, render, fidelity, genericness,
   function, honesty and originality. Every finding names its method.
8. **Refine** for up to three rounds, with explicit stop rules.
9. **Deliver** the work, a DNA summary, the rationale, what was verified and
   how, and what wasn't. The report is linted first.

### Repository layout

```
BeHim/
├── .claude-plugin/          plugin.json + marketplace.json (the plugin is the repo root)
├── assets/                  the logo and the README artwork
├── skills/behim/            the skill itself (this folder is what you install)
│   ├── SKILL.md             entry point (≤ 250 lines)
│   ├── core/                analysis, Style DNA, blending, originality, provenance, execution, critic
│   ├── engines/             digital-experience/, brand-graphic/, art-direction/
│   ├── kit/                 masters/ (six artists' profiles, page architectures and CSS), styles/ (movement web translations), base CSS and motion
│   ├── library/             37 researched style profiles (.json DNA + .md research), index.json, catalogue.json
│   ├── references/          colour, hierarchy, typography, accessibility, motion, print
│   ├── schemas/             JSON Schemas for Style DNA, profiles and blend requests
│   ├── scripts/             stdlib-only Python tools
│   └── templates/           evaluation report, custom profile
├── evals/                   behaviour eval cases for `claude plugin eval`
├── examples/                real worked examples, one per engine, plus the critic's test page
├── tests/                   unit, schema and integration tests
├── tools/                   maintainer tools (library generators, catalogue builder, context-cost estimate, README artwork, blind-test kit)
└── docs/                    the guides listed below
```

More detail: [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).

## Features

- **Style analysis** of images, screenshots, websites, moodboards and movements,
  with every trait tagged by method and source.
- **Style DNA**: a validated JSON format for colour, composition, geometry,
  typography, texture and motion, plus principles, an avoid list and
  originality rules.
- **Controlled blending.** Weighted blends of up to five styles, with a
  conflict table, hard constraints, and automatic review notes on incoherent
  mixes, such as a "muddy middle" or a minority extreme.
- **Two-layer library:** 37 researched profiles, plus a catalogue of 1,591 more
  visual styles known by name, retrieved progressively: search, then open only
  the hits.
- **Masters, not movements.** Nine masters (Klimt, Hokusai, Toulouse-Lautrec,
  Beardsley, af Klint, Mucha, Mondrian, Morris, and a Surrealist dreamscape at
  movement level), each
  with a sourced profile of the hand, composition, colour and lettering, its
  own page architecture, generated SVG artwork, a logo mark and a share
  banner, and rare Google Fonts chosen by measured popularity rank.
- **Dealt and browser-checked pages.** `deal.py` picks a master for the kind
  of client, away from recent deals; `compose.py` writes a single-file page;
  `browser_check.py` checks it in a real Chrome or Edge at four widths.
- **Painted heroes, art-directed.** BeHim draws in SVG, and an image model
  paints far better. So BeHim directs: `paint_brief.py` writes the prompt in the
  master's medium and light, with a calm area kept for the words. You paint it
  in your own image tool. `compose.py --art` then builds the page around the
  painting: words where it is calm, colours taken from it, buttons in its
  medium. `browser_check.py` measures the contrast on the real pixels.
- **From a prompt to a website, designed as a picture.** An image model
  can design the whole page at once, art and interface together, but it can't
  make it work. `mockup_brief.py` writes the prompt with the page's own short
  words, and `imagegen.py` gets the picture in the background from your free
  Cloudflare account (connect it once with `--setup cloudflare`, in your own
  terminal). Without Cloudflare, BeHim composes the page with its own drawn
  art. Your own image tool and paid APIs (only after you agree to pay) still
  work. `mockup.py` then rebuilds the picture as real HTML in your Chrome or Edge:
  it fits free fonts to the lettering, samples the colours, places everything
  in the picture's own grid with a phone layout, corrects each line against
  the picture by screenshot, and runs `browser_check.py`.
- **Three medium engines**, each with translation rules (DNA → medium decisions)
  and pre-delivery checklists.
- **Visual Critic** with seven passes, severities, three-round refinement and
  claims discipline.
- **Helper scripts** (standard library only):

| Script | What it does |
|---|---|
| `validate_dna.py` | Validate a Style DNA against the schema and semantic rules |
| `blend_styles.py` | Blend 2–5 styles with weights and constraints |
| `search_library.py` | Search the library by keywords, medium or relation; list catalogue leads and show where to start researching one |
| `profile_tool.py` | Save, list and export your own custom profiles |
| `contrast_check.py` | WCAG contrast ratios for colour pairs |
| `analyze_palette.py` | Measure an image's palette (PNG built in; JPEG/WebP with Pillow) |
| `compare_palette.py` | Find off-palette colours in HTML, CSS or SVG |
| `svg_check.py` | Lint an SVG or logo (unsafe content, missing title or viewBox, logo-readiness such as strokes, text and colour count) |
| `critic_scan.py` | Static scan of a web page for accessibility, generic and off-DNA patterns, and product claims the brief doesn't make |
| `report_check.py` | Lint an evaluation report for claims it can't back up |
| `deal.py` | Deal a web direction: a master (default) or a movement style, with palette, type and seed, away from recent deals |
| `paint_brief.py` | Write the painting brief for a master page: an image prompt with the master's medium, hand, light and palette, the brief's subject, and a calm zone for the words |
| `art_read.py` | Read a painting in your Chrome or Edge: the calm zone, the text colour and the shade it needs, the focal point, a palette with roles, and any blank strip at the edges |
| `compose.py` | Compose a single-file page from a content file and a deal or `--master`; `--art IMAGE` makes a painting the hero; `--brand DIR` writes a mark, logo and banner |
| `browser_check.py` | Check a page in your Chrome or Edge at 1440, 1024, 768 and 390: layout, overlapping text, contrast (on real pixels for text over pictures), targets, fonts, motion; saves screenshots |
| `mockup_brief.py` | Write the prompts that get a page designed as one picture: the page with its exact short words, a clean copy without the interface, and an optional phone painting |
| `imagegen.py` | Get those pictures: free from Cloudflare Workers AI once connected (`--setup cloudflare`, `--status`; BeHim stops at 9,000 of the 10,000 free daily neurons), `PROMPTS.md` for your own image tool, or the OpenAI or Gemini image API with your own key, only with `--yes-charge`; checks the pictures' sizes |
| `mockup.py` | Rebuild a mockup picture as a real page: paints the words out (or uses the clean copy), fits free Google Fonts, samples colours, calibrates every line against the picture by screenshot, and runs `browser_check.py` |
| `motifs.py` | Draw a movement style's generative SVG motifs from a seed |
| `validate_library.py`, `build_index.py` | Library checks (maintainers) |

## The Style Library

37 profiles. Each one is a machine-readable DNA (`.json`) plus human research
notes (`.md`) with context, the evidence behind each trait, what is
documented and what is interpreted, and the sources actually consulted.

| Kind | Profiles |
|---|---|
| Art movements (18) | Abstract Expressionism, Art Nouveau, Baroque, Bauhaus, Constructivism, Cubism, Dada, De Stijl, Expressionism, Futurism, Impressionism, Minimalism, Op Art, Pop Art, Renaissance, Rococo, Surrealism, Ukiyo-e |
| Graphic movements (6) | Art Deco, Arts and Crafts, Memphis Design, Postmodern Design, Psychedelic Art, Swiss / International Typographic Style |
| Digital styles (5) | Brutalist Web Design, Flat Design, Glassmorphism, Neobrutalism, Skeuomorphism |
| Techniques (5) | Biomorphism, Chiaroscuro, Collage, Grid Systems, Negative Space |
| Creators (3) | Alphonse Mucha, Piet Mondrian, William Morris |

Every profile has at least two sources that were really consulted, and every
profile passes the library validator. Where sources were thin, traits are left
out or marked low confidence instead of guessed. A human spot-check of the
library is still pending ([docs/LIBRARY_REVIEW.md](docs/LIBRARY_REVIEW.md)).
How to add profiles: [docs/STYLE_LIBRARY_GUIDE.md](docs/STYLE_LIBRARY_GUIDE.md).

### The Style Catalogue

Beyond the profiles, `catalogue.json` lists 1,591 more visual styles known by
name: art movements, styles, genres, techniques, lettering and calligraphy
styles, decorative traditions, Internet aesthetics, design languages and
architectural styles. Each entry has dates, places, related styles, a few
associated artists and links to Wikidata, Wikipedia and the Getty AAT. The
data comes from Wikidata (CC0).

**A catalogue entry is not research.** It has no Style DNA. Search lists
entries as "catalogue leads" after the profiles. Before BeHim uses one, it
reads sources and builds the DNA from them, and tells you the style has no
researched profile. Leads are also where new profiles come from: the five
newest profiles were researched from catalogue leads. How the catalogue is
built and filtered: [docs/STYLE_LIBRARY_GUIDE.md](docs/STYLE_LIBRARY_GUIDE.md#the-style-catalogue).

## Style DNA in one minute

A Style DNA records *what a style is*, trait by trait, with the evidence for
each one. This trait is copied from the Bauhaus profile
(`skills/behim/library/movements/bauhaus.json`):

```json
"primitives": {
  "value": ["rectangle", "circle", "line"],
  "evidence": {
    "kind": "documented",
    "method": "documented_source",
    "confidence": "medium",
    "source": "ref-wikipedia",
    "note": "source names rectangles and spheres; 'line' is BeHim's addition for bands of windows/rails"
  }
}
```

The note says plainly which part comes from the source and which part BeHim
added. That honesty is built into the format.

Values come from closed vocabularies, so DNAs can be validated, compared and
blended. Every trait says whether it was **documented**, **observed** or
**inferred**, and how confident that is. A DNA also carries its principles,
an `avoid` list and originality rules. Full specification:
[docs/STYLE_DNA_SPECIFICATION.md](docs/STYLE_DNA_SPECIFICATION.md).

## Installation

You need **Claude Code**. **Python 3.10 or newer** is recommended for the
helper scripts. Without Python, BeHim still works but does those steps by
reasoning, says so, and lowers its confidence.

| Method | Where it goes | Use it when |
|---|---|---|
| **A. Personal skill** | `~/.claude/skills/behim/` | You want BeHim in every project |
| **B. Project skill** | `your-project/.claude/skills/behim/` | One project, or sharing with a team through the repo |
| **C. Plugin** | Claude Code's plugin system, via this repo's marketplace | Easy updates, enable and disable |
| **D. ZIP download** | Same as A or B, without Git | No Git installed |

Quick start (Method A, PowerShell, from a copy of this repository):

```powershell
New-Item -ItemType Directory -Force "$HOME\.claude\skills" | Out-Null
Copy-Item -Recurse .\skills\behim "$HOME\.claude\skills\behim"
```

macOS / Linux:

```bash
mkdir -p ~/.claude/skills && cp -R skills/behim ~/.claude/skills/behim
```

As a plugin, in one step (Claude Code 2.1.275 or later), inside a Claude Code session:

```
/plugin install behim --marketplace Ahmed-ssam/BeHim
```

Step-by-step instructions for every method and platform, how to verify the
install, updating, uninstalling and troubleshooting:
**[docs/INSTALLATION.md](docs/INSTALLATION.md)**.

## Usage

Start a new Claude Code session and just ask. BeHim triggers on requests like
these, or call it directly with `/behim` (`/behim:behim` when installed as a
plugin):

- "My landing page looks generic. Why, and what direction would make it distinctive?"
- "Analyze these three screenshots and create a reusable Style DNA."
- "Blend Bauhaus and Art Nouveau, about 70/30, for a ceramics studio's posters."
- "Design a logo for a bike-repair co-op using Constructivist principles."
- "Write an art-direction brief for a picture book, inspired by Art Nouveau."
- "Review this page and tell me why it looks generic."

You don't need design vocabulary. BeHim explains each decision by what it
does ("big quiet margins so the headline feels confident"), in your language.

More: [docs/USAGE.md](docs/USAGE.md). Worked examples, all with fictional
clients: [examples/](examples/README.md).

## Configuration

BeHim needs no configuration. Optional settings:

| Setting | Default | Purpose |
|---|---|---|
| Custom profiles | `<project>/.behim/styles/` | Your own Style DNAs, kept outside the skill so updates never overwrite them |
| Personal profiles | `~/.behim/styles/`, or `$BEHIM_HOME/styles` when `BEHIM_HOME` is set | Profiles you want in every project |
| Pillow (optional) | not installed | JPEG and WebP palette analysis (`pip install Pillow`). PNG works without it |
| Image generation (optional) | none | The Art Direction engine produces a prompt pack and value studies when no image generator is connected |

Details: [docs/ADAPTERS.md](docs/ADAPTERS.md).



## Documentation

| Guide | Contents |
|---|---|
| [INSTALLATION](docs/INSTALLATION.md) | Methods A–D on Windows, macOS and Linux; verification; troubleshooting |
| [USAGE](docs/USAGE.md) | What to ask, what you get back, custom profiles |
| [ARCHITECTURE](docs/ARCHITECTURE.md) | How the skill is built and why |
| [STYLE_DNA_SPECIFICATION](docs/STYLE_DNA_SPECIFICATION.md) | The DNA format |
| [STYLE_LIBRARY_GUIDE](docs/STYLE_LIBRARY_GUIDE.md) | Library quality gate and research rules |
| [ENGINES](docs/ENGINES.md) | The three medium engines |
| [EVALUATION](docs/EVALUATION.md) | The Visual Critic, tests and evals |
| [BENCHMARK](docs/BENCHMARK.md) | Eval suite, context cost, A/B/C protocol |
| [BLIND_TEST](docs/BLIND_TEST.md) | Run the blind A/B/C comparison yourself |
| [ADAPTERS](docs/ADAPTERS.md) | Optional tools and what leaves your machine |
| [RIGHTS](docs/RIGHTS.md) | What the licence covers, and what it doesn't |
| [FAQ](docs/FAQ.md) | Common questions |
| [DECISIONS](DECISIONS.md) | Design decisions and their reasons |
| [RELEASE](docs/RELEASE.md) | The maintainer's release checklist |


