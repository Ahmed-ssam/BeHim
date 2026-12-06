# Piet Mondrian

> Master `piet-mondrian` · creator, 1872 to 1944 · Netherlands, Paris, New York · mode `homage_with_distance` · architecture **composition**
> Label key: **[doc]** stated by a consulted source · **[interp]** BeHim interpretation · **†** from the later part of a long article, read through a summary rather than verbatim; check before quoting

## Who, briefly
- [doc] Born Pieter Cornelis Mondriaan on 7 March 1872 in Amersfoort; died 1 February 1944 in New York. A painter and theorist, and co-founder of De Stijl with Theo van Doesburg. (Wikipedia; Tate)
- [doc] He called his aim Neoplasticism, or "pure plastic art", and spoke of "equivalent relationships" as the goal of pure abstraction. (Wikipedia)
- [doc] In a 1914 letter to H. P. Bremmer he says he builds lines and colour combinations on a flat surface by intuition. He works toward harmony and rhythm with awareness, not calculation. (Wikipedia)

## What the sources document
**Vocabulary**
- [doc] Three primary colours, three primary values (black, white and grey) and two directions (horizontal and vertical). (Wikipedia)
- [doc] Black horizontal and vertical lines on a white ground, forming rectangles filled with primary colour. (Wikipedia; Tate)
- [doc] *Composition with Red, Blue and Yellow*: thick black brushwork borders the coloured rectangles; besides black and white, the only colours are red, blue and yellow. An art historian quoted on the page reads it as a commitment to relational opposites, asymmetry and pure colour planes. (Wikipedia: Composition with Red, Blue and Yellow)

**How the grid changed**
- [doc] In the early Paris grid works, the lines are thin and grey and fade toward the edges. The forms are small, many and mostly coloured. (Wikipedia)
- [doc] Thick black lines in 1920 to 1921, thinner later, with double lines more common in the 1930s. Some 1921 lines stop short of the edge; later, all run to the edges. The forms become fewer and larger, with more white.† (Wikipedia)
- [doc] Lozenges from the mid-1920s: square canvases turned 45 degrees. One from 1926 has two black lines and a small blue triangle; one from 1933 uses thick coloured lines instead of black.† (Wikipedia)

**New York**
- [doc] The 1940s New York works have coloured lines and syncopated rhythms. (Tate)
- [doc] He added short coloured lines to black-line works, and *New York City* (1942) is a lattice of red, blue and yellow lines. *Broadway Boogie Woogie* and *Victory Boogie Woogie* replace solid lines with small adjoining coloured rectangles, some made of tape.† (Wikipedia)
- [doc] *Broadway Boogie Woogie* was inspired by the Manhattan grid and boogie-woogie, and is divided into many more squares than his earlier work. (Wikipedia: Broadway Boogie Woogie)

**Studio and surface**
- [doc] In Paris and in Manhattan he tacked coloured paper to the studio walls and rearranged it between sessions.† (Wikipedia)
- [doc] The paintings are not perfectly flat. The black lines are flattest; coloured forms show strokes running one way; whites are built up in layers.† (Wikipedia)

**Not documented by any source read:** area proportions, how much grey, frames, and "dynamic equilibrium" as a term. Smarthistory was unreachable.

## The hand [interp]
- **One line weight per page.** Straight, flat black lines (`--t`, about 7 to 14px), running edge to edge, with no rounded ends.
- **Flat planes.** The paintings show brushwork; BeHim does not imitate it on screen, so the planes stay flat.
- **Unequal division.** Rectangles are split recursively into unequal parts (`_subdivide`, `composition`). Only a few planes take colour (`plane_colours`); most stay white.
- **The late manner.** A line broken into small coloured blocks (`boogie`).

## Composition [interp]
- The page is one composition. The hero is a grid of planes whose lines run to the page edges; the title takes the largest white plane, off centre.
- Most planes are white, a few grey, two or three primary. The largest plane is never centred, and the balance is asymmetric.
- Each section is a band of the same composition: a stack of small planes beside a white body, on the left and right in turn.
- Features and facts are white planes divided by the black line. A short last row closes with one wider plane, never an empty black block.
- Words live only in white planes, or in the occasional yellow one.

## Colour
| Role | primaries | new-york |
|---|---|---|
| white (ground, planes) | `#f6f4ee` | `#f3f0e6` |
| line | `#111111` | `#e8b91c` (yellow lines, after the late manner) |
| black, ink | `#111111` | `#1a1a1a` |
| red | `#c22a22` | `#c63a2f` |
| yellow | `#f1c232` | `#e8b91c` |
| blue | `#23439b` | `#2f5ba6` |
| grey | `#d6d4cd` | `#c9c6bd` |
| muted text | `#474641` | `#47443d` |
- [interp] Text is black, on white or yellow only. No text on red or blue, and no primary as a text colour.

## Lettering
Ranks are Google Fonts popularity out of 1,961 (see METHOD.md). The "why" column is [interp], read from the specimens.

| Pair | Display (rank) | Text (rank) | Accent (rank) | Why |
|---|---|---|---|---|
| `lexend` (default) | **Lexend Mega** (1,336; Bonnie Shaver-Troup, Thomas Jockin, Santiago Orozco, Héctor Gómez, Superunion) | **Duru Sans** (1,098; Onur Yazıcıgil) | **Reddit Mono** (1,029; Stephen Hutchings, OrangeRed) | A wide geometric sans with very open spacing built in, so the title lies flat along a line like the planes. Duru Sans is plain and open. Reddit Mono sets numbers and labels like measurements |
| `nova` | **Nova Square** (997; Wojciech Kalinowski) | **Average Sans** (807; Eduardo Tunni) | **Reddit Mono** (1,029) | Letters built from squared strokes, horizontal and vertical wherever possible. Average Sans is a quiet humanist sans |
- [interp] Titles are large and set wide with slightly tight tracking. Labels and numbers use the mono face.

## Devices
- One composition of unequal planes · black lines of one weight running to the edges · most planes white, a few grey, one to three primary · asymmetric balance · a lozenge (a square turned 45 degrees) · the late manner: lines broken into small coloured blocks.

## Never
- Recreating any composition, lozenge or boogie-woogie painting, or the "Mondrian print" box cliché: the planes come from the content.
- Diagonals (other than the lozenge mark), curves, gradients, shadows and rounded corners.
- Text on red or blue; primaries as text colours.
- Centred, symmetrical grids.

## Translation
**Web (architecture `composition`)**
- Hero: a grid of planes. Seven areas are filled with white, grey and two or three primaries, and the column widths are seeded. The title takes the largest white plane, the lead and actions another, and the facts a row of small white planes. On phones, the title column has a narrow strip of planes beside it.
- Each section is a band: a stack of small planes beside a white body, on the left and right in turn. On phones the stack becomes a thin strip above the body. Features are white planes numbered in the mono face, with one in four yellow. Steps are rows, each number in its own cell. The statement marks its key phrase in yellow, with a strip of the late manner under it. Facts are white planes.
- The close is a strip of the late manner above the closing words; the black line runs above the footer.
- Buttons are black rectangles with mono capitals, turning blue on hover.

**Logo**: a lozenge, a square turned 45 degrees and divided by a few black lines and planes (`lozenge`).

**Banner** (1200 × 630): a composition (`composition`) with a white plane, framed in black, that holds the name and the line.

## Motion
The planes fill with colour one after another, in steps, as if placed by hand, once. Off under reduced motion.

## Voice
Exact, spare and declarative. Short sentences; numbers as figures.

## Becoming checklist
1. Is the page one composition, with lines of one weight running to the edges?
2. Are most planes white, a few grey, and only two or three primary?
3. Is the largest plane off centre, and the balance asymmetric?
4. Do words sit only in white (or yellow) planes, in black?
5. Is it free of curves, diagonals (except the lozenge), gradients, shadows and rounded corners?
6. Could anyone point to a specific Mondrian painting this copies? If so, change it.

## Limits
Sources: three Wikipedia articles and Tate. The long Mondrian article was read verbatim only in its first part, so points from the rest are marked †. Area proportions and amounts of grey are not documented, so BeHim's subdivision is interpretation. Rights in his works differ by country; BeHim recreates no specific work and uses only the documented constraints.

## References
- Wikipedia, "Piet Mondrian". https://en.wikipedia.org/wiki/Piet_Mondrian. Accessed 2026-12-04 and 2026-12-05 (CC BY-SA 4.0, paraphrased).
- Wikipedia, "Broadway Boogie Woogie". https://en.wikipedia.org/wiki/Broadway_Boogie_Woogie. Accessed 2026-12-05 (CC BY-SA 4.0, paraphrased).
- Wikipedia, "Composition with Red, Blue and Yellow". https://en.wikipedia.org/wiki/Composition_with_Red,_Blue_and_Yellow. Accessed 2026-12-05 (CC BY-SA 4.0, paraphrased).
- Tate, "Piet Mondrian 1872–1944" (artist biography). https://www.tate.org.uk/art/artists/piet-mondrian-1651. Accessed 2026-12-04.
- Not read: Smarthistory (unreachable, 2026-12-04).
