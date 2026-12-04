# Style Library Guide

The library lives in `skills/behim/library/` and has two layers:

- **Profiles:** researched styles with Style DNA. Every one passes the quality
  gate below. This is what BeHim designs from.
- **The catalogue** (`catalogue.json`): about 1,600 more visual styles known by
  name, from Wikidata. Not research and no DNA. It helps BeHim find styles and
  start research, and it is where new profiles come from. See
  [The Style Catalogue](#the-style-catalogue).

Each profile is a pair:

| File | Purpose | Read by |
|---|---|---|
| `<category>/<id>.json` | Library metadata plus the Style DNA (validated against `style-profile.schema.json` and `style-dna.schema.json`) | Scripts (search, blend), and the agent when it needs exact traits |
| `<category>/<id>.md` | Research: context, philosophy, characteristics, per-medium translation guidance, originality notes, limitations, references | The agent, for nuance |
| `index.json` | **Generated** by `scripts/build_index.py`. Never edit it by hand | `search_library.py` |
| `catalogue.json` | **Generated** by `tools/build_catalogue.py` from Wikidata. Never edit it by hand | `search_library.py` (leads, `--show`, `--related`) |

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
7. If the style has a catalogue entry, add its Wikidata ID to `PROFILE_LINKS` in
   `tools/build_catalogue.py` and run `python tools/build_catalogue.py relink`.
   Search then shows the profile instead of the lead.

## The Style Catalogue

`skills/behim/library/catalogue.json` is built by `tools/build_catalogue.py` from
[Wikidata](https://www.wikidata.org/), whose data is CC0. Wikipedia and the Getty
Art & Architecture Thesaurus appear only as links and identifiers that Wikidata
holds; nothing is copied from them.

**What an entry holds:** id, name, aliases, kind, Wikidata's one-line
description, dates (marked approximate when Wikidata's precision is coarser than
a year), up to three places, related styles inside the catalogue (broader,
influenced by, follows, followed by), up to three associated artists (people
whose Wikidata "movement" is this style, most notable first), the number of
Wikimedia sites with an article (a rough notability measure), and links.
`profile` is set when a researched profile covers the style.

**How styles are selected** (all checked into the tool, so the selection can be
reviewed and reproduced):
1. Direct members (`instance of`) of 25 Wikidata classes for visual styles, such
   as art movement, art style, art genre, painting technique, handwriting style,
   Internet aesthetic, design language and architectural style. Subclasses are
   not followed: that tree pulls in literary and musical movements, fashion and
   individual artworks.
2. A notability floor of 5 Wikimedia sites (3 for small, design-relevant classes
   such as Internet aesthetics and design languages). People are excluded.
3. Items only in broad classes (art style, art genre, artistic technique and
   similar) are dropped when Wikidata also types them as a culture, period,
   state or non-visual genre. One exception is kept by hand: vaporwave.
4. A hand-checked exclusion list removes the rest of the non-visual items
   (music, literature, performance, film, philosophy), each with its reason.

**Kinds:** `movement`, `style`, `genre`, `technique`, `lettering`, `decorative`
(pottery, rug and tattoo styles), `aesthetic`, `design-language`,
`architecture`. Search ranks architecture lower, since BeHim designs for screens
and print.

**Known gaps:** Wikidata covers art history far better than digital design.
Typeface classes, many printing processes (halftone, risograph) and most web
styles are missing or poorly typed. Descriptions are terse and sometimes odd.
Treat the catalogue as a map of names, not as a source of facts.

**Refreshing it** (maintainers only; this is the one place the project uses the
network):

```bash
python tools/build_catalogue.py fetch      # queries Wikidata, caches the results in .cache/, builds
python tools/build_catalogue.py build      # rebuilds offline from the cache
python tools/build_catalogue.py relink     # applies PROFILE_LINKS without the cache
```

The default endpoint is QLever's Wikidata mirror (`https://qlever.dev/api/wikidata`),
because Wikidata's own query service rate-limited and timed out during the first
build. Pass `--endpoint https://query.wikidata.org/sparql` to use the official
service. Review the diff of `catalogue.json` before committing a refresh.
`tests/unit/test_catalogue.py` checks the committed file: structure, unique ids,
relations that resolve, profile links that match the tool, and a size budget.
