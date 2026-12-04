# Art Direction: Checks

Severity:
- **B** (blocking): fix before delivery.
- **M** (major): fix, or report it explicitly.
- **m** (minor): report.

Always state whether real images were inspected.

## Concept and story
- [M] The concept answers "what is happening, and why should the audience
  care?" in one sentence.
- [M] The visual idea expresses the brief's message, not just a mood.

## Style fidelity
- [M] The value plan, palette proportions, light and texture match the DNA.
- [M] Every DNA principle can be traced in the direction document.
- [B] Nothing from the DNA's `avoid` list appears.

## Originality
- [B] No recreation of a specific artwork, character, film still or living
  artist's signature motifs.
- [B] Prompt packs contain no artist names, trademarks or real people without
  consent.
- [M] It avoids generic AI imagery tropes: glossy over-rendered skin,
  symmetrical "epic" centred heroes, teal-and-orange by default, floating
  particles, lens-flare clichés.
- [B] Moodboard and collage sources are rights-cleared, or are the user's
  own. Third-party images aren't redistributed.

## Visual quality (only when images can be seen)
- [M] One clear focal point; the eye path follows the plan.
- [M] Value structure reads in greyscale; check a desaturated version.
- [M] Anatomy, perspective and object logic are coherent. Note any artefacts
  in generated images.
- [M] Series: fixed elements stay consistent across images.

## Practical
- [M] Format, aspect ratio and the safe area for text are specified.
- [M] If text will overlay the image, a quiet area is planned and contrast
  is checked.
- [B] If an external image service was used, the user approved what was
  sent.

## Honesty
- [B] Never describe an image you have not seen. Without an image tool,
  deliver the direction and say that no image was produced or inspected.

## Running and reporting
Follow `core/critic.md`: scripts first, then inspection at every required
size, with a method recorded for each result. Report with
`templates/evaluation-report.md` and lint it with `scripts/report_check.py`
before delivery.
