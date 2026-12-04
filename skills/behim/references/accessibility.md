# Accessibility Thresholds: Reference

These are the hard numbers the engines and the critic check against. All come
from the W3C WAI "Understanding WCAG 2.2" pages (consulted 2026-12-04).
BeHim's baseline is **WCAG 2.2 AA, plus 2.3.3 for motion**.

## Contrast
| Criterion | Requirement | Level |
|---|---|---|
| 1.4.3 Contrast (Minimum) | Text **4.5:1**. Large text **3:1**. Large means at least 18pt (about 24px), or at least 14pt bold (about 18.5px bold). Logotypes and purely decorative text are exempt. Thresholds are not rounded: 4.499 fails | AA |
| 1.4.6 Contrast (Enhanced) | 7:1 (cited on the 1.4.3 page) | AAA |
| 1.4.11 Non-text Contrast | **3:1** against adjacent colours, for control boundaries needed to identify the control, for state indicators (focus, selected) and for meaningful graphics. Disabled controls and pure decoration are exempt | AA |

**Formula** (1.4.3 page, sRGB):
- For each 8-bit channel: `c = v/255`. If `c <= 0.04045`, then `c/12.92`;
  otherwise `((c+0.055)/1.055)^2.4`.
- `L = 0.2126 R + 0.7152 G + 0.0722 B`
- `ratio = (L_light + 0.05) / (L_dark + 0.05)`

To check a pair:
`python "${CLAUDE_SKILL_DIR}/scripts/contrast_check.py" "#1a1a1a" "#f4f1ea"`.

Specify text and background colours together. Setting only one of them is a
WCAG failure (F24).

## Text spacing and layout
| Criterion | Requirement | Level |
|---|---|---|
| 1.4.12 Text Spacing | Content must survive user overrides of line-height 1.5×, paragraph spacing 2×, letter-spacing 0.12× and word-spacing 0.16× the font size. Don't use fixed heights that clip text | AA |
| 1.4.8 Visual Presentation | A mechanism for: line length of 80 characters or fewer (40 for CJK); no full justification; line spacing of at least 1.5; text resizable to 200% without horizontal scrolling | AAA (BeHim uses these as **defaults**) |

## Targets
| Criterion | Requirement | Level |
|---|---|---|
| 2.5.8 Target Size (Minimum) | Pointer targets at least **24×24 CSS px**, or spaced so that a 24px circle around each one doesn't overlap another. Exceptions: inline links, user-agent defaults, equivalents, and essential cases | AA |
| 2.5.5 Target Size (Enhanced) | 44×44 | AAA |

## Motion and flashing
See `references/motion.md`: 2.2.2 (A), 2.3.1 (A) and 2.3.3 (AAA, treated as
required).

## Style-specific traps [interp]
- **Pastel palettes** (Rococo, Mucha, some flat design) often fail 4.5:1. Keep
  text in a dark neutral.
- **Glassmorphism:** test contrast against the *worst* background region
  behind the glass.
- **Neobrutalism and Memphis:** bold colour pairs such as yellow on cyan fail.
  Check every pair.
- **Brutalist web:** default links must still meet contrast and show focus.
- **Colour-only meaning** (any style): add a label, icon or pattern.

## Sources
- https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html
- https://www.w3.org/WAI/WCAG22/Understanding/non-text-contrast.html
- https://www.w3.org/WAI/WCAG22/Understanding/text-spacing.html
- https://www.w3.org/WAI/WCAG22/Understanding/visual-presentation.html
- https://www.w3.org/WAI/WCAG22/Understanding/target-size-minimum.html
