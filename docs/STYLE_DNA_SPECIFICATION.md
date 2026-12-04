# Style DNA Specification — v1

| Artifact | Path |
|---|---|
| Canonical schema | `skills/behim/schemas/style-dna.schema.json` (JSON Schema 2020-12) |
| Library wrapper | `skills/behim/schemas/style-profile.schema.json` |
| Blend input | `skills/behim/schemas/blend-request.schema.json` |
| Blend semantics | `skills/behim/schemas/vocabulary.json` (ordinal / set / range traits and the conflict table) |
| Author guide (for the agent) | `skills/behim/core/style-dna.md` |

## Design goals
1. **Deterministic.** Closed vocabularies let scripts validate, blend, compare
   and search without a model.
2. **Evidence-carrying.** Any trait can say how it is known (`observation`,
   `inference` or `documented`), by what method, with what confidence, and from
   which reference.
3. **Honest.** Confidence is qualitative (`high`/`medium`/`low`/`unknown`).
   Numbers appear only in measured fields: palette `share` requires
   `evidence.method` of `palette_extraction` or `measurement`, and the
   validator enforces this.
4. **Medium-independent.** The same DNA drives web, brand, graphic and art
   direction. Medium-specific decisions belong to the engines, not the DNA.

## Required top-level fields
`schema_version`, `id`, `name`, `source`, `visual_language`, `principles`,
`originality`, `confidence`.

Optional: `version`, `summary`, `avoid`, `references`, `blend`, `notes`.

## Categories and traits
Categories:

- `color`
- `composition`
- `geometry`
- `typography` (has an `applicable` flag)
- `texture`
- `lighting` (has an `applicable` flag)
- `motion` (website motion only; has an `applicable` flag)

Each trait is `{ "value": <enum or structured value>, "evidence"?: {...}, "notes"?: "..." }`.
Allowed values are listed in the schema `$defs`.

## Validation layers
`scripts/validate_dna.py` applies three layers:

1. **Version gate.** The major version must be supported. Today that is 1.
2. **JSON Schema.** Uses the built-in validator, a stdlib subset. It raises an
   error if a schema ever uses a keyword it doesn't implement, so the schema
   can't silently drift past what is enforced.
3. **Semantic rules** that JSON Schema can't express:
   - Every reference id used must resolve.
   - `duration_ms.min` ≤ `duration_ms.max`.
   - Motion traits imply `applicable` ≠ false.
   - Measured fields come only from measurement methods.
   - Warnings for a missing `reduced_motion` strategy and duplicate principles.

`--strict` adds the library quality gate: at least 3 populated categories, at
least 3 principles, and `avoid` present (warning only).

Exit codes: `0` valid, `1` invalid, `2` read or usage error.

## Compatibility and versioning
- `schema_version` uses SemVer: `1.MINOR.PATCH`.
- **PATCH**: documentation and description changes only.
- **MINOR**: adds optional fields or enum values. Every valid 1.x DNA stays
  valid. Adding an enum value counts as minor because it only widens what is
  accepted.
- **MAJOR**: renames, removals, required-field additions or meaning changes.
  The validator rejects other majors with a pointer to this section, rather
  than reporting dozens of field errors.

## Migration
No migrations exist yet (current major: 1). When v2 ships, this section will
contain:

1. A field-by-field mapping table from v1 to v2.
2. `scripts/migrate_dna.py`, a deterministic v1 → v2 converter that writes a
   new file and never edits in place.
3. One release in which the validator accepts both majors.

## Examples
- Valid: `tests/fixtures/dna/valid-*.json`
- Invalid, one defect each: `tests/fixtures/dna/invalid-*.json`. The expected
  error for each file is listed in `tests/schema/test_dna_schema.py`.
