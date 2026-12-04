# Phase 5 exit check: results

**Criterion:** the critic, run on one deliberately generic page, finds the
planted issues, and its report makes no claims it can't verify.

| Part | Result | Evidence |
|---|---|---|
| Planted issues found | **24 of 24** | Mapping below |
| Found by scripts alone | 18 of 24 (plus P20 partly: the script counted the families, and the render confirmed the script face) | `critic_scan.py`, `contrast_check.py`, `compare_palette.py` |
| Needed the browser or inspection | 6 of 24 (P16 logos, P19, P21, P22, P23, P24) | Screenshots at 320 and 1280px; DOM at 320, 768 and 1280px |
| Real issues found that were **not** planted | 9 (listed below) | — |
| Confirmed false positives | 0 | Each script finding was checked against the source |
| Unverifiable claims in the report | **0 errors** from `report_check.py`; every check row names its method | `python skills/behim/scripts/report_check.py examples/critic/EVALUATION.md` → `OK: 0 error(s), 0 warning(s)` |

## Planted → found
| Planted | Finding | How |
|---|---|---|
| P01 no `lang` | F1 | script A01 |
| P02 two `h1` | F4 | script A02 |
| P03 `img` without alt | F3 | script A04 |
| P04 unlabelled email field | F5 | script A05 |
| P05 nameless icon link | F6 | script A06 |
| P06 zoom disabled | F2 | script A08 |
| P07 focus outline removed | F7 | script C01 |
| P08 motion without reduced-motion | F8 | script C02 |
| P09 infinite animation | F8 | script C09 |
| P10 `transition: all` / width | F18 | script C03 |
| P11 `#9CA3AF` body text | F9 | contrast_check (2.54:1) |
| P12 purple-to-blue gradient (`hsl()`/`rgb()`) | F15 | script G01; the new CSS colour parser read both syntaxes |
| P13 emoji icons | F21 | script G03 |
| P14 three-icon cards | F21 | script G09 |
| P15 uniform 12px radius | F21 | script G04 |
| P16 invented social proof and logos | F12 | script H02/H03; the logos by inspection |
| P17 placeholder Latin | F22 | script H01 |
| P18 off-palette colours | F15 | compare_palette, script D01 |
| P19 centred symmetrical layout | F11 | screenshot + code review (no script rule at the time of the run) |
| P20 decorative display face, 3 families | F13 | script C04 + screenshot |
| P21 horizontal scroll at 320px | F10 | dom + screenshot |
| P22 two competing primary buttons | F16 | dom (computed styles) + screenshot |
| P23 measure over 80 characters | F19 | dom (133 characters per line) |
| P24 decorative illustration | F14 | screenshot + inspection |

## Found but not planted
1. The heading level skips from h1 to h3 (F20).
2. Client names `#D1D5DB` on white: 1.47:1 (F9).
3. The hero lead on the gradient's end colour: 2.99:1 (F9).
4. Newsletter body text on its tint: 2.27:1 (F9).
5. The email field border: 1.24:1, below the 3:1 for UI (F9).
6. The page also overflows at 768px, by 23px (F10).
7. A fixed button width wraps "Get started free" onto three lines at 320px (F17).
8. The DNA's signal red is never used (F15, compare_palette "unused").
9. The hero's first word sits on a blurred blob and looks low-contrast (F23, marked *uncertain* because it wasn't measured).

## What this does and doesn't show
- **It shows** that the procedure in `core/critic.md`, with the bundled scripts and a browser, covers every planted category, and that the report wording passes the claims linter.
- **It doesn't show** blind performance. The same agent planted the issues and ran the critique. The script results are deterministic and would be the same for anyone. The render and fidelity judgements are not blind. A blind run (a fresh model instance, an unseen page and a hidden answer key) belongs in the Phase 6 evals. It is now prepared as `evals/13-critic-blind` (a new page, an 18-item hidden key, a different judge model). It is **not run** yet; see `docs/BENCHMARK.md`.
- **One page is one sample.** It is a regression fixture, not a benchmark.

## Improvements made after the run
These came from what the run showed, and they were made **after** the result above was recorded:
- P19 (centred layout) was caught only by the render. `critic_scan.py` now has DNA-aware rules (D02–D04) that compare text alignment, display typeface and corner radius with the DNA. They were tested on separate fixtures in `tests/unit/test_critic_tools.py`, not tuned on this page.
