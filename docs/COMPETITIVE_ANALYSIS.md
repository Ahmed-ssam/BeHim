# Competitive analysis: taste-skill

> Studied 2026-12-04, at commit `952435f` (2026-11-26) of
> [Leonxlnx/taste-skill](https://github.com/Leonxlnx/taste-skill), version 2.5.1, MIT licence.
> Method: the repository's files read over HTTPS (its file tree, `SKILL.md`, the layout, copy, gate,
> sections, moments and photos references, the palette and type libraries, the hero list, a moment
> definition, `system.css`, the header and check list of `consistency.mjs`, the deal code in
> `start.mjs`, and the changelog). Nothing was installed or run. No code, copy or asset of
> taste-skill is used in BeHim; this document paraphrases.

## 1. Why we looked

BeHim's first visual pilot (2026-12-04) built the same landing page three ways: plain Claude,
Claude with generic design instructions, and Claude with BeHim 0.1.0. All three arrived at the
same concept and nearly the same palette. BeHim made no visible difference. taste-skill is the
most-starred design skill for coding agents (about 126k stars), so we asked what it adds to a
model's raw output, and how.

## 2. What it is, in numbers

| Part | What it holds |
|---|---|
| `SKILL.md` | 31 KB: nine house rules, a routing table by kind of business, a seven-step run, a checklist tied to check ids |
| `references/` | 23 guides, about 450 KB (layout, sections, copy, motion, photos, effects, gate ...). Five must be read in full before the first page |
| `library/` | 64 palettes (each tagged with trades and the studied sites it came from), 39 type pairings (each weighted by kind of page) |
| `assets/` | about 1,600 files: one CSS system, 11 tested hero layouts, ~120 UI fragments, 18 scroll and pointer "moments", 56 effect files, scenes, objects, ~930 real icon files, bundled licensed photographs |
| `scripts/` | Node scripts: a deal tool, a 1 MB browser checker (`consistency.mjs`, about 100 checks), a layout checker with stress tests, a copy linter, screenshots, performance, photos, icons, and the finish gate |
| Hook | A `Stop` hook in the skill's front matter runs the gate whenever the agent tries to finish |

Requirements: Node 22+ and Chrome, Edge or Chromium.

## 3. What it adds to raw model output, and how

### 3.1 It takes decisions away from the model ("deal, never choose")

A model asked for "a distinctive design" picks the same answer every time: its own idea of good
taste. taste-skill's central move is to stop the model choosing. Scripts pick at random, and
keep a history so the next build in the same folder (or, opt-in, across folders) gets something
else:

- the hero layout (11, filtered by what the page has: photographs, product UI, video);
- the palette (three dealt, made for the trade; the builder must take the first);
- the type pairing (weighted by kind of page);
- the nav, footer, closing section, section rhythm, button shape and logo mark (one-line random
  picks from lists per kind);
- one or two "moments" (scroll or pointer set pieces);
- on tech pages, a shader effect and a CSS ground.

**This is the main reason its pages differ from each other.** Variety comes from external
randomness plus history, not from the model.

### 3.2 It gives the model tested parts instead of a blank file

The model doesn't write a page from scratch. It copies `starter.html`, one hero from a tested
set, UI fragments, a motion layer and moments, then rewrites every word and picture for the
client. Each part already passes the checker at the gate's widths (`tests/kit-clean.mjs`). The
quality floor (hover states, entrance animation, focus rings, reduced motion, forms) comes with
the parts, so the model can't forget it.

### 3.3 It turns taste into measured rules

The layout rules come from a study of 327 sites at 1440x900 and 390x844: the hero alone on the
first screen, every section exactly one or two screens tall, equal left and right edges, one
heading per section, fixed padding tokens. Palettes record the studied sites they were drawn
from. The result reads as "professional company site" because the measurements of such sites are
enforced.

### 3.4 It routes everything by the kind of business

Every page declares one of six kinds (software, gaming, tech, product, service, place). The kind
decides the page plan, which assets are allowed (shader effects only on tech; photographs lead on
places), the palettes and the moments.

### 3.5 It has a copy layer

A fact sheet from the brief, a "voice card", a register, a budget per rhetorical device, and
`copy-lint.mjs`, which counts the tells of model copy in about 30 ms: the old ones (stock phrases,
banned words, residue such as "Certainly!") and the newer ones (two-fragment headings, contrast
frames, negation runs, virtue words, invented specifics, neat proof figures, a default cast of
names, perfectly even paragraphs). Device overuse fails the gate.

### 3.6 It checks the page in a real browser, and the agent can't skip it

`consistency.mjs` opens the page in headless Chrome at several widths and walks every screen:
layout (off-grid, stagger, edges, holes), containment (spill, off-viewport, cards cut by the
fold), text (cut text, contrast, heading scale), nav, buttons (one style, verb-and-object labels),
motion (scroll-linked effects, loops without pause, WebGL budget), visuals (empty frames,
upscaled photos), copy, wiring (links, forms actually sending), leftovers (placeholders, captions),
contacts, keyboard and head tags. `gate.mjs` runs the checks, counts rounds (three by default),
accepts reasoned waivers, flags pages that try to detect the checker, and flags edited kit files.
**Because the gate is a `Stop` hook, an agent that forgets the checklist is stopped anyway.**
The changelog says the instruction-only version was "easy for agents to skim past" and the same
tells kept appearing; moving rules into scripts fixed that.

### 3.7 It brings real material

Licensed photographs (bundled, plus a Wikimedia Commons search for stand-ins), real full-colour
brand icons, and live product UI built as HTML. "Show the real thing on every screen" is a house
rule.

### 3.8 It stays honest about facts

No invented reviews, quotes, customers or figures; assumed facts (a cafe's hours) are marked;
stand-in photographs are listed in the report; contact details are reduced to safe forms.

## 4. Where it is weak

1. **One look.** The bar is "a professional company site" in the figma.com / x.ai mould. Pages
   vary in palette, fonts and hero, but share one structure and one rhythm (one section per
   screen, everywhere). It can't build in the language of a real style: there is no Swiss,
   Bauhaus, Memphis or Ukiyo-e, only rules such as "never violet" and "no tilt".
2. **Randomness without a concept.** A palette is dealt by trade, a hero by what the page has,
   fonts by kind. Nothing ties the dealt parts to one idea, so coherence depends on the parts
   being neutral.
3. **Heavy.** About 25k tokens of required reading before the first page, plus a 31 KB skill
   file. It needs Node 22.
4. **Stock material.** Without the client's photographs, pages lean on stand-in photographs and
   effects from a fixed library; two builds can share frames (it added a cross-folder history to
   reduce this).
5. **Web only.** No brand or art-direction work.
6. **No published evidence.** The README makes no measured claim that its pages beat raw output.

## 5. What BeHim takes, and what it does better

| taste-skill mechanism | BeHim's version | Better because |
|---|---|---|
| Random deal with history | `deal.py` deals a **style direction** first (from the researched library, filtered by the brief's kind), then a palette, type, hero layout and section variants **from that style's web translation** | Variety with a concept: every dealt part belongs to one documented visual language |
| Fixed asset library | **Generative, seeded motifs**: each style has a grammar (Bauhaus shapes on a grid, Memphis squiggles, Op Art stripe fields, Art Deco sunbursts ...) drawn as inline SVG from the page's seed | Original by construction (never a stock file), different on every page, no network, no licences |
| Tested parts | A small kit (`kit/`): one CSS system driven by style tokens, hero layouts and section patterns, each checked at four widths by the same browser check the pages use | Same quality floor, far smaller |
| Hand-written page from parts | `compose.py` renders a complete single-file page from a content file and the deal; the agent then refines it | The structure is right on the first run; effort goes to copy and art direction. Works for "single file, no external assets" briefs |
| Copy linter | `copy_lint.py`, BeHim's own list of model tells (old and new) plus the existing invented-facts rule H04 | Combined with BeHim's evidence rules |
| Browser checker + gate + Stop hook | `browser_check.py` (system Chrome or Edge over the DevTools protocol, Python standard library only), `gate.py` with rounds, waivers and anti-gaming, run by a `Stop` hook | No Node, no dependencies; adds **style fidelity** checks (colours off the dealt palette, fonts outside the dealt pairing) |
| — | `diversity.py`: measures how different a set of pages is (palette, fonts, layout, screenshots) | Turns "they all look the same" into a number we can test against |

What BeHim deliberately does **not** copy: the one-section-per-screen rule everywhere (it fits
some styles, not all), the ban on tilt and colour families (a style decides those), and the
dependence on stock photographs.

## 6. How we will know

The claim to beat is visible, not rhetorical. BeHim makes no claim until these hold:

1. **Diversity.** Pages built for the same brief by BeHim differ measurably more than the
   pilot's three converged pages (`diversity.py`).
2. **Fidelity.** Each page carries its dealt style (browser check: palette and fonts within the
   deal; a person can name the style).
3. **Quality floor.** Every page passes the gate at 1440, 1024, 768 and 390.
4. **A fresh blind test** with plain, lazy briefs, run by a person, against plain Claude.

Results are recorded in `docs/WEB_SYSTEM_RESULTS.md`, whatever they show.
