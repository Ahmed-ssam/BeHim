# Evaluation Report: "Night Shift" art direction (example)

- **Date:** 2026-12-04
- **Engine:** art-direction
- **Style DNA:** `night-shift-light` v1.1.0, a blend of `chiaroscuro` (65%) and `impressionism` (35%), manually bounded
- **Inspection tools used:** built-in browser rendering of `value-study.svg`
- **Visual verification:** the **SVG study only**. **No final illustration exists:** no image-generation tool was connected, so none was produced or inspected.

## 1. Intended Style DNA
Low key, a single hard warm source, deep shadows, sparse highlights, one
clear focal point (chiaroscuro). Broken, saturated colour and painterly
texture bounded to the lit zone, with an everyday subject seen from an
unusual angle (impressionism).

## 2. Principles → decisions
| Principle | Decision |
|---|---|
| A single source carves the subject from darkness | The oven at lower left is the only light; no fill |
| Light–dark contrast directs attention | The largest contrast sits at the hands and loaves (focal point) |
| Volume through graded light and shade | Rim light on the figure; specified graded modelling |
| Colour bounded to the lit zone (edited principle) | Warm saturated colour only within the glow; darks in umber and near-black |
| Visible broken brushwork | Specified for the lit zone in the direction and the prompt pack |
| Ordinary subject from an unusual angle | **Specified as a low oven-side viewpoint in the direction. The SVG study does not show it** (see below) |

## 3. Checks
| Check | Sev. | Result | Method | Notes |
|---|---|---|---|---|
| Concept answers "what's happening, why care" | M | pass | inspection (direction text) | "The oven is the only light on the street" |
| Value plan and palette proportions match the DNA | M | pass | render | About 70/20/8/2 distribution visible in the study |
| Single focal point; eye path | M | pass (study) | render | Loaves and hands read first; the window is secondary |
| Headline quiet zone | M | pass | render | Upper-left dark area reserved |
| Unusual angle | M | **fail in study, addressed in the direction** | render | The study is side-on. The direction and prompt pack require a low angle |
| Figure drawing quality | m | **weak (thumbnail)** | render | The arm is a flat wedge; acceptable only as a value study |
| No artist names, trademarks or real people in the prompt pack | B | pass | inspection (prompt pack read in full) | — |
| No recreation of specific artworks | B | pass | inspection (study and direction) | New scene and composition |
| Generic AI tropes avoided | M | pass (specified) | inspection (prompt pack) | The avoid list is in the prompt pack. Can't be verified without a generated image |
| External service consent | B | n/a | inspection (no image-generation or upload tool was called in the session) | Nothing was sent anywhere |

## 4. Issues and refinements
| Round | Issue | Fix |
|---|---|---|
| 0 (DNA) | Impressionism's "colour over line" conflicted with value-led chiaroscuro | The principle was rewritten as bounded colour inside the lit zone, and logged |
| 0 (DNA) | No palette in either source | Palette authored and proportions specified |
| 1 | The study didn't show the DNA's unusual angle | The viewpoint is specified explicitly in the direction and prompt pack, and the gap is disclosed here. The study was kept as a value and colour plan |

## 5. Originality review
A new scene for a fictional brief. Rejected route 3 (a wall clock) as a
cliché. The prompt pack forbids recognisable existing compositions.

## 6. Remaining limitations
- **No final image.** Style fidelity and visual quality of the illustration
  itself remain unverified until an illustrator or a connected image tool
  produces it and BeHim (or a human) inspects it.
- The SVG study is a crude thumbnail, meant for planning values and colour,
  not as final art.
