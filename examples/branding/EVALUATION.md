# Evaluation Report: Halde mark (example)

- **Date:** 2026-12-04
- **Engine:** brand-graphic
- **Style DNA:** `de-stijl` library profile v1.0.0 (curated, single style)
- **Inspection tools used:** built-in browser rendering of `test-sheet.html`,
  screenshots and a zoom.
- **Visual verification:** yes. Rendered at 16, 24, 32, 64 and 128px, in
  monochrome, reversed, and on red and photo-like backgrounds.

## 1. Intended Style DNA
Only horizontals and verticals; primary colour plus black, white and grey;
balance through the opposition of unequal elements; abstraction toward
order.

**Avoid:** curves, diagonals, gradients, symmetric centring, and recreating
Mondrian compositions.

## 2. Principles → decisions
| DNA principle | Decision |
|---|---|
| Only horizontal and vertical lines and rectangles | The mark is four axis-aligned rectangles with no curves |
| Primary colours plus black, white and grey | Black structure, one red plane; blue reserved as the secondary |
| Balance by opposition, never symmetry | Unequal wall widths (22u vs 14u); the right wall stops short; the fire is offset |
| Abstraction toward order | The kiln is reduced to wall, lintel and fire. There is no literal kiln drawing |

## 3. Checks
| Check | Sev. | Result | Method | Notes |
|---|---|---|---|---|
| Monochrome reads | B | pass | render | The mono version keeps the 6u gap at 128px. At 16px the fire merges with the structure, so use the small version there |
| Small size (16, 24, 32) | B | pass with the small version | render | The 10u-gap small version keeps the fire separate at 16px |
| Reversed | M | pass | render | — |
| On brand colour | M | pass | render | Mono black on red: 3.32:1 non-text |
| On photography | M | **conditional** | render | The red fire is weak on mid-tones, so the guideline says use mono on photos |
| Originality / resemblance | B | pass (limited) | inspection | No resemblance to any specific known mark was noticed. **No trademark search was done**, and a frame-plus-square is a fairly common geometric idea |
| SVG hygiene | m | pass | inspection | `viewBox`, `<title>`, only rect elements, no metadata |
| Palette contrast | B | pass (grey restricted) | `contrast_check.py` | Grey `#8E8E8E` is 2.90:1, so it is restricted to decoration |
| Semantic fit | M | pass after redesign | render | v1 read as a chair (see below) |

## 4. Issues and refinements
| Round | Issue | Fix |
|---|---|---|
| 1 | **v1 read as a chair seen from the side** (tall post, seat, short leg), a semantic miss for a ceramics studio | Redesigned as v2, a kiln chamber: lintel on top, door opening at the lower right. v1 is kept in `rejected/` for transparency |
| 1 | In v1's mono version at 32px or below, the inner block merged with the structure | v2 has wider gaps, plus a dedicated small-size version |
| 1 | The grey palette colour fails non-text contrast | Limited to decoration in the guidelines |

## 5. Originality review
- The mark is newly constructed for this brief from De Stijl's *rules*, not
  from any Mondrian or van Doesburg composition.
- Route 3 (glaze test tile) was rejected precisely because it drifted toward
  Mondrian pastiche.
- **Limitation:** resemblance was checked only against the reviewer's general
  knowledge. A professional trademark search is required before real use.

## 6. Remaining limitations
- The wordmark isn't outlined, and no licensed grotesque was chosen.
- No print production files were made. The minimum print size of 8mm is an
  assumption to confirm with a printer.
- Optical overshoot and fine kerning of the lockup haven't been refined.
