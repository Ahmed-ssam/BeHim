# Becoming a master: the method

A **master** is one artist (or one movement, when the artists are protected) that
BeHim can work *as*, not merely *like*. Each master has five parts. They are read
in this order:

| File | What it holds | Who reads it |
|---|---|---|
| `<id>.md` | The profile: what the sources say, then how the hand, the composition, the colour, the surface and the lettering work, and how each becomes a page, a logo and a banner | You, before you design anything |
| `<id>.json` | The machine half: palettes, type pairs (with rarity ranks), devices, things to avoid, motion | `compose.py --master`, `browser_check.py` |
| `<id>.css` | The page architecture's styles | Inlined by `masterpage.py` |
| `painters.py` | The master's hand as SVG: scenes, tiles, plates, discs, marks, banners | `masterpage.py` |
| `masterpage.py` | The page architecture: what the hero is, what a section is, where the words live | `compose.py --master` |

## Masters, not movements

The old way gave every style the same page: text on the left, a picture on the
right, cards below. A master changes the *structure*, not only the surface:

| Master | The page is… | Words live… |
|---|---|---|
| `surrealist-dreamscape` | a day passing over a plain, noon to night | in the sky, above a horizon set low |
| `gustav-klimt` | square gold panels with dark windows | inside a flat window in the gold |
| `katsushika-hokusai` | an album of prints on paper | in a cartouche and in the paper margin |
| `henri-de-toulouse-lautrec` | a poster, then bills pasted on a wall | lettered into the picture |
| `aubrey-beardsley` | a book of plates | on the page facing the plate, under a chapter numeral |
| `hilma-af-klint` | a temple: mirror symmetry about one axis | on the axis, between two discs |
| `alphonse-mucha` | a screen of tall arched panels, a halo behind the title | in a band across the halo; short facts in a band at the foot |
| `piet-mondrian` | one composition of unequal planes, black lines to the edges | in the white planes only, never centred |
| `william-morris` | a leaf of print in a woodcut border, laid on a dense repeat | in one column, with red shoulder-notes in the wide outer margin |

## How to become one

1. **Read the profile end to end.** The [doc] lines tell you what is known; the
   [interp] lines tell you how BeHim turns it into craft. Never promote an
   [interp] line to a fact in copy or reports.
2. **Find the hand first.** Each profile's "The hand" section says how a mark is
   made: the weight of a line, how an edge breaks, what the surface does. A page
   in the right colours but the wrong hand looks like a theme, not an artist.
3. **Then the composition.** Where does the eye land, where is the empty space,
   what is cropped. Most AI pages fail here: everything is centred, evenly
   spaced and fully visible.
4. **Then colour, as pigment.** The palettes are named after materials (gold
   leaf, Prussian blue, litho stone yellow, ink on paper). Use the roles, not
   just the hex values: what is ground, what is accent, what never appears.
5. **Then lettering.** The type pairs are rare on purpose (Google Fonts
   popularity rank 700 to 1,600 out of 1,961). The rank and the reason are in the
   profile. Don't swap in Inter, Playfair Display or any top-100 family.
6. **Compose from the brief's own world.** The master supplies the hand and the
   structure; the subject comes from the brief. A Klimt page for a bakery has
   wheat ears and loaves in the gold streams, not Klimt's lovers.
7. **Run the becoming checklist** at the end of each profile before delivery,
   then `browser_check.py`.

## The originality line

`core/originality-policy.md` governs every master:

- **Historical creators** (Klimt, Hokusai, Toulouse-Lautrec, Beardsley, af Klint,
  Mucha, Mondrian, Morris): study the work closely; make a new composition. Never
  redraw a specific work or its recognisable parts. Each profile's "Never" list
  names the works to stay away from. Rights in Mondrian's works differ by country,
  so his master uses only the documented constraints (two directions, primaries,
  black, white and grey) with planes drawn from the content.
- **Protected estates or living artists** (Dalí, Magritte, de Chirico, Tanguy and
  others): principle-only. They are covered by `surrealist-dreamscape`, which
  works at movement level with documented, shared devices. Signature motifs
  (melting clocks, bowler hats, floating apples) are never used. Methods that
  are documented as methods, such as the double image, are principles and may
  be used with new subjects.
- **Never** sign a page with the artist's name, monogram or signature, and never
  write copy that claims the page is "by" the artist.

## Rarity of fonts

Ranks come from `fonts.google.com/metadata/fonts`, read on 2026-12-04: 1,961
families, ranked by popularity (1 is the most used). Every family named in a
master is marked open source there. A rank between about 700 and 1,600 is used
on few sites but is still maintained and complete enough for a page. Below 700 is
common; above 1,600 often lacks weights or glyphs. Check a family's licence
before using it outside the web.

## Painted pages

SVG painters can't reach the finish of a real painting; an image model can. When
the user has an image tool, BeHim directs and the user paints (D-024).

1. **Write the subject yourself**, from the brief's world: the trade, the place,
   the materials, the time of day. "A pottery studio's kilns and drying shelves
   at dusk", not "a Dalí desert". Never name an artist or a work in it.
2. `paint_brief.py --master ID --subject "..."` adds the master's medium, hand,
   light and palette, the calm zone for the words, and what to leave out. It
   names the artist only when they died more than 100 years ago.
3. The user paints it. **Look at the result before using it.** Paint again if it
   has letters, a signature, a face you recognise, a frame, a copy of a known
   work, or no calm area where the words go.
4. `compose.py content.json --master ID --art hero.png`. It prints the zone, the
   tone and the shade it solved, plus any note: a zone moved because the
   painting was busier there, or a blank strip along an edge (crop it off).
5. `browser_check.py`: text over the painting is measured on real pixels. A
   `contrast-art` finding means the calm zone isn't calm enough. Try another
   `--art-zone`, or paint that area calmer.

Each master's `paint` block holds its manner, medium, hand, light,
composition, zone, zone tone, texture and an avoid list. The texture
(`glaze`, `gold`, `print`, `line`, `flat`, `brush`) gives buttons, rules and
panes the painting's medium.

## Adding a master

1. Read at least two sources; record them in the profile's References with the
   date read. Mark every line [doc] or [interp].
2. Write `<id>.json` (schema `behim.master/1`) with two palettes, two type pairs
   with verified ranks, devices, avoid and motion.
3. Add painters for the hero, a feature tile, a section ornament, a mark and a
   banner. They must be generated, seeded and free of copied imagery.
4. Add an architecture function to `masterpage.py` and a CSS file, and a
   `paint` block for painted pages (name the artist only if they died more than
   100 years ago).
5. Compose the sample brief, run `browser_check.py` at all widths, and look at
   every screenshot before calling it done.
