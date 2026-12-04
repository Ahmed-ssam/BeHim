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
  calls no model or online service. **Not run yet.**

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
the README's Limitations section.
