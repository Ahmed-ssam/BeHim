# Digital Experience Engine

**Scope:** websites, landing pages, SaaS dashboards, web apps, UI/UX, design
systems, responsive interfaces, components, and **website motion**
(micro-interactions, hover, scroll, page transitions).

**Out of scope:** general motion graphics, video, 3D.

Read with:
- `engines/digital-experience/translation.md`: how DNA becomes tokens and rules
- `engines/digital-experience/checks.md`: what to verify before delivery
- `references/motion.md`, `references/accessibility.md`, `references/typography.md`
- Load `references/visual-hierarchy.md` and `references/color-harmony.md` when
  making layout or palette decisions.

## Workflow (the 15 steps, grouped)
1. **Understand the project.** Inspect the repository before deciding
   anything:
   - framework and CSS approach (plain CSS, CSS modules, Tailwind,
     CSS-in-JS…)
   - existing tokens and components
   - build tooling and browser targets
   - Never introduce React, Tailwind or a new animation library into a
     project that doesn't use it, unless the user approves.
   - In an empty project, prefer plain semantic HTML and CSS, with JavaScript
     only where interaction needs it.
2. **Get the Style DNA** using the core workflow: library, references,
   custom profile or blend. State the direction (stage 5), then go on.
3. **Translate the DNA into a design spec**, following `translation.md`:
   - color tokens with roles and verified contrast
   - type system and scale
   - spacing scale
   - grid and layout rules
   - shape tokens (radius, border, elevation)
   - component styling rules
   - motion tokens and the interaction inventory
   - the "avoid" list carried over from the DNA

   Write the spec into the project (e.g. `design-tokens.css` or the project's
   token format) so it is reusable.
4. **Implement** in the project's stack:
   - Use semantic HTML first (landmarks, headings in order, buttons for
     actions, links for navigation).
   - Build mobile-first and responsive. Use container or media queries at
     content breakpoints, not device names.
   - Motion only from the interaction inventory, using `transform` and
     `opacity`, with a reduced-motion alternative for each animation.
5. **Inspect the real output.** Use any browser or preview tool the session
   has:
   - Screenshot at about 375px, 768px and 1280px or wider.
   - Check keyboard focus order and visible focus.
   - Emulate reduced motion if the tool allows it.
   - If no inspection tool exists, say so and mark the result **not visually
     verified**.
6. **Critique and refine** using `checks.md`. Stop after 3 rounds, when no
   blocking issues remain, when the user stops you, or when no tool can check
   further.
7. **Deliver:**
   - the files changed
   - where the tokens live
   - a DNA → decision rationale (a short table)
   - verification results: what was checked, and how
   - remaining limitations

## Rules
- **Content first.** The style serves the product's message and tasks; it
  never overrides usability.
- **Dashboards and apps:** express the style through tokens (palette,
  type, shape, density) and restraint. Keep data and controls conventional
  and readable. Expressive styles belong in marketing surfaces, empty states
  and onboarding.
- **Reuse before you create.** Extend the project's existing components and
  tokens.
- **No decorative motion.** Skip parallax, floating blobs and auto-advancing
  carousels unless the DNA calls for them **and** they pass
  `references/motion.md`.
- **No new dependencies without a reason.** A material dependency, such as
  an animation library or UI kit, needs user approval.
- **Images:** use the user's assets or clearly marked placeholders. Never
  hotlink third-party images. Never present placeholders as final.
