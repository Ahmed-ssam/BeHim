# Print Production: Reference

For the Brand & Graphic engine. **Never call a file "print-ready" until every
item in the checklist below has been confirmed with the actual printer's
specification.** Printers differ, and their spec overrides anything here.
Sources were consulted on 2026-12-04.

## Bleed, trim, margin (Wikipedia: Bleed)
- **Trim** is where the piece is cut. **Bleed** is printing that extends past
  the trim, so trimming leaves no white edge. **Margin** lies inside the trim.
- Typical bleed is about 1/8 in, roughly 3 mm. Metric printers vary between
  2 and 5 mm. Large-format posters often get 0.25 in (6.35 mm). Complex
  die-cuts sometimes need 1/4 in (about 6 mm).
- Include crop and bleed marks when the printer asks for them.
- **Safe area:** the source doesn't give a figure. Keep critical text and
  logos well inside the trim, using the printer's stated safe margin. If none
  is stated, ask; don't guess [interp].

## Colour (Wikipedia: CMYK colour model; Rich black)
- RGB (additive) and CMYK (subtractive) have different gamuts. There is no
  universal conversion; it needs **ICC-profile colour management** for the
  specific press and paper. Bright RGB colours, such as saturated blues and
  greens, often can't be reproduced.
- **Rich black:** solid K over some C, M and Y. One example is 100K plus 50C,
  50M and 50Y. Keep total ink coverage within the printer's limit. A common
  rule of thumb is **240% or less on normal papers**, and lower on newsprint
  or thin stock. That example's own total is 250%, so check it against the
  limit.
- Small text over images: rich black can help avoid misregistration halos.
  Very small text is usually set in 100K only, to avoid registration blur
  [interp].
- Spot colours (e.g. Pantone) are the printer's and brand's decision. Record
  them in the brand guidelines; don't invent spot references [interp].

## Resolution (Wikipedia: Dots per inch)
- An image has no inherent physical size. Its PPI sets the printed size: a
  1000×1000 px image tagged 250 PPI prints at 4×4 in.
- Printer output DPI (300–2,880) differs from image PPI. The source does
  **not** state a universal "300 ppi" image rule. Use the printer's stated
  requirement. Vector artwork (SVG, PDF) is resolution-independent and
  preferred for logos and type [interp].

## Pre-flight checklist (confirm each item with the printer's spec)
- [ ] Final trim size and orientation
- [ ] Bleed amount applied on all sides, with background art extending into it
- [ ] Safe margin respected for text and logos
- [ ] Colour mode and ICC profile as specified
- [ ] Total ink coverage within limit; rich black recipe confirmed
- [ ] Images at or above the required effective PPI at final size
- [ ] Fonts outlined or embedded (licence permitting)
- [ ] Spot colours named correctly, if used
- [ ] File format (e.g. PDF/X) as specified
- [ ] Proof reviewed by a human

If any box can't be checked, deliver the file as a **print-preparation draft**
and list the open items.

## Sources
- Wikipedia, "Bleed (printing)". https://en.wikipedia.org/wiki/Bleed_(printing)
- Wikipedia, "CMYK color model". https://en.wikipedia.org/wiki/CMYK_color_model
- Wikipedia, "Rich black". https://en.wikipedia.org/wiki/Rich_black
- Wikipedia, "Dots per inch". https://en.wikipedia.org/wiki/Dots_per_inch
