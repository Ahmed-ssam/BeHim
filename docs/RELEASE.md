# Release checklist

For the maintainer. **Nothing here runs without the maintainer's explicit
approval.** Publishing is public and hard to undo: commits, the author email
in them, and tags can be cached and copied once pushed.

Repository: `github.com/Ahmed-ssam/BeHim` (not created yet).
Commit identity: `Ahmed-ssam`, with the email the maintainer confirmed on
2026-12-04, set in this repository's local Git config only.

## 1. Before publishing (local)

- [ ] `git status` is clean and you're on `main`.
- [ ] All checks pass:

  ```powershell
  python -m unittest discover -s tests -t .
  ```

  ```powershell
  python tools/ci_checks.py
  ```

  ```powershell
  claude plugin validate . --strict
  ```
- [ ] The secret scan is clean (included in `ci_checks.py`): `python tools/secret_scan.py`.
- [ ] Commit metadata shows only you, with no trailers:

  ```powershell
  git log --format='%an <%ae> | %cn <%ce>%n%(trailers)'
  ```
- [ ] The email in those commits is the one you want public. GitHub links commits
  to your account only if this email is verified there. To keep it private
  instead, use your `…@users.noreply.github.com` address and rewrite the
  commits before the first push. Afterwards it's too late.

## 2. Version 0.1.0

Change `0.1.0-dev` to `0.1.0` in all of these. `tests/unit/test_plugin_packaging.py` checks that they agree:
- `.claude-plugin/plugin.json` (`version`)
- `.claude-plugin/marketplace.json` (`plugins[0].version`)
- `skills/behim/SKILL.md` (`metadata.version`)
- `pyproject.toml` (`0.1.0`)
- `CHANGELOG.md`: rename `[Unreleased] — 0.1.0-dev` to `[0.1.0] — <date>`, and
  update the changelog test to match.
- README status line: "0.1.0, experimental".

Optionally add `"homepage"` / `"repository"` URLs to `plugin.json`. Allow them
in `tests/unit/test_plugin_packaging.py` first, since it currently forbids
any URL.

Commit, then run every check again.

## 3. Create the GitHub repository (on github.com)

1. **New repository** → owner `Ahmed-ssam`, name `BeHim`, **Public**.
2. Leave it **empty**: no README, no .gitignore, no licence. All three already exist here.
3. Description: *BeHim! Universal Style Intelligence Engine: a Claude Code skill
   and plugin for evidence-backed Style DNA and original design work.*
4. Topics, for example: `claude-code`, `claude-skill`, `claude-plugin`,
   `design`, `style-dna`, `art-direction`, `branding`, `web-design`.

## 4. Push (only with approval)

GitHub CLI isn't installed, so these are plain Git commands:

```powershell
git remote add origin https://github.com/Ahmed-ssam/BeHim.git
```

```powershell
git push -u origin main
```

Git asks you to sign in to GitHub in the browser the first time. Don't put a
token in a command or a file.

## 5. After the first push

- [ ] **Actions:** the `validate` workflow runs. This is the first test on
  Linux, macOS, Python 3.10 and with jsonschema/PyYAML. Fix anything it finds
  before tagging.
- [ ] **Settings → Code security:** turn on **Private vulnerability
  reporting**. SECURITY.md relies on it.
- [ ] **Settings → General:** you may turn off Wikis and Projects if unused.
- [ ] Check that `claude plugin validate . --profile directory` now finds the
  README's one-step install line. It still warns about the missing icon until you add one.
- [ ] **Clean-machine install:** follow docs/INSTALLATION.md from GitHub
  (methods A–D) on a machine or user account without BeHim. Record the
  result in the install test record.

## 6. Tag and release (only with approval)

```powershell
git tag -a v0.1.0 -m "BeHim 0.1.0 (experimental)"
```

```powershell
git push origin v0.1.0
```

Then, on GitHub, go to **Releases → Draft a new release**, choose `v0.1.0`, and
paste the 0.1.0 changelog section. Tick **Set as a pre-release**. The notes
must not claim results that weren't measured: the behaviour evals and the
benchmark haven't been run.

## 7. Verify the result

- [ ] The **Contributors** list on the repository page shows only `Ahmed-ssam`.
  GitHub builds it from commit metadata. It can't be set by a file.
- [ ] No pull requests were merged. No bot commits.
- [ ] The README renders, and its links work on GitHub.
- [ ] The installation guide's "Before the public release" note is removed.
