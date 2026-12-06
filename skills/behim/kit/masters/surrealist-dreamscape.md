# Surrealist dreamscape

> Master `surrealist-dreamscape` · movement, from 1924 · Paris, then international · mode `homage_with_distance` · architecture **plain**
> Label key: **[doc]** stated by a consulted source · **[interp]** BeHim interpretation · **†** from the later part of a long article, read through a summary rather than verbatim; check before quoting
> Library profile: `library/movements/surrealism.md`

## Why a movement, not Dalí
The painters most people picture here (Dalí, Magritte, de Chirico, Tanguy) have
protected estates. `core/originality-policy.md` keeps such artists
**principle-only**, so this master never claims to be any one of them and never
uses their signature motifs. It works with what the sources document as shared
devices and *methods* of the movement: juxtaposition, the double image, raking
light and long shadows, dislocation in time and space. A method is a principle,
so it may be used with new subjects. This is how BeHim gets the *effect* a
viewer associates with Dalí (a precise, sunlit dream that should not exist)
without copying him.

## What the sources document
**The movement**
- [doc] Breton's Surrealist Manifesto, 1924; the term was coined by Apollinaire in 1917. (Tate; Wikipedia: Surrealism)
- [doc] Surprise, unexpected juxtapositions, non sequiturs, illogical or dreamlike scenes; magic and strange beauty in the unexpected and the uncanny. (Wikipedia: Surrealism; Tate)
- [doc] Breton took the juxtaposition idea from Pierre Reverdy (1918): the more distant and true the relation between two realities brought together, the stronger the image. (Wikipedia: Surrealism)
- [doc] Techniques: automatism, frottage, grattage, decalcomania, cadavre exquis; collage grew partly out of the ideal of startling juxtaposition.† (Tate; Wikipedia: Surrealism)

**The double image (a method)**
- [doc] The paranoiac-critical method, developed by Dalí from 1930 as an active alternative to automatism, organises unrelated elements around one obsessive idea. Its accessible visual form is the double image: one ambiguous picture recognised as two different things; repeating the operation gives a multiple image. (Wikipedia: Paranoiac-critical method)

**Light and space, from Metaphysical painting**
- [doc] Metaphysical painting shows deserted squares in raking light, tiny distant figures casting long shadows, and a sense of dislocation in time and space. Magritte and Dalí are said to use formal and thematic elements derived from it. (Wikipedia: Metaphysical painting)

**Not documented by any source read:** a Surrealist colour palette, horizon rules, sky treatment. Those are interpretation.

## The hand [interp]
- **Precise, not dreamy.** Edges are hard and clean; light is clear and directional. A soft blur reads as stock "dreamy", the opposite of the effect. Only clouds are soft.
- **Illusionistic depth.** Smooth graded sky (`linearGradient`), a plain that darkens toward the viewer, a far ridge, a carved cliff with one lit face. Objects are modelled with one light side and one shade side.
- **Shadows are the drawing.** Every object throws a shadow many times its own length, all raked the same way from a sun low on the horizon (`_shadow`). One shadow enters from outside the frame; its object is never shown.
- **Cloth against stone.** Soft drapery over a hard block; folds are soft-edged fills, never stroked lines.
- **Small, far, silent.** Objects are small against the plain and far apart.

## Composition [interp]
- Horizon low (about 60 to 70% down), leaving a vast sky where the words live.
- Three to five hard objects drawn from the brief's own world, placed where they do not belong: a plinth with cloth, a sphere, a wall with a door that holds the night, a stair to nowhere, an arch.
- The page is one day: noon at the top, a dusk band with a lone figure and an immense shadow, night at the close with stars and a lit opening.
- Captions and figure numbers like a museum catalogue ("fig. iii" in copperplate script).

## The double image, as a recipe [interp]
Use it for marks and heroes, never as a pun on someone else's work:
1. Pick the brief's two ideas (for a studio planning tool: a building and a calendar).
2. Find a silhouette both share (a façade grid and a month grid).
3. Draw one so that its shape, shadow or negative space *is* the other: the shadow of a plinth falls as the brand's initial; the windows of a wall form a calendar.
4. Keep both readings exact; if one needs a caption to be seen, redraw it.

## Colour
| Role | dusk | noon | Note |
|---|---|---|---|
| sky top → mid → glow | `#22345f` `#4c6590` `#f0d9a8` | `#5f8db3` `#b5ccd8` `#f4efd9` | graded, glow at the horizon |
| plain far → near | `#c7955a` `#6e4424` | `#d6bf96` `#9a6f45` | darker toward the viewer |
| shadow | `#2b1d16` | `#3f3038` | cool, never black |
| stone, cloth | `#e9dcc3`, `#f4efe4` | `#efe6d3`, `#ffffff` | |
| night, star | `#0f1a33`, `#f3e6c4` | `#1b2440`, `#f5ecd2` | |
| accent | `#22345f` | `#7f2b1b` | |
- [interp] Sections step from day to night through `--bg/--fg/--mut` ramps; text contrast is checked at every step.

## Lettering
Ranks are Google Fonts popularity out of 1,961 (see METHOD.md). The "why" column is [interp], read from the specimens.

| Pair | Display (rank) | Text (rank) | Accent (rank) | Why |
|---|---|---|---|---|
| `kalnia-fanwood` (default) | **Kalnia** (1,025; Frida Medrano) | **Fanwood Text** (875; Barry Schwartz) | **Monsieur La Doulaise** (716; Sudtipos) | Kalnia has a high-contrast, slightly strange construction: classical at a glance, odd on a second look, which is the movement's whole trick. Fanwood Text is a quiet book face; Monsieur La Doulaise a copperplate script for figure numbers |
| `castoro-linden` | **Castoro Titling** (1,390; Tiro Typeworks, John Hudson) | **Linden Hill** (1,419; Barry Schwartz) | **Monsieur La Doulaise** (716) | Titling capitals with an engraved, museum-label calm |
- [interp] The h1 is centred in the sky, light weight, sentence case. Leads and nav in italic. Script only for figure numbers and the signature-like "fig." mark, never for headings.

## Devices
- A deep plain with a low horizon and a vast sky · a low sun: long shadows all raked one way · small hard objects far apart · cloth over stone · an opening that holds the night in daylight · a shadow whose object is out of frame · the double image · a day passing down the page · catalogue captions and figure numbers.

## Never
- Melting clocks, bowler hats, floating apples, crutches, elephants on stilts, lobster telephones, ants, burning giraffes; steeply receding arcades with mannequins. These are specific artists' signature motifs.
- Copy any painting's composition.
- Purple-blue tech gradients, glowing orbs, floating 3D blobs; a hazy blur instead of hard, precise light.

## Translation
**Web (architecture `plain`)**
- Hero: `dream_scene` fills the screen (a tall version for portrait screens). The h1, lead, actions and facts sit centred in the sky over a soft radial shade for contrast. A "fig. i" mark at lower right.
- Sections descend from day to night. Features are catalogue plates (`dream_vignette`) with "fig. ii, iii…"; alternate plates drop lower, as if standing at different distances. The table is a paper sheet throwing a long shadow. Facts are museum labels with long shadows. A dusk band (`dream_dusk`) sits between day and night; the close is a night scene (`dream_night`).
- Buttons: a paper placard with a double inner frame, small capitals; secondary actions in italic.

**Logo**: a small square scene: night sky, a crescent moon, a stone sphere on a plain and its long shadow (`logo_mark`). A stronger hand-made mark uses the double-image recipe above.

**Banner** (1200 × 630): a dream scene with the name centred in the sky and the line in italic below.

## Motion
Shadows lengthen from their objects as the page loads; the hero text rises softly in sequence. Nothing loops. Off under reduced motion.

## Voice
Calm, precise, slightly uncanny: plain statements about things that should not be. No exclamation marks, no "magic".

## Becoming checklist
1. Is the light hard and the drawing precise, with no dreamy blur except clouds?
2. Do all shadows rake the same way, many times longer than their objects, with one from outside the frame?
3. Are the objects from the brief's own world, placed where they should not be?
4. Does the page pass from day to night as it scrolls?
5. Is any signature motif from the Never list present? Remove it.
6. If there is a double image, can both readings be seen without a caption?

## Limits
Movement-level sources only (Tate, Wikipedia). The MoMA learning page returned HTTP 403. Light, horizon and colour rules are interpretation, informed by the documented features of Metaphysical painting.

## References
- Tate, "Surrealism". https://www.tate.org.uk/art/art-terms/s/surrealism. Accessed 2026-12-04 (via the library profile).
- Wikipedia, "Surrealism". https://en.wikipedia.org/wiki/Surrealism. Accessed 2026-12-04 (CC BY-SA 4.0, paraphrased).
- Wikipedia, "Paranoiac-critical method". https://en.wikipedia.org/wiki/Paranoiac-critical_method. Accessed 2026-12-04.
- Wikipedia, "Metaphysical painting". https://en.wikipedia.org/wiki/Metaphysical_painting. Accessed 2026-12-04.
- Not read: MoMA, https://www.moma.org/learn/moma_learning/themes/surrealism/ (HTTP 403).
