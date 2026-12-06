# Changelog

All notable changes to BeHim are recorded here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and versions follow
[Semantic Versioning](https://semver.org/). Until 1.0, any `0.x` release may
change formats.

## [Unreleased]

### Added
- **From a prompt to a site** (D-026): the user only types prompts.
  - `imagegen.py --provider cloudflare` gets the page picture in the
    background from the user's own free Cloudflare Workers AI account
    (FLUX.2 [klein] 4B by default, about 156 of the 10,000 free daily neurons
    per picture). BeHim keeps its own daily count and stops at 9,000.
  - `imagegen.py --setup cloudflare` connects it once, run by the user in
    their own terminal: the token is asked for with a hidden prompt, checked,
    tested with one tiny picture and saved in the home folder, never in a
    project. `--status` says whether it's connected and how much is left.
  - `mockup_brief.py` also writes a short version of the page prompt, with
    the same words, for free models that read long prompts badly.
  - Without Cloudflare, BeHim composes the page with the master's drawn art.
  - `--model flux-3-image-klein` (D-027) asks for Black Forest Labs' newer
    FLUX 3 Image Klein through the same Cloudflare connection. It is paid
    from the account's AI Gateway credits (about $0.011 a page picture), so
    it runs only with `--yes-charge`; the free FLUX.2 [klein] stays the
    default. Its picture link is fetched without the token.
  - First live run (2026-12-06): `--setup cloudflare` connected and its test
    picture worked, which confirms the FLUX.2 form fields. Five page
    pictures from the Plinth test brief were real landing-page designs with
    misspelled or stray words, and one was rebuilt into a page that passed
    `browser_check.py`. What that run showed was fixed:
    - `layout.json` takes `erase`: text or shapes the model drew that the page
      doesn't use (a garbled extra line, an empty card), painted out of the
      art and never rebuilt.
    - `mockup.py` keeps letter spacing readable. Where the picture's word is
      narrower than the real one, the letters get smaller instead of losing
      the spaces between words. Menu links share one size and weight.
    - The short prompt names each headline line ("first line", "second
      line") instead of joining them with "/", which FLUX.2 drew as a
      character, and gives the menu's link count and the cards' order.
    - Menu links and card titles the picture left out are added. A link or
      title with no box in `layout.json` is placed like its siblings: the
      menu is spaced again round its centre, and a title sits in its card
      the way the others do. The report lists them as `placed`, and the
      match figure counts only what the picture shows.
    - The gap an erased line leaves in the headline is closed: the lines
      above it move down to the picture's own line spacing, and everything
      below stays put.
    - A menu bar painted into the picture is detected, so on phones the words
      start below it instead of over it.
- **Pages designed as a picture** (D-025): the image model designs the whole
  page as one picture, and BeHim rebuilds it as a real, working site.
  - `mockup_brief.py` writes up to three prompts for one chat: the page with
    its exact short words in quotes, a clean copy with the interface removed,
    and an optional phone painting. The words come from the content file and
    are kept short (image models misspell long text); the look comes from a
    master or the user's own words. `kit/mockup-rules.json` adds BeHim's rules
    and the owner's, with the owner's last.
  - `imagegen.py` gets the pictures. By default it writes `PROMPTS.md` to
    paste into the user's own image tool, for free. Optionally it calls the
    OpenAI or Gemini image API with the user's own key from the environment,
    and only with `--yes-charge`, because those APIs charge for every picture.
    `--dry-run` shows the requests and sends nothing. `--check` checks the
    pictures' sizes and shapes.
  - `mockup.py build` rebuilds the page in Chrome or Edge from the pictures
    and a `layout.json` the agent writes (`mockup.py find` proposes the boxes).
    It uses the clean copy, or paints the words out of the mockup, and fits
    free Google Fonts to the lettering. It samples the colours and lightens or
    darkens any text that wouldn't read over the art. Everything goes in the
    picture's own grid, with a reflowed phone layout. Each line's size,
    spacing and position are then corrected against the mockup from
    screenshots of a calibration render. The run ends with
    `browser_check.py`, screenshots, a side-by-side board and a report.
  - `kit/MOCKUP.md` documents the method and the `layout.json` format.
- **Painted heroes** (D-024): BeHim art-directs and the user paints, in their
  own image tool, with nothing to install or pay for.
  - `paint_brief.py` writes the prompt from each master's new `paint` block:
    the medium, the hand, the light, the palette, the brief's subject, and a
    calm zone for the words. It names an artist only when they died more than
    100 years ago, refuses subjects that name protected or living artists,
    and always excludes text, signatures and real likenesses.
  - `art_read.py` reads the painting through Chrome or Edge: the calm zone,
    the text colour and the shade it needs on the worst pixels, the focal
    point, detail spots, a palette with roles, and blank strips at the edges.
  - `compose.py --art IMAGE` builds the hero around it, with the words in its
    calm zone, its colours, panes with crops of it, buttons in its medium
    (`master-painted.css`) and a phone layout cropped to the focal point.
  - `browser_check.py` measures contrast on real pixels for text over
    pictures, gradients and SVG art (new stdlib `pngread.py`).
- **Masters, not movements** (D-023): nine masters in `kit/masters/`, each
  with its own page architecture, not a shared layout in new colours:
  Gustav Klimt (gold panels with a dark window), Katsushika Hokusai (an album
  of prints), Henri de Toulouse-Lautrec (a poster, then bills on a wall),
  Aubrey Beardsley (a book of plates), Hilma af Klint (a mirrored temple),
  Alphonse Mucha (a screen of arched panels with a halo behind the title),
  Piet Mondrian (one composition of unequal planes), William Morris (a
  Kelmscott-style leaf in a woodcut border on a dense repeat) and a
  Surrealist dreamscape (a day passing over a plain), which covers
  protected-estate painters such as Dalí at movement level.
  - A sourced profile per master (`<id>.md`): what the sources document,
    then the hand, composition, colour as pigment, lettering, devices, a
    Never list, web, logo and banner translations, motion, voice and a
    becoming checklist. `METHOD.md` explains how to work as a master.
  - Two palettes and two type pairs each. The fonts are rare Google Fonts
    (popularity rank 697 to 1,605 out of 1,961, read from the Google Fonts
    metadata), with designers and the reasons for each choice.
  - `painters.py` draws each master's hand as seeded SVG: dream plains with
    raked shadows, gold leaf with inlaid ornament, woodblock prints with
    off-register colour blocks, lithograph posters with spatter, ink plates
    with white hairlines, symmetrical discs, arched panels with mosaic halos
    and whiplash stems, recursive plane compositions and broken-line strips,
    and mirrored repeats with woodcut borders and initials. Also a logo mark
    and a share banner per master.
  - `masterpage.py` builds the nine page architectures;
    `compose.py --master ID` (or a dealt master) composes a page, and
    `--brand DIR` writes `mark.svg`, `logo.svg` and `banner.svg`.
  - `deal.py` deals a master by default, weighted by the kind of client and
    away from recent deals; `--movements` and `--style` deal the older
    movement styles.
  - Card grids balance their rows: features and facts choose a column count
    that leaves no card alone on the last row, and masters built on a grid
    (Klimt, Mondrian) stretch the last card to close a short row.
- **A dealt, composed, browser-checked web system** (D-022): `deal.py`,
  movement web translations in `kit/styles/`, `motifs.py`, `compose.py` and
  `browser_check.py`, which drives your Chrome or Edge at 1440, 1024, 768
  and 390 px and checks layout, overlapping text, contrast, targets, head
  tags, motion and palette fidelity, and saves screenshots.
- **Visual identity:** the BeHim! logo (`assets/logo.webp`).
- **Animated README:** a banner built around the logo, feature cards, a
  pipeline diagram and buttons, all SVG in the logo's colours. They're drawn by
  `tools/make_readme_art.py`, and `tests/unit/test_readme_art.py` keeps them in
  sync and checks they are safe (no scripts, no external files) and respect
  reduced motion.
- `tools/ci_checks.py` also parses every SVG file.
- **Blind-test kit** (`tools/blind_test.py`, guide in `docs/BLIND_TEST.md`):
  a visual pilot of the A/B/C benchmark that you run in your own Claude Code
  sessions. It prepares the session folders and prompts, blinds the outputs
  under random codes, generates a rating page and scores the ratings. It
  calls no model or online service. **Started:** the first brief was run
  (three sessions) and stopped there, see "Fixed".
- `critic_scan.py --brief FILE` and rule **H04**: flags claims about the
  client's product or terms that copy often invents ("no card needed",
  guarantees, integrations, imports and exports, compliance, uptime, set-up
  time), unless the brief makes the same claim or the page marks it
  `[confirm: …]`.
- **Style Catalogue** (`library/catalogue.json`): 1,591 visual styles known by
  name, from Wikidata (CC0): movements, styles, genres, techniques, lettering,
  decorative traditions, Internet aesthetics, design languages and
  architecture. Each entry has dates, places, related styles, associated
  artists and links, and no Style DNA. Built and filtered by the maintainer
  tool `tools/build_catalogue.py` (the only code that uses the network; not
  shipped with the skill). See D-021.
- `search_library.py` lists **catalogue leads** after the profiles, and gains
  `--show ID` (an entry's facts and links to start research) and `--related`
  for catalogue entries. SKILL.md says a lead is not evidence and must be
  researched, or marked low confidence, before use.
- **Library batch 5:** Op Art, Dada, Arts and Crafts, Ukiyo-e and Psychedelic
  Art, researched from catalogue leads (37 profiles in total). Islamic
  geometric patterns was attempted and left out: not enough readable sources.

### Changed
- **Web and UI only** (D-028). BeHim now does web design and UI/UX:
  websites, landing pages, web apps, dashboards, design systems and web
  animation, plus the logo, favicon and share image a site needs. Brand
  identity, print, posters, packaging, illustration and art direction are out
  of scope; BeHim says so and offers the web part. Evals 02, 05 and 08 and
  the blind pilot's poster and logo briefs now ask for websites. The README,
  SKILL.md, the plugin listing and the docs say so.
- **No approval stop** (D-026, replacing the approval half of D-020). BeHim
  builds from the prompt and states the direction with the result; the next
  prompt steers it. It stops first only when the user asks to see the
  direction. Facts the prompt doesn't give are still never invented. Eval 14
  is now `14-prompt-to-site`: it checks that a page is built without a stop,
  with the direction stated and no invented facts.
- The privacy rule: a page picture's prompt goes to the user's connected
  Cloudflare account without asking (connecting it is the consent); the
  user's own files still never leave without a yes.
- Tried and left out: Pollinations' keyless image API. Its test pictures
  ignored the page layout and the style, and carry its logo.
- D-024 said BeHim calls no image service. D-025 amends that: it still
  doesn't by default, and calls one only through `imagegen.py`, with the
  user's own key, after the user agrees to pay (`--yes-charge`).
- `SECURITY.md` and `docs/ADAPTERS.md` now list the scripts that start a
  browser or reach the network, and exactly what each one sends.

### Removed
- The Brand & Graphic and Art Direction engines, `references/print-production.md`,
  the `branding` and `illustration` examples, and evals 10 (brand logo) and 11
  (art-direction moodboard), with their context-cost workflows (D-028). They
  remain in git history.

### Fixed
Found by CI on Windows (2026-12-06):
- **Scripts printed in the Windows code page.** Before Python 3.15, Windows
  writes piped output in cp1252. Since library batch 5, a search result held
  an en dash ("900–700 BCE"). It came out as a byte that isn't UTF-8, and the
  install tests, which read the output as UTF-8, failed on both Windows jobs.
  A character cp1252 lacks would have stopped the script. Every script now
  prints UTF-8: `behim_lib` switches the output when it's imported, and the
  three scripts that don't import it call `utf8_output()`. New tests run the
  scripts with a cp1252 locale.

Found by a second test brief and the new masters (2026-12-05):
- Text over the masters' own SVG artwork was never measured: the contrast
  probe skipped it. The new pixel check found real problems on two masters:
  - On the dreamscape, the hero lead, the facts and the quiet link sat on the
    bright horizon glow or the orange plain at 1.4 to 4:1, and the brand name
    sat on the grey sky at 768px. The facts are now paper placards, like
    exhibit labels; the shade behind the words holds its strength further out;
    the menu and the quiet link have a soft shade.
  - On Klimt, at tablet widths, the gold field overflowed its box. The facts
    strip under it sat gold on gold and could not be seen. The field and the
    window now share one grid cell.
- The content schema allowed a 90-character title, but the browser check
  warns above 70. The schema now caps titles at 70, so search results show
  them whole.
- `browser_check.py` retries once when the browser fails to start or drops
  its connection, and no longer crashes when Windows still holds the
  browser's port file open. The palette probe skips shapes inside clip
  paths and masks, which are never painted. The full-page screenshot is
  taken under reduced motion, because the capture's resize replayed entrance
  motion and caught it halfway.
- Share banners no longer cut the description off with an ellipsis when the
  headline is long. They use the title's own words or the eyebrow instead. A
  banner line is set in italic only when the text face has one.

Found in the first visual-pilot brief (2026-12-04):
- **The approval gate didn't hold.** Asked to "deliver `index.html`", BeHim
  treated the request as approval and built without presenting its direction.
  SKILL.md now says that a request for a finished file is not approval. The
  stop is skipped only when the user says the direction is approved or asks
  not to be checked with first. Eval 14's prompt now asks for a file, to test
  exactly this.
- **Invented product facts.** The page said "No card needed" and promised
  pricing "before your trial ends"; the brief said neither. Rule 2 in SKILL.md
  now covers the client's facts, not only style research. The critic's
  honesty pass includes a facts audit. The digital and brand checklists have
  a blocking check for facts the brief doesn't give. Eval 09's quality grader
  also checks for invented facts about the client.

## [0.1.0] — 2026-12-04

First public release. Experimental.

### Added
- **Skill** (`skills/behim/SKILL.md`): a 9-stage workflow with a hard approval
  gate, originality, evidence and honest-verification rules, and progressive
  loading of supporting files.
- **Style DNA v1**: JSON Schema with closed vocabularies. Every trait records
  how it is known (documented, observed or inferred), its method, its
  confidence and its source. Also the profile and blend-request schemas.
- **Blending** of 2–5 styles with weights, constraints, a conflict table, and
  coherence review notes (muddy middle, minority extreme, minority only, near
  tie).
- **Style library:** 32 researched profiles (15 art movements, 4 graphic
  movements, 5 digital styles, 5 techniques, 3 creators), each with DNA,
  research notes and at least two consulted sources, plus 6 theory references.
- **Medium engines:** Digital Experience, Brand & Graphic and Art Direction,
  each with translation rules and pre-delivery checks.
- **Visual Critic** (`core/critic.md`): seven passes, recorded methods,
  severities, at most three refinement rounds with stop rules, and claims
  discipline.
- **Scripts** (standard library only): `validate_dna`, `blend_styles`,
  `search_library`, `profile_tool`, `contrast_check`, `analyze_palette`,
  `compare_palette`, `svg_check`, `critic_scan`, `report_check`,
  `validate_library`, `build_index`.
- **Examples:** a website, a brand identity, an art direction, and the
  critic's planted-issue test page, each with an honest evaluation report.
- **Plugin packaging:** `.claude-plugin/plugin.json` and `marketplace.json`.
  `claude plugin validate . --strict` passes.
- **Evals:** 14 `claude plugin eval` cases with 39 graders, including a blind
  critic case. **Not run** (they use paid model usage).
- **Tests:** unit, schema and integration tests, including an end-to-end
  pipeline test, context-cost budgets, documentation checks (links, facts
  kept in sync with the code) and an install-layout test for methods A, B and D.
- **Docs:** README, installation (methods A–D), usage, architecture, DNA
  specification, library guide, engines, evaluation, benchmark protocol,
  adapters, rights, FAQ, security policy, code of conduct, contribution policy.

### Fixed during development
- The Phase 3 website overflowed at 320px. Found during the Phase 5 quality pass
  and fixed.
- Two `report_check.py` R03 bugs:
  - "not checked (no browser)" counted as a visual method;
  - the honest wording "not visually verified" was read as a claim.

### Known limitations
Tested only on Windows 11 with Python 3.15. Behaviour evals and the A/B/C
benchmark have not been run. A human spot-check of the library is pending. See
the Limitations section of the 0.1.0 README.
