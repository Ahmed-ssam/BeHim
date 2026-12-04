# Installing BeHim

BeHim is one folder, `skills/behim/`, that Claude Code loads as a skill. There are
four ways to install it. Pick one. Installing more than one gives you two
copies.

| Method | Where it goes | Use it when |
|---|---|---|
| [A. Personal skill](#method-a-personal-skill) | `~/.claude/skills/behim/` | You want BeHim in every project |
| [B. Project skill](#method-b-project-skill) | `your-project/.claude/skills/behim/` | One project, or sharing with a team through that project's repository |
| [C. Plugin](#method-c-plugin) | Claude Code's plugin system | Easy updates, enable and disable |
| [D. ZIP download](#method-d-zip-download) | Same as A or B | No Git installed |

## Requirements

| Need | Version | Notes |
|---|---|---|
| Claude Code | tested with 2.1.334 | The CLI, desktop app or IDE extension |
| Python | 3.10 or newer (recommended) | Runs the helper scripts. Standard library only: no `pip install` needed. Without Python, BeHim still works but does those steps by reasoning and says so |
| Git | any | Only for cloning. Not needed for Method D |
| Pillow | optional | Only for JPEG and WebP palette analysis: `pip install Pillow` |

`~` means your home folder: `C:\Users\<you>` on Windows (`$HOME` in
PowerShell), `/Users/<you>` on macOS and `/home/<you>` on Linux. If you set
`CLAUDE_CONFIG_DIR`, Claude Code uses that folder instead of `~/.claude`, so
put personal skills in its `skills/` subfolder.

## Method A: Personal skill

Available in every Claude Code session on your computer.

**Windows (PowerShell)**

```powershell
git clone https://github.com/Ahmed-ssam/BeHim.git
```

```powershell
New-Item -ItemType Directory -Force "$HOME\.claude\skills" | Out-Null
Copy-Item -Recurse .\BeHim\skills\behim "$HOME\.claude\skills\behim"
```

**macOS and Linux**

```bash
git clone https://github.com/Ahmed-ssam/BeHim.git
mkdir -p ~/.claude/skills
cp -R BeHim/skills/behim ~/.claude/skills/behim
```

Expected result:

```
~/.claude/skills/behim/SKILL.md
~/.claude/skills/behim/core/ …
~/.claude/skills/behim/scripts/ …
```

If `~/.claude/skills/behim` already exists, both copy commands put the new copy
*inside* it (`behim/behim/`). Remove the old folder first: see
[Updating](#updating-methods-a-b-and-d).

## Method B: Project skill

Available only in sessions started inside that project. Commit the folder to
share it with everyone who works on the project.

**Windows (PowerShell)**, run inside your project folder:

```powershell
New-Item -ItemType Directory -Force .\.claude\skills | Out-Null
Copy-Item -Recurse C:\path\to\BeHim\skills\behim .\.claude\skills\behim
```

**macOS and Linux**, run inside your project folder:

```bash
mkdir -p .claude/skills
cp -R /path/to/BeHim/skills/behim .claude/skills/behim
```

Expected result: `your-project/.claude/skills/behim/SKILL.md`.

Custom style profiles you save in this project go to
`your-project/.behim/styles/`. That is outside the skill folder, so updating
BeHim never touches them.

## Method C: Plugin

The repository is also a Claude Code plugin marketplace named `behim`, with
one plugin, `behim`. Installed this way, the skill's command is
`/behim:behim`.

**One step** (Claude Code 2.1.275 or later). This adds the marketplace and
installs the plugin:

```
/plugin install behim --marketplace Ahmed-ssam/BeHim
```

From a terminal: `claude plugin install behim --marketplace Ahmed-ssam/BeHim`.

**Or in two steps, in a Claude Code session:**

```
/plugin marketplace add Ahmed-ssam/BeHim
/plugin install behim@behim
/reload-plugins
```

**Or from a terminal:**

```powershell
claude plugin marketplace add Ahmed-ssam/BeHim
```

```powershell
claude plugin install behim@behim
```

The plugin takes effect in new sessions, or after `/reload-plugins` in a running one.

### From a local folder

To work offline, or from your own copy, add the marketplace from a copy of the
folder. Use the full path:

```powershell
claude plugin marketplace add C:\path\to\BeHim
```

```bash
claude plugin marketplace add /path/to/BeHim
```

Then `claude plugin install behim@behim` as above. Or do both at once:
`claude plugin install behim --marketplace C:\path\to\BeHim`.

A plugin installed from a local folder is **read from that folder in place**:
- Keep the folder where it is.
- Edits there take effect at the next session start, or after `/reload-plugins`.
- `claude plugin update` reports that there is nothing to update.

### Verify, update, disable, uninstall

| Task | Command |
|---|---|
| Check it is installed and enabled | `claude plugin list` (look for `behim@behim`, Status: enabled) |
| See what it contains and its context cost | `claude plugin details behim` |
| Update | `claude plugin marketplace update behim`, then `claude plugin update behim@behim`, then restart Claude Code |
| Disable or enable | `claude plugin disable behim@behim` · `claude plugin enable behim@behim` |
| Uninstall | `claude plugin uninstall behim@behim` |
| Remove the marketplace | `claude plugin marketplace remove behim` |

The plugin is the whole repository, about 1.1 MB, including the docs, tests
and examples. Only `skills/behim/` is loaded into Claude's context, and only
on demand.

## Method D: ZIP download

1. On the repository page, choose **Code → Download ZIP**.
2. Extract it. GitHub names the folder `BeHim-main`.
3. Copy `BeHim-main/skills/behim` to the place Method A or B describes.

**Windows (PowerShell):**

```powershell
Expand-Archive "$HOME\Downloads\BeHim-main.zip" -DestinationPath "$HOME\Downloads"
```

```powershell
New-Item -ItemType Directory -Force "$HOME\.claude\skills" | Out-Null
Copy-Item -Recurse "$HOME\Downloads\BeHim-main\skills\behim" "$HOME\.claude\skills\behim"
```

**macOS and Linux:**

```bash
unzip ~/Downloads/BeHim-main.zip -d ~/Downloads
mkdir -p ~/.claude/skills
cp -R ~/Downloads/BeHim-main/skills/behim ~/.claude/skills/behim
```

## Verify the installation

Replace `<skill>` with your install folder, for example `$HOME\.claude\skills\behim`
on Windows or `~/.claude/skills/behim` on macOS and Linux.

1. **The files are in the right place.** `<skill>/SKILL.md` exists and
   `<skill>/behim/` does **not**:

   ```powershell
   Test-Path "$HOME\.claude\skills\behim\SKILL.md"
   ```

   This should print `True`.

2. **The scripts run.** These run locally and cost nothing:

   ```powershell
   python "$HOME\.claude\skills\behim\scripts\validate_library.py"
   ```

   Expected: `32 valid profile(s), 0 error(s), 0 warning(s)`.

   ```powershell
   python "$HOME\.claude\skills\behim\scripts\search_library.py" "geometric primary colours" --limit 3
   ```

   Expected: a short ranked list of library styles.

3. **Claude Code recognises BeHim.** Start a **new** session, because skills load
   when a session starts. Type `/` and look for `behim` (`behim:behim` for the
   plugin). Typing `/` only opens the menu and sends nothing. For the plugin,
   `claude plugin list` in a terminal should also show `behim@behim` as
   enabled. Personal and project skills don't appear in that list.

4. **The command works, and the supporting files are reachable.** In the new
   session, ask:

   ```
   /behim Which medium engines do you have, and which library styles are closest to "geometric, primary colours"?
   ```

   BeHim should name its three engines (read from `engines/`) and run
   `search_library.py`. Claude Code may ask permission to run `python`; allow
   it. This uses your normal Claude usage, like any message.

## Updating (Methods A, B and D)

Delete the old folder, then copy the new one as in the install steps. Your custom
profiles live in `.behim/styles/` or `~/.behim/styles/`, outside the skill
folder, so they are not affected. Check the path before you delete.

```powershell
Remove-Item -Recurse -Force "$HOME\.claude\skills\behim"
```

```bash
rm -rf ~/.claude/skills/behim
```

## Uninstalling

- **A, B, D:** delete the `behim` skill folder, as above.
- **C:** `claude plugin uninstall behim@behim`, then optionally
  `claude plugin marketplace remove behim`.

Custom profiles in `.behim/styles/` and `~/.behim/styles/` are yours. Delete
them separately if you want them gone.

## Troubleshooting

| Symptom | Cause and fix |
|---|---|
| `/behim` doesn't appear | Start a new session: skills load at start. Check that the folder is `skills/behim/SKILL.md`, not `skills/behim/behim/SKILL.md`. For Method B, start Claude Code inside the project folder |
| Two BeHim entries (`behim` and `behim:behim`) | Installed both as a skill and as a plugin. Remove one |
| `python` opens the Microsoft Store, or "not found" (Windows) | Install Python 3.10+ from python.org and tick "Add python.exe to PATH", or use `py -3` instead of `python`. BeHim also tries `python3` and `py -3` itself |
| `SyntaxError` when a script runs | Python is older than 3.10. Check with `python --version` |
| "Pillow is not installed" | Expected for JPEG and WebP. Use PNG, or `pip install Pillow` |
| Claude asks to run `python …` | Normal: the helper scripts run through Claude Code's shell tool. Allow it, or deny it and BeHim continues without the script, saying so |
| `claude plugin install` says the plugin isn't found | Add the marketplace first (`claude plugin marketplace add …`), and use the full id `behim@behim` |
| `claude` isn't recognised in the terminal | The CLI isn't on your PATH. The `/plugin` commands inside a Claude Code session do the same job |

## Install test record

Each method was run on **2026-12-04** following this guide's commands,
starting from a clean copy of the repository (no local or git-ignored files)
and a GitHub-style `BeHim-main.zip`. Environment: Windows 11, PowerShell 5.1,
Python 3.15.2, Claude Code 2.1.334. Scratch folders stood in for `$HOME` and
`CLAUDE_CONFIG_DIR`, so the maintainer's real setup was not changed.

| Method | Steps run | Result |
|---|---|---|
| A. Personal skill | `New-Item`, `Copy-Item`, `Test-Path`, `validate_library.py`, `search_library.py`; then the update procedure (`Remove-Item`, copy again) | Works. The layout is correct and the scripts run from the installed copy (32 profiles valid; the search returns De Stijl first). Copying over an existing install creates `behim/behim/`, as the warning says |
| B. Project skill | `New-Item`, `Copy-Item` inside a project folder, `validate_library.py` | Works |
| C. Plugin (local folder) | one step: `install behim --marketplace <folder>`; two steps: `marketplace add`, `install behim@behim`, `list`, `details behim`, `marketplace update`, `update`, `disable`, `enable`, `uninstall`, `marketplace remove` | All succeed. `details` shows one skill, `behim`, at about 166 always-on tokens |
| D. ZIP | `Expand-Archive`, `New-Item`, `Copy-Item`, `validate_library.py`, `search_library.py` | Works |

The same copies are repeated automatically by
`tests/integration/test_install_layout.py` (methods A, B and D, including
saving a custom profile outside the skill).

**From GitHub, after the release (2026-12-04).** Same machine and the same
scratch-folder approach, so this is not a separate clean machine:

| Method | Steps run | Result |
|---|---|---|
| A. Personal skill | `git clone https://github.com/Ahmed-ssam/BeHim.git`, check out `v0.1.0`, copy `skills/behim` into a scratch `.claude/skills/`, run `search_library.py` and `validate_library.py` | Works. The clone passes the full test suite and `tools/ci_checks.py` |
| C. Plugin (GitHub marketplace) | `marketplace add Ahmed-ssam/BeHim`, `install behim@behim`, `list`, `uninstall`, `marketplace remove` | All succeed. Version 0.1.0 is installed from GitHub |

The automated tests (not the install steps) also pass on GitHub Actions on
Linux, macOS and Windows with Python 3.10 and 3.13.

**Not tested yet:**
- the macOS and Linux install commands, by hand;
- a separate clean machine;
- the ZIP from GitHub's **Code → Download ZIP** (a GitHub-style ZIP was tested before release);
- the in-session `/plugin` commands;
- Claude Code discovering the skill in a live session (the `/` menu check).
