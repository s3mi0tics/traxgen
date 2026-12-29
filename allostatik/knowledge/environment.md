# traxgen — Environment (project-runtime)

Project-runtime environment context. Machine-wide setup lives in the user-scope environment file, not here.

> **Never put secrets here.** Env-var *names*, ports, and URLs are fine; actual keys, tokens, passwords, and credentials are not — these files are meant to be committed.

**Last updated:** 2026-12-28 (s60)

## Runtime

- **Three pages hold the rest of this file, moved word for word in s61. Open each at its moment. New entries of these kinds go to the pages, not here:**
  - `allostatik/knowledge/render.md`: before any render, any emulator boot or kill, any `adb` command, before you read or report a render's result, and before any GraviTrax app update or change to `android.MEASURED_APP_VERSION`. It holds the AVD, the app version, the launch timing and the emulator's gotchas.
  - `allostatik/knowledge/tools.md`: before you run a probe, a board builder, `deliver`, a night or a report script, when you look for the script that does a job, and before you give Colby a command for one. It holds the tool lists by session, s50 to s58, and two gotchas about boards and nights.
  - `allostatik/knowledge/other-surfaces.md`: when this session is on Cowork, the bridge VM or a claude.ai cloud session, before its first shell command, and before you write a handoff that may be read on one.

- Mac M1. Python 3.12 pinned via `.python-version`; `uv` for env management; `pytest` runs the tests. Editor: VS Code, optionally Cursor (`.cursorrules` at repo root).
- Default pytest addopts include `-m 'not network'` — network-marked tests (the live upload canary) run only via `uv run pytest -m network`.
- **The work now runs in a container, and renders cross a drop folder.** `.devcontainer/` (D091) and `scripts/render_door.py` (D090); the how-to-run is `.devcontainer/README.md`. The Mac needs `~/traxgen-door` and a second checkout at `~/Claude/Projects/traxgen-render` that only a human updates, and the watcher runs there in its own terminal. Build notes that cost time to learn: the devcontainers Ubuntu base image carries **no Node**, and `@anthropic-ai/claude-code` declares `engines.node >= 22.0.0` while Ubuntu 24.04's own repo has 18 -- so Node comes from NodeSource and each layer prints the version of what it installed.
- `gh` CLI is installed and authenticated over SSH — GitHub operations (PRs, issues, releases) can go through `gh` rather than the web UI.
- Hammerspoon is installed, so macOS-side automation is available if a workflow ever wants it.
- The completion chime (`scripts/chime.py`, D083) is audible on this Mac -- Colby confirmed it in s37.
- **Two Claude accounts on this Mac, one per terminal (s58).** traxgen moves to a second account (Claude Max) from s59.
  - `claude-max` is an alias in `~/.zshrc`, `CLAUDE_CONFIG_DIR=$HOME/.claude-max claude`; plain `claude` stays on the old account (Ultra). Each settings folder keeps its own login, conversation records, prompt history and plugins; `/status` shows which account a terminal is on.
  - In `~/.claude-max`, `settings.json` and `CLAUDE.md` are symlinks to `~/.claude`'s, so there is one copy, tracked in `~/.claude`'s git. `ls -l ~/.claude-max/settings.json` must still show `->`: a save that replaces the file would quietly turn the link into a copy. The old one-line settings file is kept as `settings.json.bak-s58`.
  - Claude's auto-memory notes for traxgen were copied to `~/.claude-max/projects/-Users-colbykauk-Claude-Projects-traxgen/memory/`, so the two copies drift from here. The old account's conversation records (traxgen back to 2026-11-24, about 500 MB) stay in `~/.claude/projects/`, kept by `cleanupPeriodDays` 36500, which the linked settings give the new account too.
  - `scripts.night_tokens` needs `--project-dir ~/.claude-max/projects/-Users-colbykauk-Claude-Projects-traxgen` on the new account (plan.md, *Named, not fixed*).
  - An exported `ANTHROPIC_API_KEY` or `CLAUDE_CODE_OAUTH_TOKEN` would override both logins; neither is set (checked 2026-12-15).
  - **Open at s58's close:** the `claude-max` folder was still signed in with the old email, because `/login`'s browser page used the browser's own claude.ai account; the fix is `/login` with the link pasted into a private window. pstack's plugin install there was not confirmed.
  - Max usage: a 5-hour window from the first message, and a weekly limit, both shared with claude.ai and counting subagents; `/usage` shows them. Every turn re-sends the whole conversation, so `/clear` between unrelated pieces of work, and pick the model at a session's start (switching mid-session re-reads it uncached).
- Repo lives at `/Users/colbykauk/Claude/Projects/traxgen`. (The old `~/Desktop/Hub/Projects/traxgen` checkout is deleted — anything still naming that path is stale.)

- **The course corpus lives at `~/Claude/Projects/traxgen-corpus/`** — `buildable_courses.json` (820 codes) + `raw/*.course` (808 files), harvested 2026-08-18 from murmelbahn: `POST /api/buildable` with a maximal sets inventory enumerates its cached corpus; `/api/course/{code}/raw` fetches bytes. Outside the repo by locked decision (`decisions.md` 2026-08-18); refetchable; the sandbox egress proxy cannot reach murmelbahn.fly.dev, so harvesting runs from this Mac. The corpus holds 14 GUIDs with more than one saved version; dedupe by GUID when per-course counts matter (s52-t16). Since s57-t4 the parser reads 700 v3-v5 and 31 v7 courses; the v2 files are refused. s58-t10's count: 808 files, 700 v3-v5, 31 v7 and 77 v2; 25 duplicate files of 14 courses; `FLW4TMLP5V` in it is traxgen's own upload.

- **Claude Code on this Mac renders in-session** (s41). Unlike Cowork and the container, it has adb and the emulator, so a render is a background command, not a handoff. `numpy` and `scipy` are not project dependencies; a one-off analysis uses `uv run --with numpy --with scipy`.

- **s59 tools and gotchas** are in `knowledge/docs/s59-close-notes.md` (kept out of this file for the start's budget, #110). Its ENV-6 corrects the gotcha below about agent shells; its ENV-4 says how to read `deliver.json`.

## Gotchas (each learned the hard way)

- Agents in worktrees: add `.claude/worktrees/` to `.git/info/exclude` so `task_check` ignores them.
- Workflow and `isolation: worktree` agents put their worktrees under `.claude/worktrees/` inside the repo, where `task_check` counts them as changed files. Remove them (`git worktree remove`) once their branches are committed.
- `uv run python -m scripts.affected_tests [--base REF] [--run]`: the tests of every file that imports what changed; run it before calling a change done (s58-t39). It does not see a module run by name in a subprocess (`python -m scripts.x`).
- **Agent worktrees refuse compound shell commands** (s57, in most task reports): heredocs that write a file and run it, `cd ... && ...`, `time` wrappers and shell-variable paths come back "too complex to verify". Write the file with the Write or Edit tool, then run it in its own Bash call, paths spelled out.
- **If the suite's progress dots show stray `F`s, read `--junitxml`**, not the dots (s57-t1).
- **A scratch file named `inspect.py` shadows the standard library** (s57-t3).
- **`timeout` is not installed on this Mac**; run long measurements in the background (s57-t18).
- **`uv run` in a fresh worktree builds its own `.venv` there first** (gitignored, harmless; s57-t2).
- **zsh does not word-split `$VAR`**, so a loop over `$R` silently matches nothing and looks like a clean result; run such scripts under `bash` (s57-t8).

- **An exit code read through `| tail` is `tail`'s** (s52, #77). Capture to a file and `echo $?`, or `set -o pipefail`.

- **`probe_finish_frames` has no `--help`: every argument but `--link` and `--runs` is a share code, and it boots the emulator to try it** (s50, #71). Read a script's argument handling in its source first.

- **`direnv: unloading` with no matching load line means no `.envrc` here.** This repo has none. That line comes from direnv unloading whatever env the *previous* directory had as you `cd` in, and it appears on every `{ cd ...; }` one-liner. Harmless in itself — but it was misread for a whole session as confirmation that a (nonexistent) repo `.envrc` was working.

- `uv run python -m scripts.foo` puts the project on `sys.path`; plain `uv run python scripts/foo.py` does NOT.
- Run deliberately broken versions of the code (mutants) with `PYTHONDONTWRITEBYTECODE=1` set (s38-t4). Python reuses a cached `.pyc` while the source's recorded size and modification time, to the second, still match, so a broken file the same size as the original, restored within the same second, kept the broken version's bytecode and produced a false failure.
- Shell-quoted Python containing `!` triggers zsh history expansion — use a heredoc (`cat > /tmp/foo.py << 'PYEOF' … PYEOF`) for anything beyond a trivial one-liner.
- Long bash blocks with markdown-bearing heredocs fail silently sometimes; prefer writing the file via a standalone artifact download when that happens.
- Filenames with parens/commas/coordinates (screenshot naming convention) work on the filesystem but break unquoted shell references.
- The murmelbahn source clone lives at `/tmp/murmelbahn-src` when present; `/tmp` gets wiped — re-clone from github.com/lfrancke/murmelbahn if needed.
- `ctree` outputs the project structure — ask for it rather than reconstructing the tree.
