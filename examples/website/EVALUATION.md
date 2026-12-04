# Evaluation Report: Tessel landing page (example)

- **Date:** 2026-12-04
- **Engine:** digital-experience
- **Style DNA:** `tessel-swiss-organic` v1.1.0. A blend of `swiss-international-style` (70%) and `biomorphism` (30%) with the constraint `color.temperature: warm`. Produced by `scripts/blend_styles.py`, then edited by hand for coherence (see `style-dna.json` → `blend.decisions`).
- **Inspection tools used:** the BeHim maintainer session's built-in browser, with screenshots at 1280×900, 768×1024 and 375×812, plus DOM checks via JavaScript.
- **Visual verification:** yes, at the three widths above. Reduced motion was checked by **code review only**, because the browser tool couldn't emulate `prefers-reduced-motion`.

> Tessel is fictional. All figures on the page are illustrative and labelled as such in the footer.

## 1. Intended Style DNA
- **Dominant (Swiss):** an objective, content-led modular grid; asymmetric, flush-left grotesque type with high scale contrast; generous white space; photography rather than illustration.
- **Secondary (biomorphic):** organic forms, **bounded** to one photo-mask corner and one curved section edge.
- **Palette:** oat background, warm black text, a rust accent used once per view, moss secondary, linen neutral.
- **Motion:** restrained, 100–280 ms, ease-out; the reduced-motion alternative is the static final state.
- **Avoid:** centred symmetric layouts; decorative illustration; generic blobs; "hero plus three icon cards"; stock photos of people at laptops.

## 2. Principles → decisions
| DNA principle | Decision |
|---|---|
| Every layout begins with a modular grid | A 12-column CSS Grid with gutter and margin tokens; section titles in columns 1–4, content in 5–12 |
| Asymmetric, flush-left sans-serif type | 7/5 hero split, all text flush left, a system grotesque stack with no web-font dependency |
| White space as an active element | Section spacing token `--space-5` up to 9rem; low density |
| Content determines form | Real tasks lead: how it works, the catalogue table, and joining. The table uses tabular numbers |
| Photography over illustration | The hero is a photo slot (a labelled placeholder); no decorative illustration |
| Organic forms only as masks and one edge (bounded) | One rounded corner on the photo, plus the curved top edge of the join section. Controls have radius 0 |
| Accent spotting | Rust appears only on the primary button, step numbers and the focus ring |

## 3. Checks
| Check | Sev. | Result | Method | Notes |
|---|---|---|---|---|
| Text contrast ≥ 4.5:1 | B | pass | `contrast_check.py --pairs contrast-pairs.json` | Lowest: rust/oat at 4.62:1 |
| Focus indicator ≥ 3:1 and visible | B | pass | script + screenshot | Rust outline at 4.62:1, visible on keyboard Tab |
| Semantic structure | B | pass | DOM check | 1 h1, headings in order, header/nav/main/footer, labelled placeholder |
| No horizontal scroll at 375px | B | pass | DOM check | `scrollWidth == clientWidth` |
| No horizontal page scroll at 320px | B | **fail → pass after fix (round 3)** | DOM check in the browser at 1280/768/375/320px + screenshot at 320px | The catalogue table pushed the page 21px wider at 320px. The original checklist run only tested 375px |
| Targets ≥ 24px | M | pass | DOM check | No undersized targets outside running text |
| Reduced motion honoured; content visible without JS | B | pass | browser simulation (round 3) | `matchMedia` forced to reduce and the reduced-motion block applied: no `motion-ok` class, all 4 reveal blocks at opacity 1 with no transform, transitions at 0.01ms. With scripts removed, all 4 reveal blocks are visible. A real OS-level setting was not toggled |
| Motion uses only transform and opacity | M | pass | code review | — |
| Durations within 100–500 ms | M | pass | code review | 100 / 280 ms, stagger at most 180 ms |
| DNA avoid list absent | B | pass after fix | screenshot | The first render produced a generic blob (see round 1) |
| Generic-pattern blocklist | M | pass | screenshot | No centred hero, three cards, gradient or emoji icons |
| Responsive at 768 and 1280px | M | pass | screenshot | Stacks below 52rem; asymmetric split above |
| No new dependencies | M | pass | code review | Plain HTML and CSS plus about 15 lines of vanilla JS |
| Text-spacing override survival | M | pass after fix (round 3) | WCAG 1.4.12 override CSS injected in the browser, 4 widths | Before the fix: 15px page overflow at 375px, 70px at 320px. After: 0px page overflow at every width; at 320px only the table scrolls (43px) inside its own labelled, focusable region (WCAG 1.4.10 exempts data tables). No clipped text found (the only clipped element is the intentionally visually hidden table caption) |
| Colours used match the DNA palette | M | pass after fix (Phase 4 re-check) | `compare_palette.py` | `#5A544B` had been used without being in the DNA; the DNA was updated to v1.1.1 |

## 4. Issues found and refinements
| Round | Issue | Fix |
|---|---|---|
| 0 (DNA) | The blend kept single-source very-high curvature from biomorphism, contradicting the dominant geometric form | Manual coherence edit: curvature and angularity set to moderate, organic influence bounded, decisions logged |
| 0 (DNA) | No source defined a palette or motion | Added a warm palette (contrast-verified) and restrained motion, logged as manual additions |
| 1 | The hero mask rendered as a large organic **blob**, which is on the avoid list and breaks the bounded rule | Changed to a rectangle with a single organic corner |
| 1 | Hero rows stretched by the figure spanning 4 rows, leaving large vertical gaps | Text wrapped in a single grid item; figure vertically centred |
| 1 | The arrow glyph touched the link text | `margin-left` on `::after` |
| 1 | **The copy contained an unsourced statistic** ("used for thirteen minutes in its lifetime") | Replaced with a non-factual line. BeHim must not fabricate facts, even in demo copy |
| 2 (2026-12-04, Phase 4 tools) | `compare_palette.py` flagged `#5A544B` (muted text) as off-palette (ΔE 20.4 from the nearest swatch). It had been derived in `tokens.css` but never recorded in the DNA | Added to the DNA palette as a derived text tone, logged in `blend.decisions`, DNA v1.1.1. Re-check: 0 off-palette colours |
| 1 | Steps 03 and 04 looked missing in screenshots | Investigated: the screenshots caught the reveal mid-transition. The DOM showed all items at opacity 1 and the next screenshot confirmed it. No change needed |
| 3 (2026-12-04, quality pass) | **Blocking: horizontal page scroll at 320px** (21px; 70px under text spacing). The table's min-content width widened its grid track | Table wrapped in `div.table-scroll` (`role="region"`, `aria-labelledby`, `tabindex="0"`, `overflow-x: auto`, `min-width: 0`). Below 24rem: table text 15px, header labels 12px. Header gaps checked at 8px or more (a first attempt left 4px, which read as one word, and was rejected) |
| 3 | Re-check after the fix | `compare_palette.py`: 0 off-palette colours. `contrast_check.py`: all pairs pass. Screenshot at 320px inspected |

## 5. Originality review
- Not derived from any specific website. The layout, copy and palette were created for this brief.
- No third-party imagery: the photo slot is an explicitly labelled placeholder.
- The wordmark is plain lowercase type, with no attempt to resemble an existing brand.

## 6. Remaining limitations
- The photo is a placeholder. The style's photography principle can only be fully judged with real images.
- Reduced motion was simulated (forced `matchMedia` plus the media block), not tested with a real OS setting or a screen reader.
- The 320px check found a blocking bug that the original 375px-only run missed. The checklists now say 320px explicitly, and the critic (`core/critic.md`) requires the narrowest width.
- The font stack depends on locally installed grotesques, so rendering varies by OS.
- One example cannot show that BeHim beats unassisted output. That needs the Phase 6 benchmark.
