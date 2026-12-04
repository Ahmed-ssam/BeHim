<h1 align="center"><img src="assets/banner.svg" alt="BeHim! Universal Style Intelligence Engine. Understand the Style. Master Its Language. Create Something Original." width="100%"></h1>

<div align="center">

![Claude Code](https://img.shields.io/badge/Claude%20Code-skill%20%2B%20plugin-FE7B11?style=flat-square&labelColor=050512)
![Version](https://img.shields.io/badge/version-0.1.0%20experimental-A452FB?style=flat-square&labelColor=050512)
![Python](https://img.shields.io/badge/Python-3.10%2B%2C%20stdlib%20only-FEF3E4?style=flat-square&labelColor=050512)
![Library](https://img.shields.io/badge/library-32%20styles-FE7B11?style=flat-square&labelColor=050512)
![License](https://img.shields.io/badge/license-Apache--2.0-A452FB?style=flat-square&labelColor=050512)
[![validate](https://github.com/Ahmed-ssam/BeHim/actions/workflows/validate.yml/badge.svg)](https://github.com/Ahmed-ssam/BeHim/actions/workflows/validate.yml)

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
> and Windows with Python 3.10 and 3.13. Its behaviour evals are written but
> have not been run. See [Limitations](#limitations).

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
<img src="assets/pipeline.svg" alt="Nine stages: 1 Understand, 2 Investigate, 3 Select, 4 Style DNA, 5 Approval (a hard gate: you decide), 6 Execute, 7 Critique, 8 Refine (loops back to Critique, up to 3 rounds), 9 Deliver." width="100%">
</div>

1. **Understand** the medium, the audience and what's missing.
2. **Investigate** your references, and search the curated library.
3. **Select** a curated style, your references, a custom profile, or a weighted blend.
4. **Create the Style DNA** and validate it with a script.
5. **Approval.** You see the direction in plain language (key principles, palette,
   type, what it will avoid, open uncertainties) and approve, change or re-weight it.
   No major creative work happens before this.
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
│   ├── library/             32 researched style profiles (.json DNA + .md research) and index.json
│   ├── references/          colour, hierarchy, typography, accessibility, motion, print
│   ├── schemas/             JSON Schemas for Style DNA, profiles and blend requests
│   ├── scripts/             stdlib-only Python tools
│   └── templates/           evaluation report, custom profile
├── evals/                   behaviour eval cases for `claude plugin eval`
├── examples/                real worked examples, one per engine, plus the critic's test page
├── tests/                   unit, schema and integration tests
├── tools/                   maintainer tools (library generators, context-cost estimate, README artwork, blind-test kit)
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
- **Curated library** of 32 researched profiles, retrieved progressively: search
  the index, open only the hits.
- **Three medium engines**, each with translation rules (DNA → medium decisions)
  and pre-delivery checklists.
- **Visual Critic** with seven passes, severities, three-round refinement and
  claims discipline.
- **Deterministic helper scripts** (standard library only):

| Script | What it does |
|---|---|
| `validate_dna.py` | Validate a Style DNA against the schema and semantic rules |
| `blend_styles.py` | Blend 2–5 styles with weights and constraints |
| `search_library.py` | Search the library by keywords, medium or relation |
| `profile_tool.py` | Save, list and export your own custom profiles |
| `contrast_check.py` | WCAG contrast ratios for colour pairs |
| `analyze_palette.py` | Measure an image's palette (PNG built in; JPEG/WebP with Pillow) |
| `compare_palette.py` | Find off-palette colours in HTML, CSS or SVG |
| `svg_check.py` | Lint an SVG or logo (unsafe content, missing title or viewBox, logo-readiness such as strokes, text and colour count) |
| `critic_scan.py` | Static scan of a web page for accessibility, generic and off-DNA patterns |
| `report_check.py` | Lint an evaluation report for claims it can't back up |
| `validate_library.py`, `build_index.py` | Library checks (maintainers) |

## The Style Library

32 profiles. Each one is a machine-readable DNA (`.json`) plus human research
notes (`.md`) with context, the evidence behind each trait, what is
documented and what is interpreted, and the sources actually consulted.

| Kind | Profiles |
|---|---|
| Art movements (15) | Abstract Expressionism, Art Nouveau, Baroque, Bauhaus, Constructivism, Cubism, De Stijl, Expressionism, Futurism, Impressionism, Minimalism, Pop Art, Renaissance, Rococo, Surrealism |
| Graphic movements (4) | Art Deco, Memphis Design, Postmodern Design, Swiss / International Typographic Style |
| Digital styles (5) | Brutalist Web Design, Flat Design, Glassmorphism, Neobrutalism, Skeuomorphism |
| Techniques (5) | Biomorphism, Chiaroscuro, Collage, Grid Systems, Negative Space |
| Creators (3) | Alphonse Mucha, Piet Mondrian, William Morris |

Every profile has at least two sources that were really consulted, and every
profile passes the library validator. Where sources were thin, traits are left
out or marked low confidence instead of guessed. A human spot-check of the
library is still pending ([docs/LIBRARY_REVIEW.md](docs/LIBRARY_REVIEW.md)).
How to add profiles: [docs/STYLE_LIBRARY_GUIDE.md](docs/STYLE_LIBRARY_GUIDE.md).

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

## Limitations

Honest about what isn't done or proven:

- **Experimental (0.1.0).** The formats may change before 1.0.
- **Hand-tested on one machine.** Windows 11 with Python 3.15. The automated
  tests pass on GitHub Actions on Linux, macOS and Windows with Python 3.10 and
  3.13, but nobody has installed and used BeHim by hand on macOS or Linux yet.
- **Behaviour evals not run.** Fourteen eval cases exist, but running them uses
  paid model usage, and they haven't been run. **No claim is made that BeHim
  beats Claude without it** ([docs/BENCHMARK.md](docs/BENCHMARK.md)). A
  blind-test kit you can run on your own plan is ready
  ([docs/BLIND_TEST.md](docs/BLIND_TEST.md)); it hasn't been run yet.
- **The library is small (32 profiles)** and its sources are mostly
  encyclopaedic and museum texts. A human spot-check is pending.
- **No image generation built in.** BeHim does analysis, direction, code and
  SVG itself. Raster images need a generator you connect.
- **Visual checks need tools.** Without a browser or screenshot tool, BeHim
  can only review code, and it says so.
- **JPEG and WebP analysis** needs Pillow, which hasn't been tested here.
- **Not legal advice.** "No resemblance found" is never a trademark or copyright clearance.

## Privacy and security

- No telemetry, no network access in the scripts, no credentials stored.
- Your references and profiles stay local. BeHim asks before sending anything
  to an external service.
- Scripts use only the Python standard library: no `eval`, no shell calls,
  JSON only.

Report a vulnerability: [SECURITY.md](SECURITY.md). Rights and licences of the
library content: [docs/RIGHTS.md](docs/RIGHTS.md).

## Roadmap

| Phase | Status |
|---|---|
| 0–5: requirements, core, library, engines, execution, critic | ✅ done |
| 6: tests and optimisation | ✅ done (behaviour evals not run, by the maintainer's choice) |
| 7: documentation and packaging | ✅ done (install methods tested on Windows) |
| 8: GitHub preparation | ✅ done |
| 9: public release `v0.1.0` (experimental) | ✅ released 2026-12-04 (install from GitHub tested on Windows) |

Full plan: [docs/IMPLEMENTATION_ROADMAP.md](docs/IMPLEMENTATION_ROADMAP.md).
Changes: [CHANGELOG.md](CHANGELOG.md).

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

## License

[Apache License 2.0](LICENSE). See also [NOTICE](NOTICE). The licence covers
BeHim's own code, instructions and original research notes, not the
third-party works those notes describe ([docs/RIGHTS.md](docs/RIGHTS.md)).

## Maintainer

**Created and maintained by Ahmed Elmasry Essam** ([Ahmed-ssam](https://github.com/Ahmed-ssam) on GitHub).

BeHim is a sole-maintainer project. Bug reports and suggestions are welcome
as issues. Pull requests are not merged under the current policy
([docs/CONTRIBUTING.md](docs/CONTRIBUTING.md)).

AI tools (Claude Code) were used as development tools while building BeHim.
They are not contributors.

The logo (`assets/logo.webp`) is BeHim's visual identity. The rest of the README
artwork is drawn in code by `tools/make_readme_art.py`, in the logo's colours,
and uses your system's fonts. The badges come from shields.io.
