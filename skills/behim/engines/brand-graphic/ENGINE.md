# Brand & Graphic Engine

**Scope:**
- **Brand and identity:** logos, symbols, wordmarks, typography and colour
  systems, guidelines.
- **Graphic design:** posters, editorial layouts, advertising and social
  graphics, typography-led compositions.
- **Packaging and print:** packaging, labels, brochures, print layouts.

Read with:
- `engines/brand-graphic/translation.md`
- `engines/brand-graphic/checks.md`
- `references/print-production.md` for anything printed
- `references/typography.md`, `references/accessibility.md`,
  `references/color-harmony.md`

## Know which job you're doing
| Job | Output | Not to be confused with |
|---|---|---|
| **Brand strategy** | Positioning, audience, personality, the message | Visuals. Ask for the strategy, or draft one for approval; don't invent it silently |
| **Visual identity** | The system: logo, palette, type, imagery rules, layout grid, voice cues | A single logo |
| **Logo construction** | Vector mark, its variants and a clear-space rule | The whole identity |
| **Graphic composition** | One piece (poster, ad, social post) using the system | The system itself |
| **Print production** | A file that meets the printer's specification | Design. See `references/print-production.md` |

## Workflow
1. **Brief.** Get the name, what the brand does, the audience, 3–5
   personality words, competitors to stay distinct from, required
   applications (web, app icon, signage, packaging…), and fixed constraints
   (existing colours, legal text). If the strategy is missing, propose a
   short one and state it with the result.
2. **Style DNA** via the core workflow, then state the direction (stage 5).
3. **Concept routes.** Propose 2–3 distinct directions, each in one
   sentence, each tied to DNA principles and to the brand's meaning. The
   user picks one. Don't polish three logos.
4. **Construct** the chosen route as vector:
   - SVG with a `viewBox`, no embedded raster, minimal nodes, shapes rather
     than strokes where possible, and a `<title>` for accessibility.
   - Build on a construction grid. Document it.
   - Variants: primary, horizontal or stacked lockups, symbol only,
     monochrome (black and reversed white), and a small-size version if
     needed.
5. **Test** using `checks.md`: monochrome, small size (16, 24 and 32px),
   reversed, on photo and colour backgrounds, negative space, and
   resemblance.
6. **System:** palette with roles and contrast-verified pairs, type pairing,
   clear-space and minimum-size rules, do and don't examples, a layout grid
   for applications.
7. **Applications:** compose 1–3 real applications (business card, social
   post, poster or packaging face) to prove the system works.
8. **Deliver:**
   - SVG files
   - a short guidelines document (Markdown or HTML)
   - the test results
   - for print: a pre-flight list marked done or open

## Rules
- **Never reproduce or closely imitate an existing logo or brand.** If a
  concept turns out to resemble a known mark, drop it. Never claim a mark is
  "unique", "trademark-safe" or "registrable". Recommend a professional
  trademark search.
- **Simplicity:** a mark must survive one colour and 16px. Lose detail
  before you lose recognition.
- **Type licensing:** use open-licence or user-licensed fonts. For
  wordmarks, outline the lettering in the final SVG and record the source
  font and its licence.
- **Print:** never call a file "print-ready" unless the
  `references/print-production.md` checklist was completed against the
  printer's specification. Otherwise label it a "print-preparation draft".
- **Raster imagery** (photos, illustration) goes through the Art Direction
  engine or the user's assets. Never use third-party images of unknown rights.
