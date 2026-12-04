# Website Motion: Reference

For the Digital Experience engine only. General motion graphics and video are
out of scope. Sources were consulted on 2026-12-04 and are listed at the end.
Items marked [interp] are BeHim's guidance; everything else is sourced.

## 1. Purpose first
Motion catches the eye, because peripheral vision detects movement, so it
distracts when it has no purpose (NN/g, *Role of Animation*). Legitimate
purposes:

- **Feedback**: a control responds; a dragged item previews its drop.
- **State or mode change**: an icon morphs between states.
- **Loading**: skeleton screens.
- **Spatial metaphor**: zoom for hierarchy, slide for sequential steps.
- **Orientation**: accordions, scrolling to an anchor, so users don't get lost.
- **Signifier**: movement hints at how to interact, e.g. swipe to dismiss.

If an animation serves none of these, remove it. Concurrent animations weaken
each other (NN/g's Hipmunk example).

## 2. Timing (NN/g, *Executing UX Animations*)
| Case | Duration |
|---|---|
| Simple feedback (checkbox, toggle) | about 100 ms, the lower edge of perceivable motion |
| Substantial change (modal, panel) | 200–300 ms |
| Large movement across a large screen | up to about 400 ms |
| General range | 100–500 ms. At 500 ms motion "feels like a drag". Animations are more often too long than too short |
| Enter vs exit | Entering is slightly longer, e.g. about 300 ms in and 200–250 ms out |
| Frequency | The more often an animation is seen, the shorter and subtler it should be |

**Easing:** ease-out for entering elements; ease-in or ease-in-out for some
exits. Linear motion looks unnatural (NN/g). Map the DNA's
`motion.duration_ms` and `motion.easing` onto these ranges. Values outside
100–500 ms need a stated reason [interp].

## 3. Performance (web.dev, Paul Lewis)
- Animate only **`transform` and `opacity`**. These are the properties the
  compositor can handle alone. Remap layout-affecting animations onto them
  using the FLIP technique.
- Set `will-change: transform` only on elements you will animate. Never
  promote everything (`* { will-change: transform }` is a named
  anti-pattern), because every layer costs memory and GPU upload.
- Check the Layers and Paint panels in DevTools. Aim for about 4–5 ms of
  compositing during scroll or transitions.
- NN/g notes opacity can be expensive on some platforms. Profile on the
  target devices.

## 4. Accessibility (non-negotiable)
| Rule | Requirement | Level |
|---|---|---|
| `prefers-reduced-motion` | Values `no-preference` and `reduce`. Widely available since Jan 2020. Users set it in their OS (Windows Animation Effects, macOS/iOS Reduce Motion, Android Remove animations, GNOME and KDE settings) (MDN) | — |
| WCAG 2.3.3 Animation from Interactions | Motion triggered by interaction can be disabled unless essential. Parallax is named as often non-essential. Scrolling content into view is allowed; extra scroll effects must be switchable. Sufficient technique: the CSS reduced-motion query (C39) | AAA (BeHim treats it as **required**) [interp] |
| WCAG 2.2.2 Pause, Stop, Hide | Content that moves, blinks or scrolls, starts automatically, lasts more than 5 s and runs alongside other content needs pause, stop or hide. "Automatically" includes starting on scroll or hover. Pausing must not trap focus | A |
| WCAG 2.3.1 Three Flashes | No more than 3 flashes in any 1-second period, unless below the general and red flash thresholds | A |

Under WCAG's definition, "motion animation" covers movement and size or
position changes. Colour and opacity changes that don't alter perceived size,
shape or position are excluded. The page has an erratum about blur, so treat
blur as motion to be safe [interp].

## 5. Default pattern [interp]
```css
:root {
  --dur-feedback: 100ms;
  --dur-enter: 280ms;
  --dur-exit: 200ms;
  --ease-out: cubic-bezier(0.2, 0.7, 0.2, 1);
}
.reveal { transition: transform var(--dur-enter) var(--ease-out), opacity var(--dur-enter) var(--ease-out); }

@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after {
    animation-duration: 0.01ms !important;
    animation-iteration-count: 1 !important;
    transition-duration: 0.01ms !important;
    scroll-behavior: auto !important;
  }
}
```
- The global reset is a safety net. Also design an explicit alternative for
  each important animation, following the DNA's `motion.reduced_motion`:
  - `remove`: no animation.
  - `reduce_to_fade`: opacity only.
  - `static_equivalent`: the final state, shown immediately.
- Reveal-on-scroll: content must be visible without JavaScript and when
  reduced motion is on. Never hide content behind an animation that might not
  run.
- Carousels: no auto-advance. If one is unavoidable, provide pause and stop
  (WCAG 2.2.2).

## 6. Mapping DNA `motion.character` to behaviour [interp]
| character | Typical durations | Easing | Notes |
|---|---|---|---|
| still | none, or 100 ms feedback only | ease-out | State changes only |
| restrained | 100–250 ms | ease-out | Fades and small translates of 4–8px or less |
| precise_mechanical | 120–240 ms | linear or steps for indicators, ease-out elsewhere | Crisp, grid-aligned movement |
| fluid_organic | 250–450 ms | ease-in-out | Continuous, no overshoot |
| playful_elastic | 200–400 ms | spring with light overshoot | Use sparingly: frequent motion must be subtle |
| dramatic_cinematic | 300–500 ms, one moment per page | ease-in-out | Hero only, never on routine interactions |
| abrupt_glitch | 50–150 ms steps | steps() | Keep flashes under 3 per second (2.3.1) |

## Sources
- MDN, "prefers-reduced-motion". https://developer.mozilla.org/en-US/docs/Web/CSS/@media/prefers-reduced-motion
- MDN, "prefers-reduced-transparency" (marked experimental, limited availability). https://developer.mozilla.org/en-US/docs/Web/CSS/@media/prefers-reduced-transparency
- W3C WAI, Understanding SC 2.3.3. https://www.w3.org/WAI/WCAG22/Understanding/animation-from-interactions.html
- W3C WAI, Understanding SC 2.2.2. https://www.w3.org/WAI/WCAG22/Understanding/pause-stop-hide.html
- W3C WAI, Understanding SC 2.3.1. https://www.w3.org/WAI/WCAG22/Understanding/three-flashes-or-below-threshold.html
- web.dev, Paul Lewis, "Stick to compositor-only properties and manage layer count". https://web.dev/articles/stick-to-compositor-only-properties-and-manage-layer-count
- NN/g, Page Laubheimer, "Executing UX Animations: Duration and Motion Characteristics" (2020). https://www.nngroup.com/articles/animation-duration/
- NN/g, Page Laubheimer, "The Role of Animation and Motion in UX" (2020). https://www.nngroup.com/articles/animation-purpose-ux/
