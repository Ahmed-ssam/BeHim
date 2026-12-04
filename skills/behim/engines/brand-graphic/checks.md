# Brand & Graphic: Checks

Severity:
- **B** (blocking): fix before delivery.
- **M** (major): fix, or report it explicitly.
- **m** (minor): report.

Record the method used for each check: `render`, `script`, `inspection`, or
`not checked (reason)`.

## Logo
- [B] **Monochrome:** it reads in solid black on white and in solid white on
  black, with no reliance on colour or gradient.
- [B] **Small size:** rendered at 16, 24 and 32px, the silhouette is still
  recognisable. Provide a simplified small version if needed.
- [B] **Originality:** compared against well-known marks in the same
  category and against obvious generic tropes (a swoosh, a globe, a
  lightbulb, initials in a circle). Nothing resembles a specific existing
  logo. Never claim trademark clearance.
- [M] **Negative space:** counters and gaps survive at small sizes; there
  are no accidental shapes.
- [M] **Construction:** the grid is documented, curves are consistent, the
  optical balance is checked (e.g. circles overshoot slightly to look equal
  to squares).
- [M] **Scalability:** a clean vector with minimal nodes, no strokes that
  disappear when scaled (outline them), and no embedded raster.
- [M] **Contexts:** tested on photography and on each brand colour.
- [m] SVG hygiene: a `viewBox`, `<title>`, no editor metadata, ids without
  personal data. Run `scripts/svg_check.py --logo` on every variant.

## System
- [B] Text/background pairs meet contrast (4.5:1 for text, 3:1 for large
  text); verified with `scripts/contrast_check.py`.
- [M] Every DNA principle shows up in the system, and the mapping is
  documented.
- [M] Clear space, minimum size and misuse examples are defined.
- [M] Font licences are recorded.

## Composition (poster, editorial, social, packaging)
- [M] One clear focal point and reading order; the squint test passes (see
  `references/visual-hierarchy.md`).
- [M] Text meets contrast over imagery. Use scrims or solid panels where
  needed.
- [B] No third-party imagery of unknown rights.
- [B] Every fact on the piece comes from the brief and matches it: names,
  dates, times, places, prices, entry terms and programme. Nothing is added to
  fill space. Anything missing is left out or marked `[confirm: …]`.
- [M] Social: text within the platform safe area, and the format size stated.

## Print (see `references/print-production.md`)
- [B] "Print-ready" may only be claimed when the full pre-flight checklist
  was confirmed against the printer's specification. Otherwise, label the
  file a draft and list the open items.
- [M] Bleed applied; safe margin respected; total ink coverage within the
  limit; the image resolution meets the printer's requirement at final size.

## Running and reporting
Follow `core/critic.md`: scripts first, then inspection at every required
size, with a method recorded for each result. Report with
`templates/evaluation-report.md` and lint it with `scripts/report_check.py`
before delivery.
