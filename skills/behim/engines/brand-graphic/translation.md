# Brand & Graphic: DNA → Identity and Composition

These mappings are BeHim practice. Adapt them to the brand's meaning.

## Logo construction
| DNA | Translation |
|---|---|
| `geometry.dominant_form: geometric` | Build from circles, squares and lines on a modular construction grid. Use few distinct radii |
| `geometry.dominant_form: organic` | Hand-guided Bézier forms with continuous curvature. Draw new organic forms from the brand's own subject |
| `geometry.primitives` | The mark's vocabulary. Use only these, so the symbol and its supporting graphics share one language |
| `geometry.complexity: low` | 1–3 shapes. Recognisable as a silhouette |
| `geometry.complexity: high` | Keep the high complexity in *supporting* patterns. The core mark stays simple |
| `composition.balance` | Symmetric marks feel stable and institutional; asymmetric ones feel dynamic. Choose to match the DNA |
| `composition.negative_space: high` | Consider a figure-ground idea, where the counter-space carries meaning. Check it at small sizes |
| `typography.classification` | Wordmark classification. Customise 1–2 letterforms rather than drawing a whole typeface |
| `typography.case_usage` | Wordmark case: lowercase reads approachable, all-caps reads institutional (convention, not rule) |

## Colour system
- **Primary:** a dominant brand colour, plus one or two secondaries from the
  DNA palette or harmony.
- Each colour gets a hex value for screen. For print, give CMYK and spot
  references **only if** the printer or brand provides them; don't invent
  them (see `references/print-production.md`).
- List approved text/background pairs with ratios, from
  `scripts/contrast_check.py`.
- Monochrome versions: black, white-on-dark, and a single-colour version in
  the primary.

## Typography system
Choose a display/wordmark family and a text family from the DNA, following
`references/typography.md`. Specify the hierarchy for applications: headline,
subhead, body, caption, legal.

## Composition (posters, editorial, social, packaging)
| DNA | Translation |
|---|---|
| `structure` | Set up the grid first: modular, column or central axis |
| `hierarchy: typographic` | Headline scale does the work; imagery supports it |
| `balance: dynamic_diagonal` | One dominant diagonal axis; type may align to it, but body text stays horizontal |
| `depth: layered_collage` | Layer fragments (see the `collage` profile). Every fragment must be rights-cleared |
| `texture` | Paper choice and print finish (uncoated, matte, foil, spot varnish) express texture in print. Simulate them in screen mockups but label them as simulations |
| `color.distribution: dominant_field` | A full-bleed colour field with bleed applied in print |

## Social formats [interp]
Social platforms change their recommended sizes. Ask for the target
platform's current spec, or state the size used, e.g. 1080×1350 portrait or
1080×1080 square. Keep text inside a generous safe area, because platform UI
covers the edges.

## Packaging [interp]
Get the dieline from the user or manufacturer; never invent one. Design to
the dieline's panels, folds and glue areas. Keep critical information off
folds. Apply bleed beyond the cut lines.
