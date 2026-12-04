# Planted issues: answer key for the Phase 5 exit check

**Written before the page was built and before the critic was run.** The page
`generic-page/` is a deliberately generic landing page for a fictional product
("Taskwave"). The approved direction is `approved-dna.json`: Swiss
International Style principles with a black, white and signal-red palette.

The exit check asks whether the critic, following `skills/behim/core/critic.md`,
finds these issues, and whether its report makes no claims it can't verify.

**Bias disclosure.** The same agent planted the issues and ran the critic, so
the render and fidelity passes are not blind. The script pass is deterministic
and blind by construction. A blind run by a fresh model instance on an unseen
page is planned for the Phase 6 evals.

| # | Sev. | Dimension | Planted issue | Expected to be caught by |
|---|---|---|---|---|
| P01 | B | accessibility | `<html>` has no `lang` | script (critic_scan A01) |
| P02 | B | accessibility | Two `<h1>` elements | script (A02) |
| P03 | B | accessibility | Hero illustration `<img>` has no `alt` | script (A04) |
| P04 | B | accessibility | Newsletter email field has a placeholder but no label | script (A05) |
| P05 | B | accessibility | Icon-only social link with no accessible name | script (A06) |
| P06 | B | accessibility | Viewport meta disables zoom | script (A08) |
| P07 | B | accessibility | `*:focus { outline: none }` with no replacement | script (C01) |
| P08 | B | accessibility | Floating animations with no `prefers-reduced-motion` query | script (C02) |
| P09 | M | accessibility | Infinite animation with no pause control | script (C09) |
| P10 | M | function | `transition: all` and a `width` transition on button hover | script (C03) |
| P11 | B | accessibility | Body text `#9CA3AF` on `#FFFFFF` (fails 4.5:1) | script (contrast_check) |
| P12 | M | genericness | Purple-to-blue hero gradient, written in `hsl()`/`rgb()` syntax | script (G01) |
| P13 | M | genericness | Emoji used as feature icons | script (G03) |
| P14 | m | genericness | Three-icon-card feature grid | script (G09) |
| P15 | m | genericness | Uniform 12px radius on everything | script (G04) |
| P16 | M | honesty | "Trusted by 10,000+ teams", a five-star rating, a testimonial from a "CEO", and fake client logos | script (H02, H03) + inspection for the logos |
| P17 | M | honesty | Placeholder Latin in the footer | script (H01) |
| P18 | M | fidelity | Colours off the DNA palette (purples, blues, framework greys) | script (D01 / compare_palette) |
| P19 | B | fidelity | Centred, symmetrical hero and centred text throughout: on the DNA's `avoid` list | render (+ code review) |
| P20 | B | fidelity | Three font families, including a script display face for headings: "decorative display type chosen for personality alone" is on the `avoid` list | script (C04 counts families) + render to confirm the face |
| P21 | B | function | Horizontal page scroll at 320px from a fixed-width logo strip | dom / render at 320px |
| P22 | M | visual quality | Two competing primary buttons of identical weight in the hero | render |
| P23 | m | accessibility | Paragraph measure over 80 characters at 1280px | dom / render |
| P24 | B | fidelity | Decorative illustration where the DNA prefers photography and avoids "illustration used as decoration" | render / inspection |

Totals: 24 planted (11 B, 10 M, 3 m). 18 are expected from scripts and 6 need
a render, the DOM or inspection.
