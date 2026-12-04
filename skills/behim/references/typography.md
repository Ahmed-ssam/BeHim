# Typography: Reference

Read this when translating `typography` DNA into a type system. Sourced rules
are cited. **[interp]** marks BeHim practice.

## Sourced constraints
- **Measure:** 80 characters or fewer per line (40 for CJK). Avoid full
  justification. Line spacing of at least 1.5 within paragraphs (WCAG 1.4.8,
  used as a default; see `references/accessibility.md`).
- **Survive overrides:** line-height 1.5×, paragraph spacing 2×,
  letter-spacing 0.12× and word-spacing 0.16× must not break the layout (WCAG
  1.4.12).
- **Scale discipline:** use 3 sizes or fewer and 2 large elements or fewer.
  Web example: body 14–16px, subhead 18–22px, header up to 32px (NN/g, see
  `references/visual-hierarchy.md`). Editorial and expressive DNAs may exceed
  32px for display type. Set `typography.scale_contrast` accordingly [interp].
- **Large text** for contrast purposes is at least 24px regular or 18.5px
  bold (WCAG 1.4.3).

## Translating DNA to a type system [interp]
| DNA trait | Decision |
|---|---|
| `classification` | Choose families by *classification*, never by imitating a style's famous typeface. Prefer fonts the project already licenses, then system stacks, then open-licence fonts (check the licence before bundling) |
| `stroke_contrast` | Low means grotesque or geometric sans and slab. High means didone or high-contrast serif, used only at display sizes |
| `weight` | `mixed_extreme`: pair a very light weight with a very heavy one, but keep body text at 400–500 |
| `case_usage` | `all_caps`: only for short labels and headings, with +0.05 to +0.1em tracking. Never for paragraphs |
| `tracking` | Tight tracking for large display; normal for body; loose only for small caps and labels |
| `scale_contrast` | `low`: ratio about 1.125–1.2. `moderate`: about 1.25. `high`: 1.333–1.5. `very_high`: 1.618 or more for editorial display |
| `alignment` | `flush_left` by default. Use `centered` only for short blocks. Avoid `justified` on the web (WCAG 1.4.8) |
| `orientation` | Rotated or vertical type only for display. It must not carry essential reading content |
| `expressiveness` | Concentrate expression in one display family. Keep the body family quiet |

## Generating a scale [interp]
`size_n = base × ratio^n`, with base 16px (1rem). Round to whole pixels, or
use `clamp()` for fluid display sizes:
`font-size: clamp(2rem, 1.2rem + 3vw, 3.5rem);`

## Performance and licensing [interp]
- Load at most 2 families and 4 weights. Use `font-display: swap` and subset
  where the licence allows.
- Never embed or redistribute a font without checking its licence. Record the
  font and licence in the delivery notes.
- Don't claim a specific typeface was identified from a screenshot unless it
  is documented in the CSS or by the user.
