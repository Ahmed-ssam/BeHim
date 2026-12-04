# Evaluation Report: <project / piece>

- **Date:** YYYY-MM-DD
- **Engine:** digital-experience | brand-graphic | art-direction
- **Style DNA:** <id> v<version> (<source: curated / references / custom / blend>)
- **Inspection tools used:** <browser screenshots at …px / rendered SVG at …px / Python scripts / none>
- **Visual verification:** yes (<what was inspected, at which sizes>) | **not visually verified** (<why>)
- **Rounds:** <n> of at most 3 · stopped because: <done / budget / user / tools / no progress>

## 1. Intended Style DNA
<2–4 lines: key principles, palette, type, composition, motion, and the avoid list>

## 2. Principles → decisions
| DNA principle | Where it shows in the output (selector, region or element) |
|---|---|
| <principle> | <decision> |

## 3. Checks
| Check (from engines/<engine>/checks.md) | Sev. | Result | Method | Notes |
|---|---|---|---|---|
| <check> | B/M/m | pass / pass (code review) / fail / fixed (round n) / not checked | script (`name.py`) / screenshot (<size>) / render / dom (<width>) / simulation / code review / inspection / not checked (<reason>) | <evidence> |

## 4. Issues found and refinements made
| ID | Sev. | Dimension | Location | Evidence | Method | Fix | Status |
|---|---|---|---|---|---|---|---|
| F1 | <B/M/m> | <dimension> | <file:line / region + size> | <what was measured or seen> | <method> | <change made> | <open / fixed (round n) / accepted: reason / uncertain> |

**Three most generic decisions** (even if kept):
1. <decision> → <what the DNA would do instead>

## 5. Originality review
<Is it a copy of any specific work? Any brand resemblance? Generic template patterns? The rights status of every asset.>

## 6. Remaining limitations
- <what was not checked, and why>

<!-- Lint before delivery: python scripts/report_check.py <this file>.
     No numeric quality scores. Never claim visual verification you did not perform. -->
