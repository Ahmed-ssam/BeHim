# The web engine

BeHim does web design and UI/UX only (D-028), so it has one engine, Digital
Experience. Once the Style DNA is set, BeHim loads it. It has three files in
`skills/behim/engines/digital-experience/`:

| File | Role |
|---|---|
| `ENGINE.md` | Scope, workflow and rules for the medium |
| `translation.md` | How each DNA trait becomes a web decision (tokens, layout, type, motion) |
| `checks.md` | Pre-delivery checks, each marked blocking or major, used by the Visual Critic |

## Digital Experience

**For:** websites, landing pages, dashboards, web apps, UI and UX, design
systems, website animation.

**How it works:**
1. Inspect the project first: framework, CSS approach, existing tokens, build
   tooling.
   - It never adds React, Tailwind or a new animation library to a project
     that doesn't already use it, unless you approve.
   - In an empty project it prefers plain semantic HTML and CSS.
2. Translate the DNA into a written design spec: colour tokens with roles and
   checked contrast, type scale, spacing, grid, shape tokens, component rules,
   motion tokens and an interaction inventory.
3. Implement mobile-first and responsive. Motion uses `transform` and `opacity`,
   with a reduced-motion alternative for each animation.
4. Inspect the real output with whatever browser tool the session has. If
   there is none, it says "not visually verified".
5. Critique and refine with `checks.md`. That includes no horizontal scroll at
   320px, keyboard focus, contrast, reduced motion, generic-pattern checks
   and a swap test.

**References it uses:** motion, accessibility and typography, plus colour harmony
and visual hierarchy when needed.

## Site assets

A site still needs a header logo, a favicon and a share image. BeHim makes
these as part of the page (`compose.py --brand DIR`, checked with
`svg_check.py --logo` at 16, 24 and 32px). It never reproduces an existing
logo and never calls a mark "trademark-safe".

## Out of scope

Brand identity and guidelines, print, posters, editorial, packaging,
illustration and art direction, 3D, character design, general motion graphics
and video. BeHim says so and offers the web part instead, such as the site.

Worked examples of each engine: [examples/](../examples/README.md).
