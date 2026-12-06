# FAQ

**Does BeHim copy a style?**
No. It learns a style's *principles* (how composition, colour, geometry,
typography and motion work together) and uses them to make something new. It
never reproduces specific artworks, logos or layouts. For living artists, it
works from general principles only.

**Is it free?**
BeHim itself is free and open source (Apache-2.0). Using it means chatting
with Claude in Claude Code, which uses your normal Claude plan or API usage,
like any other conversation. The helper scripts run locally and cost nothing.

**Do I need Python?**
It is recommended (3.10 or newer, no extra packages). Without it, BeHim still
works but does the script steps by reasoning, says so, and lowers its
confidence.

**Does it send my images or files anywhere?**
No. Your references stay on your machine. If you connect an external tool,
such as an image generator, BeHim asks before sending anything and tells you
what will be sent ([ADAPTERS](ADAPTERS.md)).

**Why does it stop and ask me to approve a direction?**
Because building the wrong thing well is expensive. You see the key
principles, palette, type and what it will avoid, then approve, change or
re-weight. Say "approved" to go ahead.

**Why doesn't it give my design a score out of 10?**
A number from an AI reviewing its own work would look precise without being
measured. BeHim lists findings by severity (blocking, major, minor), each with
how it was checked.

**Why does the report say "not visually verified"?**
Because nothing looked at the rendered result. That happens when there was no
browser or screenshot tool in the session. BeHim doesn't claim checks it
didn't do.

**Can it generate images?**
Not by itself. For a page designed as a picture, it gets the picture from
your free Cloudflare account once you connect it (`imagegen.py --setup
cloudflare`), and rebuilds it as a real page. Without it, BeHim composes the
page with a master's drawn art. Paid image APIs run only after you agree to
pay.

**Can it do 3D, character design or video?**
No, those are out of scope. It will offer the in-scope part, such as a style
direction document a 3D artist or animator could use.

**Is a logo it makes safe to trademark?**
BeHim can't tell you that. It checks for resemblance to the references it saw,
but that is not a trademark search. Get a professional search before relying
on a mark.

**Can I add my own styles?**
Yes. Ask BeHim to save a Style DNA as a custom profile, or use
`profile_tool.py`. Profiles live outside the skill (`.behim/styles/` in your
project, or `~/.behim/styles/`), so updates never overwrite them.

**Does it work on claude.ai or through the API?**
The skill uses only portable metadata so that it can, but that hasn't been
tested. The scripts need an environment that can run Python.

**Has it been proven to beat Claude without BeHim?**
No. The comparison is designed ([BENCHMARK](BENCHMARK.md)) but hasn't been
run, because it uses paid model usage. No such claim is made.

**Which languages does it speak?**
It answers in your language. The library and docs are in English.

**Can I contribute?**
Issues (bugs, research corrections with sources, style requests) are
welcome. Pull requests are not merged under the sole-maintainer policy
([CONTRIBUTING](CONTRIBUTING.md)).
