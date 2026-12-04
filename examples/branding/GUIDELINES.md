# Halde: Mini Identity Guidelines (BeHim example)

> Halde is a **fictional** ceramics studio used to demonstrate the Brand &
> Graphic engine. Style DNA: library profile `de-stijl` (single style, no
> blend).

## Brief (assumed for the example)
A small studio making stoneware for restaurants. Personality: honest,
structured, warm and quietly confident. Applications: a stamp on pottery,
packaging labels, website and social.

## Concept routes considered
1. **Kiln chamber** *(chosen)*. A rectilinear chamber, open at one side,
   with the fire as the single primary-colour plane. It says "fired in our
   kiln" using De Stijl's vocabulary.
2. **Stacked shelves.** Unequal horizontal bars, like kiln shelves loaded
   with ware.
3. **Glaze test tile.** A grid of unequal test squares with one red tile.
   Rejected: too close to generic "Mondrian grid" pastiche, which the DNA's
   avoid list rules out.

## The mark
| File | Use |
|---|---|
| `halde-mark.svg` | Primary: black structure plus red fire |
| `halde-mark-small.svg` | 16–32px: wider gaps so the fire stays separate |
| `halde-mark-mono.svg` | One-colour applications: pottery stamp, laser etch, fax/legal |
| `halde-mark-reversed.svg` | On black or dark photography |

**Construction:**
- 120-unit square, with a 12-unit margin on every side.
- Left wall 22u wide. Lintel 16u high. Right wall 14u wide, ending at 70u
  so the "door" opens below it.
- Fire plane 38u square, inset 6u from the left wall.
- All strokes are horizontal or vertical (DNA: *only horizontals and
  verticals*). The unequal wall thicknesses and the offset fire make the
  balance **asymmetric** (DNA: *balance through opposition*).

**Clear space:** 12u on every side, i.e. the lintel height ×0.75.
**Minimum size:** 16px on screen with the small version; 8mm in print
(an assumption, to confirm with the printer).

## Colour (from the de-stijl palette)
| Role | Hex | Contrast on paper `#F4F1EA` |
|---|---|---|
| Structure / text | `#111111` | 16.74:1 (text AA) |
| Fire (accent) | `#C8202A` | 5.04:1. Paper text on red is also 5.04:1 (AA) |
| Secondary | `#1D3F8F` | 8.62:1 (text AA) |
| Paper | `#F4F1EA` | — |
| Grey | `#8E8E8E` | **2.90:1. Fails the 3:1 non-text threshold, so it is decorative only**, never for text, borders or icons |

Yellow (`#F2C200`) from the movement's palette is held back for packaging
accents only. It fails as text on paper.

## Do / don't
- **Do** use the mono version on busy or mid-tone photography. The red fire
  loses contrast there.
- **Do** keep the mark rectilinear: no rounding, no diagonals.
- **Don't** add gradients or shadows, recolour the walls, or place the mark
  in a circle.
- **Don't** build "Mondrian grid" decoration around it.

## Wordmark
In the example the lockup is set in a system grotesque (`Helvetica Neue` /
Arial). For production, choose a licensed or open-licence grotesque,
customise one or two letterforms, and **outline** it in the final SVG.
Record the font and its licence.

## Not done in this example
- No trademark search. **Nothing here claims the mark is unique or
  registrable.**
- No print production files. The pottery-stamp and label dielines would come
  from the manufacturer (see `references/print-production.md`).
