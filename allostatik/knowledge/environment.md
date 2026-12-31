# traxgen — Environment (project-runtime)

Project-runtime environment context. Machine-wide setup lives in the user-scope environment file, not here.

> **Never put secrets here.** Env-var *names*, ports, and URLs are fine; actual keys, tokens, passwords, and credentials are not — these files are meant to be committed.

**Last updated:** 2026-12-30 (s61)

## Runtime

- **Four pages hold the rest of this file, moved word for word in s61. Open each at its moment. New entries of these kinds go to the pages, not here:**
  - `allostatik/knowledge/render.md`: before any render, any emulator boot or kill, any `adb` command, before you read or report a render's result, and before any GraviTrax app update or change to `android.MEASURED_APP_VERSION`. It holds the AVD, the app version, the launch timing and the emulator's gotchas.
  - `allostatik/knowledge/tools.md`: before you run a probe, a board builder, `deliver`, a night or a report script, when you look for the script that does a job, and before you give Colby a command for one. It holds the tool lists by session, s50 to s58, and two gotchas about boards and nights.
  - `allostatik/knowledge/other-surfaces.md`: when this session is on Cowork, the bridge VM or a claude.ai cloud session, before its first shell command, and before you write a handoff that may be read on one.
  - `allostatik/knowledge/accounts.md`: its moments are in the accounts note below.

- Mac M1. Python 3.12 pinned via `.python-version`; `uv` for env management; `pytest` runs the tests. Editor: VS Code, optionally Cursor (`.cursorrules` at repo root).
- Default pytest addopts include `-m 'not network'` — network-marked tests (the live upload canary) run only via `uv run pytest -m network`.
- **The container and its render door are no longer used** (Colby, 2026-12-30, s61). Renders run in Claude Code on this Mac. Why they were built is in D090 and D091, and how they ran is in `.devcontainer/README.md`.
- The completion chime (`scripts/chime.py`, D083) is audible on this Mac -- Colby confirmed it in s37.
- **Two Claude accounts on this Mac, one per terminal (s58).** traxgen moves to a second account (Claude Max) from s59.
  - **The alias, the linked settings file, where the memory notes and conversation records sit, what overrides a login, and the `/login` fix are in `allostatik/knowledge/accounts.md`, moved word for word in s61. Read it before you change or check a settings file or a login, before you look for or copy memory notes or conversation records, before you export a key or token for Claude or run it headless, and when someone asks which account a terminal is on.**
  - Max usage: a 5-hour window from the first message, and a weekly limit, both shared with claude.ai and counting subagents; `/usage` shows them. Every turn re-sends the whole conversation, so `/clear` between unrelated pieces of work, and pick the model at a session's start (switching mid-session re-reads it uncached).
- Repo lives at `/Users/colbykauk/Claude/Projects/traxgen`. (The old `~/Desktop/Hub/Projects/traxgen` checkout is deleted — anything still naming that path is stale.)

- **The course corpus lives at `~/Claude/Projects/traxgen-corpus/`**, outside the repo. What it holds, how it was harvested, which files the parser reads and its duplicates are in `allostatik/knowledge/tools.md`, under *The course corpus*, moved word for word in s61. Read that before you read, count or harvest the corpus.

- **Claude Code on this Mac renders in-session** (s41). Unlike Cowork and the container, it has adb and the emulator, so a render is a background command, not a handoff. `numpy` and `scipy` are not project dependencies; a one-off analysis uses `uv run --with numpy --with scipy`.

- **s59 tools and gotchas** are in `knowledge/docs/s59-close-notes.md` (kept out of this file for the start's budget, #110). **Read its ENV-5 and ENV-6 before you work in a git worktree, or brief a helper agent that will.** Its ENV-4 says how to read `deliver.json`.

## Gotchas (each learned the hard way)

- Remove a helper agent's worktree (`git worktree remove`) once its branch is committed.
- `uv run python -m scripts.affected_tests [--base REF] [--run]`: the tests of every file that imports what changed; run it before calling a change done (s58-t39). It does not see a module run by name in a subprocess (`python -m scripts.x`).
- **If the suite's progress dots show stray `F`s, read `--junitxml`**, not the dots (s57-t1).
- **A scratch file named `inspect.py` shadows the standard library** (s57-t3).
- **`timeout` is not installed on this Mac**; run long measurements in the background (s57-t18).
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
