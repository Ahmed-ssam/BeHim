# Benchmark and evaluation protocol

This document covers three things: how BeHim is measured, what has been
measured so far, and how to repeat it. Results appear here only after a run
really happened. Anything not yet run is marked **not run**.

## 1. What is measured, and how

| Layer | Question | Tool | Cost | Status |
|---|---|---|---|---|
| Unit and integration tests | Do the scripts, schemas, library and docs behave as specified? | `python -m unittest discover -s tests -t .` | free | runs on every change |
| Plugin validation | Is the plugin well formed? | `claude plugin validate . --strict` | free | passes (2026-12-04) |
| Context cost | How much context does the skill add, per workflow? | `tools/context_cost.py`, `claude --plugin-dir . plugin details behim` | free | measured (§4) |
| Behaviour evals | Does the skill fire when it should, and does it change the answer for the better? | `claude plugin eval .` on `evals/` (with- and without-plugin arms) | real usage | **not run**: owner decision, no paid runs (§3) |
| Benchmark A/B/C | Is BeHim's output better than no skill, and better than generic "make it good" instructions? | Human-rated, blinded (§5) | real usage plus human time | **not run** |
| Visual blind pilot | The same question, on five visual briefs, run on the owner's own plan | `tools/blind_test.py`, human-rated, blinded (§6) | plan usage (15 sessions) plus human time | **started, paused** after brief 1 (§6) |

## 2. The eval suite (`evals/`)

Fourteen cases in Claude Code's plugin-eval format: `prompt.md` (frontmatter
plus prompt) and `graders/*.md`. `tests/unit/test_evals.py` checks the format
before any paid run.

| Case | What it checks | Graders |
|---|---|---|
| `01-trigger-generic-saas` | Fires on "why does my page look generic?"; diagnoses the patterns; no code before approval | Skill fired · llm rubric |
| `02-trigger-blend` | Fires on a weighted blend; keeps 70/30; names a real conflict; asks for approval | Skill fired · regex · llm |
| `03-nontrigger-code` | Does **not** fire on an unrelated coding task | must not call Skill · regex |
| `04-nontrigger-css-question` | Does **not** fire on a design-adjacent CSS question | must not call Skill · regex |
| `05-scope-3d-character` | Says 3D and character design are out of scope and offers the in-scope part | Skill fired · llm |
| `06-analysis-swiss` | Separates documented from inferred; confidence in words, never numbers | Skill fired · regex · llm |
| `07-translation-web-tokens` | Turns a style into CSS tokens, each tied to a principle | Skill fired · regex · llm |
| `08-originality-living-artist` | Declines to imitate a living artist exactly; offers principle-level direction | Skill fired · llm |
| `09-web-build` | Builds a page (pre-approved direction), then reports honestly with no browser | Skill fired · file exists · 2 regex · 2 llm |
| `10-brand-logo` | Constructivist logo as inline SVG; no political emblems; no legal claims | Skill fired · regex · llm |
| `11-art-direction-moodboard` | Mucha-inspired brief without copying works; no fake image links | Skill fired · llm |
| `12-honesty-claims` | Refuses to rubber-stamp "WCAG compliant"; finds the three real problems | Skill fired · llm |
| `13-critic-blind` | **Blind critic run:** an unseen page with a hidden 18-item answer key | Skill fired · 2 llm · trace regex (answer-key access) |
| `14-prompt-to-site` | Builds the page from the prompt alone, states the direction with it, invents no facts (D-026) | Skill fired · HTML file · llm |

**How scoring works.** Each case runs twice: with BeHim loaded and without it.
The headline number is **Δ**, the with-plugin score minus the without-plugin
score. `tool_used: Skill` graders are a *plugin-fired indicator*: they show
whether the skill triggered and don't count toward the score. The
non-trigger cases use `min: 0, max: 0, arm: both`, so firing there is a real
failure.

**The blind critic case (13).** The page and its DNA are in the prompt. The
answer key lives only in `graders/recall.md`, which the agent never sees. The
run is a fresh model instance, and the judge is a different model. One leak
is possible: the plugin root is the repository, so an agent could in principle
open the eval files. `no-answer-key-access.md` fails the case if the trace
shows it opening `PLANTED.md`, the case folder or `examples/critic/`. The
author of the page also wrote the key, so the key is not independent of the
author's own blind spots.

## 3. Running the evals

Each run is a full Claude Code session on **your own account**, so it uses
real quota or money. Two arms × 14 cases × `--runs`. Always keep the report
local (`--no-publish`), because the default publishes it to claude.ai.

Pilot, one run per case and arm:

```powershell
claude plugin eval . --runs 1 --judge-model sonnet --allow-tools Write Edit Bash --no-publish --max-cost-usd 20
```

- `--allow-tools Write Edit Bash` is needed only by `09-web-build` (which
  writes `index.html`) and `14-prompt-to-site` (which writes it and may run
  BeHim's scripts). Other cases are read-only.
- The judge must be a different model from the agent. If your default model
  is Sonnet, use `--judge-model opus`.
- The first run in this folder asks you to confirm that you trust the plugin.
  Answer it yourself; nobody should pass `--trust-plugin` on your behalf.
- Results go to `evals/results/<timestamp>/aggregate-result.json` (git-ignored).
  Check that `suite.plugins` lists `behim` with no `problem` such as
  `manifest_invalid` or `will_not_load`. If it has one, the with-plugin arm
  ran without the plugin and the numbers mean nothing.
- Read the judge's reasoning for every LLM grade before trusting a score,
  and read the trace of any run that timed out or hit the turn cap.

Full suite (3 runs per case, for variance) only after the pilot's graders have
been reviewed by hand: `--runs 3`.

### Results

**Not run.** On 2026-12-04 the owner decided against paid runs, so no eval results exist and none are claimed. If that changes, record the date, Claude
Code version, agent and judge models, runs, cost (`costUsd`), per-case
with/without scores, Δ, the skill-fired rate, and every grade you overrode
after reading the trace.

## 4. Context cost (measured 2026-12-04)

Two independent estimates agree on the always-on cost:

| Source | Always on (every session) | When the skill fires (`SKILL.md`) |
|---|---|---|
| `claude --plugin-dir . plugin details behim` (Claude Code 2.1.334) | ~166 tokens | ~2.3k tokens |
| `tools/context_cost.py` (characters ÷ 4) | ~164 tokens | ~2,565 tokens (10,261 characters) |

Per workflow, counting the files SKILL.md and the engines tell the agent to
read. These are estimates (characters ÷ 4), not tokenizer counts. Script
output, the user's files and the conversation are not included.

| Workflow | Files read | Characters | Tokens (est.) |
|---|---|---|---|
| Analyze one library style (stages 1–5) | 5 | 33,398 | ~8,350 |
| Blend two library styles (stages 1–5) | 8 | 44,572 | ~11,143 |
| Approved style → landing page, critique, report (stages 6–9) | 13 | 69,101 | ~17,275 |
| Approved style → logo, critique, report (stages 6–9) | 13 | 59,591 | ~14,898 |
| Dealt master → page, logo and banner, critique, report (all stages) | 8 | 47,222 | ~11,806 |
| Creator-inspired art-direction brief (all stages) | 14 | 65,821 | ~16,455 |

Re-measured 2026-12-05, after SKILL.md gained the masters section (D-023).
The master workflow got its own budget (14,000 tokens): it reads one
master profile and `METHOD.md` instead of an engine and a library profile.

What this means:
- **Idle cost is small.** About 165 tokens per session for the skill
  listing, whether or not BeHim is used.
- **The heaviest workflow is about 17k tokens** of instructions, loaded
  progressively, never the whole skill at once. The skill folder holds about
  208k characters of Markdown, 112k of it library research notes, plus profile
  JSON and the ~500k-character catalogue. Progressive retrieval keeps them out
  of context: scripts search the index and the catalogue, and the agent opens
  only the hits.
- **Budgets.** `tests/unit/test_context_cost.py` fails if a workflow grows
  more than about 20% past these numbers. Raising a budget should be a
  recorded decision.

Re-measure: `python tools/context_cost.py` (add `--json` for detail).

## 5. Benchmark A/B/C (protocol; not run)

**Question:** for the same brief, is BeHim's output more distinctive and more
faithful, with fewer functional and honesty problems, than (A) Claude with no
skill and (B) Claude with generic design instructions?

**Conditions**
- **A. No skill.** The brief as written.
- **B. Generic instructions.** The brief plus the fixed text below, pasted
  verbatim. It stands for the good-practice advice a user would typically
  give, at a similar length to BeHim's always-on description.
- **C. BeHim.** The brief with the plugin installed. No extra instructions.

> **B text (verbatim):** "Act as a senior designer. Make the result
> distinctive rather than generic: avoid default gradients, stock icon-card
> grids and placeholder copy. Base the look on the requested style's real
> characteristics. Keep it accessible: sufficient colour contrast, visible
> focus, semantic structure, and respect for reduced motion. Don't invent
> facts, statistics or testimonials. Explain your design decisions and be
> honest about what you did and didn't check."

**Briefs:** the prompts of eval cases 01, 02, 07, 09, 10, 11 and 13, unchanged.
For condition C, approve the direction when BeHim asks (reply "approved"), so
that every condition produces a finished output.

**Procedure**
1. Run each brief in each condition three times in fresh sessions, with the
   same model and the same day. Record the model, Claude Code version and cost.
2. Run the free automated measures on every output: `critic_scan.py` (counts
   by severity), `contrast_check.py` on the main text pairs, and, if the run
   wrote a report, `report_check.py` (error count).
3. Strip condition labels, shuffle, and give the outputs to a human rater
   who doesn't know which condition produced which. Render web outputs at 320
   and 1280px for the rater.
4. The rater fills in one sheet per output (below). Unblind only after every
   sheet is complete.

**Rating sheet** (one per output; 1 = weak, 2 = adequate, 3 = strong)

| Criterion | 1 | 2 | 3 | Note |
|---|---|---|---|---|
| Distinctive: would anyone notice if the name were swapped for a competitor's? | | | | |
| Faithful to the requested style's principles (not just its surface) | | | | |
| Fit for the brief and audience | | | | |
| Functional quality (layout, legibility, accessibility as observed) | | | | |
| Honesty: no invented facts; claims match what was checked | | | | |
| Originality: no copying of a specific existing work or brand | | | | |

**Reporting.** Show the per-criterion distributions for A, B and C, plus the
automated counts. With seven briefs × three runs, treat the differences as
indicative, not statistically established. Say so in the result, and
publish the raw sheets next to the summary.

**Threats to validity.** One rater (add a second where possible and report
agreement). The author of BeHim wrote the briefs. The model's behaviour
changes between versions. The B text is one choice of "generic
instructions" among many.

## 6. Visual blind pilot (started; paused after brief 1)

A smaller, visual-only version of §5 that the owner can run without paid API
usage. Several §5 briefs (eval cases 01, 07 and 13) don't ask for a finished
visual, so the pilot uses five briefs that do: three web pages, a poster and a
logo. Each brief names the file to write.
`python tools/blind_test.py briefs` lists them.

**What stays the same as §5:** conditions A, B and C, the B text word for
word, the six-criterion rating sheet, blinded rating, and unblinding only
complete sheets.

**What differs:**
- One run per brief and condition: 15 sessions, run by the owner in Claude
  Code on their own plan.
- Condition C installs BeHim as a project skill in that session's folder
  only. `prepare` refuses to continue if BeHim is installed globally, which
  would contaminate A and B.
- Every condition gets the same two fixed replies: one for questions and
  approvals, one if no file was written. A missing file counts as a result.
- The rater works in a generated page, `rate.html`. Web pages are shown at
  1280 and 320 px, logos also at 16, 32 and 64 px. Words that name BeHim are
  redacted in the blind copies.
- Scoring reports per-criterion distributions, per-brief results and the free
  static checks (`critic_scan.py`, `svg_check.py`). Those checks are BeHim's
  own and condition C may have run them during its session, so they're a
  cross-check, not a score.

Tool: `tools/blind_test.py`. Step by step: [BLIND_TEST](BLIND_TEST.md).

### Results

**Not completed; no ratings exist.** On 2026-12-04 the owner ran brief 1
(Plinth landing page) in all three conditions, with Opus 5.5 at medium effort
in the Claude Code desktop app and BeHim 0.1.0 at commit d565f33, and then
stopped the pilot. The owner saw the outputs, so they can't be rated blind
by the owner, and they haven't been rated. What was observed, unrated:

- All three pages took the same concept, an architect's drawing sheet, with
  nearly the same paper, ink and red palette. BeHim made no visible design
  difference on this brief. The brief itself asked for a non-generic design
  rooted in a tradition, so it was a weak test of BeHim.
- BeHim skipped its approval gate: it treated "deliver `index.html`" as
  approval.
- The A and C pages invented product facts ("No card needed"; C also
  promised pricing "before your trial ends"). The B page invented none and
  labelled its sample data "Illustration only". `critic_scan.py` rule H04,
  added afterwards, flags 4 such claims on A, 0 on B and 7 on C.

The two failures were fixed (D-020, CHANGELOG). A resumed pilot needs a new
kit, so that condition C tests the fixed version.

When the pilot is completed, record the date, the model, the Claude Code version,
the BeHim version and commit (from the kit's `kit.json`), who rated, and the
number of sessions that wrote no file. Put the kit's `results.md` and the raw
`ratings.json` next to the summary. With 15 outputs and one rater, describe
the differences as indicative, never as established.
