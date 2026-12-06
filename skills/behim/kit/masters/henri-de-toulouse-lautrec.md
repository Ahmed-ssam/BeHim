# Henri de Toulouse-Lautrec

> Master `henri-de-toulouse-lautrec` · creator, 1864 to 1901 · Paris · mode `homage_with_distance` · architecture **poster**
> Label key: **[doc]** stated by a consulted source · **[interp]** BeHim interpretation · **†** from the later part of a long article, read through a summary rather than verbatim; check before quoting

## Who, briefly
- [doc] Commissioned by the Moulin Rouge, which opened in 1889, to make a series of posters; he also made posters for other cafés and cabarets, among them the Café des Ambassadeurs and Aristide Bruant. (Wikipedia: Henri de Toulouse-Lautrec)
- [doc] His figures rest on a strongly linear approach that emphasises contour; his style drew on Japanese ukiyo-e.† (Wikipedia: Henri de Toulouse-Lautrec)
- [doc] Subjects from working life and Paris nightlife; many works can be called drawings in coloured paint.† (Wikipedia: Henri de Toulouse-Lautrec)

## What the sources document
**Lithography, the medium**
- [doc] Lithography is planographic: the image is drawn on stone with a greasy medium such as crayon and fixed with gum arabic and weak acid, so ink holds only where drawn. (Wikipedia: Lithography)
- [doc] Colour lithography used a separate stone for each colour, printed in separate passes; keeping them aligned was the hard part. The method suited large flat areas of colour and produced the typical posters of the period. (Wikipedia: Lithography)
- [doc] His prints combine crayon, brush, spatter and scraper: the *Divan Japonais* poster (1892 to 1893) in four colour layers of crayon, brush, spatter and transferred screen; *Jane Avril* (1893) in five colours; *The Box with the Gilded Mask* (1894) with crayon, brush, spatter and scraper; a brush lithograph in a light olive green.† (Wikipedia: Henri de Toulouse-Lautrec)

**The first poster**
- [doc] *Moulin Rouge: La Goulue* (1891), his first lithograph: a bold four-colour print, about 3,000 copies, 170 × 118.7 cm. (Wikipedia: Moulin Rouge: La Goulue)
- [doc] The audience is reduced to silhouettes, evoking Japanese art; the club's name is repeated three times; the dancer's white petticoats are a few lines on bare paper. (Wikipedia: Moulin Rouge: La Goulue)

**Not documented by any source read:** cropping by the frame, diagonal floors, hand-lettering integrated in the picture, a general palette. BeHim's use of these is interpretation.

## The hand [interp]
- **Contour first.** Forms are bounded by a confident, slightly irregular line; fill is flat. `hand_poly` plus a displacement filter gives every edge a hand-cut wobble, never a ruler edge.
- **Spatter** (documented above) speckles colour where one flat meets another: `spatter` scatters hundreds of fine dots biased toward one side of a field.
- **Bare paper is a colour.** Whites are the paper left unprinted, so the paper tone (`#f0e4c8`) is a working colour, not a background.
- **Off-register stones.** A colour printed a little off its black: the brand initial is printed in vermilion and again in black, shifted by a few pixels.
- **Lettering is drawn, not typeset.** Each word of the h1 sits on its own slightly tilted baseline (`words()` with `--r`, `--y`), as letters drawn on stone.

## Composition [interp]
- The hero is a poster: one picture, words lettered into it at top left, a large black form cropped by the right edge (here the brand's initial, so no figure is copied).
- A steep floor diagonal crossing the poster, with plank lines raking toward the viewer; a yellow field above it; a gaslight globe with halo rings.
- Name repetition, as on the first poster: the brand name may appear more than once in the hero (nav, poster, band) as a rhythm.
- Sections are bills pasted on a wall: each a flat colour with a torn, uneven top edge (`clip-path` with a jittered polygon), overlapping the one above by a few pixels.
- Small things tilt (tickets, bills, buttons) by a degree or two; text blocks never rotate.

## Colour, as stone
| Role | cabaret | absinthe | Note |
|---|---|---|---|
| paper | `#f0e4c8` | `#ece5cc` | unprinted stock |
| yellow | `#e2b33c` | `#d9c25b` | the poster field |
| olive | `#6e6a2e` | `#4f6b3a` | floors, statement bill |
| vermilion | `#c4381e` | `#b5302a` | the offset initial, the main action, highlights |
| black | `#17130f` | `#141210` | contour, cropped forms, bands |
| flesh, slate | `#ebc9a2`, `#56677e` | `#e7c6a9`, `#3f5b6f` | bills |
- [interp] Each bill takes one stone colour; at most four colours plus black and paper on any screen, as four or five stones would allow.

## Lettering
Ranks are Google Fonts popularity out of 1,961 (see METHOD.md). The "why" column is [interp], read from the specimens.

| Pair | Display (rank) | Text (rank) | Why |
|---|---|---|---|
| `henny-della` (default) | **Henny Penny** (1,153; Brownfox) | **Della Respira** (912; Nathan Willis) | Henny Penny's letters vary in weight and sit unevenly, like lettering drawn by hand on stone; Della Respira is a roman with a period flavour |
| `galindo-average` | **Galindo** (1,420; Astigmatic) | **Average** (935; Eduardo Tunni) | Galindo is chunky and hand-cut, for a louder bill; Average is an even, readable roman |
- [interp] Henny Penny's ascenders are tall: give it a line-height of at least 1.15 and let words tilt no more than about 1.5°, or lines collide. Never set it below about 20px.

## Devices
- Lettering on uneven baselines · flat stone colours with hand-cut edges · a steep floor diagonal with planks · spatter where flats meet · a cropped black form at the edge · a red shape printed off register behind the black · a gaslight globe with halo rings · sections as bills with torn edges · tickets with dashed borders.

## Never
- Redraw *La Goulue*, *Jane Avril*, *Aristide Bruant* or *Divan Japonais*, or any recognisable performer, silhouette crowd or composition from them.
- The artist's own monogram; can-can dancers, top hats or absinthe glasses as decoration.
- Gradients, soft shadows and glassy surfaces: everything is printed flat.

## Translation
**Web (architecture `poster`)**
- Hero: `poster_scene` fills the screen (a tall version for portrait screens). The h1 is lettered at top left word by word; the lead sits on a black band; actions are a vermilion stamp button with a hard black offset shadow and a paper ticket; facts are dashed tickets.
- Sections are bills (`lt-bill`): flat colour, torn top edge, headings in tilted words. Features are small bills with a big Roman numeral printed off register (`bill`). The statement is a large olive bill with the key phrase on vermilion. Facts are dashed paper tickets.
- The close is a yellow bill with spatter.
- Buttons: flat vermilion or black, a degree of tilt, a hard offset shadow; hover nudges the shadow.
- Tables: a paper sheet with a black border and a hard shadow; black head row in the display face.

**Logo**: a yellow, hand-cut rounded shape with the initial in the display face in black over vermilion, offset (`logo_mark`). With a wordmark: the name in the display face, black, on a slight tilt.

**Banner** (1200 × 630): the poster scene with the name lettered at top left on a −4° baseline and the line on a black band.

## Motion
Headline words drop onto the stone one by one with a small extra tilt that settles, once. Bands fade in after. Off under reduced motion.

## Voice
Lively, immediate, a little brash: the voice of a bill on a wall. Short lines, strong verbs, the name said more than once.

## Becoming checklist
1. Are all edges hand-cut (no ruler-straight fields), with spatter where flats meet?
2. Is the h1 lettered into the poster, word by word, readable with no collisions?
3. Is there one big cropped black form and one off-register colour?
4. Four stone colours or fewer, plus black and paper, on any screen?
5. Do sections read as bills pasted on a wall?
6. Could anyone point to a specific Lautrec poster this copies? If so, change it.

## Limits
The Metropolitan Museum essay returned HTTP 429 and was not read. Several technique facts come from the later part of the Wikipedia biography, read through a summary (marked †). Cropping, floors and lettering are interpretation.

## References
- Wikipedia, "Henri de Toulouse-Lautrec". https://en.wikipedia.org/wiki/Henri_de_Toulouse-Lautrec. Accessed 2026-12-04 (CC BY-SA 4.0, paraphrased).
- Wikipedia, "Moulin Rouge: La Goulue". https://en.wikipedia.org/wiki/Moulin_Rouge:_La_Goulue. Accessed 2026-12-04.
- Wikipedia, "Lithography". https://en.wikipedia.org/wiki/Lithography. Accessed 2026-12-04.
- Not useful: https://en.wikipedia.org/wiki/Divan_Japonais redirects to the venue's article, which says nothing about the poster.
- Not read: Metropolitan Museum, https://www.metmuseum.org/toah/hd/laut/hd_laut.htm (HTTP 429).
