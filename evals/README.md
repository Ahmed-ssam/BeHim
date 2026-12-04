# BeHim eval suite

Cases for `claude plugin eval`, in Claude Code's format: one folder per case,
holding `prompt.md` (frontmatter plus the prompt) and `graders/*.md`.

- What each case checks, how scoring works, and how to run it:
  [`docs/BENCHMARK.md`](../docs/BENCHMARK.md).
- Format check, free and run before any paid run:
  `python -m unittest tests.unit.test_evals`.
- **Every run uses real quota on your own account.** Keep reports local with
  `--no-publish`, and set `--max-cost-usd`.
- `results/` is git-ignored.

Case `13-critic-blind` holds a hidden answer key in `graders/recall.md`.
Don't paste it into prompts or examples.
