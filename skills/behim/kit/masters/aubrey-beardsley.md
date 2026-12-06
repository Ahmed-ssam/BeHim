# Aubrey Beardsley

> Master `aubrey-beardsley` · creator, 1872 to 1898 · London · mode `homage_with_distance` · architecture **book**
> Label key: **[doc]** stated by a consulted source · **[interp]** BeHim interpretation · **†** from the later part of a long article, read through a summary rather than verbatim; check before quoting

## Who, briefly
- [doc] His first commission was a deluxe edition of *Le Morte d'Arthur* (J. M. Dent, 1893). (Wikipedia: Aubrey Beardsley)
- [doc] First art editor of *The Yellow Book*; he drew the covers of its first four volumes and is credited with the idea of the yellow cover. (Wikipedia: Aubrey Beardsley; The Yellow Book)
- [doc] Oscar Wilde commissioned him to illustrate the first English edition of *Salome* (1894): ten plates, plus a peacock-feather cover design and decorated borders for the title and contents pages. (Wikipedia: The Peacock Skirt)
- [doc] His contribution to Art Nouveau and to poster styles is called significant. (Wikipedia: Aubrey Beardsley)

## What the sources document
**Medium and reproduction**
- [doc] Black ink drawings, black and white on a white ground; most of his images are in ink. (Wikipedia: Aubrey Beardsley)
- [doc] *The Peacock Skirt* is a pen-and-ink drawing. It was first reproduced as a wood engraving by Carl Hentschel in 1894; later editions used a photographic line block, in which the drawing was photographed and the negative used to make a light-sensitive printing plate. (Wikipedia: The Peacock Skirt)

**Line and mass**
- [doc] Large dark areas set against large blank ones, and areas of fine detail against areas with none. (Wikipedia: Aubrey Beardsley)
- [doc] Refined, curving lines, influenced by Japanese woodblock prints; Whistler's Peacock Room also influenced *The Peacock Skirt*. (Wikipedia: The Peacock Skirt)
- [doc] A stylised peacock-feather pattern on robe and headdress; feathers drape down the back. (Wikipedia: The Peacock Skirt)
- [doc] His black ink drawings were influenced by Japanese woodcuts. (Wikipedia: Aubrey Beardsley)

**The book page**
- [doc] *The Yellow Book*'s layout used abundant white space and lavish margins, and gave each work its own title page; its layout is said to owe a debt to Whistler. (Wikipedia: The Yellow Book)
- [doc] His signature on the *Salome* engravings is a stylised mark of parallel lines; in 1892 he used a Japanese-influenced mark, sometimes with "A.B." in capitals. (Wikipedia: The Peacock Skirt; Aubrey Beardsley)

**Not documented by any source read:** stippled or dotted lines, plant-form ornament, the borders and initials of *Le Morte d'Arthur*, his lettering. BeHim's use of these is interpretation.

## The hand [interp]
- **Ink or paper, nothing between.** No greys, no tints, no gradients, no shadows. A tone is made only by the density of lines or dots.
- **The mass.** One large black shape sweeps across white, never spread evenly. It has a long, swelling edge, like a robe or a wave seen from far off (`ink_plate`, `.bd-mass`).
- **White inside black.** Hairlines in paper colour run inside the black mass, following its flow, with feather-like eyes (layered teardrops ringed by fine barbs) set into it.
- **The line** is fine and even, drawn with a steel pen: curving, unbroken, no taper. Dotted outlines (stipple) trace some edges as a lighter alternative to a solid line.
- **Whiplash stems** rise from a corner and end in small spiral blooms.

## Composition [interp]
- The page is a book opening: a framed plate on one side, the title page on the other.
- Plates have a double hairline frame and a caption under them ("Plate I"). The black mass enters from one edge and leaves a large white field.
- Lavish margins, as documented for *The Yellow Book*: generous white around everything.
- Sections are chapters with Roman numerals; the first paragraph opens with an initial in a black square; fleurons sit between sections.
- Facts are set like a table of contents, label and value joined by dotted leaders.

## Colour
| Role | ink | nocturne |
|---|---|---|
| paper | `#f6f2e8` | `#0f0e0d` |
| ink | `#0d0c0b` | `#efe9dc` |
| muted (text only) | `#3b3833` | `#c4bdaf` |
- [interp] Two colours. `muted` exists only for long text, never in drawings. *Nocturne* inverts the plate: paper lines on an ink ground. Pages may borrow one flat colour for a cover band only if the brief asks for it (yellow, in homage to the cover idea).

## Lettering
Ranks are Google Fonts popularity out of 1,961 (see METHOD.md). The "why" column is [interp], read from the specimens.

| Pair | Display (rank) | Text (rank) | Why |
|---|---|---|---|
| `unicase-rosarivo` (default) | **Cormorant Unicase** (863; Christian Thalmann) | **Rosarivo** (976; Pablo Ugerman) | Cormorant Unicase mixes capital and small-capital forms in one height, an odd, bookish elegance close to the decorative title lettering of the 1890s; Rosarivo is a slanted-feeling, calligraphic book face |
| `fell` | **IM Fell Double Pica SC** (1,510; Igino Marini) | **IM Fell French Canon** (1,148; Igino Marini) | Revivals of the Fell types with the uneven ink spread of old letterpress, for a darker, older book |
- [interp] Titles in the display face at moderate size; italics of the text face for leads and captions. Small capitals for chapter labels.

## Devices
- One large black mass against white · white hairlines inside the black · stippled outlines · feather eyes set into the mass · whiplash stems with spiral blooms · framed plates with a double hairline and a caption · initials in black squares · contents-page leaders · fleurons · strictly two colours.

## Never
- Redraw *The Peacock Skirt*, *The Climax* or any *Salome* plate, or the peacock head and figure from them; the artist's signature mark.
- Grotesques, erotica, caricatured faces.
- Grey, tints, gradients or drop shadows; filling the page evenly with pattern.

## Translation
**Web (architecture `book`)**
- Hero: a book opening: a framed plate (`ink_plate`, wide on desktop and tall on phones) and a title page with the h1, a fleuron, the lead in italics and the actions. A caption below: "Plate I" and the facts.
- Sections are chapters (`bd-sec`): a Roman numeral label, a title in the display face, an initial box on the first paragraph, fleurons between chapters. The statement is an inverted slab (paper type on ink). Facts are leaders.
- Buttons: solid ink rectangles with paper text in small capitals; secondary actions are underlined text.
- Tables: hairline rules, small-capital heads, no fills.

**Logo**: the initial in the display face, paper on an ink square with a hairline inner frame (`initial_box`). With a wordmark: the name in the display face beside it.

**Banner** (1200 × 630): a plate with the black mass on the right and the name and line on the white at left.

## Motion
Hairlines draw themselves once, as a pen would (`pathLength` with a dash offset). Nothing else moves. Off under reduced motion.

## Voice
Elegant, dry, exact. Long sentences are allowed if they are clean; wit over enthusiasm.

## Becoming checklist
1. Only ink and paper in every drawing: no grey anywhere?
2. One large black mass, unevenly placed, with white hairlines inside?
3. Lavish margins and real white space around the plate and the text?
4. Chapters, initials, fleurons and leaders: does it read as a book?
5. Are lines fine and even, with stipple used for lighter edges?
6. Could anyone point to a specific Beardsley plate this copies? If so, change it.

## Limits
Wikipedia only: the Tate and V&A pages returned HTTP 404. Stipple, plant ornament and lettering are interpretation.

## References
- Wikipedia, "Aubrey Beardsley". https://en.wikipedia.org/wiki/Aubrey_Beardsley. Accessed 2026-12-04 (CC BY-SA 4.0, paraphrased).
- Wikipedia, "The Yellow Book". https://en.wikipedia.org/wiki/The_Yellow_Book. Accessed 2026-12-04.
- Wikipedia, "The Peacock Skirt". https://en.wikipedia.org/wiki/The_Peacock_Skirt. Accessed 2026-12-04.
- Not read: Tate, https://www.tate.org.uk/art/artists/aubrey-beardsley-731 (HTTP 404); V&A, https://www.vam.ac.uk/articles/aubrey-beardsley-an-introduction (HTTP 404).
