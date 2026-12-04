# Library Review Log

## Batch 1 — 2026-12-03 (12 profiles)

How sources were gathered: a web-fetch research pass read each candidate page and reported only what the page said. Wikipedia pages were read verbatim up to about 40k characters; anything beyond that was model-summarised, so claims from the summarised part are marked as such or carry low confidence.

| Profile | Status | Sources read | Notes |
|---|---|---|---|
| bauhaus | reviewed | Tate, Wikipedia | Colour and typography not covered → omitted from the DNA |
| art-nouveau | reviewed | Tate, Wikipedia | Met unreachable (429). Colour omitted |
| de-stijl | reviewed | Tate, Wikipedia | Hex values are representative, not measured |
| constructivism | reviewed | Tate, Wikipedia | Wikipedia flagged "needs more citations" |
| impressionism | reviewed | Tate, Wikipedia | Lighting traits are interpretation (low confidence) |
| baroque | **draft** | Wikipedia ×2 | Britannica 403, Met 429. Needs an independent source |
| swiss-international-style | reviewed | Wikipedia ×2 (ITS, Swiss Style) | Two Wikipedia articles; dates and terminology disputed. Candidate for an independent source |
| art-deco | reviewed | Tate, Wikipedia | Colour and motifs rest on the summarised portion (low confidence) |
| memphis-design | reviewed | Wikipedia, Design Museum | — |
| brutalist-web-design | reviewed | NN/g, brutalistwebsites.com | No encyclopedic source exists; the directory defines no criteria |
| chiaroscuro | reviewed | Tate, Wikipedia | — |
| grid-systems | reviewed | Wikipedia, NN/g | Material Design page 404 |

Unreachable during this batch: Britannica (403), MoMA (403), and Met Heilbrunn Timeline pages (429).

**Open follow-ups:**
- ~~Add an independent source for baroque, then promote it to reviewed.~~ Done in batch 2 (Tate).
- Consider an independent source for swiss-international-style.
- Human spot-check before any profile is marked `published`.

## Batch 2: 2026-12-04 (10 profiles, 2 references, 1 promotion)

| Profile | Status | Sources read | Notes |
|---|---|---|---|
| baroque | **promoted to reviewed** | + Tate | Tate confirms general character only; detail still rests on Wikipedia |
| rococo | reviewed | Tate, Wikipedia | Sources disagree on dates and on its relation to the Baroque |
| surrealism | reviewed | Tate, Wikipedia | Visual DNA sparse and low-confidence (sources cover aims and methods, not form) |
| pop-art | reviewed | Tate, Wikipedia | Originality constraint: no third-party brands or characters |
| minimalism | reviewed | Tate, Wikipedia (general article) | Visual-arts sub-article not read |
| futurism | reviewed | Tate, Wikipedia | Ideology explicitly excluded in the originality constraints |
| william-morris | reviewed | V&A, Wikipedia | Historical creator; dye and type details were only in the summarised portion, so not used |
| piet-mondrian | reviewed | Wikipedia, Tate (biography) | Historical creator; Smarthistory 403 |
| flat-design | reviewed | Wikipedia, NN/g | — |
| neobrutalism | **draft** | NN/g only | Wikipedia 404; IxDF had no topic page |
| negative-space | reviewed | Wikipedia, IxDF | — |

**Moved to `references/` instead of profiles:** colour harmony (`references/color-harmony.md`) and visual hierarchy (`references/visual-hierarchy.md`). Both are universal theory with no distinctive look to encode as Style DNA.

Unreachable in this batch: Smarthistory (403).

**Library total:** 22 profiles: 21 reviewed, 1 draft.

## Batch 3: 2026-12-04 (9 profiles)

| Profile | Status | Sources read | Notes |
|---|---|---|---|
| renaissance | reviewed | Tate, Wikipedia, National Gallery | Visual traits from Wikipedia's verbatim sections; Italian tradition emphasised |
| expressionism | reviewed | Tate, Wikipedia | Movement boundaries blurred |
| abstract-expressionism | reviewed | Tate, Wikipedia | Two strands (action / colour field); the originality constraint says to pick one |
| cubism | reviewed | Tate, Wikipedia | DNA mixes Analytical and Synthetic phases (noted in Limitations) |
| biomorphism | reviewed | Tate, Wikipedia | Wikipedia's *Organic design* page 404 |
| alphonse-mucha | **draft** | Wikipedia ×2 (Mucha, Slav Epic) | Mucha Foundation site certificate error; most visual detail was in the summarised portion |
| skeuomorphism | reviewed | Wikipedia, NN/g | — |
| glassmorphism | reviewed | NN/g, Wikipedia | Wikipedia article has unsourced statements |
| collage | reviewed | Tate (Collage, Photomontage), Wikipedia | Rights constraint: only client, licensed or public-domain fragments |

**Dropped:** Postmodern design. Every candidate source returned 404 (two Wikipedia titles and a V&A article), and the Design Museum home page had no relevant article. It was left out rather than written from memory.

**Library total after batch 3:** 31 profiles: 29 reviewed, 2 draft (neobrutalism, alphonse-mucha).
Coverage by kind: 15 movements, 3 graphic movements, 5 digital styles, 5 techniques, 3 historical creators.

**Open follow-ups:**
- Second sources for neobrutalism and alphonse-mucha.
- Postmodern design, once a working source is found.
- Human spot-check of all 29 reviewed profiles before marking any `published`.

## Batch 4 and promotions: 2026-12-04 (1 new profile, 2 promotions)

Sources were found by web search, then read by a fetch pass that reported only what each page said.

| Profile | Status | Sources read | Notes |
|---|---|---|---|
| neobrutalism | **promoted to reviewed** | NN/g, + LogRocket (2023), + HubSpot (2025) | All three are industry blogs; no encyclopedic source exists. They agree on thick borders, hard unblurred shadows, contrast and loud type. They disagree on colour count (NN/g 2–3; LogRocket "several"; HubSpot one or two, or many), which is now recorded instead of the earlier fixed "2–3" rule |
| alphonse-mucha | **promoted to reviewed** | Wikipedia ×2, + Cambridge University Library blog (2018) | Cambridge confirms pastels, halos and floral framing, and adds commercial range and *Documents décoratifs*. Line, lettering and print technique remain undocumented, so they are not in the DNA. Europeana: 403 |
| postmodern-design | reviewed (new) | V&A, open textbook (BCcampus, CC BY 4.0, Lumen edition), AIGA Eye on Design | Type and grid traits rest on the textbook. Dates differ between sources. Only the body of the AIGA article was read verbatim. Philadelphia Museum of Art: 404; BCcampus original: 403 |

**Validator upgrade, same day.** `validate_library.py` now cross-checks every `.md` against its JSON: the review status in the header, the reference URLs in both directions, and a `[doc]`/`[interp]` label on every top-level claim bullet. The first run found 3 profiles (constructivism, swiss-international-style, grid-systems) whose Wikipedia URLs contain parentheses. These were a parser bug in the new check, not a data error, and are now covered by a regression test. It also found that the test fixtures cited URLs their JSON did not list; the fixtures are fixed.

**Library total:** 32 profiles, all reviewed (0 drafts).
Coverage by kind: 15 movements, 4 graphic movements, 5 digital styles, 5 techniques, 3 historical creators.

**Open follow-ups:**
- Human spot-check of all 32 reviewed profiles before any is marked `published`.
- An independent (non-Wikipedia) source for swiss-international-style.
