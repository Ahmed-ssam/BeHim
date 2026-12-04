# Changelog

All notable changes to BeHim are recorded here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and versions follow
[Semantic Versioning](https://semver.org/). Until 1.0, any `0.x` release may
change formats.

## [Unreleased]

### Added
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

### Fixed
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
