# Decision Log

Status values: **Proposed** (needs owner approval), **Assumed** (non-blocking default, reversible), **Accepted**, **Superseded**.

---

### D-001 · One repository = marketplace + plugin + skill
- **Date:** 2026-12-03 · **Status:** Accepted (architecture approved)
- **Decision:** Root `.claude-plugin/plugin.json` (name `behim`) and `.claude-plugin/marketplace.json` (plugins[0] `source: "./"`). The skill lives at `skills/behim/`.
- **Reason:**
  - The docs state a relative source of `"."`/`"./"` means the marketplace root itself.
  - One repo gives users four install routes: personal, project, plugin, ZIP.
- **Alternatives:**
  - Skill-only repo: no plugin route.
  - Separate marketplace repo: more upkeep for a solo maintainer.
- **Consequences:**
  - As a plugin, the command is `/behim:behim`. Installed directly, it is `/behim`.
  - The docs don't show `plugin.json` and `marketplace.json` sharing one `.claude-plugin/` folder, so `claude plugin validate` must confirm it before release.

### D-002 · Python is required for helper scripts (not installed on the dev machine)
- **Date:** 2026-12-03 · **Status:** Accepted — owner installing Python ≥ 3.10
- **Decision:** Keep Python ≥ 3.10, standard library only, as the spec requires. The owner installs Python.
- **Alternatives:**
  1. Node.js. It is installed, but the spec names Python, Node is less common among design users, and the script logic would be the same.
  2. No scripts. This loses deterministic validation, blending, and the tests.
- **Consequences:**
  - Phase 1 cannot run tests until Python is installed.
  - The skill still works without Python. SKILL.md tells the agent to do the steps by reasoning and to lower its confidence when it can't run a script.

### D-003 · Zero runtime dependencies; built-in schema validator
- **Date:** 2026-12-03 · **Status:** Assumed
- **Decision:** Scripts use only the stdlib. A small validator covers the JSON Schema 2020-12 subset our schemas use: type, enum, required, properties, additionalProperties, items, pattern, min/max, `$ref` within the file, oneOf. Pillow is an optional extra, used only by `analyze_palette.py` for JPEG/WebP; PNG decoding uses the stdlib.
- **Reason:** Users install a skill by copying a folder. A `pip install` step would break three of the four install methods.
- **Alternatives:** Require `jsonschema` + PyYAML. That is more complete but adds install friction.
- **Consequences:** In CI, a test cross-checks every fixture against the reference `jsonschema` package (a dev-only dependency), so the two validators can't drift apart.

### D-004 · Canonical profile format = JSON + Markdown pair; YAML is export-only
- **Date:** 2026-12-03 · **Status:** Assumed
- **Decision:**
  - `<id>.json` holds the validated DNA and metadata.
  - `<id>.md` holds the research prose, evidence, references and limitations.
  - YAML export is offered through an optional PyYAML dependency, or written by the agent.
- **Reason:** The stdlib can't parse YAML, and JSON keeps validation deterministic. Splitting the files lets the agent read the `.md` for nuance without parsing structure.
- **Consequences:** The spec's "YAML authoring" becomes "JSON authoring, YAML export". The owner may override this.

### D-005 · Qualitative confidence, numeric only when measured
- **Date:** 2026-12-03 · **Status:** Assumed
- **Decision:** `confidence` is one of `high`, `medium`, `low`, `unknown`, paired with a `method`. Numeric values appear only inside `measured` blocks produced by scripts.
- **Reason:** The spec says never to invent numeric confidence values.

### D-006 · Library seed size for v0.1: quality-gated, not a target count
- **Date:** 2026-12-03 · **Status:** Accepted (approved with architecture)
- **Decision:**
  - v0.1 ships roughly 30–40 fully researched profiles across all five categories.
  - Each one is checked against sources I actually open during the build (museum, university and encyclopedic pages).
  - The architecture and tooling support hundreds. Later releases add batches that pass the same gate.
- **Reason:** "Wide and deep" plus "never fabricate". A single session cannot honestly research 300 profiles.
- **Alternatives:** Ship 150+ profiles marked `uncertain`. Rejected because they would weaken trust in the whole library.

### D-007 · Living creators: principles-only profiles
- **Date:** 2026-12-03 · **Status:** Assumed
- **Decision:**
  - Profiles of living creators contain only documented facts and general, non-identifying principles. They have no execution recipe and no "make it look like X" path.
  - SKILL.md redirects "in the exact style of <living person>" toward the underlying movement or technique profiles.
  - v0.1 favors historical (deceased) creators.

### D-008 · Evals use the official `claude plugin eval` format
- **Date:** 2026-12-03 · **Status:** Assumed
- **Decision:**
  - Behavior evals are `evals/<case>/prompt.md` plus `graders/*.md`.
  - Triggering is checked with `tool_used: Skill`. Outputs are checked with regex and llm rubrics.
  - The with/without-plugin arms cover benchmark arms A vs C. Arm B (generic design instructions) runs through `append_system_prompt` on a separate case set.
- **Consequences:**
  - Running evals costs real model usage, so they are manual, not CI.
  - No benchmark results are published until they have been run.

### D-009 · License
- **Date:** 2026-12-03 · **Status:** Accepted — Apache-2.0
- **Options:**
  - **MIT:** shortest and most familiar. No explicit patent grant. Attribution is a copyright notice.
  - **Apache-2.0:** explicit patent grant and patent-retaliation clause. Requires NOTICE handling and marking of changes. Better for corporate adopters.
- **Recommendation:** **Apache-2.0** for the whole repository (code, instructions, original research text). It applies only to material the owner has the right to license. Third-party quotations and references are cited, not relicensed, and a `docs/RIGHTS.md` explains this split.

### D-010 · Commit attribution and sole-maintainer policy
- **Date:** 2026-12-03 · **Status:** Accepted (owner instruction)
- **Decision:**
  - All commits are authored by the owner's verified identity.
  - No `Co-Authored-By` trailers, including the AI-tool trailer this environment adds by default. The owner's explicit instruction takes precedence.
  - No bot commits. CI is read-only.
  - The README may state that AI tools were used during development.

### D-011 · Project location
- **Date:** 2026-12-03 · **Status:** Accepted — `Documents/BeHim` in the owner's home folder
- **Decision:** Move from this temporary session folder to a permanent folder the owner chooses, e.g. `Documents\BeHim`, before `git init`.

### D-012 · Future: retrieval upgrade trigger
- **Date:** 2026-12-03 · **Status:** Assumed
- **Decision:** Keep keyword/field search over `index.json`. Revisit embeddings only if the eval "retrieves the right profile" pass rate falls below 90%, or the library passes about 1,000 profiles.

### D-013 · The critic's evidence model
- **Date:** 2026-12-04 · **Status:** Assumed (Phase 5)
- **Decision:**
  - Every critic result names its method (`script`, `screenshot`, `dom`, `simulation`, `code review`, `inspection`, `not checked`). A claim may not be stronger than its method.
  - No numeric quality scores; findings carry a severity (B/M/m) instead.
  - Two deterministic helpers back this up: `critic_scan.py`, a static HTML/CSS scan, and `report_check.py`, a linter for report wording. Both are evidence, not verdicts.
- **Why:** an AI critic reviewing its own output is biased toward passing it. Methods make each claim checkable, and the linter catches overclaiming that a reviewer would otherwise have to spot by eye.

### D-014 · Blend coherence review notes
- **Date:** 2026-12-04 · **Status:** Assumed
- **Decision:** `blend_styles.py` flags decisions that are often incoherent (muddy middle, minority extreme, minority only, near tie) with a `review` note. `validate_dna.py` warns on unresolved notes, and `--strict` (the library gate) rejects them.
- **Why:** the Phase 3 website blend needed a manual fix for an orphan trait (biomorphism's very-high curvature at 30% weight). The script now finds that class of problem itself.

### D-015 · The repository root is the plugin root
- **Date:** 2026-12-04 · **Status:** Assumed (Phase 6; revisit in Phase 7)
- **Decision:** `.claude-plugin/marketplace.json` lists one plugin with `source: "./"`. The skill loads as `behim:behim`. The manifests name the owner only, with no email or URL, until the owner supplies them.
- **Why:** one folder to validate, evaluate and install, and the repository is small (about 1.1 MB in 265 files, without local-only files).
- **Trade-offs:** an install also copies `tests/`, `docs/`, `examples/` and `evals/`. During eval runs an agent could read the eval files, including the blind critic's answer key, so case 13 fails if its trace shows that. Alternative for Phase 7: move the plugin into a subfolder that holds only `skills/`.

### D-016 · Paid eval runs
- **Date:** 2026-12-04 · **Status:** Assumed
- **Decision:**
  - The owner starts eval runs, because each run uses their quota.
  - Always pass `--no-publish` (the default publishes the report to claude.ai) and `--max-cost-usd`.
  - The judge model differs from the agent model.
  - The owner answers the plugin-trust prompt; nobody passes `--trust-plugin` on their behalf.
  - Pilot with `--runs 1`, review every LLM grade by hand, then run the full suite.
  - Until a run happens, the docs say **not run**.
- **Why:** honesty about results, cost control, and keeping the owner's data local.
- **Owner decision (2026-12-04):** no paid runs. The evals stay unrun, and the docs say so. No result or benchmark claim may be made from them.

### D-017 · Measuring context cost
- **Date:** 2026-12-04 · **Status:** Assumed
- **Decision:** estimate tokens as characters ÷ 4 per workflow (`tools/context_cost.py`), cross-check with `claude plugin details`, and enforce budgets about 20% above the current measurement in `tests/unit/test_context_cost.py`.
- **Why:** it is deterministic and dependency-free, and accurate enough to spot growth. The two methods agree on the always-on cost (~164 vs ~166 tokens). It is labelled an estimate wherever it appears.

### D-018 · Git identity and repository setup
- **Date:** 2026-12-04 · **Status:** Accepted (owner-confirmed)
- **Decision:**
  - The commit author is `Ahmed-ssam`, with the account's GitHub noreply address (`…@users.noreply.github.com`). It is set in the repository-local config, not globally. The owner chose it before the first push, and the three local commits were rewritten to use it, so no personal email is in the public history.
  - The GitHub account is `Ahmed-ssam` and the repository is `BeHim`. The default branch is `main`.
  - Line endings are LF in the repository (`.gitattributes`).
  - CI is read-only: `contents: read`, no secrets, no pushes, `persist-credentials: false`.
- **Why:** the sole-maintainer policy (R-OWN-1, D-010). The email stays out of files, so it lives only in commit metadata, which the owner accepted as public when pushed.
- **Note:** the manifests' author field stays "Ahmed Elmasry Essam" (the project's credited name). Commits use the GitHub handle. Both refer to the same person, the owner.


### D-019 · A visual blind pilot before the full benchmark
- **Date:** 2026-12-04 · **Status:** Accepted (owner-confirmed: "Prove output first")
- **Decision:**
  - Prove output quality with a blinded visual pilot that the owner runs in their own Claude Code sessions: five visual briefs × conditions A, B and C × one run (BENCHMARK §6).
  - `tools/blind_test.py` prepares, blinds and scores. It calls no model or online service, so it costs nothing beyond the owner's plan usage.
  - BeHim loads only in the C folders, as a project skill. `prepare` refuses to run if BeHim is installed globally.
  - Every condition gets the same two fixed replies, so the owner can't steer one condition more than another.
- **Why:** the owner won't pay for API or eval runs (D-016), and the eval prompts include cases with no visual output. A pilot that someone can run and rate blind gives real evidence, without claiming more than one rater and fifteen outputs can show.
- **Trade-offs:** one run per condition, usually one rater, briefs written by BeHim's author, and static checks that are BeHim's own scripts. `results.md` states these caveats every time.

### D-020 · What counts as approval, and whose facts copy may state
- **Date:** 2026-12-04 · **Status:** Accepted (owner-confirmed: "Stop and fix BeHim")
- **Context:** in the first visual-pilot brief, BeHim built straight away when the brief said "deliver `index.html`". Its page also invented product facts ("No card needed", pricing "before your trial ends"). The plain-Claude page invented the first one too. The page from the generic-instructions condition (B) invented neither.
- **Decision:**
  - A request for a finished file is not approval of a direction. BeHim presents the direction and stops. It skips the stop only when the user says the direction is already approved, or explicitly asks not to be checked with first, and then it says so and states the direction before the work.
  - Rule 2 (evidence over invention) covers the client's facts: copy states only what the user gave. Anything else is left out or marked `[confirm: …]` on the page, and sample data is labelled as illustrative. The checklists treat a fact the brief doesn't give as blocking.
  - `critic_scan.py` flags common invented product claims (H04). With `--brief`, it skips claims the brief also makes.
- **Why:** the README promises a hard gate, and BeHim's honesty rules are only worth something if they hold for the copy as well as the research.
- **Trade-offs:** BeHim now asks one more question when a brief asks for a finished file, so it is slower for users who wanted a one-shot result. H04 matches phrases, so it can miss reworded claims and flag ones the brief makes in other words. The critic still reads the copy against the brief.
- **Not settled by this decision:** in the same brief, all three conditions produced the same design concept, so BeHim made no visible design difference there. These fixes don't change that. What BeHim should add beyond plain Claude is an open question.

### D-021 · A two-layer library: researched profiles plus a Wikidata catalogue
- **Date:** 2026-12-04 · **Status:** Accepted (owner asked for a "massive style library"; the two-layer plan was proposed earlier and chosen as "Bigger style library")
- **Context:** the library had 32 researched profiles. Writing hundreds more without research would produce guesses, which BeHim's own rules forbid. But BeHim also couldn't find or name most styles a user might mention.
- **Decision:**
  - Keep profiles as the only layer BeHim designs from, with the same quality gate.
  - Add `library/catalogue.json`: 1,591 visual styles known by name, built from Wikidata (CC0) by `tools/build_catalogue.py`, with dates, places, related styles, associated artists and links. No Style DNA.
  - `search_library.py` lists catalogue matches as "catalogue leads" after the profiles, and `--show` gives an entry's links as a start for research. SKILL.md says a lead is not evidence: BeHim reads sources and builds the DNA from them, or marks traits `expert_inference` / `low` without sources, and tells the user the style has no researched profile.
  - The selection rules (classes, notability floor, type filter, hand-checked exclusions) live in the tool. The committed file is a reviewed snapshot; refreshing it is a maintainer action.
  - The catalogue builder is the only code in the repository that uses the network. It is in `tools/`, not shipped with the skill; the skill's scripts still make no network requests.
  - New profiles are researched from catalogue leads in batches (batch 5: five profiles).
- **Why:** breadth without fabrication. BeHim can recognise and place about 1,600 styles and say honestly that most are unresearched, while the profiles stay small enough to research properly. Search reads the file, so the context cost doesn't grow with it.
- **Trade-offs:** the skill folder grows by about 0.5 MB. Wikidata's coverage is uneven: strong on art history, weak on digital design and typography. Entries were filtered, not reviewed one by one, so odd descriptions remain. The default endpoint is QLever's mirror, because the official query service was rate-limiting during the build. A bigger library doesn't address the open question in D-020: it widens what BeHim can name, not how different its designs look.

### D-022 · A dealt, generative, browser-checked web system
- **Date:** 2026-12-04 · **Status:** Accepted (owner: surpass taste-skill in web design, "engaging and original"; analysis in `docs/COMPETITIVE_ANALYSIS.md`)
- **Context:** the pilot showed BeHim's style knowledge didn't change what Claude built: the model already knows art history, and picks the same "tasteful" answer every time. taste-skill gets different pages by taking choices away from the model (random deals with history), handing it tested parts, and checking the result in a real browser through a `Stop` hook. It has one look and no style vocabulary.
- **Decision:**
  - **Deal, don't choose.** `deal.py` picks a style direction from the web-ready styles (filtered by the kind of client, away from the folder's recent deals), then a palette, a type pairing, a hero layout, section variants and a seed **from that style's web translation**. A style the user names is used as given.
  - **Web translations** live in `kit/styles/<id>.json`: palettes, system and web font stacks, shape tokens, layout tendencies and the motif grammar. Each links to its researched profile, and every colour and font in it is labelled BeHim interpretation.
  - **Generative motifs.** `motifs.py` draws each style's visual grammar as inline SVG from the page's seed (Bauhaus shapes on a grid, De Stijl subdivisions, Op Art stripe fields ...). No stock files, no network, original by construction.
  - **Composed, not hand-assembled.** `compose.py` renders a complete single-file page (inline CSS, SVG and script) from a content file and the deal. The agent writes the copy, composes, then refines.
  - **Checked in a real browser.** `browser_check.py` drives the system's Chrome or Edge over the DevTools protocol (standard library only, 127.0.0.1 only) at 1440, 1024, 768 and 390, and checks layout, text, contrast, targets, images, head tags, motion and style fidelity. `copy_lint.py` catches model copy tells. `gate.py` runs both plus `critic_scan.py --brief`, counts rounds and takes reasoned waivers, and a `Stop` hook in SKILL.md runs it before the agent finishes.
  - **Measured variety.** `diversity.py` scores how different a set of pages is.
  - `browser_check.py` is the first skill script that starts a process: the local browser, with a fixed argument list and no shell, and it connects only to 127.0.0.1. No script uses the internet.
- **Why:** the pilot proved knowledge alone doesn't change output; mechanics do. Dealing from researched styles gives variety with a concept, which taste-skill's palette-and-layout deal lacks.
- **Trade-offs:** a page starts from a fixed set of layouts and sections, so a hand-built page can still be more inventive. Web translations and motif grammars are BeHim's interpretation, not research. The browser check needs Chrome, Edge or Chromium installed. Until a fresh blind test shows a difference, BeHim makes no claim that its pages are better.
- **Built so far (2026-12-05):** `deal.py`, `kit/styles/`, `motifs.py`, `compose.py` and `browser_check.py`. Not built yet: `copy_lint.py`, `gate.py` and its `Stop` hook, and `diversity.py`. Since D-023, `browser_check.py` lets the browser load fonts from Google Fonts by default.

### D-023 · Masters, not movements
- **Date:** 2026-12-05 · **Status:** Accepted (owner: the movement pages "all share the exact same structure" and feel derivative; the work should feel as if the artist made it, with rare fonts, for websites, logos and banners)
- **Context:** D-022's movement styles changed colours, fonts and motifs, but every page kept the same skeleton: text on the left, a picture on the right, cards below. The owner's contact sheet of eight styles showed it at a glance.
- **Decision:**
  - A **master** is one artist (or one movement, when the artists have protected estates) with its own **page architecture**: what the hero is, what a section is, where the words live. Six to start: `gustav-klimt` (gilded), `katsushika-hokusai` (album), `henri-de-toulouse-lautrec` (poster), `aubrey-beardsley` (book), `hilma-af-klint` (temple) and `surrealist-dreamscape` (plain). Three more followed the same day: `alphonse-mucha` (panel), `piet-mondrian` (composition) and `william-morris` (tapestry).
  - Each master has a **sourced profile** (`kit/masters/<id>.md`) with every line marked [doc] or [interp] and the sources actually read; a machine file (`<id>.json`, schema `behim.master/1`); a CSS file; painters in `painters.py`; and an architecture in `masterpage.py`.
  - **Rare fonts by measurement.** Type pairs are chosen from the Google Fonts metadata (1,961 families) by popularity rank, about 700 to 1,600, each marked open source there. Masters link them from Google Fonts by default; `--fonts system` falls back to local stacks.
  - **Dalí and other protected estates** stay principle-only under `core/originality-policy.md`. `surrealist-dreamscape` works with documented, shared methods (juxtaposition, the double image, raking light and long shadows) and never with signature motifs.
  - `deal.py` deals a master by default. Movement styles remain available with `--movements` or `--style`.
  - `browser_check.py`'s collision test compares texts that share a transformed (tilted) box by their untransformed layout, so a tilted card no longer reports its own label and value as overlapping.
  - **Balanced grids.** Features and facts pick a column count (`grid_cols`) that leaves no card alone on the last row; a stranded card read as unfinished in every master. Klimt and Mondrian also stretch the last card to close a short row (`--last-span`), because an empty cell in their grid shows as a gold or black hole.
  - A second brief (a pottery studio) checked the architectures against content they weren't built on. It led to the balanced grids, a 70-character title cap in the content schema to match the browser check, and browser-check fixes: a retry on transient browser failures, full-page shots taken under reduced motion, and a palette probe that skips clip paths and masks.
- **Why:** structure is what makes a page read as generated. Changing the skeleton per artist, and drawing the artist's hand rather than a motif, is the only change that addresses the owner's complaint.
- **Trade-offs:** nine masters is still a small range, and each new one costs a profile, painters, an architecture and CSS. The fonts are an external request from the visitor's browser (and from the browser check), which some briefs rule out. Master pages are heavier (50 to 270 KB, from inline SVG). The profiles rest mostly on Wikipedia; museum pages that were tried returned 403, 404 or 429. There is still no blind test showing the pages are better.

### D-024 · Painted heroes: BeHim directs, the user paints
- **Date:** 2026-12-05 · **Status:** Accepted (owner: sent five AI-painted pages as "the level I would like to reach" and chose "You paint, BeHim directs" over local or paid generation)
- **Context:** the examples are image-model paintings with a page around them. Procedural SVG (`painters.py`) can't reach that finish. BeHim must stay free, local and stdlib-only, and the owner pays for no service.
- **Decision:**
  - `paint_brief.py` writes the prompt from the master's `paint` block (manner, medium, hand, light, composition, texture, avoid list), the brief's own subject, the palette, and a calm zone kept for the words (left, right, top, centre, or a panel laid over a full pattern). The user paints it in whatever image tool they already use. BeHim calls no image service.
  - **Names.** A prompt names an artist only when they died more than 100 years ago, so their work is out of copyright even under life-plus-100 terms: Klimt, Hokusai, Toulouse-Lautrec, Beardsley and Morris. Mucha, af Klint and Mondrian are described by method. The dreamscape's avoid list names the signature motifs of protected Surrealists without naming anyone. A guard refuses subjects that name protected or living artists, and prompts always exclude text, signatures, frames, copies of existing works and real likenesses.
  - `art_read.py` opens the painting in the system's Chrome or Edge (which decodes PNG, JPEG and WebP), takes a 160-pixel-wide grid, and works out in plain Python: the calmest zone (the master's, unless clearly busier), the text tone, and the shade that keeps text at 4.8:1 over all but the worst 3% of pixels there; the same for the menu strip (3%) and the card strip (1%, since a small pane can land on the one bright spot); the focal point; detail spots for thumbnails; a six-colour palette with roles; and blank strips at the edges.
  - `compose.py --art` copies the painting next to the page and makes it the hero: the words go in the calm zone over the solved shade (or on an opaque leaf for a panel), and panes with crops of the same painting open the sections. The palette nearest the painting is chosen, and the painting's colours join the dealt colours. Buttons, rules and panes take the painting's medium (`glaze`, `gold`, `print`, `line`, `flat`, `brush`). Phones show the picture first, cropped to its focal point, and the words under it on its deepest colour. The sections keep the master's own architecture, and the close shows a band of the same painting.
  - `browser_check.py` now measures text it can't judge from CSS (over pictures, gradients or paintings) on real pixels. It hides that text, captures its line boxes and compares every pixel behind them with the text colour: FAIL if the median falls short, WARN if the worst tenth does. This also covers text over the masters' own SVG artwork, which the probe used to skip.
- **Why:** the finish the owner wants comes from painting, which BeHim can't do and the owner already has a tool for. What BeHim can do reliably is the part image tools do badly: real text, layout, contrast that's measured rather than hoped for, and a page system around the picture.
- **Trade-offs:** the result depends on a painting BeHim doesn't control. A poor one (text in it, a busy calm zone, a letterbox bar) is caught and reported, not fixed. Reading the painting needs Chrome or Edge, as `browser_check.py` already does. The image adds weight to the page (often 1 to 3 MB unless the user exports a WebP). Only stand-in paintings rendered from BeHim's own SVG have been tested so far, not real image-model output.

### D-025 · Pages designed as a picture: the image model designs, BeHim rebuilds
- **Date:** 2026-12-05 · **Status:** Accepted (owner: after BeHim rebuilt a page mockup they had made in ChatGPT, "quite satisfied with the process of converting an image into a website"; asked for a prompt → picture → site pipeline and chose "Add an API option too")
- **Context:** in D-024 the image model paints only the art, and BeHim builds the page around it. The owner's test went the other way: the image model designed the whole page, interface included, and BeHim rebuilt it by hand within 2 px at 1536×1024, with `browser_check.py` passing at every width. When one model designs the art and the interface together, they agree. The work is to make that rebuild repeatable, and to get the pictures from the user's request.
- **Decision:**
  - **Prompts.** `mockup_brief.py` writes up to three prompts for one chat: the page (art and interface, 1536×1024, with the page's exact words in quotes), a clean copy (the same picture with the interface removed) and an optional phone painting. The words come from the content file and are kept short (headline ≤48 characters, the line under it ≤90, labels ≤22), because image models misspell long text. The look comes from a master's painting block or the user's own words. `kit/mockup-rules.json` adds BeHim's rules, then the owner's, so the owner's win. Protected and living artists are never named.
  - **Pictures.** `imagegen.py` writes `PROMPTS.md` for the user's own image tool by default (free). Optionally it calls the OpenAI or Gemini image API with the user's own key, read from the environment only. A paid call runs only with `--yes-charge`, which the agent passes only after the user agrees to the cost; `--dry-run` shows the requests and sends nothing. This amends D-024's "BeHim calls no image service": it still doesn't by default, and never without the user's yes.
  - **Layout.** The agent looks at the mockup and writes `layout.json`: what each piece of the interface is, its box, and its real words, from the content, never read off the picture. `mockup.py find` proposes boxes from the difference between the mockup and its clean copy.
  - **Rebuild.** `mockup.py build` works in headless Chrome or Edge.
    - The art: the clean copy if it matches the mockup outside the interface, else the interface painted out of the mockup (push-pull fill, the painting's texture mirrored under cards).
    - The fonts: about a hundred free Google Fonts fitted to every line by size and spacing; per font group, the family whose letters overlap the mockup's best.
    - The colours are sampled, and words over the art are lightened or darkened until they read.
    - The page: HTML and CSS placed in the picture's own grid, with a reflowed phone layout.
    - Calibration: renders of the words alone, each line in its own hue on black, so every line is measured with nothing in the way; the best round is kept.
    - Then `browser_check.py`, screenshots, a side-by-side board and a report.
    - Sections come from the content. A link with nothing behind it gets a visibly marked placeholder, never invented copy.
- **Why:** image models are good at the look and bad at text, links, structure, contrast and responsiveness. BeHim does the part they do badly, and measures it.
- **Trade-offs:** the build needs Chrome or Edge, and Google Fonts reachable; the font fit takes minutes the first time (it is cached). The font is the nearest free family, not the model's own, which doesn't exist. The API adapters follow the providers' documentation as read on 2026-12-05 and are tested against recorded answers only, not the live services, which cost money. One run makes one landing page.
- **Tested:** on 2026-12-05, on two pages.
  - The owner's own test mockup (made in ChatGPT, kept local), with no clean copy, so the words were painted out. Every line came within 3 px of the mockup at 1536×1024, and `browser_check.py` passed at 1536, 1366, 1024, 768 and 390 wide, with one warning: the darkest tenth behind the short line on phones. The serif choice matched the hand rebuild's (Castoro); the sans and the script differed from it, and the type renders slightly heavier than the mockup's.
  - A synthetic mockup drawn in the browser with known fonts (an opt-in test). Both families were recovered exactly, every line came within 4 px, and the check passed.
  - No other image-model output has been tried yet, and no live API call has been made.

### D-026 · From a prompt to a site: no approval stop, pictures from the user's free Cloudflare account
- **Date:** 2026-12-06 · **Status:** Accepted (owner: "i just want the user to add prompts", then "Yes, build it")
- **Context:** in D-025 the user had to make the pictures in their own tool or pay for an API, and BeHim stopped for approval before building (D-020). The owner rejected both: the point is that a user types a prompt and gets a site. Free image APIs were checked on 2026-12-06. Gemini's and Hugging Face's free tiers no longer cover image generation. Cloudflare Workers AI's free plan gives 10,000 neurons a day and hosts FLUX.2 [klein] 4B, which its pricing page puts at about 156 neurons for a 1536×1024 picture. Pollinations has a keyless tier.
- **Decision:**
  - **No approval stop.** BeHim decides the direction, builds straight away, and states the direction with the result; the user steers with their next prompt. It stops first only when the user asks to see the direction. Client facts the prompt doesn't give are still never invented: they are left out or marked `[confirm: …]`. This replaces the approval half of D-020; its facts half stands. Asking first still applies to dependencies, money, sending the user's own files, destructive operations and publishing.
  - **Free pictures from Cloudflare.** `imagegen.py --provider cloudflare` gets the mockup from the user's own Workers AI account (default FLUX.2 [klein] 4B; `phoenix-1.0` optional). The user connects it once with `--setup cloudflare` in their own terminal: a hidden prompt for the token, refused without a terminal, so the token never passes through Claude; the connection is saved in the home folder, never in a project. BeHim keeps its own daily count and stops at 9,000 neurons, so even a paid Workers plan isn't charged by BeHim's use. Only the mockup is made (Cloudflare documents no reliable edit), from a short version of the prompt that `mockup_brief.py` now writes, because these models read long prompts badly.
  - **Without Cloudflare,** the agent composes the page with the master's drawn art (`compose.py`) and says once that connecting Cloudflare gives painted pages. `imagegen.py --status` tells it which route to take.
  - **Pollinations left out.** Three keyless test pictures on 2026-12-06 (two page mockups and one hero painting, from a fictional fixture brief) ignored the page layout, the headline and the style, read only the start of the prompt, and every one carries a Pollinations logo in the corner.
  - **Privacy.** The page picture's prompt (the page's short public words and the look) goes to the user's connected Cloudflare account without asking; connecting it is the consent. The user's own files still never leave without a yes.
- **Why:** the owner's bar is a prompt in and a site out. A free, connected-once provider is the only way to get pictures without the user doing the work or paying.
- **Trade-offs:** connecting Cloudflare is one manual step (about three minutes) that BeHim can't do for the user. Cloudflare's page for FLUX.2 lists no form fields, so the request (prompt, width, height, seed as multipart fields) follows the model's general documentation and is first checked by setup's test picture. No FLUX.2 page mockup has been seen yet, so whether a free model designs pages well enough for `mockup.py` is unknown. Building without a stop means a wrong guess costs a rebuild rather than a question.
- **Tested:** `imagegen.py`'s Cloudflare adapter, setup and daily limit against recorded answers (unit tests). The Pollinations results above were live.
  - **Live, 2026-12-06:** the owner ran `--setup cloudflare` (a Workers AI template token can't list accounts, so setup asked for the account ID). Its test picture worked, which confirms the FLUX.2 form fields. Five page pictures from the Plinth fixture brief (about 156 free neurons each) were real landing-page designs with the art the prompt asked for, but every one had misspelled or stray words, and the layout varied between seeds. One was rebuilt with `mockup.py`: the page passed `browser_check.py` at five widths, with its largest remaining offset 12 px from the picture. That run led to `erase` in the layout, a readable range for letter spacing, one size for the menu, and a short prompt that names each headline line. The picture also showed two titled cards instead of three and three menu links instead of four. On the owner's "Yes, add them", a link or card title with no box is now placed like its siblings. The rebuilt page has all four links and three cards; every line from the picture lands within 6 px, and five placed lines aren't measured against it. On the owner's "Yes, close it", the gap an erased line left in the headline is closed: the lines above it move down to the picture's own line spacing. Closing it showed a phone flaw: the picture's painted menu bar showed as a band at the top of the phone art, and the headline ran into it. The build now detects a painted bar and starts the phone words below it. The final page passes `browser_check.py` with no failures or warnings.

### D-027 · FLUX 3 Image Klein: adopted as a paid option through Cloudflare, free FLUX.2 [klein] stays the default
- **Date:** 2026-12-06 · **Status:** Accepted (owner: "Adopt this model, then.", then "Keep free default")
- **Context:** Black Forest Labs' newer FLUX 3 Image Klein (5.6B parameters, open weights, layout control with bounding boxes) appeared after D-026. Checked on 2026-12-06: Cloudflare's Workers AI list (its own `@cf/` models, paid for from the free neurons) doesn't have it, but Cloudflare's wider model catalogue does, as a "Third-party" model served by Black Forest Labs. Third-party models are billed only through Unified Billing: prepaid AI Gateway credits on a card, with a 5% fee on credits bought. The free 10,000 neurons don't cover them. Black Forest Labs' own API is paid as well. The open weights need at least an RTX 3090 and a 9B prompt upsampler (BFL's docs).
- **Decision:**
  - `imagegen.py --provider cloudflare --model flux-3-image-klein` uses the same connection (`--setup cloudflare`, same token) and the AI Gateway envelope (`POST /accounts/{id}/ai/run` with `model` and `input`: prompt, aspect ratio, resolution, seed, as in the model page's schema).
  - It is marked paid: it runs only with `--yes-charge`, after the user agrees. The estimate is from the model page's price ($0.009 for the first output megapixel, $0.001667 for each further one; about $0.011 at the default `1.5k`). Free neurons aren't counted for it.
  - The answer is a link to the picture. BeHim fetches it over HTTPS only, without the token, up to 40 MB, and keeps it only if it is a PNG, JPEG or WebP. The link is left out of messages.
  - Setup's test picture always uses the free model. `--status` says when the chosen model (`BEHIM_CLOUDFLARE_IMAGE_MODEL`) is paid, so the agent asks first.
  - FLUX.2 [klein] 4B stays the default (the owner's choice), because D-026's bar is a free generator and the owner pays nothing.
- **Why:** the owner asked for the newer model. Making it the default would put a card and credits in front of every user's first page.
- **Trade-offs:** only new pictures are made with it. Its edit mode takes reference pictures as links, and BeHim doesn't upload the user's pictures anywhere to make links. Its layout boxes could pin the menu bar, headline and cards in place, but that isn't used yet. The free `@cf/` FLUX.2 [klein] 9B (about 1,455 neurons a picture, so about 6 a day within 9,000) was not added.
- **Tested:** against recorded answers only: the envelope, both answer shapes on the model page, base64, failures, the refusal without `--yes-charge`, the status and setup's free test picture. No live call: it would cost money, and this project never runs a paid generation.

### D-028 · Web and UI only
- **Date:** 2026-12-06 · **Status:** Accepted (owner: "i just want our tool to focus only on web designs and ui/ux"; the cut plan approved with "Yes, cut it")
- **Context:** BeHim had three engines: Digital Experience (web and UI), Brand & Graphic (identity, logos, posters, editorial, packaging, print) and Art Direction (illustration direction, moodboards, concepts). Since D-022 to D-027, nearly all the work has gone into web pages: masters, painted heroes, pages designed as a picture and the prompt-to-site flow. The owner felt the project had sprawled and wanted one clear product.
- **Decision:**
  - BeHim does web design and UI/UX only: websites, landing pages, web apps, dashboards, design systems and web animation, plus the header logo, favicon and share image a site needs.
  - Removed: the brand-graphic and art-direction engines, `references/print-production.md`, the branding and illustration examples, and evals 10 (brand logo) and 11 (art-direction moodboard). They stay in git history.
  - Brand identity, print, posters, packaging, illustration and art direction are out of scope. BeHim says so and offers the web part.
  - Evals 02, 05 and 08 now ask about a website instead of posters. The blind pilot's poster and logo briefs are now web pages.
  - Kept: the library (its profiles still rate each style for brand, graphic, print and illustration, as facts about the style; the skill documents only `--medium web`), the masters and their hero layouts named after the art ("poster", "album", "print"), `svg_check.py --logo` for site logos, and the report linter's rule against an unchecked "print-ready" claim.
  - The name and tagline ("Universal Style Intelligence Engine") are unchanged for now.
- **Why:** one product that does one thing well is easier to explain, test and trust. The strongest work so far is all web.
- **Trade-offs:** users who want a logo system, a poster or an illustration brief are turned away. "Universal" in the tagline now overstates the scope.
