# BeHim Examples

Real worked examples: a website, plus the critic's exit check. Each was produced with the
shipped scripts and library, inspected in a browser, critiqued, refined, and
documented honestly, including what was *not* verified. All organisations
are **fictional**.

| Example | Engine | Style DNA | What to look at |
|---|---|---|---|
| [website/](website/) | Digital Experience | Blend: Swiss International Style (70%) + Biomorphism (30%), warm constraint | `index.html`, `tokens.css` (each token traced to a DNA trait), `style-dna.json` (with manual coherence edits logged), `EVALUATION.md` |
| [critic/](critic/) | Visual Critic (Phase 5 exit check) | `approved-dna.json` (Swiss principles + brief palette) | A **deliberately flawed** page (`generic-page/`), the answer key written first (`PLANTED.md`), the critic's report (`EVALUATION.md`) and the score (`RESULTS.md`). Never copy this page |

## Viewing locally
```powershell
python -m http.server 8765 --bind 127.0.0.1 --directory examples
```
Then open http://127.0.0.1:8765/website/index.html or
http://127.0.0.1:8765/critic/generic-page/.

## What these examples do *not* prove
They show the workflow and its checks working end to end. They do **not**
show that BeHim produces better work than Claude Code without it. That claim
needs the comparative benchmark in [docs/BENCHMARK.md](../docs/BENCHMARK.md). It has
not been run (it uses paid model usage), so no such claim is made.
