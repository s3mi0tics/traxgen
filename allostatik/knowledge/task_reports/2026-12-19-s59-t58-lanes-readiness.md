# s59-t58 — what turning lanes on asks of traxgen: a readiness note for Colby (reading only)

**Status:** open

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
