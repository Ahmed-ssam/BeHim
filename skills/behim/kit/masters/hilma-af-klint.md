# Hilma af Klint

> Master `hilma-af-klint` · creator, 1862 to 1944 · Stockholm · mode `homage_with_distance` · architecture **temple**
> Label key: **[doc]** stated by a consulted source · **[interp]** BeHim interpretation · **†** from the later part of a long article, read through a summary rather than verbatim; check before quoting

## Who, briefly
- [doc] Her first abstract series dates from 1906. *The Paintings for the Temple* were made from 1906 to 1915 in two phases, with a break from 1908 to 1912. The article gives 196 works for the series, though a letter quoted on the same page gives 111. (Wikipedia: Hilma af Klint)
- [doc] With The Five, a group of women linked to Theosophy and séances, she made automatic drawings from as early as 1896. She wrote that the Temple paintings came through her without preliminary drawings. (Wikipedia: Hilma af Klint)
- [doc] She asked that the work stay unseen until twenty years after her death. She exhibited only a few times in her life, mostly at spiritual gatherings. The Hilma af Klint Foundation owns more than 1,200 works; Moderna Museet has a permanent room for her (2018 agreement). (Wikipedia: Hilma af Klint)

## What the sources document
**Scale and material**
- [doc] *The Ten Largest* (1907), about 240 × 320 cm each, describe the stages of life from early childhood to old age. The Temple paintings are mostly oil; later work also uses watercolour, and later paintings are much smaller. (Wikipedia: Hilma af Klint)

**Series and numbering**
- [doc] *The Swan* and *The Dove* are series within the Temple paintings, said to stand for transcendence and love; *Primordial Chaos* is a group. (Wikipedia: Hilma af Klint)
- [doc] Titles follow a group-and-number pattern, for example "Group IX/SUW, The Swan, No. 1".† (Wikipedia: Hilma af Klint)

**Vocabulary**
- [doc] Symbols, letters and words; symmetrical dualities (up and down, in and out, male and female); a segmented circle; a helix split into lightly painted spectral colours. (Wikipedia: Hilma af Klint)
- [doc] Grids, circles, spirals and petal-like forms, sometimes diagrammatic, sometimes biomorphic; spirals recur. Her studies of shells and flowers fed the work. (Wikipedia: Hilma af Klint)

**Colour with meaning**
- [doc] Blue for the female spirit, yellow for the male, pink and red for physical and spiritual love; colour was meant metaphorically. (Wikipedia: Hilma af Klint)

**Not documented by any source read:** the palette of *The Ten Largest* (BeHim's lilac and salmon grounds are interpretation), tempera, paper supports. The Ten Largest article returned 404; the Guggenheim and Moderna Museet pages had no description of the works.

## The hand [interp]
- **Flat, even colour with soft edges.** Paint laid in large calm areas; edges are clean but not ruled. No texture, no shadow.
- **Drawn diagrams.** Circles are concentric and exact; spirals grow from the centre at a steady pitch (`spiral_path`); petals are identical and evenly spaced. It looks measured, like a botanical or geometric plate.
- **Small handwritten words** placed inside the diagrams, as labels on a chart (`textPath` letters, the accent face Felipa).
- **Halves.** A disc is split down the middle into yellow and blue: the duality made visible.

## Composition [interp]
- One vertical axis down the centre of the page (a 1px line), with strict mirror symmetry about it.
- The hero: a disc on each side of the title, the right disc a mirror image of the left.
- Steps climb the axis, alternating left and right, each numbered in a coloured circle on the axis.
- Facts are mirrored: label right-aligned on the left of the axis, value left-aligned on the right.
- Numbered series: features are "No. 1", "No. 2", each its own disc variant (six variants, then they repeat).
- Large calm grounds (lilac or salmon) with one deep colour for ink; small saturated yellow and blue in the discs only.

## Colour, with meaning
| Role | lilac | salmon | Meaning |
|---|---|---|---|
| ground, ground 2 | `#d3bfdc`, `#e8dcea` | `#efb29b`, `#f6d3c2` | the calm field |
| deep (ink of headings, buttons) | `#4e3566` | `#3f2a4f` | |
| yellow | `#eab54b` | `#f0c35a` | male, per the documented meaning |
| blue | `#7e9fc0` | `#6f93b8` | female |
| salmon | `#e8957f` | `#d9705c` | love |
| cream, green | `#f5ecdb`, `#9db07a` | `#f8eedd`, `#8fa66c` | discs, petals |
| ink | `#2a2131` | `#2c1f2a` | |
- [interp] Use yellow and blue together, as halves. Never put body text on yellow or salmon.

## Lettering
Ranks are Google Fonts popularity out of 1,961 (see METHOD.md). The "why" column is [interp], read from the specimens.

| Pair | Display (rank) | Text (rank) | Accent (rank) | Why |
|---|---|---|---|---|
| `ysabeau` (default) | **Ysabeau SC** (1,141; Christian Thalmann) | **Ysabeau** (1,324) | **Felipa** (1,547; Fontstage) | Ysabeau is a humanist sans with a calligraphic, slightly flared stroke: modern enough to feel abstract, warm enough to feel written. Its small-capital cut gives quiet, tracked titles. Felipa is a handwriting face for the small labels in the diagrams |
| `sedan` | **Sedan SC** (1,605; Sebastián Salazar) | **Sedan** (1,549) | **Felipa** (1,547) | A serif alternative with small capitals, for a more archival, notebook feel |
- [interp] Titles centred on the axis, in small capitals, tracked wide (about 0.2em), light weight. Notes and numbers in Felipa.

## Devices
- One vertical axis and strict mirror symmetry · discs split into yellow and blue halves · spirals from the centre · petal rosettes and dotted rings · small handwritten labels in the diagrams · numbered series · mirrored definition lists.

## Never
- Copy the composition of any Temple painting, *The Ten Largest*, the *Altarpieces* or *The Swan*.
- Spiritual or occult claims in the copy; messages "from beyond".
- Pastel mush: keep one deep colour for text; no gradients; no asymmetry in the hero.

## Translation
**Web (architecture `temple`)**
- Hero: disc, title, disc, mirrored about the axis (`temple_disc`); the title block sits on the ground colour so the axis line stops behind it. Facts as a mirrored pair under the actions. On phones one disc sits above the title.
- Sections are centred on the axis with a handwritten note above each heading. Features are small discs with "No. N". Steps climb the axis. The statement highlights its key phrase with a yellow underline band. Facts mirror about the axis.
- The close is the deep colour with one disc and a yellow button.
- Buttons: deep colour pills with tracked small capitals; secondary actions are underlined text.
- Tables: a cream sheet with ink rules and dotted row lines; tags as pills.

**Logo**: a cream disc split into yellow and blue halves with a deep spiral over them (`logo_mark`). With a wordmark: the name in small capitals, tracked wide, centred under the disc.

**Banner** (1200 × 630): one disc centred on the ground, a cream band across it holding the name in tracked capitals, the line below.

## Motion
Discs turn a few degrees into place and spirals draw outward from the centre, once. Off under reduced motion.

## Voice
Calm, clear, almost instructional, like notes on a chart. Plain words, no mysticism.

## Becoming checklist
1. Is the page mirror-symmetric about one axis, hero included?
2. Do yellow and blue appear together as halves, used for meaning rather than decoration?
3. Are the diagrams exact: concentric, evenly spaced, spirals at a steady pitch?
4. Are the small labels handwritten (accent face) and the titles in tracked small capitals?
5. Is body text always on the calm ground in the deep or ink colour?
6. Could anyone point to a specific af Klint painting this copies? If so, change it.

## Limits
One substantive source (Wikipedia). The Ten Largest article returned 404; the Guggenheim and Moderna Museet pages carried no description of the works. Palettes and the temple layout are interpretation.

## References
- Wikipedia, "Hilma af Klint". https://en.wikipedia.org/wiki/Hilma_af_Klint. Accessed 2026-12-04 (CC BY-SA 4.0, paraphrased).
- Read, no usable content: Guggenheim, "Hilma af Klint: Paintings for the Future", https://www.guggenheim.org/exhibition/hilma-af-klint; Moderna Museet, https://www.modernamuseet.se/stockholm/en/exhibitions/hilma-af-klint/. Accessed 2026-12-04.
- Not read: https://en.wikipedia.org/wiki/The_Ten_Largest (HTTP 404).
