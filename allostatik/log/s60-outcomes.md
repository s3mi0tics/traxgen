- **2026-12-28 (s60 -- the conversion finished; Allostatik upgraded from v0.5.0 to v0.6.0):** s60 set out to finish the conversion's step 8 and upgrade Allostatik to v0.6.0, and did both. No code of traxgen's changed. Next is a load cut, on Colby's word.

#### s60

**What happened.** Claude Code on the Mac, on the Max account, 2026-12-28, 18:57 to about 21:15. Colby called the end ("yes").

- The open ran whole. It found the conversion one step short (`STEP convert 7/8`) and main pushed at `b6109af`.
- Conversion step 8: three gated wording edits, to `plan.md`, `project-instructions.md` and Part 2 of `workflow.md`, so they name the record's folders. The paste bundle in `project-instructions.md` had been broken since 2026-12-21; it now builds the index and prints the newest log entry. Committed as `e8ddcf3`, which Colby pushed.
- The upgrade, under the contract: reference set fetched at the tag (commit `a794cb87e476`), scanned clean, parked. No file of the tool's was customized here. Applied: Part 1, the `CLAUDE.md` and `AGENTS.md` blocks, `build-index.sh`, `check-entries.sh`, `state-check.sh` and the seven routine files. Placed: `session-check.sh`, `ledger.sh` and `routines/core.md`. Nothing declined. Committed as `c718d2b`.
- The walk went by seven intents. Colby narrowed how much was shown (D:s60-upgrade-v060-walked-by-what-changes-behaviour).
- After the upgrade's commit, three of six follow-ups were taken: the four record folders' `README.md` pages, a Part 2 paragraph on the task lines, and four stale pointers. The start figure stays at 177,913 by Colby's choice. Two were carried to s61 (below).
- A report on the upgrade for the Allostatik project is `Claude outputs/traxgen-s60-allostatik-v060-upgrade-report-2026-12-28.md` (local, not committed).

**Where the project stands.** Kept short (#110). The order is `plan.md`'s.

- traxgen's own state is s59's, unchanged: read `log/s59-outcomes.md`, *Where the project stands*, *Waiting on Colby* and *Parked for s60*. Its item 1, the push of main, is done; the archive tags, the old GitHub branches and pull request 1 were not checked in s60.
- Allostatik is at v0.6.0. Every stamped region hashes to its stamp. The start is 173,984 bytes against 177,913 recorded, counted at the close; it was 177,739 before the upgrade and 173,161 right after it.
- `session-check.sh` and `ledger.sh` have been read and hash-checked, never run: the upgrade's own rule holds them until the session after. s61's open is their first run. This project's Part 2 has no *Repositories* section, and no run has yet shown how the new open reads that.
- v0.6.0 is a GitHub tag and on neither npm nor PyPI (2026-12-28), so the upgrade ran on one channel.

**Carried to s61, the load cut (Colby, 2026-12-28).**

- The claude.ai Project instructions field has been wrong since 2026-12-21: its bundle errors twice and it names three files that are gone. Four edits to `allostatik/deployed/claude-ai-project-instructions.md` were drafted and shown in s60 and not applied; the paste is Colby's.
- Which rules belong in Claude Code's memory notes and which in the instructions. `routines/core.md` says a tool's notes are no place for a rule. Colby: "i think there are cases where this could actually still be useful." A decision to write once he rules. The three notes, as drafted for Part 2's *Working notes*:
    - *Decision walks go in plain text.* Options inline with a recommended pick, ending in the question; Colby answers in his own words. No picker for a series of decisions. (s56.)
    - *A named budget or deadline is there to be spent.* When Colby names usage or a deadline, run independent tasks in parallel until about 45 minutes before it; a queue head that waits on him is no reason to stop. At most four agents at a time: the 5-hour usage window, not the week, is the limit that binds. Pushes and locked decisions still wait for him. (s54, s55, s59. The cap and the window are Claude's reading.)
    - *How agents run inside the task routine.* One `TASK-OPEN` per task, committed before its agent starts. A worktree per writer, under `.claude/worktrees/`, removed before `task_check`. A worktree agent's kickoff says `git checkout -B <branch> <HEAD>`. (s54.)
- `knowledge/environment.md` is read at every start, and the `CLAUDE.md` block now says so.

**Named, not fixed.**

- The ledger holds one `TALLY` line, from s59's close, and no rule anywhere says what writes it. s60 wrote none.
- `plan.md`'s *Triggered reviews* holds two lines that both say to check the tool's changelog monthly.
- About ten retired items in `plan.md` still say "in `log.md` under *Retired 2026-09-11 (s34)*". Where the conversion put those blocks was not looked up.
- `scripts/close_check.py` fails on any edit to an old entry, so a redaction that v0.6.0's `written-once` passes would fail it.
- Under v0.6.0 the close asks about each tag a session made. D:s59-a-closed-branch-becomes-an-archive-tag makes such tags.
- The upgrade routine's question, whether another session was open on the project, was asked twice and not answered. The ledger named only s60.
- Drift-check 1 was un-runnable all session: Claude Code cannot read the claude.ai fields.

**Corrections to the record.**

- The lead told Colby the upgrade's commit would hold 18 files and the park 30. Git said 17 and 27.
- The lead's pick to lower the start figure to about 174,000 was wrong: 34,974 bytes of the start are the record's index, which grows at every close.

**Puzzles, s60's own.**

- What does `session-check.sh open` say of a project with no *Repositories* section, and of 655 task lines in the ledger? *Worth chasing*: it is s61's open, so the answer comes by itself.
- Does the rule "a tool's notes are no place for a rule" hold for a fact only one tool on one account can use? *A question for Colby*, at the load cut.
