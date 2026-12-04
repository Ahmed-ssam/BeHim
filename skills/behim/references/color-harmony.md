# Colour Harmony: Reference

Read this when building or critiquing a palette. It maps directly onto the DNA
trait `color.harmony`. Sources were consulted on 2026-12-04 (listed at the end).

## Scheme types (as defined by the sources)
Angles are on a colour wheel. The sources use different wheels (RYB, RGB and
perceptual models), so treat angles as approximate.

| DNA value | Definition | Character |
|---|---|---|
| `monochromatic` | Tints, tones and shades of one hue (Color scheme; IxDF) | Calm and cohesive. Hierarchy has to come from value |
| `analogous` | A root colour and its neighbours, about 30° each side; one colour dominates (Color scheme; Harmony) | Described as "the simplest and most stable harmony" (Harmony) |
| `complementary` | Opposite hues (all three sources) | "Greatest visual tension" (Harmony). Use one as the field and the other as the accent |
| `split_complementary` | Base plus the two hues next to its complement, about 150° and 210° (Color scheme; IxDF) | The sources disagree: it keeps tension (Harmony) or softens it (IxDF) |
| `triadic` | Three hues 120° apart (all three) | Lively. Needs one dominant colour |
| `tetradic` | Two complementary pairs, rectangle or square (90°) (all three) | Rich but hard to balance (Harmony; IxDF) |
| `achromatic` | Black, white and greys, sometimes beiges (Color scheme) | The default for web text. Add one accent to get `neutral_plus_accent` |
| `polychromatic` | Many hues without a single scheme (BeHim term) | Use for deliberately exuberant styles, such as Memphis |
| `neutral_plus_accent` | An achromatic base plus one accent hue (BeHim term) | A common distinctive-but-restrained choice |

Colour has three components: hue, value (lightness) and saturation (chroma)
(IxDF). Most harmony problems are value problems, not hue problems.

## Using it in BeHim
1. Choose the scheme the DNA calls for, then assign **roles**: background,
   text, dominant, secondary, accent. IxDF suggests a proportional split such
   as 60-30-10. That proportion comes from the summarised part of the IxDF
   page, so treat it as a starting point, not a rule.
2. Check every text/background pair for WCAG contrast with
   `contrast_check.py` (added in Phase 4), or by calculation.
3. **Never use colour as the only signal of meaning.** Pair it with an icon,
   label or pattern (IxDF). Red/green distinctions fail for protanopia and
   deuteranopia; blue against yellow-orange is safer (IxDF).
4. Colour meaning is cultural. IxDF gives an example of light blue reading as
   mourning in one market. Ask about the audience's region when colour carries
   meaning.

## Caveat
Wikipedia notes the view that predictive harmony formulae are "fundamentally
unsound" and have limited practical application. Treat schemes as a vocabulary
for describing and varying palettes, not as a guarantee of beauty. Judge the
result in context.

## Sources
- Wikipedia, "Harmony (color)". https://en.wikipedia.org/wiki/Harmony_(color). Accessed 2026-12-04.
- Wikipedia, "Color scheme". https://en.wikipedia.org/wiki/Color_scheme. Accessed 2026-12-04.
- Interaction Design Foundation, "What is Color Harmony?". https://ixdf.org/literature/topics/color-harmony. Accessed 2026-12-04.
