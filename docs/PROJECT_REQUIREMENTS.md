# BeHim! — Project Requirements

> Status: **Draft for owner review** · Phase 0 · 2026-12-03
> Source: the owner's Master Build Prompt. This document restates it as testable requirements.
> Each requirement has an ID so tests, evals and the final report can refer to it.

Founder & sole maintainer: **Ahmed Elmasry Essam**
Tagline: *Understand the Style. Master Its Language. Create Something Original.*

---

## 1. Product statement

BeHim is a Claude Code Agent Skill, also packaged as a plugin, that:

1. Analyzes artistic and design references.
2. Extracts their underlying visual principles into a structured, validated **Style DNA**.
3. Uses that DNA to drive original work in three disciplines: digital experience, brand & graphic, and art direction.

It exists to counter generic AI-generated visual output.

**Non-goal:** imitating the surface of a reference, reproducing protected expression, or promising to replicate a specific creator's style exactly.

## 2. Scope

| ID | In scope | Engine |
|---|---|---|
| S-1 | Websites, landing pages, SaaS dashboards, web apps, UI/UX, design systems, responsive UI, components | Digital Experience |
| S-2 | Website motion: micro-interactions, hover, scroll, page transitions; timing, easing, `prefers-reduced-motion` | Digital Experience |
| S-3 | Logos, wordmarks, symbols, brand identity and guidelines, typography and color systems | Brand & Graphic |
| S-4 | Posters, editorial layouts, advertising and social graphics, packaging, labels, brochures, print | Brand & Graphic |
| S-5 | Illustration direction, editorial art, moodboards, creative and campaign concepts, visual storytelling | Art Direction |

| ID | Explicitly **out** of scope (v0.x–v1.x) |
|---|---|
| X-1 | 3D design |
| X-2 | Character design |
| X-3 | General motion graphics and animated ad campaigns |
| X-4 | Video production |

**R-SCOPE-1:** When a request falls in X-1…X-4, the skill says it is out of scope and offers only the in-scope part, such as a style direction document.

## 3. Functional requirements

### 3.1 Style acquisition (hybrid)
- **R-ACQ-1 Curated library.** Covers art movements, graphic-design movements, digital/web design languages, creators, and techniques.
  - The architecture scales to hundreds of profiles.
  - Every published profile passes the quality gate (R-LIB-*).
- **R-ACQ-2 Reference analysis.** Accepts local images, multiple images, URLs, screenshots, moodboards, and text descriptions. Runs the 10-step analysis in spec §3.3.
  - If a URL or asset can't be accessed, the skill asks for a screenshot or file. It never guesses.
- **R-ACQ-3 Custom profiles.** Stored separately from the curated library. Each has DNA, reference metadata, attribution, user edits, confidence, version history, export, reuse, and composition.

### 3.2 Library quality gate
- **R-LIB-1** Each profile includes the 17 sections in spec §3.2 where applicable. A section that doesn't apply is marked `not_applicable`; it is never padded.
- **R-LIB-2** Historical claims carry a reference the author actually consulted. Unverified claims are marked `uncertain` or left out.
- **R-LIB-3** Creator profiles separate *documented facts* from *visual interpretation*.
  - Profiles of living creators extract only general, non-identifying principles.
  - They contain no "in the style of X" execution recipe.
- **R-LIB-4** Profiles pass the automated validator (schema, required sections, reference format, relation integrity).
- **R-LIB-5** No scraped copyrighted text or images. Reference images are never redistributed unless their license allows it.

### 3.3 Style DNA
- **R-DNA-1** Formal schema with JSON Schema as the canonical contract. Categories:
  - Color, composition, geometry, typography, texture, lighting/contrast, motion (web only), principles.
- **R-DNA-2** Each important trait can carry: confidence, evidence description, source reference, `observation` | `inference` classification, and notes.
- **R-DNA-3** Confidence is never invented.
  - It is expressed as a qualitative level tied to an analysis method.
  - Numeric values are allowed only when a deterministic measurement produced them (e.g. palette extraction).
- **R-DNA-4** Schema versioning, a backward-compatibility policy, migration guidance, readable validation errors, and valid/invalid example fixtures.
- **R-DNA-5** Measurable values (hex colors, proportions) are extracted where a deterministic tool can measure them.

### 3.4 Blending
- **R-BLD-1** Accepts N ≥ 2 source DNAs with weights. Identifies shared and conflicting traits, resolves conflicts, and outputs one valid DNA plus a decision log.
- **R-BLD-2** Weights express **influence priority**, not pixel mixing. The output classifies each principle as dominant, secondary, supporting, or rejected-conflict.
- **R-BLD-3** Single-style mode (no blending) is supported.
- **R-BLD-4** The user's hard requirements (brand colors, accessibility, stack) override any style trait.

### 3.5 Medium engines
- **R-ENG-1** Each engine has its own knowledge, workflow, output requirements, validation rules and eval scenarios. Each reuses Core knowledge rather than duplicating it.
- **R-ENG-DX-1** The digital engine runs the 15-step flow in spec §7.1. It produces design tokens: color, type, spacing, radius, elevation, and motion.
- **R-ENG-DX-2** It adapts to the project's existing stack. It adds no framework or dependency unless justified and, when the addition is material, approved.
- **R-ENG-DX-3** Motion rules: each animation has a purpose, prefers transform/opacity, and degrades under `prefers-reduced-motion`. No decorative parallax by default.
- **R-ENG-BG-1** Logos as clean SVG, checked for:
  - monochrome variant
  - 16–32 px legibility
  - negative space
  - no resemblance to known marks (reviewed by the critic)
- **R-ENG-BG-2** Print outputs state dimensions, bleed, safe area, resolution and color-profile requirements. The skill never claims "print-ready" unless those were checked.
- **R-ENG-AD-1** Art direction runs the 8-step flow in spec §7.3. It never assumes raster generation is available: it detects the capability or offers an alternative (an SVG study, a written brief, or a prompt pack for an external tool).

### 3.6 Execution adapters
- **R-EXE-1** Provider-agnostic stages: analysis → DNA → translation → execution → evaluation.
- **R-EXE-2** Core works with no image-generation provider. Image-generation adapters are optional, documented, and credential-free in the repo.

### 3.7 Visual critic
- **R-CRT-1** Evaluates style fidelity, originality, visual quality and functional quality, per medium (spec §9.1).
- **R-CRT-2** Loop: analyze → evaluate → identify → prioritize → refine → re-evaluate, with explicit stop conditions:
  - no blocking issues remain
  - an iteration cap (default 3)
  - the user stops it
  - tools are missing
- **R-CRT-3** When the output can't be seen (no screenshot or render), the report says so and makes no claim of visual verification.
- **R-CRT-4** The report follows the evaluation-report template. It uses no unsupported numerical quality scores.

### 3.8 Workflow and approvals
- **R-WF-1** Nine stages: Understand → Investigate → Select → DNA → **Approval** → Execute → Critique → Refine → Deliver.
- **R-WF-2** The skill asks before:
  - replacing an approved direction
  - major structural changes
  - material new dependencies
  - sending content externally
  - destructive operations
  - publishing or deploying
  - pushing
- **R-WF-3** Clarifying questions only when essential. Otherwise the skill states its assumption and proceeds.

### 3.9 Originality, provenance, privacy
- **R-ORG-1** Extracts principles, not expressions (spec §11.1 list).
- **R-ORG-2** Provenance fields: source, creator, URL, date accessed, license, permission status, curated/user-provided, notes.
- **R-PRV-1** Local processing by default. Nothing is sent externally without authorization. No telemetry. No credentials in the repo.

## 4. Non-functional requirements

| ID | Requirement |
|---|---|
| N-CTX-1 | `SKILL.md` stays under 500 lines (official guidance); target ≤ 250. Engines, profiles and references load on demand. |
| N-CTX-2 | Frontmatter `description` + `when_to_use` ≤ 1,536 chars (official listing cap). |
| N-PORT-1 | Frontmatter uses only portable Agent-Skills keys (`name`, `description`, `license`, `compatibility`, `metadata`, `allowed-tools`) so the skill also uploads to claude.ai / the Skills API. |
| N-DEP-1 | Scripts use only the Python standard library at runtime. Optional extras (e.g. Pillow for raster palette analysis) fail with a clear message when missing. |
| N-PLAT-1 | Scripts run on Windows, macOS and Linux: `pathlib`, no shell-outs, UTF-8 I/O, no absolute paths. |
| N-SEC-1 | Inputs are validated. No `eval`/`exec`, no `shell=True`, no network access in scripts, downloaded content treated as untrusted. |
| N-TEST-1 | Every script has unit tests. Schemas have valid and invalid fixtures. Library validation runs in CI. |
| N-DOC-1 | Installation methods A–D are tested against the real tree before release. |

## 5. Ownership and release requirements
- **R-OWN-1** Every commit is authored by the owner's verified name and GitHub-linked email.
  - No co-author trailers.
  - No bot commits.
  - No fabricated contributors.
  - No CI that pushes.
- **R-OWN-2** The README says: "Created and maintained by Ahmed Elmasry Essam." AI may be acknowledged as a development tool, never as a contributor.
- **R-REL-1** SemVer. First tag `v0.1.0`, marked experimental.
- **R-REL-2** Nothing is pushed or published without the owner's explicit approval at that moment.

## 6. Definition of Done
Spec §22 applies in full. The final report classifies every requirement ID as one of:

- Completed
- Tested
- Partial
- Not implemented
- Needs external integration
- Needs owner action

## 7. Environment facts (observed 2026-12-03, owner's Windows 11 machine)

| Item | Finding | Impact |
|---|---|---|
| Working folder | Empty, temporary folder created by the app for this session | **The project must move to a permanent folder before Git init** |
| Git | 2.56.1 installed; **no `user.name` / `user.email`** configured | Identity must be set before the first commit (owner action) |
| Python | **Not installed** (only the Microsoft Store alias) | **Blocks scripts and tests.** Owner must install Python ≥ 3.10, or accept the alternative in DECISIONS D-002 |
| Node.js | v26.13.1 / npm 11.20.0 | Available; not needed by the design |
| GitHub CLI | Not installed | Publishing will use manual `git` commands, or the owner installs `gh` |
| `claude` CLI on PATH | Not found in Git Bash | `claude plugin validate` / `claude plugin eval` must be run where the CLI is available |
