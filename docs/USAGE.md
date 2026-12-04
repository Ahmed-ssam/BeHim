# Using BeHim

Install it first ([INSTALLATION](INSTALLATION.md)), then start a new Claude
Code session. There are no special commands to learn: describe what you want.
To call BeHim explicitly, start your message with `/behim` (`/behim:behim`
if you installed the plugin).

## What to ask

| You want to… | Ask something like |
|---|---|
| Find out why a design feels generic | "Our landing page looks like every startup site. Why, and what would make it distinctive?" |
| Understand a style | "Analyze the Swiss International Style: principles, palette, type, and how sure you are about each." |
| Capture your references | "Here are three screenshots of sites I like. Create a reusable Style DNA from them." |
| Combine styles | "Blend Bauhaus and Art Nouveau, about 70/30, for a ceramics studio's posters." |
| Apply a style to a website | "Restyle this project's landing page in a De Stijl direction." |
| Create a brand mark | "Design a logo for a bike-repair co-op using Constructivist principles." |
| Direct illustration | "Write an art-direction brief for a picture book about tide pools, inspired by Art Nouveau." |
| Review existing work | "Critique this page against our brand's Style DNA." |

You don't need design vocabulary. BeHim explains decisions by what they do,
and answers in your language.

## What happens

1. **BeHim asks only what it can't work out itself.** It inspects your project
   (framework, existing tokens) and states its assumptions.
2. **It proposes a direction.** You see the 3–6 key principles, the palette,
   the type and shape character, what it will avoid, the open uncertainties,
   and for a blend, the weights.
3. **You decide.** Reply in plain words:
   - "approved": go ahead;
   - "warmer palette, keep the rest": a modification;
   - "more Bauhaus, 80/20": re-weight;
   - "try Swiss style instead": replace.

   BeHim doesn't start major work before this.
4. **It builds** with the matching engine (see [ENGINES](ENGINES.md)).
5. **It critiques its own work** against the approved DNA, fixes blocking and
   major issues, and re-checks, for up to three rounds.
6. **It delivers** the work, a short DNA summary, the reasoning behind the
   main decisions, what was verified and *how*, and what wasn't.

If you already know what you want, say so up front ("the direction is
approved: neobrutalism, thick borders, flat shadows") and BeHim skips
straight to building.

## Reading the report

Every check names its method:

| Method | Means |
|---|---|
| `script (name.py)` | A bundled script measured it |
| `screenshot (320px)` / `render` | A rendered image was actually inspected, at that size |
| `dom (1280px)` / `browser` | Measured in a live page |
| `simulation` | A condition was forced, such as reduced motion |
| `code review` | Read in the source, not seen |
| `not checked (reason)` | Not done. Listed under limitations |

There are no numeric scores. Findings are **B** (blocking), **M** (major) or
**m** (minor). "Not visually verified" means nothing looked at the rendered
result, usually because the session had no browser tool.

## Custom style profiles

Ask BeHim to save a Style DNA ("save this as our house style"), or use the
script yourself:

```bash
python "<skill>/scripts/profile_tool.py" save dna.json --scope project --note "approved 2026-12-04"
python "<skill>/scripts/profile_tool.py" list
python "<skill>/scripts/profile_tool.py" export my-house-style --format yaml
```

| Scope | Folder |
|---|---|
| `project` (default) | `<project>/.behim/styles/<id>/` |
| `personal` | `~/.behim/styles/<id>/` |
| `env` | `$BEHIM_HOME/styles/<id>/` |

Saving validates the DNA and keeps the previous version in `history/`.
Reference images are never copied into a profile.

## Useful scripts on their own

All run locally, without Claude, from the installed skill's `scripts/` folder:

```bash
python search_library.py "organic editorial ornament" --medium web --limit 5
python search_library.py --show ukiyo-e
python contrast_check.py "#595959" "#FFFFFF"
python svg_check.py logo.svg --logo
python critic_scan.py index.html styles.css --dna style-dna.json --brief brief.txt
python report_check.py EVALUATION.md
```

Each script prints its options with `--help`.

## Good habits

- Give real constraints early: brand colours, fonts you own, the tech stack, and
  deadlines.
- Share references as files or screenshots. They stay on your machine.
- Ask for the **three most generic decisions** in any output. BeHim lists them
  in every report anyway.
- If something must be true (a statistic, a client name), provide it. BeHim
  won't invent facts, and labels placeholders as placeholders.
