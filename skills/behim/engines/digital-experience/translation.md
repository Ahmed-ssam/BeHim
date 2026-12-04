# Digital Experience: DNA → Interface Translation

Every DNA trait becomes a **token** or a **rule**. These mappings are BeHim
practice: a starting point to adapt to the content, not a law.

## Color → tokens
| DNA | Translation |
|---|---|
| `palette.swatches[].role` | Map to tokens `--color-bg`, `--color-surface`, `--color-text`, `--color-text-muted`, `--color-accent`, `--color-accent-contrast`, `--color-border`, `--color-focus`. Add any missing roles: derive surface and muted tones from the palette, not from generic greys |
| `distribution: dominant_field` | Large full-bleed section backgrounds; the accent appears rarely |
| `distribution: accent_spotting` | A neutral page; the accent appears only on primary actions and key data |
| `distribution: blocked_flat` | Solid colour panels; no gradients |
| `distribution: gradient_continuous` | Gradients allowed, but text never sits on a busy gradient |
| `saturation` / `contrast` | Set the accent's chroma and the text/background value gap. Then **verify every pair** with `scripts/contrast_check.py` |
| `temperature` | Tint the neutrals warm or cool rather than using pure grey |

Dark mode: derive it from the same roles. Don't invert the palette. Recheck
contrast.

## Typography → type system
See `references/typography.md`. Output:
- a family or stack for display, body and mono
- a scale (ratio taken from `scale_contrast`)
- weights
- line-heights (body at least 1.5)
- tracking per size
- the maximum measure (about 65–75ch, and never over 80)

## Composition → layout
| DNA | Translation |
|---|---|
| `structure: modular_grid` / `column_grid` | An explicit CSS Grid with column, gutter and margin tokens. The column count comes from the content, not "12 by habit" |
| `balance: asymmetrical` | Off-centre content columns, such as 7/5 or 8/4 splits. The hero is not centred |
| `balance: symmetrical` / `central_axis` | Centred compositions, best for ceremonial or editorial surfaces |
| `negative_space: high+` | A larger spacing scale step between sections, e.g. a ratio of 1.5–2 |
| `density: high` | Tighter spacing, more content per view. Still meet the 24px target size |
| `hierarchy: typographic` | Hierarchy comes from type scale and weight, not colour or boxes |
| `alignment: strict_grid` | All edges snap to grid lines. One deliberate break per view at most |
| `depth: flat` / `shallow` / `layered_collage` | Elevation tokens: none / one subtle level / overlapping layers with z-index rules |

## Geometry & texture → shape tokens
| DNA | Translation |
|---|---|
| `angularity: high`, `curvature: low` | `--radius: 0–2px`. Hard edges |
| `curvature: high` | Larger radii, pill buttons, organic `clip-path` masks for images (not for controls) |
| `primitives` | Decorative motifs, dividers and icon style drawn from the listed primitives only |
| `texture.surface: flat_clean` | No noise or texture overlays |
| `texture.surface: grainy` / `paper_print` / `painterly` | A subtle texture in an image or background layer, at about 5% opacity or less, never behind body text. Optimise the asset |
| `lighting.shadow: none` / `flat_cast` / `soft_modeled` | Shadow tokens: none / hard offset (e.g. `4px 4px 0 var(--color-text)`) / soft layered |

## Motion → motion tokens and inventory
Use `references/motion.md` §6 to map `character` to durations and easing.
Then write an **interaction inventory** table: element → trigger → animation
→ duration and easing → reduced-motion alternative → purpose. If an element
has no purpose, it gets no animation.

## Principles and avoid
- Each DNA **principle** must be traceable to at least one concrete rule in
  the spec. List them in the delivery rationale.
- Each **avoid** item becomes a review check. The critic searches the output
  for it.

## Generic-pattern blocklist (always on)
Unless the DNA explicitly calls for them, avoid:
- centred hero, then three icon cards, then logo strip, then testimonial
  carousel, as the default skeleton
- purple-to-blue gradients
- glassmorphism by default
- floating decorative blobs
- emoji used as icons
- uniform 8–12px radius on everything
- grey #6b7280-style text everywhere
- stock "hero illustration of people at laptops"
