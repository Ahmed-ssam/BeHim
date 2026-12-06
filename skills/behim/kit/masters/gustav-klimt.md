# Gustav Klimt

> Master `gustav-klimt` · creator, 1862 to 1918 · Vienna · mode `homage_with_distance` · architecture **gilded**
> Label key: **[doc]** stated by a consulted source · **[interp]** BeHim interpretation · **†** from the later part of a long article, read through a summary rather than verbatim; check before quoting

## Who, briefly
- [doc] A founding member and president of the Vienna Secession, 1897. (Wikipedia: Gustav Klimt)
- [doc] Co-founded *Ver Sacrum*, the Secession's official magazine (1898 to 1903), with Max Kurzweil. Koloman Moser was its chief designer; Alfred Roller designed the first cover. (Wikipedia: Ver Sacrum (magazine))
- [doc] Of the Secession artists, the one most influenced by Japanese art. (Wikipedia: Gustav Klimt)
- [doc] A golden phase in which many works include gold leaf. Pallas Athene (1898) is often called its first work and Judith I (1901) an early example.† (Wikipedia: Gustav Klimt)

## What the sources document
**Materials**
- [doc] *The Kiss*: oil with gold leaf, silver and platinum on canvas, 180 × 180 cm, a square. (Wikipedia: The Kiss)
- [doc] *Beethoven Frieze*: charcoal, graphite, chalk, pastel, casein colours, gold, silver, gilt stucco, and applied materials such as mother-of-pearl and brass buttons, mirror fragments, ground glass and semi-precious stones, on mortar over reed matting. 2.15 m high, 34.14 m long, made only for one exhibition. (Wikipedia: Beethoven Frieze)
- [doc] *Stoclet Frieze*: three mosaics for a dining room in Brussels (1905 to 1911) in marble, ceramic, gilded tiles, enamel, pearls and semi-precious stones. Two large figural panels face each other; a smaller geometric panel sits between them. (Wikipedia: Stoclet Frieze)
- [doc] He saw the mosaics of San Vitale in Ravenna in 1903; their flatness, he found, made the gold brilliant. (Wikipedia: The Kiss)

**Ornament and composition**
- [doc] *The Kiss*: a flat gold ground; the man's robe has geometric patterns with swirls, the woman's dress floral patterns; the spirals recall Bronze Age tendril motifs. (Wikipedia: The Kiss)
- [doc] The man's head sits very close to the top edge, a break with Western convention attributed to Japanese prints. (Wikipedia: The Kiss)
- [doc] The figure paintings emphasise flatness and decoration.† (Wikipedia: Gustav Klimt)
- [doc] The *Beethoven Frieze* mixes Ancient Greek, Byzantine, early medieval and Japanese styles. (Wikipedia: Beethoven Frieze)
- [doc] *Nuda Veritas* (1899) carries a Schiller quotation in stylised lettering. (Wikipedia: Gustav Klimt)

**Not documented by any source read:** a rule about square formats in general, the lettering style of *Ver Sacrum*, a fixed ornament vocabulary, colour other than gold. BeHim's use of these is interpretation.

## The hand [interp]
- **Gold is laid, not painted.** Leaf comes in small squares; each square catches light at a slightly different angle, so a gold field is a grid of near-identical squares, each a little tilted, with hairline seams. `gold_field` lays leaves on a jittered grid with a three-stop gradient per leaf. Flat yellow is never gold.
- **Ornament is inlaid.** Motifs sit *in* the gold like enamel or stone set into metal: hard edges, solid colour, a thin dark rim. No shading inside a motif.
- **Two speeds of drawing.** Pattern is precise and repetitive; the few living parts (a face, hands, here: the words) are quiet and flat. The contrast between dense ornament and an empty window is the whole effect.
- **Line** is a thin, even contour in black or deep brown. Spirals are drawn with a constant stroke; rectangles are filled, never outlined only.

## Composition [interp]
- A square or near-square panel, the gold filling it edge to edge.
- Ornament flows in vertical streams (stacked rectangles; chains of spirals; rows of ringed flowers), not as an even wallpaper. Streams leave calmer gold between them.
- One flat dark window holds the words, the way a face sits inside a robe. It is set high and off-centre, close to the top edge, echoing the head near the frame.
- Checker bands of black and ivory as borders, and tall narrow strips of lettering beside a panel.
- Gold is precious because it is rare on the page: dark ground (gold-night) or ivory ground carries most of the page; gold is reserved for the hero square, one band, feature tiles and the close.

## Colour, as material
| Role | gold-night | ivory-gold | Material |
|---|---|---|---|
| ground | `#15110b` | `#efe6cf` | night panel / gesso |
| gold, shadow → light | `#7d5b17` `#a37a28` `#c69c3a` `#f1d87e` | same | leaf at four angles |
| inlay | oxblood `#7a2a1d`, malachite `#2e6a4d`, lapis `#2b4f8c`, rose `#d8a3a0` | same | enamel and stones |
| ink | ivory `#f2e8cc` | `#1d160c` | |
- [interp] Inlay colours appear only in small pieces inside the gold, never as large fields. One stone colour may lead per section.

## Lettering
Ranks are Google Fonts popularity out of 1,961 (see METHOD.md). The "why" column is [interp], read from the specimens.
| Pair | Display (rank) | Text (rank) | Why |
|---|---|---|---|
| `megrim-wittgenstein` (default) | **Megrim** (898; Daniel Johnson) | **Wittgenstein** (1,348; Jörg Drees) | Megrim is a geometric display face built from thin strokes and arcs, close in spirit to the constructed capitals of Vienna around 1900; Wittgenstein is a sturdy roman with tall proportions |
| `bigelow-bona` | **Bigelow Rules** (1,440; Astigmatic) | **Bona Nova** (1,006; Capitalics, Mateusz Machalski, Andrzej Heidrich) | Bigelow Rules is a condensed, decorative display face for tall narrow strips; Bona Nova a warm book roman |
- [interp] Display in capitals, tracked open (about 0.08em), set in narrow columns. Never set the display face below about 22px: its thin strokes break.

## Devices
- Gold laid in tilted square leaves with seams · ornament in vertical streams · a flat window where the words live · square panels · black-and-ivory checker bands · a vertical strip of lettering · eye shapes, spirals, stacked rectangles and ringed flowers as inlay.
- [interp] Draw the inlay motifs from the brief's world (tools, plants, products) simplified to the same flat, rimmed shapes.

## Never
- Copy *The Kiss*, the *Beethoven Frieze*, *Adele Bloch-Bauer I* or the Stoclet tree of life, or any recognisable figure, couple or tree from them.
- Flat yellow standing in for gold; gold everywhere; shading or gradients inside inlay.
- Figures in robes as decoration.

## Translation
**Web (architecture `gilded`)**
- Hero: a left strip (eyebrow, vertical), a square `gold_field` with a dark window holding the h1, lead and actions, a right strip (facts, vertical). On phones the window drops below the gold.
- Sections are dark panels with a thin gold rule; feature tiles are small square gold fields, one motif each (`klimt_tile`). The statement sits on a gold band. The close repeats the gold at full width.
- Buttons: a gold plate with dark text in the text face (small capitals tracked open; the display faces are unreadable at button size), square corners. Links underline in gold.
- Tables: dark rows, gold hairlines, capitals in the head.

**Logo**: a small gold square, a black-and-ivory checker in one corner, one black spiral (`logo_mark`). With a wordmark: the name in the display face, capitals, tracked wide, gold on dark.

**Banner** (1200 × 630): a gold field with a dark window in the middle holding the name in tracked capitals and one line in the text face.

## Motion
One slow sweep of light crosses the gold on load, as if a candle passed, and the window opens. Nothing loops. Off under reduced motion.

## Voice
Measured, ceremonial, a little formal. Short declarative lines, as on a dedication. No exclamation marks.

## Becoming checklist
1. Does the gold read as leaf (tilted squares, seams, four tones), not as a gradient or flat yellow?
2. Is gold rare: one hero square, a band, tiles, the close, and dark or ivory everywhere else?
3. Do the words sit in one flat window, high and off-centre, with nothing behind them?
4. Do the ornament streams use motifs from the brief's world, flat and rimmed?
5. Is the display face set in capitals at 22px or more, in a narrow column?
6. Could anyone point to a specific Klimt painting this copies? If so, change it.

## Limits
Wikipedia only: the Metropolitan Museum essay returned HTTP 429 and was not read. Square formats, the colours beyond gold and the lettering are interpretation.

## References
- Wikipedia, "Gustav Klimt". https://en.wikipedia.org/wiki/Gustav_Klimt. Accessed 2026-12-04 (CC BY-SA 4.0, paraphrased).
- Wikipedia, "The Kiss (Klimt)". https://en.wikipedia.org/wiki/The_Kiss_(Klimt). Accessed 2026-12-04.
- Wikipedia, "Beethoven Frieze". https://en.wikipedia.org/wiki/Beethoven_Frieze. Accessed 2026-12-04.
- Wikipedia, "Stoclet Frieze". https://en.wikipedia.org/wiki/Stoclet_Frieze. Accessed 2026-12-04.
- Wikipedia, "Ver Sacrum (magazine)". https://en.wikipedia.org/wiki/Ver_Sacrum_(magazine). Accessed 2026-12-04.
- Not read: Metropolitan Museum, "Gustav Klimt", https://www.metmuseum.org/toah/hd/klim/hd_klim.htm (HTTP 429).
