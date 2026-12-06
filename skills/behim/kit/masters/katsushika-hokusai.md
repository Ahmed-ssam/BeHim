# Katsushika Hokusai

> Master `katsushika-hokusai` · creator, 1760 to 1849 · Edo (Tokyo) · mode `homage_with_distance` · architecture **album**
> Label key: **[doc]** stated by a consulted source · **[interp]** BeHim interpretation · **†** from the later part of a long article, read through a summary rather than verbatim; check before quoting

## Who, briefly
- [doc] An ukiyo-e artist. His series *Thirty-Six Views of Mount Fuji* was published by Nishimura Yohachi; its first print is dated about 1829 to 1832. (Wikipedia: Hokusai; Thirty-six Views; The Great Wave)
- [doc] Woodblock prints were made by a team: the artist drew, a carver cut the blocks, a printer printed, a publisher paid and sold. (Wikipedia: The Great Wave; Woodblock printing in Japan)
- [doc] *Hokusai Manga*: sketchbooks of people, animals, plants, Buddhist figures and the supernatural, block-printed in black, grey and a pale flesh tone; ten volumes appeared from 1814 to 1819, more later. (Wikipedia: Hokusai Manga)
- [doc] Japonisme: the Goncourts named the Fuji album as an inspiration for Impressionist landscape; van Gogh, Monet and Debussy are said to have been influenced by *The Great Wave*. (Wikipedia: Thirty-six Views; The Great Wave)

## What the sources document
**Pigment**
- [doc] Prussian blue reached Japan from Europe shortly before the series, and Hokusai used it extensively. (Wikipedia: Thirty-six Views) It was imported through the Dutch from about 1820 and in quantity from 1829; before it, the usual blue was indigo, which fades quickly.† (Wikipedia: The Great Wave)
- [doc] In worn impressions, pinks and yellows in the sky fade first.† (Wikipedia: The Great Wave)

**The process**
- [doc] The design is drawn on thin paper, pasted face down on a close-grained block such as cherry, and carved through, so the drawing is destroyed. (Wikipedia: Woodblock printing in Japan; Thirty-six Views)
- [doc] Each colour has its own block; the key block carries the outlines. (Wikipedia: Thirty-six Views) *The Great Wave* used at least seven blocks.† (Wikipedia: The Great Wave)
- [doc] Two registration marks (*kentō*) are cut into each block and the paper is laid into them. Inks are water-based. (Wikipedia: Woodblock printing in Japan)
- [doc] *Bokashi*, a colour gradation, is wiped by hand onto the block. (Wikipedia: The Great Wave)

**Format and composition**
- [doc] *The Great Wave* is a horizontal (*yoko-e*) print in *ōban* size, about 25 × 37 cm. (Wikipedia: The Great Wave)
- [doc] Fuji often sits in the distance; in *The Great Wave* it is blue with white highlights, seen behind a wave whose curve forms a spiral through the centre. (Wikipedia: Thirty-six Views; The Great Wave)
- [doc] The print joins Japanese composition with perspective learned from European prints. Hokusai studied Western perspective in the 1790s.† (Wikipedia: The Great Wave)
- [doc] The foam's small curves repeat the large wave's curves; the crest breaks into claw-like detail. (Wikipedia: The Great Wave)
- [doc] The title sits in a rectangular cartouche at upper left, with the signature beside it. (Wikipedia: The Great Wave)
- [doc] In an 1812 drawing manual he proposed building forms from the circle and the square.† (Wikipedia: The Great Wave)

**Not documented by any source read:** the order in which blocks were printed, seals, the paper of the Fuji series, a low viewpoint, framing through foreground objects. BeHim's use of these is interpretation.

## The hand [interp]
- **Two layers, never one.** A crisp black key block of outlines, and under it flat colour blocks that sit a pixel or two off register. `print_scene` translates the colour group by about 2px against the key. Never let the colour and the outline line up perfectly: that reads as vector clip art.
- **Line** is carved, not drawn: even weight, clean ends, no taper or wobble. Waves use heavier outlines nearer the viewer.
- **Self-similar water.** Small white curves inside each wave repeat the wave's own curve (documented above); spray is a scatter of dots.
- **Flat colour with one wiped gradient.** Colour areas are flat; the one exception is *bokashi*: a dark band at the top of the sky fading down into paper colour.
- **Surface**: paper fibre over everything (`body::after` turbulence), faint horizontal wood grain in flat skies.

## Composition [interp]
- A wide horizontal sheet with a keyline border and a generous paper margin around it; the margin is part of the design.
- A mountain small and far, the sea or land large and near; the horizon around the middle.
- Mist bands with rounded ends cross the scene at different heights, hiding parts of the mountain and coast.
- The title in a double-ruled cartouche at upper left (documented); the brand's initial in a small red seal at a lower corner.
- Section pages are prints of a series: same border, same margin, a different subject each time (`mini_print`: moon, pine, bridge, rain, boat, mountain).

## Colour, as pigment
| Role | prussian | indigo-dusk | Pigment |
|---|---|---|---|
| paper | `#efe5cf` | `#ebe0c8` | unbleached paper |
| key | `#1d1b18` | `#1b1917` | sumi ink |
| blue, deep → pale | `#1f3d5e` `#4f7393` `#a9bfcc` | `#253552` `#5d6f93` `#b6bfd3` | Prussian blue at three strengths |
| sky, mist | `#dfe4dc`, `#e9c9ad` | `#f0d9c4`, `#d8b9c3` | faded pinks and yellows |
| earth | ochre `#c79a52`, green `#8d9b6a` | `#b98a4a`, `#7e8c63` | |
| seal | `#b3302a` | `#a8291f` | cinnabar |
- [interp] Blue carries the page. Red appears only as the seal, the primary button and small rules: never as a field.

## Lettering
Ranks are Google Fonts popularity out of 1,961 (see METHOD.md). The "why" column is [interp], read from the specimens.

| Pair | Display (rank) | Text (rank) | Why |
|---|---|---|---|
| `zen-antique-kaisei` (default) | **Zen Antique** (824; Yoshimichi Ohira) | **Kaisei Opti** (856; Font-Kai) | Both are Japanese families (primary script Japanese in the metadata) with Latin glyphs. Zen Antique's Latin has the slightly worn, heavy-serifed feel of old printed type; Kaisei Opti is a calm Mincho-style text face. A Japanese brief works with no font change |
| `syuku-hina` | **Yuji Syuku** (777; Kinuta Font Factory) | **Hina Mincho** (697; Satsuyako) | Yuji Syuku is a Japanese family whose strokes end like a written brush, so it is a real Japanese face, not a fake "oriental" one; Hina Mincho is a light Mincho |
- [interp] The h1 is set in sentence case inside the cartouche, never in all caps. No faux-brush Latin fonts.

## Devices
- Keyline border and wide paper margin · title cartouche with a double rule, upper left · red seal with the brand initial · colour blocks off register under the key · bokashi band at the top of the sky · rounded mist bands · foam curves that repeat the wave · spray as dots · wood grain and paper fibre · the printing order as motion.

## Never
- Redraw *The Great Wave*'s claw wave or *Fine Wind, Clear Morning*'s red mountain, or any print's composition.
- Brush-script Latin fonts pretending to be Japanese; cherry blossom, torii gates or geisha as decoration.
- Gradients other than *bokashi*; drop shadows; perfect registration.

## Translation
**Web (architecture `album`)**
- Hero: one wide print (`print_scene`, "sea" variant) with the cartouche holding the h1 at upper left and the seal at lower right. Below the print, in the paper margin: lead and actions on the left, facts with red rules and a vertical brand line on the right.
- Sections are sheets of the album: a keyline border, a heading set in a small ruled cartouche, a side print for statement, facts and FAQ. Features are small prints of one subject each.
- The close is a night print (`print_scene`, "night" variant) with a moon.
- Buttons: flat cinnabar with paper text, square corners. Nav links are separated by thin vertical rules, like the columns of a colophon.
- Tables: ink head row, Prussian-blue tags, thin ink rules.

**Logo**: the seal: a red square with a double inner rule and the brand initial in paper colour (`seal`). It works at 16px.

**Banner** (1200 × 630): a sea print with the cartouche at upper left holding the name and one line.

## Motion
The print pulls itself: outlines first, then each colour block fades in under them in order. Nothing loops. Off under reduced motion.

## Voice
Plain and observant, close to a caption. Name things exactly; let the reader look.

## Becoming checklist
1. Are the colour blocks visibly a little off register under a crisp key block?
2. Is Prussian blue carrying the page, with red only for the seal and the main action?
3. Is the title in a double-ruled cartouche at upper left, in sentence case?
4. Is there a real paper margin around each print, and paper fibre over the page?
5. Does the only gradient sit at the top of the sky?
6. Could anyone point to a specific Hokusai print this copies? If so, change it.

## Limits
Wikipedia only. Seals, printing order, viewpoint and framing are interpretation. The museum sources tried for the other masters were not tried here.

## References
- Wikipedia, "Hokusai". https://en.wikipedia.org/wiki/Hokusai. Accessed 2026-12-04 (CC BY-SA 4.0, paraphrased).
- Wikipedia, "Thirty-six Views of Mount Fuji". https://en.wikipedia.org/wiki/Thirty-six_Views_of_Mount_Fuji. Accessed 2026-12-04.
- Wikipedia, "The Great Wave off Kanagawa". https://en.wikipedia.org/wiki/The_Great_Wave_off_Kanagawa. Accessed 2026-12-04.
- Wikipedia, "Woodblock printing in Japan". https://en.wikipedia.org/wiki/Woodblock_printing_in_Japan. Accessed 2026-12-04.
- Wikipedia, "Hokusai Manga". https://en.wikipedia.org/wiki/Hokusai_Manga. Accessed 2026-12-04.
