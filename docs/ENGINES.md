# Medium engines

After the Style DNA is approved, BeHim loads **exactly one** engine for the
job. Each engine has three files in `skills/behim/engines/<engine>/`:

| File | Role |
|---|---|
| `ENGINE.md` | Scope, workflow and rules for the medium |
| `translation.md` | How each DNA trait becomes a decision in this medium |
| `checks.md` | Pre-delivery checks, each marked blocking or major, used by the Visual Critic |

When a request spans two media (a brand *and* its website), BeHim runs the
brand engine first and reuses its system in the digital engine.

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

## Brand & Graphic

**For:** logos, brand identity, guidelines, posters, editorial, social
graphics, packaging, print.

**It first separates the job:** brand strategy, visual identity, logo
construction, a single graphic composition, or print production. These are
different deliverables.

**How it works:**
1. Brief: name, purpose, audience, personality words, competitors to stay
   distinct from, required applications and fixed constraints. A missing
   strategy is proposed for approval, never invented silently.
2. Propose 2–3 one-sentence concept routes tied to DNA principles. You pick one.
3. Construct the chosen route as clean SVG on a documented grid. Variants:
   primary, lockups, symbol, monochrome and reversed, and a small-size version.
4. Test at 16, 24 and 32px, in one colour, reversed, on photos, and for
   resemblance to existing marks.
5. Build the system (palette with roles, type pairing, clear space, minimum
   size, do and don't) and 1–3 real applications.

**Rules:** never reproduce an existing logo, and never claim a mark is
"trademark-safe". Fonts must be open-licence or licensed by you. Nothing is
called print-ready before a full pre-flight against the printer's spec.

## Art Direction

**For:** illustration direction, moodboards, creative and campaign concepts,
visual storytelling.

**It first detects capabilities:**
- If an **image generator** is connected, it may use it, after asking before
  sending any of your content.
- If there is none, it produces a direction document, a provider-neutral
  prompt pack and SVG composition and value studies. It labels which.

**How it works:** message → references → direction (DNA and approval) → 2–3
concepts → execution instructions (composition, value structure, palette
proportions, light, texture, figure treatment, do and don't) → produce →
evaluate → deliver.

**Rules:** no imitation of living artists (requests are translated into
general principles, and it says so); no recreations of specific artworks,
characters or film stills; every image needs a point of view.

## Out of scope

3D, character design, general motion graphics, animated ad campaigns and
video. BeHim says so and offers what it can do, usually a style direction
document for the specialist who will make it.

Worked examples of each engine: [examples/](../examples/README.md).
