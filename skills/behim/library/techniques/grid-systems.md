# Grid Systems

> Kind: technique · modern typographic grid after WWII; web grids today · Review: reviewed 2026-12-03
> Label key: **[doc]** stated by a consulted source · **[interp]** BeHim interpretation

## Context
- [doc] A grid is a structure of intersecting lines that serves as the framework for organising content. (Wikipedia) NN/g describes it as columns, gutters and margins.
- [doc] Max Bill, Emil Ruder and Josef Müller-Brockmann, influenced by Tschichold, created the modern typographic grid. Müller-Brockmann's *Grid systems in graphic design* spread it. By the mid-1970s it was standard in design curricula. CSS Grid Layout became a W3C Candidate Recommendation in 2017. (Wikipedia)
- [doc] The early-1980s reaction against dogmatic grids means the grid is taught today as a tool, not a requirement. (Wikipedia)

## Visual philosophy
- [doc] Organise graphic elements in a rational, easy-to-absorb way. (Wikipedia) Help designers align, help users scan, and adapt to any screen. (NN/g)

## Distinctive characteristics
- [doc] Three common types (NN/g):
  - **Column grids** align content to vertical columns.
  - **Modular grids** add rows, creating modules.
  - **Hierarchical grids** give the most important content the largest areas.
- [doc] Content goes in columns, never in gutters. A typical setup is 12 columns on desktop and 4 on mobile, on an 8px base unit. Break the grid only occasionally, for a valid reason. (NN/g)

## Translation guidance
- **Web/UI** [interp]: define the columns, gutter and margin as design tokens, and use CSS Grid when the project supports it. Choose the grid type by content: column grids for editorial, modular for catalogues, hierarchical for news and dashboards. Allow one deliberate grid break per view at most.
- **Brand** [interp]: a layout grid in the guidelines, so every application shares the same proportions.
- **Graphic/print** [interp]: a baseline grid plus columns. Account for bleed and safe areas separately from the grid.
- **Illustration** [interp]: limited. Use it for composition scaffolding only.

## Originality considerations
Grids are general practice and carry no originality risk. The risk is genericness: the default 12-column layout with centred content. Derive the column count and proportions from the content.

## Limitations
The Material Design layout page returned 404. NN/g's guidance is more prescriptive than Wikipedia's account.

## References
- Wikipedia, "Grid (graphic design)". https://en.wikipedia.org/wiki/Grid_(graphic_design). Accessed 2026-12-03 (CC BY-SA 4.0, paraphrased).
- Nielsen Norman Group, Kelley Gordon, "Using Grids in Interface Designs" (2022). https://www.nngroup.com/articles/using-grids-in-interface-designs/. Accessed 2026-12-03.
