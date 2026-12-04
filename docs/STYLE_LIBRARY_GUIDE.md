# Style Library Guide

The curated library lives in `skills/behim/library/`. Each profile is a pair:

| File | Purpose | Read by |
|---|---|---|
| `<category>/<id>.json` | Library metadata plus the Style DNA (validated against `style-profile.schema.json` and `style-dna.schema.json`) | Scripts (search, blend), and the agent when it needs exact traits |
| `<category>/<id>.md` | Research: context, philosophy, characteristics, per-medium translation guidance, originality notes, limitations, references | The agent, for nuance |
| `index.json` | **Generated** by `scripts/build_index.py`. Never edit it by hand | `search_library.py` |

Categories:

- `movements/`: art movements
- `graphic-movements/`: graphic and design movements
- `digital-styles/`: web and digital design languages
- `creators/`: artists and designers
- `techniques/`: visual techniques

## Quality gate (enforced by `validate_library.py` and CI)
1. Both schemas pass, including the strict DNA gate: at least 3 populated categories and at least 3 principles.
2. The `.md` file has every required section: Context, Visual philosophy, Distinctive characteristics, Translation guidance, Originality considerations, Limitations, References.
3. **Reviewed and published profiles cite at least 2 sources with URLs** that were actually consulted, with access dates.
4. The JSON references and the `.md` References section list exactly the same URLs, in both directions.
5. The `.md` header's `Review:` status matches the JSON `review.status`.
6. Every top-level bullet in Context, Visual philosophy and Distinctive characteristics is labelled **[doc]** (stated by a consulted source) or **[interp]** (BeHim interpretation). The only exceptions are explicit gap notes (`**Not documented…**`, `**Only in…**`, `**Where sources disagree…**`) and cross-references (`See the …`). Missing labels are warnings.
7. There are no numeric confidence values. Palette hex values that weren't measured are marked `expert_inference` with confidence `low`.
8. Profiles of living creators must use `originality.mode: principle_only`.
9. Relations point only to profiles that exist. The index is current.
10. Every shipped profile is produced by a generator in `tools/library_src/`, and the generator output equals the committed JSON (checked by `tests/integration/test_real_library.py`).

## Review status
- `draft`: fails a research requirement, for example only one independent source family. It is **excluded from search by default** (`--include-drafts` shows it).
- `reviewed`: passes the gate. Sources were read by the maintainer's research process on `reviewed_on`.
- `published`: reviewed, and spot-checked by a human. Reserved for releases.

## Research rules
- Use only legally accessible pages: museum glossaries (Tate and others), encyclopedias, reputable design publications. Never scrape books, image collections or proprietary databases.
- Paraphrase. Keep at most one short quotation per profile.
- Record disagreements between sources in Context or Limitations rather than silently picking one.
- If a category isn't covered by the sources, **leave it out of the DNA** and say so in Limitations.
- Every interpretation gets `kind: inference` and an honest confidence level.

## Adding profiles
1. Research at least 2 sources and note what each one actually says.
2. Add the DNA to a generator in `tools/library_src/` (batch files are the source of truth for the JSON), then run it.
3. Write the `.md` file by hand.
4. Run `python skills/behim/scripts/build_index.py` and `python skills/behim/scripts/validate_library.py`.
5. Run the test suite. `tests/integration/test_real_library.py` checks that the generator output matches the committed JSON.
6. Log the batch in `docs/LIBRARY_REVIEW.md`.
