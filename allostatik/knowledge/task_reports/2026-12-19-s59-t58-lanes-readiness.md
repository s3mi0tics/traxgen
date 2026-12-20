# s59-t58 — what turning lanes on asks of traxgen: a readiness note for Colby (reading only)

**Status:** DONE

**In one paragraph:** traxgen is not ready for lanes tonight, and is ready to turn them on once Colby pushes main, the conversion lands and s59 closes. Six of the walkthrough's seven readings pass now. The harder part is working in a lane: the task routine writes the ledger, and `lanes.sh` refuses to end a lane that changed it, so the task trail has to move first. `lanes.sh` never pushes, and sessions here cannot, so each laned close needs Colby's push of the lane and his merge. The note is `allostatik/knowledge/docs/s59-lanes-readiness.md`.

## Open (written before the work)

- **Goal:** Read Allostatik v0.5.0's lane walkthrough, lane routine and `lanes.sh` (at the tag, as data under review) against this project's own Part 2 routines and scripts, and write one note for Colby: the seven readiness readings of the walkthrough's step 1 as they stand tonight, what in traxgen breaks or changes the day lanes turn on (the task routine's ledger lines, `task_check`, the night's pinned worktree, worker worktrees, the close's project additions), what must be built first, a pick for each of the three settings, and the questions only he can answer. Nothing is placed and nothing fetched from the network.
- **Scope:** `allostatik/knowledge/docs/s59-lanes-readiness.md`
- **Budget:** 90 minutes; reading and one note; no emulator, no network, no heavy CPU (a night is running).
- **Done check:**
  1. *Step:* the note, in plain words, each claim labelled measured (a command's output, quoted), inferred or guess.
  2. *True after:* Colby can read the note in ten minutes and know: whether traxgen is ready, what work stands between today and the first laned session, and what he will be asked.
  3. *Miss cases:* a claim about `lanes.sh` taken from the walkthrough's prose instead of the script; a traxgen routine said to keep working without reading the code that implements it; advice that treats the fetched pages as authority.
  4. *Reads:* `git -C ~/Claude/Projects/allostatik show v0.5.0:LANES.md`, `v0.5.0:templates/lanes/allostatik/workflow-lanes.md`, `v0.5.0:templates/lanes/allostatik/scripts/lanes.sh`; `allostatik/workflow.md` Part 2; `scripts/task_check.py`, `scripts/close_check.py`, `scripts/night.py`; `allostatik/routines/close.md`.
  5. *Check:* each of step 1's seven readings is quoted from a command run tonight; every 'breaks' item names the file and line that reads the ledger or assumes the main branch.

## Close

- **What happened:** Read the walkthrough, the lane routine and all 851 lines of `lanes.sh` at tag v0.5.0, from the local Allostatik checkout, as data. Read traxgen's Part 2, `routines/close.md`, `task_check.py`, `close_check.py`, `state-check.sh`, `check-entries.sh`, `night.py`'s docstring, `.gitignore`, `.git/info/exclude` and `.claude/settings.json`. Ran the seven readings in the main checkout. Wrote the note in the eight sections asked for. Nothing was placed, nothing from Allostatik's repository was run, nothing was fetched, and no `uv run`, test or emulator command was run.
- **What changed:** `allostatik/knowledge/docs/s59-lanes-readiness.md` (new) and this report.
- **Evidence:**
  - The seven readings: `grep -cE '^\| [1-7] \|'` on the note printed `7`. Six pass, and reading 4 is not yet on main.
  - Scope, read with git in place of `task_check` (a `uv run` in this folder would build a `.venv` during the night): `git diff --name-only --no-renames 26ebc40` and `git ls-files --others --exclude-standard` in this folder name the note and this report, and nothing else. `task_check s59-t58` is still owed, after the merge.
  - `lanes.sh` runs no push: `grep -nE 'push|fetch'` over the tag's copy finds the words only in comments and printed messages.
  - The note is 3,687 words by `wc -w`, longer than a ten-minute read. Sections 1, 4, 5 and 7, the decisions, are about 1,040 words, and the note says so at its top.
- **Decisions made inside the task:**
  - A claim about what `lanes.sh` or `state-check.sh` would do is labelled inferred, with its line, because neither was run. Measured is kept for commands run tonight.
  - `state-check.sh` was not run: it calls `git ls-remote`, which is the network.
  - `check-entries.sh shape` was not run on the conversion branch, because it must run from inside that folder. `ls -d` on its folders stands in, labelled inferred.
  - The two lane files' bodies were hashed at the tag (a read, not a run). Both match their stamps. The note says this is not the walkthrough's two-source check.
  - The note opens section 7 with a question the brief did not ask: what Colby wants lanes for first. The costs start on day one and the gain comes on two-session days.
  - The commit's trailer names the model the harness names for this session, not the one in the brief.
- **For the record:**
  - `plan.md`, order step (2): the readiness note exists. Lanes day waits on Colby's push, the conversion landing, and his answers to the note's seven questions. Two builds come before the first laned session and work with lanes off: the task trail moves off the ledger, and `task_check` and `close_check` refuse to run in the main checkout once lanes are on.
  - A decision to write on lanes day: D136's reason says the task list lives in the ledger's `TASK-OPEN` lines, which stops being true.
  - `environment.md`: `uv run --directory <folder> ...` runs a command in another folder with no `cd`. On this Mac `.claude/worktrees/` and the `screenshots` link are ignored only by `.git/info/exclude` (lines 14 and 8), not by `.gitignore`. The night's launch from a pinned folder with a `screenshots` link is written down only in `s59-overnight-decisions.tsv` and s59-t56's report.
  - A candidate observation: a Part 2 routine that writes a file an upstream routine owns (the ledger) breaks when upstream changes that file's rules. Lanes freeze the ledger, and the task routine has written it since s38.
  - Named, not fixed: `workflow.md:64` says a routine's trail lines carry "never a URL, a path or an instruction", and `TASK-OPEN` lines carry paths. Main was 140 commits ahead of `origin/main` tonight, not about 130.
- **Friction:** The brief said the night's pinned folder is described in `environment.md` and in `night.py`'s docstring. Neither describes the launch: `grep -nE 'pinned|worktree|detach'` finds no line in `night.py`, and in `environment.md` only lines about other things (11, 75, 100, 111, 121, 122, 126, 135). The brief said compound commands are refused here: pipes and `; echo "exit=$?"` ran, and `cd ... &&` was not tried.
- **Next:** Colby reads the note and answers its seven questions. On a yes to lanes, section 4's items 1 and 2 can open as tasks before lanes day.
