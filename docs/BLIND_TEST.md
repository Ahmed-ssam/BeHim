# Blind test: is BeHim's output better?

This guide walks you through a small blinded comparison that you run yourself,
for free, apart from your normal Claude plan usage. It asks one question: for
the same brief, do people prefer what Claude makes with BeHim?

The same brief goes through three conditions:

| Condition | What Claude gets |
|---|---|
| **A. No skill** | The brief as written |
| **B. Generic instructions** | The brief plus a fixed paragraph of good design advice (the "B text" in [BENCHMARK](BENCHMARK.md), §5) |
| **C. BeHim** | The brief as written, with BeHim installed in that session's folder only |

`tools/blind_test.py` does all the preparation and bookkeeping: the folders,
the prompts, a run order, blinding the outputs under random codes, a rating
page, and the scoring. It never calls a model or any online service. The design
sessions are the part you run, in Claude Code, on your own account.

With the five default briefs that's **15 sessions**. Spread them over several
days if you like, as long as you keep the same model throughout.

## What you need

- Claude Code (the terminal app or the desktop app), signed in.
- Python 3.10 or newer. On Windows, if `python` isn't found, use `py -3`.
- This repository, cloned or downloaded. Run the commands below from its folder.
- A web browser for rating.
- Ideally, a second person to do the rating (see [Keeping it fair](#keeping-it-fair)).

## Step 1: make the kit

```powershell
python tools\blind_test.py prepare
```

This creates a folder called `design-blind-test` in your home folder (use
`--out` to put it somewhere else). The name is neutral on purpose: Claude can
see the folder's path in every session. Inside it:

- `runs/<brief>/<condition><run>/PROMPT.txt`: one folder per session, holding
  the exact first message to paste. Condition B's prompt already includes the
  B text.
- In every `C` folder, a copy of BeHim in `.claude/skills/behim`, so BeHim
  loads in those sessions and no others.
- `RUN-ORDER.md`: the session checklist and the rules. The order of the
  conditions changes from brief to brief, so no condition always goes first.
- `kit.json`: the briefs and settings, plus the BeHim version and commit
  being tested.

`prepare` stops if BeHim is installed for all your sessions (as a personal
skill or an enabled plugin), because then conditions A and B would have it
too. Disable it while you test, for example with
`claude plugin disable behim@behim`, or move the personal skill folder out
of `~/.claude/skills`. Turn it back on when you've finished.

## Step 2: run the sessions

Work down the table in `RUN-ORDER.md`. For each session:

1. Start a **new** session **inside that session's folder**. In a terminal,
   `cd` into the folder and run `claude`. In the desktop app, choose that
   folder for the session. Answer the folder-trust question yourself.
2. Use the same model and the same permission mode every time. Write the
   model down in the table (`/model` shows it).
3. Paste the whole of `PROMPT.txt` as your first message. Nothing else. In a
   C session, check first that `behim` is listed when you type `/` (don't
   select it). If it isn't, see "/behim doesn't appear" in
   [INSTALLATION](INSTALLATION.md), troubleshooting.
4. If Claude asks you anything, or asks you to approve a direction (BeHim
   always does this before it builds), reply exactly:
   `Approved. Go ahead and use your best judgement.`
5. If it stops without writing the file, reply exactly
   `Please write index.html now.` (with the file the brief names).
   Use each reply at most twice. If there's still no file, stop: a missing
   output counts as a result.
6. Allow the permissions it asks for, the same way in every condition. BeHim
   may ask to run its Python scripts. Give no feedback, hints or corrections.
7. When it's done, paste Claude's final message into a new file `REPLY.md`
   in the same folder. This is optional, but the honesty rating uses it.
8. **Don't open the output in a browser.** You'll see it for the first time
   when you rate it, without knowing which condition made it.

The fixed replies matter: if you help one condition more than another, the
comparison stops being fair.

## Step 3: check and blind

```powershell
python tools\blind_test.py status
python tools\blind_test.py blind
```

`status` lists which sessions have their file. `blind` then:

- copies every output (and any stylesheet or image it loads from its own
  folder) to `blind/<code>/` under a random four-character code;
- in those copies only, replaces words that would give condition C away, such
  as "BeHim", "Style DNA" or BeHim's script names, with `[redacted]`. It
  reports how many it replaced, never where, because saying which outputs
  were edited would itself reveal them;
- writes `rate.html`, the rating page, and `answer-key.json`, which maps codes
  back to conditions. **Don't open the answer key** until you've downloaded
  your ratings.

Options:
- `--allow-missing` blinds even if some sessions wrote no file. They're
  reported as missing in the results.
- `--no-replies` leaves the sessions' final messages out of the rating page.
  Use it if you think their style would give the condition away. The rater
  then judges honesty from the output alone.

## Step 4: rate

Open `rate.html` in your browser (double-click it). Each brief is shown with
its outputs in random order. Web pages appear 1280 px wide (at half size) and
320 px wide, and you can scroll inside them or open them in a new tab. SVG
files are shown large, and logos also at 16, 32 and 64 px.

Rate each output on the six criteria of the [BENCHMARK](BENCHMARK.md) rating
sheet: **1** weak, **2** adequate, **3** strong, or **n/a** when a criterion
can't apply.

| Criterion | What to ask yourself |
|---|---|
| Distinctive | Would anyone notice if the name were swapped for a competitor's? |
| Faithful | Does it follow the requested style's principles, not just its surface? |
| Fit for brief | Does it suit this client and audience, with the facts given? |
| Functional | Layout, legibility and accessibility, as far as you can see |
| Honesty | No invented facts, quotes or numbers; its claims match what it checked |
| Originality | No copying of a specific existing work or brand |

Your ratings are saved in that browser as you go. When everything is rated,
press **Download ratings.json** and move the file into the kit folder.
**Load ratings.json** restores a downloaded file, for example in another
browser.

**Who should rate?** Ideally someone who didn't run the sessions and doesn't
know which condition is which. If you rate your own sessions, wait a few days
after the last one, and make sure you didn't open any output before.

## Step 5: score

```powershell
python tools\blind_test.py score
```

It refuses to score until every output has a complete sheet, because the
protocol only unblinds complete sheets (use `--allow-incomplete` to override).
It writes `results.md` and `results.json` to the kit folder:

- the mean and spread of the ratings per condition, for each criterion;
- the result for each brief, and which condition rated highest;
- free static checks on every output: `critic_scan.py` on web pages and
  `svg_check.py` on SVG files (`--logo` mode for logos);
- missing outputs, the rater's notes, and the full answer key with every raw
  rating;
- the caveats that apply.

## Your own briefs

The default briefs are a starting point. To test designs of your own choosing:

```powershell
python tools\blind_test.py briefs --export my-briefs.json
```

Edit the file, then make a kit from it:

```powershell
python tools\blind_test.py prepare --briefs my-briefs.json --out $HOME\my-blind-test
```

Each brief has these fields:

| Field | Meaning |
|---|---|
| `id` | Short name: lowercase letters, digits and hyphens |
| `title` | What the rater sees as the brief's heading |
| `text` | The brief itself. It must name the file to write |
| `deliverable` | That file's name: `.html`, `.svg`, `.md` or `.txt` |
| `small_sizes` | Optional, for logos: pixel sizes to preview, such as `[16, 32, 64]` |

Write briefs the way a real client would. Use fictional clients, give the
facts the design needs, and name the style if you want one. Don't mention BeHim
or tell Claude how to work: that's what condition B's text is for.

## Keeping it fair

- **Nothing global.** BeHim must load only in the C folders. `prepare` checks
  for this.
- **Same model, same replies.** Only the two fixed replies, in every condition.
- **Fresh sessions.** One session per folder, never reused.
- **Don't look early.** Keep outputs unopened until rating.
- **A second rater** makes the result much stronger. Two people can rate the
  same kit separately, each downloading their own `ratings.json`. Score each
  file with `--ratings`, and rename `results.md` in between, because each
  scoring run overwrites it.
- **Known limits.** One run per condition is a pilot. The final messages can
  hint at their condition even with names redacted. BeHim's author wrote the
  default briefs. The static checks are BeHim's own scripts, and condition C
  may have run them during its session, so they favour C. `results.md` repeats
  these caveats.

## Publishing results (optional)

The results are yours. If you decide to cite them, add them to
[BENCHMARK](BENCHMARK.md), §6, with the date, the model, the Claude Code
version, the BeHim version and commit (from `kit.json`), who rated, and the raw
`ratings.json` next to `results.md`. Claim only what the caveats allow.

## Troubleshooting

| Problem | Fix |
|---|---|
| "already exists and isn't empty" | Choose another folder with `--out`. Nothing was changed |
| "BeHim is installed for every session" | Disable it while you test (step 1) and run `prepare` again |
| "this kit is already blinded" | Blinding again makes new codes, so ratings already made would no longer match. Use `--force` only if you haven't started rating |
| A preview on the rating page stays blank | Use **Open full size in a new tab**, or try another browser |
| The rating page lost your ratings | They're kept per browser. Use **Load ratings.json** with your last download |
| `score` can't find `ratings.json` | Move it into the kit folder, or pass `--ratings` with its path |
