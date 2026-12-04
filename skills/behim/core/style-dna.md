# Writing Style DNA

The canonical contract is `schemas/style-dna.schema.json` (version 1.x). This
page covers the parts that are easy to get wrong. When you need exact allowed
values, open the schema.

## Shape

```json
{
  "schema_version": "1.0.0",
  "id": "kebab-case-id",
  "name": "Human Name",
  "version": "1.0.0",
  "summary": "One or two plain sentences.",
  "source": { "type": "user_references", "reference_ids": ["ref-01", "ref-02"] },
  "visual_language": {
    "color":       { "...": { "value": "...", "evidence": { "...": "..." }, "notes": "optional" } },
    "composition": { "...": "..." },
    "geometry":    { "...": "..." },
    "typography":  { "applicable": true },
    "texture":     { "...": "..." },
    "lighting":    { "applicable": false },
    "motion":      { "applicable": true, "reduced_motion": { "value": "reduce_to_fade" } }
  },
  "principles": [
    { "statement": "Specific, checkable principle", "category": "composition",
      "evidence": { "kind": "inference", "method": "expert_inference", "confidence": "medium", "source": "ref-02" } }
  ],
  "avoid": ["anti-patterns that would break or genericize this language"],
  "originality": { "mode": "transformative", "constraints": ["no reuse of ref-03's illustration motifs"] },
  "confidence": { "overall": "medium", "rationale": "why" },
  "references": [ { "id": "ref-01", "type": "screenshot", "provenance": "user_provided", "permission": "user_owned" } ]
}
```

- `source.type` is one of `curated`, `user_references`, `custom`, `blend`,
  `description`.
- In the example, `"..."` stands for a trait name, such as
  `"saturation": {"value": "moderate"}`.

## Rules

1. **Closed vocabulary.** Every trait `value` must come from the schema's
   enum. If nothing fits, choose the closest value and explain the nuance in
   `notes`. Don't invent values. A closed vocabulary is what makes blending,
   search and checks deterministic.
2. **Evidence on traits that matter.** At minimum, give evidence for traits
   you'll rely on during execution, and for anything with confidence `low`.
   `evidence.kind` is one of:
   - `observation`: visibly present
   - `inference`: derived from observations
   - `documented`: stated by a source you consulted
3. **No invented numbers.** Overall and per-trait confidence are qualitative.
   Palette `share` values and similar measured fields are allowed **only**
   when `evidence.method` is `palette_extraction` or `measurement`. The
   validator enforces this.
4. **Applicability.** Set `typography.applicable` and `lighting.applicable` to
   `false` instead of filling them with guesses. `motion` describes **website
   motion only**. Every motion profile needs a `reduced_motion` strategy.
5. **Principles carry the style.** Aim for 3–7 statements. Each should explain
   several traits at once and be checkable in the output. Library profiles
   need at least 3 principles and at least 3 populated categories (`--strict`).
6. **`avoid` is mandatory in practice.** List the generic moves this language
   rejects, for example "soft purple-blue gradients", "centered hero with
   three feature cards", "decorative floating blobs". The critic checks
   output against this list.
7. **Reference integrity.** Every `ref-…` id used in `evidence.source` or in
   `source.reference_ids` must exist in `references`.

## Validate every time

```bash
python "${CLAUDE_SKILL_DIR}/scripts/validate_dna.py" dna.json
```

Fix every error. Read the warnings: they flag missing reduced-motion
strategies, missing anti-patterns and mismatched evidence.

## Versioning

- `schema_version` follows SemVer.
- **Minor** versions only add optional fields, so old DNA stays valid.
- **Major** versions may rename or remove fields. They ship a migration note
  in `docs/STYLE_DNA_SPECIFICATION.md`, and the validator reports an
  unsupported major version clearly instead of failing on individual fields.
- The DNA's own `version` tracks edits to that profile. Bump it when you
  change traits, and save custom profiles through `profile_tool.py save`,
  which keeps history.

## Presenting DNA to the user

Don't paste raw JSON unless asked. Translate it into plain language:

- what it looks like
- why it works
- what it will avoid
- what is uncertain

Offer to save it as a custom profile.
