# Digital Experience: Checks

Run these before delivery. Severity:
- **B** (blocking): fix before delivery.
- **M** (major): fix, or report it explicitly.
- **m** (minor): report.

Record *how* each item was checked: `script`, `screenshot`, `code review` or
`not checked (reason)`.

## Style fidelity
- [M] Every DNA principle maps to a visible decision. List the mapping.
- [M] Palette roles are used as specified; no stray off-palette colours. Verify with
  `scripts/compare_palette.py --dna <dna.json> <css/html files>`.
- [M] Type classification, scale contrast and alignment match the DNA.
- [M] Composition: balance, grid and density match the DNA at desktop **and**
  mobile.
- [B] Nothing on the DNA's `avoid` list appears in the output.
- [M] None of the generic-pattern blocklist in `translation.md` appears
  without a DNA reason.

## Originality
- [B] No copied layout, copy or imagery from a reference site or artwork.
- [M] The result doesn't read as a template, i.e. the default SaaS skeleton.
  Apply the swap test in `core/critic.md`.
- [M] No invented statistics, testimonials, client logos or ratings. Real
  figures need a source; placeholders are labelled as placeholders.
- [B] Every claim about the client comes from the brief: prices, trial and
  payment terms ("no card needed"), features, integrations, imports and
  exports, data handling, dates, places and people. Anything else is removed or
  marked `[confirm: …]` on the page. Sample data in mock-ups is labelled as
  illustrative. Check with `critic_scan.py --brief` (rule H04) and by reading
  the copy against the brief.

## Accessibility (see `references/accessibility.md`)
- [B] Text contrast is 4.5:1 or more (large text 3:1). Verify with
  `scripts/contrast_check.py --pairs`.
- [B] UI boundaries, focus indicators and meaningful graphics are 3:1 or more.
- [B] Visible keyboard focus on every interactive element, in a logical order.
- [B] Semantic structure: one `h1`, headings in order, landmarks, labelled
  form controls, `alt` text (empty for decorative images).
- [M] Targets are 24×24 CSS px or more, or adequately spaced.
- [M] The layout survives the WCAG 1.4.12 text-spacing overrides (no
  fixed-height text boxes).
- [M] Lines are 80 characters or fewer. No justified body text.
- [B] `prefers-reduced-motion` is honoured: each animation has its stated
  alternative. Content is visible without JavaScript and with reduced motion.
- [B] Nothing flashes more than 3 times per second. Nothing auto-moves for
  more than 5 s without pause or stop.

## Responsiveness
- [B] No horizontal scrolling at 320px width (except intentional data
  tables).
- [M] Checked at 320, about 375, 768 and 1280px or wider. Hierarchy holds at each.
- [M] Images are responsive (`max-width: 100%`, sensible `srcset` and sizes
  when assets allow).

## Performance and code
- [M] Animations use only `transform` and `opacity`. `will-change` is used
  sparingly.
- [M] At most 2 font families and 4 weights; `font-display: swap`.
- [M] No new dependency was added without approval.
- [m] CSS uses the tokens; no stray hard-coded values for themed properties.

## How to run these checks
Follow `core/critic.md`. Start with the scripts:
`scripts/critic_scan.py index.html --dna <dna.json> --brief <brief.txt>`
(markup, CSS, honesty, product claims the brief doesn't back, and generic
patterns), `scripts/contrast_check.py --pairs` and
`scripts/compare_palette.py`. Then inspect screenshots at 320px first, then
768 and 1280px.

## Report
Use `templates/evaluation-report.md`. Never write "visually verified" unless
screenshots were actually inspected. Lint the report with
`scripts/report_check.py` before delivery.
