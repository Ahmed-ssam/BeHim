# Art Direction: DNA → Image Direction

These mappings are BeHim practice. They turn DNA into instructions an
illustrator, photographer or image tool can act on.

## Composition
| DNA | Direction |
|---|---|
| `focal_points: single` + `hierarchy: clear_single_focus` | One subject, the largest value contrast at the focal point, everything else subordinate |
| `balance: asymmetrical` | Subject placed off-centre (thirds or an asymmetric grid), with counterweight from a smaller mass or empty space |
| `balance: dynamic_diagonal` | The main action along a diagonal; camera tilt or a strong leading line |
| `balance: all_over` | Pattern-like field with no single focus. Only suitable when the message is texture or mood |
| `depth: deep_perspective` | A clear foreground, middle ground and background; atmospheric perspective |
| `depth: flat` | Overlapping flat planes; no cast shadows; scale shows importance |
| `structure: framed_panels` | Borders or cartouches frame the subject (Art Nouveau or Rococo moods) |

**Eye path:** describe it explicitly, e.g. "entry at the lit face, then the
gesture of the hand, then the title".

## Value and colour
- Write a **value plan** first (light, mid, dark masses). Colour comes
  second.
- `value_key: low_key`: mostly dark, with light reserved for the focus.
  `high_key`: mostly light.
- Palette proportions follow `color.distribution`. Express them as
  percentages, e.g. 70% field, 25% secondary, 5% accent.
- `temperature`: warm light with cool shadows, or the reverse, chosen
  deliberately.

## Light (when `lighting.applicable`)
| DNA | Direction |
|---|---|
| `direction: chiaroscuro` | A single strong source; deep shadow; tenebrist drama (see the `chiaroscuro` profile) |
| `quality: soft` / `hard` | Diffuse, wrapping light / crisp shadow edges |
| `highlight: sparse_points` | Small specular accents only at the focus |

## Texture and medium
| `texture.surface` | Direction |
|---|---|
| `painterly` | Visible brush marks; the stroke direction follows form |
| `grainy` / `paper_print` | Print grain, risograph-like registration, paper tooth |
| `flat_clean` | Vector-flat; consistent edge treatment |
| `photographic` | Photo direction: lens, depth of field, film or digital character |
| `patterned` | Pattern as structure. Specify the pattern's motif source, which must be original |

## Form
- `geometry.dominant_form` and `primitives` set the stylisation of figures
  and objects, for example "every form built from arcs and circles".
- `complexity` sets the detail budget. Concentrate detail at the focal point.

## Prompt-pack format (when no generator is connected) [interp]
```
CONCEPT: <one line>
SUBJECT & ACTION: <what is happening>
COMPOSITION: <focal point, placement, crop, eye path>
LIGHT: <source, quality, shadows>
PALETTE: <hex values with proportions>
TEXTURE/MEDIUM: <surface description>
FORM: <stylisation rules>
AVOID: <from DNA avoid + generic AI tropes>
FORMAT: <aspect ratio, final size, safe area for text>
```
Rules for every prompt pack:
- No artist names. Describe principles instead.
- No trademarks, logos or real people without consent.
- Write it in the user's language if they prefer.
