# Controlled Style Blending

Blending makes one coherent language out of 2–5 sources. It is **not** mixing
images, and weights are **not** pixel ratios. A weight says how much priority a
source has when the sources disagree.

## When to blend

- The user asks for a combination, such as "Bauhaus structure with Art Nouveau
  softness".
- The user's references contain two clearly different languages, and they
  want both.

When one style fits, use it alone. Single-style mode is the default.

## Procedure

1. **Get valid DNA for each source.** Use library profiles, the user's
   reference DNA, or custom profiles.
2. **Agree the roles.** Ask, or propose with reasons, which source is dominant
   and which are secondary or supporting. Turn that into weights. Example: a
   60 / 25 / 15 split means "structure from A, ornament from B, typographic
   discipline from C".
3. **State hard constraints**, such as brand colors, accessibility contrast,
   or "must work in monochrome". Write each one as a trait constraint where
   possible: `{"color.temperature": "warm"}`. Constraints always win.
4. **Run the script:**

   ```bash
   python "${CLAUDE_SKILL_DIR}/scripts/blend_styles.py" request.json --out blended.json
   ```

   The request format is in `schemas/blend-request.schema.json`. Sources can
   be library ids, custom profile ids, or file paths.
5. **Read the decision log** in `blended.json` → `blend.decisions`:

   | action | meaning |
   |---|---|
   | `shared` | All sources agree. These traits are the backbone of the blend |
   | `weighted_mean` | Ordinal traits averaged by weight, e.g. density *high* + *low* → *moderate* |
   | `union` | Set traits merged; items with less than 25% backing dropped |
   | `weighted_vote` | Different but compatible values; the heavier one is kept |
   | `conflict_resolved` | Incompatible values (from `schemas/vocabulary.json`); the heavier one wins and the loser is in `rejected` |
   | `constraint_override` | A user requirement replaced the style value |
   | `single_source` | Only one source defines this trait |

6. **Resolve every `review` note.** The script flags decisions that are often
   incoherent and prints them as `review:` lines:

   | Flag | What happened | Typical fix |
   |---|---|---|
   | muddy middle | Ordinal sources are 3 or more steps apart, so the mean may read as neither style | Let the dominant source keep its value, or split by zone (display vs body, hero vs content) |
   | minority extreme | A `very_low`/`very_high` value came from one source holding less than 50% of the weight | Soften it one step, confine it to accents, or confirm it with the user |
   | minority only | A trait came from a source holding less than 25% of the weight | Keep it only if it serves the direction |
   | near tie | A conflict was won by less than 0.10 of the weight | Ask the user, or add a constraint |

   A flag is a prompt to decide, not an error. A constraint on that trait
   clears the flag, because the user has decided.
7. **Judge the rest of the coherence yourself.** The script can't see:
   - **Principle tension.** A dominant principle that contradicts a secondary
     one. Rewrite the secondary one as a *bounded* influence, for example
     "organic curves appear only in illustrative accents, never in layout
     structure".
   - **Palette and principle mismatch.** A palette that contradicts the
     colour principles, such as a "restrained" principle beside eight saturated
     swatches.
8. **Edit by hand if needed, then re-validate.** For each flag you resolve,
   replace the `review` note with an `explanation` of what you decided.
   Deliver no DNA that still has unresolved `review` notes.
9. **State it with the result** in plain language:
   - the dominant principles and where each comes from
   - each conflict and how it was resolved
   - the palette
   - what the blend avoids

   The user can re-weight it with their next prompt; then re-run.

## Built-in safety properties

- **Originality.** The blend takes the *most restrictive* originality mode of
  its sources.
- **Confidence.** The blend's confidence is the *lowest* of its sources. A
  blend is never more certain than its weakest input.
- **References.** Reference ids are namespaced per source
  (`ref-<source>-<id>`), so provenance survives the merge.
