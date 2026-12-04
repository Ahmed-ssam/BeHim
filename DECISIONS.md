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
