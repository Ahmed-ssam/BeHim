# Evaluation

How BeHim checks its own output, and how BeHim itself is tested.

## 1. The Visual Critic (checking the output)

Defined in [`skills/behim/core/critic.md`](../skills/behim/core/critic.md).
It runs at workflow stages 7 (Critique) and 8 (Refine). It judges the output
against the **approved Style DNA**, the brief and the engine's `checks.md`,
never against taste.

**Seven passes, in order:**

| # | Pass | Typical method |
|---|---|---|
| 1 | Mechanical: run every script that applies | `script` |
| 2 | Render: inspect screenshots at each required size, narrowest first | `screenshot`, `render` |
| 3 | Fidelity: where each DNA principle shows; the avoid list is absent | `screenshot`, `code review`, `script` |
| 4 | Genericness: blocklist, swap test, the three most generic decisions | `screenshot`, `script` |
| 5 | Function: accessibility, responsiveness, motion safety, medium needs | `script`, `dom`, `simulation` |
| 6 | Honesty: no invented facts, statistics, testimonials or logos | `script`, `inspection` |
| 7 | Originality: no resemblance to a specific work beyond shared principles | `inspection`, `screenshot` |

**Findings** have an ID, a severity (**B** blocking, **M** major, **m** minor),
a location, evidence, a method, a concrete fix and a status.

**Refinement:**
- Each round fixes every B, then the Ms, and re-runs everything.
- It stops when no B is left and every M is fixed or accepted, or after
  three rounds, or when you say stop, or when no tool can check further, or
  when a round makes no progress.

**Claims discipline:**
- A claim can't be stronger than its method.
- "Looks", "reads" and "feels" need a screenshot or render.
- No "WCAG compliant", "pixel-perfect", "production-ready" or
  "trademark-safe". The report states the specific checks instead.
- `report_check.py` lints the report before delivery.

**Bundled checking scripts:** `critic_scan.py` (static HTML and CSS: accessibility,
generic patterns, DNA fidelity, and product claims the brief doesn't back), `contrast_check.py`, `compare_palette.py`,
`svg_check.py`, `analyze_palette.py`, `report_check.py`. They produce
evidence, not verdicts.

**Evidence that it works:** the Phase 5 exit check planted 24 issues in a
generic page. The critic found all 24, plus 9 real issues that weren't
planted, with 0 report-lint errors. That run was **not blind**: the same agent
planted and found the issues ([examples/critic/RESULTS.md](../examples/critic/RESULTS.md)).

## 2. Tests (checking BeHim)

```bash
python -m unittest discover -s tests -t .
```

| Suite | Covers |
|---|---|
| `tests/unit/` | Every script, the validators, blending (including review notes), the critic tools, the library research files, skill metadata and size budgets, portability (Python 3.10 syntax, standard library only, explicit encodings), the eval-suite format, plugin packaging, context-cost budgets, the docs |
| `tests/schema/` | Valid and invalid Style DNA fixtures against the schema |
| `tests/integration/` | Each script run as a real subprocess; the real library; the end-to-end pipeline (blend → validate → critic scan → palette and contrast → report lint); installing the skill folder into a fresh location |

Two optional cross-checks run only when `jsonschema` and `PyYAML` are
installed. Otherwise they are skipped and reported as skipped.

Also free to run:

```bash
claude plugin validate . --strict
python skills/behim/scripts/validate_library.py
python tools/context_cost.py
```

## 3. Behaviour evals and benchmark

Fourteen `claude plugin eval` cases (triggering, analysis, translation,
originality, three media, honesty, building from a prompt without stopping, and a blind critic run)
and an A/B/C benchmark protocol. Both use paid model usage and **have not
been run**. See [BENCHMARK](BENCHMARK.md). A smaller visual pilot of the
benchmark runs in your own Claude Code sessions instead, with a kit that
handles the prompts, blinding, rating and scoring:
[BLIND_TEST](BLIND_TEST.md). It was started and paused after its first
brief; see BENCHMARK §6 for what that showed.

## 4. Not verified yet

- macOS, Linux and Python 3.10 at runtime.
- JPEG and WebP analysis (needs Pillow).
- Behaviour evals, the blind critic run and the A/B/C benchmark.
- Use on claude.ai or through the Skills API.
- A human spot-check of the style library.
