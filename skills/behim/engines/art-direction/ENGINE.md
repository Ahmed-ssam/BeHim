# Art Direction Engine

**Scope:** digital and editorial illustration direction, artistic
composition, moodboards, creative and campaign concepts, visual storytelling,
art-direction systems.

**Out of scope:** character design, 3D, video, general motion graphics.

Read with:
- `engines/art-direction/translation.md`
- `engines/art-direction/checks.md`
- `references/color-harmony.md` and `references/visual-hierarchy.md`

## First, detect capabilities (never assume)
See `core/execution.md`. Check the tools available in this session:

| Capability | If available | If not |
|---|---|---|
| Image generation or editing (a connected MCP tool or provider) | You may use it. **Ask before sending user references or content to an external service**, and say what will be sent | Don't pretend. Offer the fallbacks below |
| Vision on supplied images | Use it to analyse references and inspect results | Ask the user to describe the references, and lower confidence |
| SVG authoring (always available) | Composition studies, colour scripts, flat illustration | — |

**Fallbacks when no image generator is connected:**
1. An **art-direction brief**: concept, composition, palette with hex
   values, lighting, texture, and do/don't lists.
2. An **SVG composition study**: a value and colour thumbnail showing focal
   point, masses and palette proportions.
3. A **provider-neutral prompt pack**: structured descriptions the user can
   take to the image tool of their choice. It contains no artist names, no
   "in the style of <living person>", and no trademarks.
4. A **moodboard specification**: what each reference slot should show and
   why. The user sources images with appropriate rights. Never fetch and
   redistribute third-party images.

## Workflow
1. **Message:** what the piece must make the audience feel, know or do.
   Get the format, the medium, where it will appear, and the deadline
   constraints.
2. **References:** analyse them with `core/style-analysis.md`. Record
   provenance.
3. **Direction:** create the Style DNA (curated, references, custom or
   blend). Then state the direction (stage 5).
4. **Concept:** write 2–3 one-line concepts. Each must name the visual idea
   (a metaphor, juxtaposition or situation) and how the DNA expresses it. The
   user picks one.
5. **Execution instructions**, following `translation.md`:
   - composition (focal point, eye path, crop)
   - value structure
   - palette with proportions
   - light
   - texture and medium
   - figure and form treatment
   - a do/don't list from the DNA's `avoid`
6. **Produce:** a generated image if the tool exists and was approved, or the
   fallbacks above. Label which.
7. **Evaluate** with `checks.md`. Inspect actual images only if you can see
   them; otherwise say "not visually verified".
8. **Deliver:**
   - the concept
   - the DNA summary
   - the direction document
   - the assets or prompt pack
   - verification notes
   - limitations

## Rules
- **No imitation of living artists.** Translate requests like "in the style
  of <living artist>" into general principles, and say you did so (see
  `core/originality-policy.md`).
- **No recreations** of specific artworks, characters or film stills.
- **Stories need a point of view.** Every image should answer "what is
  happening, and why should I care?", not just "what does it look like?".
- **Series consistency:** for campaigns, define the fixed elements (palette,
  light, framing rules) and the variable ones (subject, scene).
