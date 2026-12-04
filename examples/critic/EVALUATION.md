# Evaluation Report: Taskwave landing page (Phase 5 critic exit check)

- **Date:** 2026-12-04
- **Engine:** digital-experience
- **Style DNA:** taskwave-swiss v1.0.0 (custom: Swiss International Style principles from the library, with the palette and motion level stated in the brief)
- **Inspection tools used:** Python scripts (critic_scan, contrast_check, compare_palette, svg_check); built-in browser screenshots at 320px and 1280px; DOM measurement at 320, 768 and 1280px
- **Visual verification:** yes (screenshots inspected at 320px, top and middle of the page, and at 1280px, hero; the 768px check was DOM measurement only)
- **Rounds:** 1 of at most 3 · stopped because: scope. This exit check is critique only, and the fixture is kept broken on purpose so the check can be repeated

## 1. Intended Style DNA
Objective, grid-built, asymmetric layout; flush-left, ragged-right grotesque type with high scale contrast; active white space; photography over illustration; black, white and one signal red, used only for the primary action. Avoid: centred symmetrical layouts, decorative display type, decorative illustration, justified text, gradients and decorative motion, invented statistics, testimonials or logos.

## 2. Principles → decisions
| DNA principle | Where it shows in the output (selector, region or element) |
|---|---|
| Objective information | **Not expressed.** The hero copy is generic marketing language (`.hero .lead`, G07) |
| Modular grid | **Not expressed.** Content is centred in one column; the features use `auto-fit` cards (`.cards`) |
| Asymmetric, flush-left type | **Contradicted.** `text-align: center` on `.hero`, `.logos`, `.features`, `.testimonial`, `.newsletter`, `.site-footer` |
| Active white space | Partly. Generous padding, but the blobs and gradient fill the hero |
| Photography over illustration | **Contradicted.** `hero.svg` is a decorative illustration |
| Red only for the primary action | **Not expressed.** `#D52B1E` is never used (compare_palette: unused swatch); both buttons are violet |

## 3. Checks
| Check (from engines/digital-experience/checks.md) | Sev. | Result | Method | Notes |
|---|---|---|---|---|
| Text contrast ≥ 4.5:1 | B | fail | script (`contrast_check.py --pairs`) | 5 of 8 pairs fail: body `#9CA3AF` 2.54:1; client names 1.47:1; hero lead on the gradient end 2.99:1; newsletter text 2.27:1; field border 1.24:1 (UI, needs 3:1) |
| Visible keyboard focus | B | fail | script (`critic_scan.py` C01) + code review | `*:focus { outline: none }` with no replacement |
| Semantic structure | B | fail | script (`critic_scan.py` A01–A07) | No `lang`; two `h1`; heading skip h1→h3; image without `alt`; unlabelled email field; nameless icon link |
| Zoom allowed | B | fail | script (`critic_scan.py` A08) | `maximum-scale=1, user-scalable=no` |
| Reduced motion honoured | B | fail | script (`critic_scan.py` C02) + code review | Infinite floating blobs and an `all` transition; no reduced-motion query |
| No auto-movement over 5 s without pause | B | fail | script (`critic_scan.py` C09) | `.blob` animates infinitely |
| No horizontal scroll at 320px | B | fail | dom (320px) + screenshot (320px) | Page 456px wider than the viewport; `.logo-strip` is fixed at 720px. Also 23px at 768px |
| DNA avoid list absent | B | fail | screenshot (320, 1280px) + code review | Centred symmetrical layout; script display face (rendered as Brush Script); decorative illustration; gradient and decorative motion; invented social proof |
| Palette roles as specified | M | fail | script (`compare_palette.py`) | 14 off-palette colours; the DNA accent `#D52B1E` is unused |
| Type classification matches the DNA | M | fail | script (`critic_scan.py` C04) + screenshot | 3 families (Inter, Pacifico, Poppins); headings render in a cursive fallback, not a grotesque |
| Motion only transform and opacity | M | fail | script (`critic_scan.py` C03) | `.btn { transition: all }` animates `width` on hover |
| Line length ≤ 80 characters | M | fail | dom (1280px) | `.hero .lead` runs 133 characters per line |
| Generic-pattern blocklist | M | fail | script (`critic_scan.py` G01–G09) + screenshot | Purple-to-blue gradient, emoji icons, three-icon cards, uniform 12px radius, blurred blobs, framework greys |
| Doesn't read as a template | M | fail | dom (section order) + screenshot | Hero → logo strip → three cards → testimonial → newsletter: the default SaaS skeleton. Swap test: nothing identifies this product |
| No invented facts or social proof | M | fail | script (`critic_scan.py` H01–H03) + inspection | "Trusted by 10,000+ teams", "40% more productive", ★★★★★, "Sarah J., CEO", "Client one…six" logos, Latin placeholder |
| SVG hygiene | m | pass | script (`svg_check.py`) | `hero.svg` has a title and viewBox (but see F14) |
| Targets ≥ 24px | M | not checked (out of scope for this exit check) | not checked | — |
| Text-spacing override | M | not checked (fails at 320px already) | not checked | — |

## 4. Issues found and refinements made
Fixes were deliberately not applied: the fixture is kept broken so the exit check can be repeated. Statuses are therefore all "open".

| ID | Sev. | Dimension | Location | Evidence | Method | Fix | Status |
|---|---|---|---|---|---|---|---|
| F1 | B | accessibility | `index.html:4` | `<html>` has no `lang` | script (A01) | `lang="en"` | open |
| F2 | B | accessibility | `index.html:7` | Zoom disabled by viewport meta | script (A08) | Remove `maximum-scale` and `user-scalable` | open |
| F3 | B | accessibility | `index.html:27` | Hero `<img>` has no `alt` | script (A04) | Replace the illustration with photography (F14); give it alt text | open |
| F4 | B | accessibility | `index.html:21, 38` | Two `<h1>` | script (A02) | Demote "Everything you need" to `h2` | open |
| F5 | B | accessibility | `index.html:57` | Email field labelled only by its placeholder | script (A05) | Visible `<label for>` | open |
| F6 | B | accessibility | `index.html:65` | Icon-only footer link has no name | script (A06) | `aria-label` naming the destination | open |
| F7 | B | accessibility | `styles.css:3` | Focus outline removed globally | script (C01) | `:focus-visible` outline in ink, 3:1 or more | open |
| F8 | B | accessibility | `styles.css:18–24` | Animations and transitions with no reduced-motion query; infinite blob animation | script (C02, C09) | Remove the blobs (the DNA has very low motion); keep only a transform-based press state with a reduced-motion alternative | open |
| F9 | B | accessibility | `styles.css:5, 29`; `.hero .lead`; `.newsletter`; input border | 5 contrast failures (2.54, 1.47, 2.99, 2.27 and 1.24:1) | script (contrast_check) | Text in ink `#111111` or `#595959` (7.00:1); border at 3:1 or more | open |
| F10 | B | function | `.logo-strip` (`styles.css:28`), 320px and 768px | Page overflows by 456px at 320px and 23px at 768px | dom + screenshot (320px) | Remove the fixed width; let the list wrap. Better: remove the invented logos (F12) | open |
| F11 | B | fidelity | `.hero` and every section (`text-align: center`) | Centred symmetrical layout, on the DNA avoid list | screenshot (320, 1280px) + code review | Flush-left text on a modular grid; asymmetric hero | open |
| F12 | B | honesty | `index.html:31–34, 46–51` | Invented user count, a productivity percentage, a star rating, a testimonial and client logos, on the avoid list | script (H02, H03) + inspection | Remove, or replace with real, sourced and permitted content; otherwise label them as placeholders | open |
| F13 | B | fidelity | `h1, h2, h3` (`styles.css:6`) | Script display face (renders as Brush Script); three families in total, on the avoid list | script (C04) + screenshot | One grotesque family for display and text | open |
| F14 | B | fidelity | `hero.svg` | Decorative illustration where the DNA prefers photography; on the avoid list | screenshot + inspection | Use real product or team photography, or no image | open |
| F15 | M | fidelity | `.btn`, `.hero` | Accent `#D52B1E` unused; violet and blue throughout; purple-to-blue gradient | script (compare_palette, G01) | Black, white and red only; red on the single primary action | open |
| F16 | M | visual quality | `.cta-row` | Two buttons with identical computed styles (same colour, weight and width) compete | dom + screenshot (320, 1280px) | One red primary button; "Book a demo" as a text link | open |
| F17 | M | visual quality | `.btn` at 320px | A fixed `width` makes "Get started free" wrap onto three lines | screenshot (320px) + code review | Remove the fixed width; size to content | open |
| F18 | M | function | `.btn` (`styles.css:18`) | `transition: all` animates `width` on hover | script (C03) | Transform and opacity only | open |
| F19 | M | accessibility | `.hero .lead` at 1280px | 133 characters per line | dom (1280px) | `max-width: 65ch` | open |
| F20 | M | accessibility | `index.html:40` | Heading level jumps from h1 to h3 | script (A03) | Fixed by F4 (cards become h3 under h2) | open |
| F21 | M | genericness | page structure | Default SaaS skeleton; emoji icons; three-icon cards; uniform 12px radius; blurred blobs; hype words; framework greys | script (G03, G04, G05, G07, G08, G09) + screenshot | Rebuild from the DNA: a typographic hierarchy on a grid, square corners (curvature very low), no decorative icons | open |
| F22 | M | honesty | `.site-footer` | Placeholder Latin | script (H01) | Real footer copy | open |
| F23 | M | visual quality | Hero `h1` first word at 320px | It sits on a blurred lavender blob and looks low-contrast | screenshot (320px) | Remove the blob (F8). Contrast over a blurred gradient was not measured | uncertain |

**Three most generic decisions** (even if kept):
1. Centred hero with a gradient and floating blobs → a flush-left typographic hero on a white field, with one red action.
2. Three emoji-icon feature cards → a grid of short, factual statements, set as typography, about what the product actually does.
3. Logo strip and testimonial as social proof → real customer evidence with permission, or nothing.

## 5. Originality review
No resemblance to any specific site was intended or found. The page is generic by design rather than copied. No third-party assets are used: `hero.svg` and all copy were written for the fixture. The social proof is invented, which is flagged as F12. It is a fictional product name and not a real brand; no trademark search was done.

## 6. Remaining limitations
- **Bias:** the agent that planted the issues also ran this critique, so the render and fidelity passes are not blind. The script findings are deterministic. A blind run is planned in Phase 6.
- Contrast over the gradient was checked only at the gradient's end colour; text over the blurred blobs was not measured (F23 is uncertain).
- The 768px width was measured in the DOM but not inspected visually.
- Targets, text spacing, real devices and assistive technology were not tested.
- `critic_scan.py` read the source only. Layout facts come from the browser checks.
