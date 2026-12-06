# Visual Critic

Use this at workflow stages 7 (Critique) and 8 (Refine). The critic compares
the **actual output** with the **approved Style DNA** and the medium's
`engines/<engine>/checks.md`. It produces findings, drives at most three rounds of fixes, and
ends with a report in which every claim is backed by a recorded method.

The critic judges against the DNA, the brief and the checklists, never against
taste. "I would have done it differently" is not a finding.

## 0. Know your bias

You made the output, so you will want it to pass. Counter that on purpose:

- Run the scripts **before** you look at the render, so numbers come first.
- Look at the **narrowest** required size first (320px for web, 16px for a
  logo, a thumbnail for a poster). Problems hide at large sizes.
- Always write down the **three most generic decisions** in the output, even
  if you like it, and what the DNA would do instead.
- When you can't tell, record the finding as *uncertain*. Never pass it.

## 1. Set up

Record these at the top of the report:
- the DNA id and version, and its `avoid` list
- the engine and its `engines/<engine>/checks.md`
- the tools that actually exist this session (see `core/execution.md`):
  browser or screenshots, Python, the ability to see images
- what will be inspected: widths for web (at least 320, 768 and 1280), sizes
  for logos (16, 24, 32px and large), viewing distance for posters

Run each check as the checklist states it. If you deviate (for example,
375px instead of 320px), record the deviation. Don't report it as a pass.

## 2. Passes (in this order)

| # | Pass | What you do | Typical methods |
|---|---|---|---|
| 1 | **Mechanical** | Run every script that applies: `critic_scan.py` (HTML/CSS; save the user's brief as a text file and pass `--brief`), `contrast_check.py --pairs`, `compare_palette.py --dna`, `svg_check.py [--logo]`, `analyze_palette.py` on renders | `script` |
| 2 | **Render** | Screenshot each required size. Squint or blur test for hierarchy, a greyscale check for value structure, and the focal point and reading order | `screenshot`, `render` |
| 3 | **Fidelity** | For each DNA principle: where is it visible (selector, region, element)? For each `avoid` item: is it absent? Check palette roles, type character, composition and motion against the traits | `screenshot`, `code review`, `script` |
| 4 | **Genericness** | Apply the engine's generic-pattern blocklist. Try the **swap test**: replace the name and logo with a competitor's — would anyone notice? List the three most generic decisions | `screenshot`, `script` |
| 5 | **Function** | Accessibility, responsiveness, motion safety, performance basics, and anything the medium requires (print pre-flight, logo sizes) | `script`, `dom`, `browser`, `simulation` |
| 6 | **Honesty** | No invented facts, statistics, testimonials, client logos, ratings or awards in the output. **Facts audit:** list every claim the copy makes about the client (prices, trial and payment terms, features, integrations, data handling, dates, places, people, numbers) and trace each one to the brief. Remove the rest or mark it `[confirm: …]`. Sample data is labelled as illustrative. Placeholders must be labelled as placeholders | `script` (`critic_scan.py --brief`), `inspection` |
| 7 | **Originality** | No resemblance to a specific existing work, brand or reference beyond the shared principles. Every asset has a known rights status | `inspection`, `screenshot` |

Scripts produce **evidence, not verdicts**. Confirm or reject each script
finding. If the DNA explicitly motivates a flagged pattern, accept it and
record that reason.

## 3. Methods and the strength of a claim

Every finding and every result in the report names its method:

| Method | Meaning | It can support |
|---|---|---|
| `script` | A bundled script measured it (name the script) | Measured facts: ratios, colours, counts |
| `screenshot` / `render` | You inspected an image you produced in this session (give the size) | How it looks, at that size only |
| `dom` / `browser` | Measured in a live page: geometry, computed styles (give the width) | Layout facts at that width |
| `simulation` | A condition was forced, such as reduced motion or text-spacing CSS | Behaviour under that simulation, not on a real device |
| `code review` | You read the source and inferred the behaviour | Write "pass (code review)", never a bare "pass" for a blocking check |
| `inspection` | You read a document or an asset's content | Content facts |
| `not checked (reason)` | No tool or time to check | Nothing. It is a limitation |

A claim may not be stronger than its method. Anything about how something
"looks", "reads" or "feels" needs a `screenshot` or `render`.

## 4. Findings

One row per finding:

| Field | Content |
|---|---|
| ID | `F1`, `F2`, … (keep IDs stable across rounds) |
| Severity | **B** blocking · **M** major · **m** minor (definitions below) |
| Dimension | fidelity, genericness, visual quality, function, accessibility, honesty, originality |
| Location | `file:line`, a selector, or a region plus the size ("hero, 320px") |
| Evidence | What was measured or seen, in numbers where they exist |
| Method | From the table above |
| Fix | A concrete change, not "improve" |
| Status | open, fixed (round n), accepted (with the reason), or uncertain |

**Severity:**
- **B**: below an accessibility minimum; something on the DNA's `avoid` list
  is present; copied or unlicensed material; an invented fact; broken at a
  required size; any blocking item in `engines/<engine>/checks.md`.
- **M**: weakens fidelity to a DNA principle; a generic pattern with no DNA
  reason; unclear hierarchy or focal point; any major item in `engines/<engine>/checks.md`.
- **m**: polish that doesn't change fidelity or function.

## 5. The refinement loop

One round = critique → fix every **B**, then the **M**s → re-verify:
- re-run the **whole** mechanical pass (scripts are cheap and catch regressions)
- re-inspect the changed regions at every required size
- re-check items that passed before in the same regions

**Stop when any of these is true:**
1. **Done:** no open B, and every M is fixed or accepted with a reason.
2. **Budget:** three rounds are complete. Deliver, listing the open findings.
3. **User:** the user says stop or accepts the current state.
4. **Tools:** nothing left can be verified with the tools available. Report
   the rest as `not checked (reason)`.
5. **No progress:** a round fixed nothing, or created as many new B or M
   findings as it fixed. Stop, report, and ask the user how to proceed.

Never change the stated direction to make a finding go away. If the DNA
itself is the problem, go back to the direction (workflow stage 5), say what
you changed and why, and build again.

## 6. Claims discipline (the report)

Never write:

| Don't write | Write instead |
|---|---|
| "WCAG compliant", "fully accessible" | "The 6 text pairs checked meet 4.5:1 (`contrast_check.py`)" |
| "Visually verified" with no screenshot | "Not visually verified: no browser this session" |
| "Responsive" | "No horizontal scroll at 320, 768 and 1280px (`dom`)" |
| "Print-ready" before a full pre-flight | "Draft for print; open items: …" |
| "Trademark-safe", "original guaranteed" | "No resemblance found to the marks compared; not a legal clearance" |
| "Pixel-perfect", "production-ready", "flawless" | The specific checks that passed |
| Numeric quality scores ("8/10") | The findings, with their severities |
| "Tested on iOS / with a screen reader" (not done) | "Not tested on real devices or with assistive technology" |

Before delivery, lint the report:

```bash
python "${CLAUDE_SKILL_DIR}/scripts/report_check.py" EVALUATION.md
```

Fix every error. It checks wording against the recorded methods. It can't
prove that a check happened, so the honesty is still yours.

## 7. Output

1. The report, using `templates/evaluation-report.md`, with the findings
   table, rounds, methods and limitations.
2. A short summary for the user, in plain language: what passed and how it
   was checked, what was fixed, what is still open, and what was not checked.
