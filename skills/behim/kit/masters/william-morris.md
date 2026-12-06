# William Morris

> Master `william-morris` · creator, 1834 to 1896 · England · mode `homage_with_distance` · architecture **tapestry**
> Label key: **[doc]** stated by a consulted source · **[interp]** BeHim interpretation · **†** from the later part of a long article, read through a summary rather than verbatim; check before quoting

## Who, briefly
- [doc] Born 24 March 1834 in Walthamstow; died 3 October 1896 in Hammersmith. He designed wallpapers, textiles, carpets, embroideries, tapestries, tiles and books (V&A). He was also a poet, novelist, translator and socialist, and he founded the Kelmscott Press in 1891 (Wikipedia).
- [doc] A leading figure of the Arts and Crafts movement, he championed handmade work against Victorian industry. The V&A quotes his maxim about owning nothing that is not useful or beautiful. (Wikipedia; V&A)

## What the sources document
**Pattern**
- [doc] His wallpapers were inspired by English gardens and hedgerows. (V&A)
- [doc] Plants named in his designs include jasmine, tulip, willow, honeysuckle, acanthus, African marigold, snakeshead and anemone. The birds include thrushes, a peacock, a dove and a woodpecker. (Wikipedia: William Morris textile designs)
- [doc] His 1893 rules: a pattern combines clear form and firm structure with richness of detail. Leave out any line or object the structure cannot explain. A logical sequence of form, or "growth", keeps the eye from tiring of the repeat. (Wikipedia: textile designs)
- [doc] Light outlines on dark grounds, for contrast.† (Wikipedia: textile designs)

**Block printing**
- [doc] Printed by hand from pear-wood blocks, with brass strips set in for fine lines. Each colour had its own block, often fifteen or more per design, and one design could take weeks to print. The same blocks printed both fabric and wallpaper. (Wikipedia: textile designs)
- [doc] He experimented with indigo and other natural dyes, and disliked commercial dyes that faded badly. (Wikipedia: textile designs)

**The Kelmscott page**
- [doc] Three typefaces: Golden Type, a 14-point roman after 15th-century Jenson-style types; Troy, an 18-point face Morris called semi-Gothic; and Chaucer, a 12-point version of Troy. (Wikipedia: Kelmscott Press)
- [doc] 15th-century proportions, with tightened word and line spacing. The inner margin was the smallest, and wide outer margins held shoulder-notes. (Kelmscott Press)
- [doc] Thick, dark ink from an iron hand press. Red was used for titles and shoulder-notes; other colours were tried and dropped. (Kelmscott Press)
- [doc] Morris designed woodblock borders and initials whose motifs resemble his wallpapers. The Chaucer used 14 large borders, 18 frames and 26 large initials. Early initials came out too dark or too large. (Kelmscott Press)
- [doc] Handmade paper, dampened before printing. (Kelmscott Press)

**Not documented by any source read:** repeat structures (no source names a turnover, half-drop or net), background density and layering, madder and weld, page sizes and exact margins, how borders were cut and set, and any ink colour beyond black and red.

## The hand [interp]
- **Pale outlines on a dark ground** around every leaf and flower, following the summarised point on light outlines.
- **Ribbed leaves**, each with a midrib and short side veins (`_morris_motif`).
- **A back layer** of fine scrolling foliage, in a tone just off the ground, lies under the main stems so no ground is left bare.
- **Flat colour, as if block-printed.** Each colour is a separate flat area, and there are few of them.
- **Woodcut**: a pale vine and rosettes cut from a dark block, for borders and initials (`woodcut_border`, `woodcut_initial`).

## Composition [interp]
- A turnover repeat: half a tile, mirrored about its centre, then wrapped (`morris_pattern`). An ogee stem gives the firm structure, a large flower sits on the axis, and a rosette sits at every corner. The turnover is BeHim's choice; no source names the structures he used.
- The hero is a leaf of print inside a woodcut border, laid on the dense repeat. It has a text column with a decorated initial and a red title, and red shoulder-notes in the wide outer margin.
- Each section is a text column with a red shoulder-note in the outer margin. A band of the repeat follows every second section, and the statement is framed in the woodcut border.
- The pattern never sits behind text: the leaf is paper.

## Colour
| Role | indigo | willow |
|---|---|---|
| ground (pattern) | `#1f2f45` | `#2c4232` |
| block (borders, initials) | `#1c2430` | `#22281f` |
| paper | `#f1e8d6` | `#f2ead8` |
| ink, muted | `#1d1a17`, `#4b4339` | `#1e1c18`, `#4a4438` |
| red (titles, shoulder-notes) | `#a3271c` | `#9e2b1f` |
| outline | `#e9dcc0` | `#e6dcbf` |
| leaf, leaf 2 | `#5d7a4e`, `#3f5a3b` | `#8a9a5b`, `#5f7445` |
| madder, madder 2 | `#b0473a`, `#d27a5f` | `#b65a45`, `#dd9a72` |
| weld | `#d8b44a` | `#dcc05a` |
- [interp] "Madder" and "weld" are BeHim's names for a red and a yellow, after natural dyes; no source read names them. Text is black and red only, as on a Kelmscott page.

## Lettering
Ranks are Google Fonts popularity out of 1,961 (see METHOD.md). The "why" column is [interp], read from the specimens. There is no accent face: shoulder-notes are the text face, upright, in red.

| Pair | Display (rank) | Text (rank) | Why |
|---|---|---|---|
| `texturina` (default) | **Texturina** (1,446; Guillermo Torres, Omnibus-Type) | **Brawler** (1,032; Cyreal) | A gothic text letter softened toward roman, semi-Gothic in the documented sense without copying Troy. Brawler is a sturdy, dark old-style serif that holds up like thick ink |
| `grenze` | **Grenze Gotisch** (796; Omnibus-Type) | **IM Fell DW Pica** (993; Igino Marini) | Blackletter with roman proportions, over an old printing type with an uneven, inked edge |
- [interp] Titles are red, set tight. The first letter of the hero title and of each intro is a decorated initial, but the letter stays real text: the woodcut block is drawn behind it.

## Devices
- A dense all-over repeat with no bare ground · pale outlines on a dark ground · a page set like a Kelmscott leaf: a narrow inner margin and a wide outer margin with red shoulder-notes · red for titles and notes, black for text · woodcut borders, blocks and decorated initials · a turnover repeat with a firm, visible structure.

## Never
- Copying a named Morris pattern, or drawing a thrush with strawberries.
- Pattern behind body text.
- A third ink colour in the text.
- Loose, airy layouts: the page is dense.

## Translation
**Web (architecture `tapestry`)**
- Hero: the repeat fills the field. A paper leaf sits on it inside a woodcut border (`border-image`), with a text column holding a decorated initial, the red title, the lead and the actions. The hero facts are red notes in the outer margin.
- Each section is a text column with a red shoulder-note; the intro opens with a decorated initial. Features are flower blocks with red titles, three to a row. Steps carry red numbers. Facts run in two columns like a list. The statement is framed in the woodcut border. A band of the repeat follows every second section.
- The close is a deeper band of the repeat, then the closing words on paper.
- Buttons are solid black blocks: bold text, square corners.

**Logo**: a flower block, one plant drawn symmetrically on the dark ground inside a pale frame (`flower_block`).

**Banner** (1200 × 630): the repeat across the whole banner, with a paper leaf in a dark frame holding the name in red and the line in black.

## Motion
None beyond a soft fade of the leaf: a printed page does not move. Off under reduced motion.

## Voice
Plain, sturdy and unhurried. Concrete nouns, like a workshop's notice.

## Becoming checklist
1. Is the repeat dense, with no bare ground, and is its structure visible (stem, axis flower, corners)?
2. Are outlines pale on a dark ground, and the colours flat, as if block-printed?
3. Is the text set like a Kelmscott leaf, a column with a wide outer margin of red shoulder-notes?
4. Is the text black and red only, and never on the pattern?
5. Do the borders and initials look cut from a block, with the initial still real text?
6. Could anyone point to a named Morris pattern this copies? If so, change it.

## Limits
Sources: the V&A and three Wikipedia articles. The Kelmscott Press and textile-designs articles were read verbatim only for roughly their first 40,000 characters, and † marks a point from the rest. No source documents repeat structure or density, so BeHim's turnover repeat is interpretation. Madder and weld are names, not documented dyes.

## References
- Victoria and Albert Museum, "Introducing William Morris". https://www.vam.ac.uk/articles/introducing-william-morris. Accessed 2026-12-04.
- Wikipedia, "William Morris". https://en.wikipedia.org/wiki/William_Morris. Accessed 2026-12-04 (CC BY-SA 4.0, paraphrased).
- Wikipedia, "Kelmscott Press". https://en.wikipedia.org/wiki/Kelmscott_Press. Accessed 2026-12-05 (CC BY-SA 4.0, paraphrased).
- Wikipedia, "William Morris textile designs". https://en.wikipedia.org/wiki/William_Morris_textile_designs. Accessed 2026-12-05 (CC BY-SA 4.0, paraphrased).
