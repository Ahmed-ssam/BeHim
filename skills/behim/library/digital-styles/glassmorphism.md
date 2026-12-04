# Glassmorphism

> Kind: digital style · named in 2020 · Review: reviewed 2026-12-04
> Label key: **[doc]** stated by a consulted source · **[interp]** BeHim interpretation

## Context
- [doc] Coined by Michał Malewicz in 2020. macOS Big Sur is an early example; Windows Aero was a precursor. Apple's Liquid Glass followed in 2025. Wikipedia claims it began replacing flat design by the mid-2020s. (Wikipedia)
- [doc] Popular since 2020 and prominent in Apple and Microsoft design systems, where it is often called a "material" (Fluent's Acrylic). (NN/g, Megan Brown, 2024)

## Visual philosophy
- [doc] Use levels of translucency to create depth and contrast between foreground and background, like frosted glass. (NN/g)

## Distinctive characteristics
- [doc] Opacity plus background blur. Strokes and gradients add depth, and a gradient fill can mimic light reflecting off glass. NN/g's example: a 30%-opacity white panel with 25px blur keeps background edges visible; 100px blur blends them. (NN/g)
- [doc] Vibrant colours under semi-transparent layers, rounded edges, a thin outline, soft lighting. More transparent surfaces read as closer to the user. (Wikipedia)
- [doc] The main problem is readability. Meet WCAG contrast, increase blur over busy backgrounds, prefer simple backgrounds, let users adjust transparency, use the effect sparingly, and reuse platform materials. (NN/g)

## Translation guidance
- **Web/UI** [interp]: in CSS, use `backdrop-filter: blur()` on a semi-transparent surface with a 1px light border. Provide a solid fallback for browsers without backdrop-filter, and when the user requests reduced transparency (`prefers-reduced-transparency` where supported). Limit it to overlays such as nav bars, sheets and dialogs. Test text contrast against the *worst* background region.
- **Brand** [interp]: limited.
- **Graphic/print** [interp]: limited. The effect depends on screen layering.
- **Illustration** [interp]: limited.

## Originality considerations
Glassmorphism is a common template look. Use it where layering means something (context kept visible behind an overlay), not as decoration.

## Limitations
Wikipedia's article contains unsourced statements, and its "replacing flat design" claim is unverified. `prefers-reduced-transparency` browser support is BeHim's note and should be checked per project.

## References
- Nielsen Norman Group, Megan Brown, "Glassmorphism: Definition and Best Practices" (2024). https://www.nngroup.com/articles/glassmorphism/. Accessed 2026-12-04.
- Wikipedia, "Glassmorphism". https://en.wikipedia.org/wiki/Glassmorphism. Accessed 2026-12-04 (CC BY-SA 4.0, paraphrased).
