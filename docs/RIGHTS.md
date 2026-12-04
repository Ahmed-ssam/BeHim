# Rights and licences

This page explains what BeHim's licence covers, and what it doesn't. It is not
legal advice.

## Covered by the Apache License 2.0

Everything the maintainer wrote and has the right to license:

| Material | Where |
|---|---|
| Source code (scripts, tests, tools) | `skills/behim/scripts/`, `tests/`, `tools/` |
| Skill instructions, engines, references, templates, schemas | `skills/behim/` (except as noted below) |
| Original style research notes | `skills/behim/library/**/*.md` and the DNA in `*.json` |
| Original examples (fictional brands, original SVG, HTML and CSS) | `examples/` |
| Documentation | `docs/`, `README.md` and the other root files |

## Not covered: third-party works

- **Artworks, designs, logos and brands** that the library *describes* belong to
  their creators and owners. BeHim contains **no reproductions** of them: no
  images, no traced artwork, no copied logos.
- **Sources** cited in each profile (museum pages, encyclopaedias, books,
  articles) belong to their publishers. The research notes summarise them in
  BeHim's own words and link to them. They don't redistribute them.
  - Each reference records `permission: analysis_only`.
  - Where the source's licence is known, it is recorded too. For example, the
    open textbook behind *Postmodern design* is CC BY 4.0, and the notes
    paraphrase it.
- **Names** of movements, artists, designers and brands are used only to
  describe them.

If you believe something in BeHim infringes your rights, open an issue (or a
private report, see [SECURITY.md](../SECURITY.md)). It will be reviewed and
removed if necessary.

## Your content

- **Your references** (images, screenshots, URLs, moodboards) remain yours. BeHim
  analyses them on your machine and never copies reference images into the
  skill or into saved profiles. It asks before sending anything to an external
  service.
- **Your custom profiles** in `.behim/styles/` or `~/.behim/styles/` are yours.
  Updates never touch them.

## What you make with BeHim

- Rights in your output depend on you, your inputs and the tools you use.
  BeHim's licence claims nothing over it.
- BeHim works from **principles, not expressions**, and checks for resemblance
  to the references it was given. That reduces the risk of copying, but **it is
  not a trademark search or a legal clearance**. For a logo or brand, get a
  professional trademark search before you rely on it.
- For **living creators**, BeHim works only from general principles and won't
  imitate their personal style ([`core/originality-policy.md`](../skills/behim/core/originality-policy.md)).
- **Fonts** must be open-licence or licensed by you. BeHim records the font
  source it used.
