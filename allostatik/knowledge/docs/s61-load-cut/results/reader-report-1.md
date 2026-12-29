# The fresh reader's report on the first build (2026-12-28)

The reader was a fresh agent that did not build the copy. It was given the two checkouts and one question: what worked before and works worse now? It read the first build (branch `s61-trial`, since deleted). The lead's answer to each finding is at the end. The report is as received.

---

Fresh-reader report on the load cut. Paths are relative to NEW unless they start with `/`. Read-only throughout; nothing edited.

## Findings, most serious first

**1. The check for tasks left open has lost its trigger. Hurts: Claude Code at open and close, Cursor, any session after a summary.**
- Words: "`uv run python -m scripts.task_check --unclosed` lists them from the ledger. The session open runs it, and resuming or closing any it names is that session's first job. The session close runs it too, before `CLOSED`."
- Now only in `allostatik/knowledge/task-routine.md` line 42. No start file, routine, script, `close.md` or `close-additions.md` names `--unclosed`.
- The pointer's trigger is "when the open or the close finds a task left open". That is circular: the command that finds one is inside the page.
- Fix: keep that sentence (364 bytes) in the kept *Task routine* paragraph of `allostatik/workflow.md`.

**2. The stop conditions are out of view between a task's first edit and its close. Hurts: a long session after a summary, and a helper agent.**
- Words: "**Stop and ask Colby** when the first of these fires, and only then: 1. The next step needs his hands: a Mac restart, a sign-in, an app update, a push, or code that has to run on the Mac outside the agent's box. 2. A result would change the shape of the session's goal, or overturn a locked decision. 3. Every way forward is hard to undo. 4. Stuck: ..."
- These fire with no warning, and 1 to 3 are about things that cannot be undone. After a summary mid-task, no trigger fires again until "before you write a `TASK-CLOSED` line".
- Fix: keep the lead and four lines (437 bytes) in view. Add: "after a summary, a page counts as unread; open it again at its next moment."

**3. The claude.ai bundle lost about 40 KB that the chat cannot fetch. Hurts: claude.ai project chat.**
- The bundle in `allostatik/project-instructions.md` is unchanged. It carries `workflow.md` (50,317 to 33,494 bytes) and `plan.md` (35,822 to 12,007). It never carried `environment.md`, so only the `workflow.md` and `plan.md` moves matter.
- Lost to that reader:
  - all of `drift-surfaces.md`, whose first trigger ("when this surface can read the claude.ai fields") is true mainly on the surface that cannot open it;
  - "**If this session cannot push, the handoff waits for Colby's push output.**" (a chat never can push);
  - the other handoff conventions, including the D058 line for Cowork;
  - every plan item's history, so "what was done on item 3" now needs a paste of `knowledge/docs/plan-parked.md` (84 KB).
- Fix: add the pages and the s61 section of `plan-parked.md` to the bundle list. It already carries `routines/close.md` and `routines/stamps.md` for the same reason, and a paste has no 150k limit. The older list in `allostatik/deployed/claude-ai-project-instructions.md` needs the same.

**4. The one-writer rule and the read-back check no longer cover the moved text. Hurts: Claude Code, helper agents.**
- `scripts/task_check.py` `CLOSE_ONLY` and `scripts/close_check.py` `ENTRIES_CANONICAL` name `allostatik/knowledge/environment.md` only.
- 34 KB left that file for `render.md`, `tools.md` and `other-surfaces.md`. A task may now declare and edit those, and the close's numeral read-back skips them.
- `tools.md` and `other-surfaces.md` invite it: "New entries of this kind go here, not there."
- The kept sentence still says only the close writes "`knowledge/environment.md` and `knowledge/resources.md`". `.devcontainer/README.md` line 77 says the same.
- Fix: add the three paths to both tuples and to the kept sentence.

**5. The emulator kill command is out of view at the close. Hurts: Claude Code, a session after a summary.**
- Kept: "Its first step comes before anything else in the close: shut the emulator down." Gone from view: "`uv run python -m scripts.emulator kill`" and "killing the process directly can strand the AVD's lock file".
- The step goes first "so it survives a close that gets truncated". The close now reads `routines/close.md` (17,922 bytes) and `close-additions.md` (6,520) before the command is seen.
- Fix: put the command in the pointer line.

**6. The pointer to `other-surfaces.md` sits in the file those surfaces load least. Hurts: Cowork, Cursor.**
- It is only in `allostatik/knowledge/environment.md`. Cowork reads that last ("read fifth"). `AGENTS.md` calls it "Read when relevant (optional)". Its trigger is a state, not an event.
- The two Cowork notes kept in `workflow.md` cover git and the `Read` tool. Not covered now: "**Do not run `uv sync` inside the mount — it will overwrite the Mac's `.venv` with Linux binaries.**"
- The kept note cites "`environment.md`'s fifth-bridge note", which is no longer there.
- Fix: a third Cowork line in `workflow.md` *Working notes*: "On any surface but Claude Code on the Mac, read `allostatik/knowledge/other-surfaces.md` before the first shell command; never `uv sync` inside the mount." Correct the citation.

**7. A helper whose checkout predates the cut has no pages. Hurts: helper agent in a worktree.**
- Checked with `git ls-tree`: `main`, `origin/main`, `s59-t77` and `s59-t78` hold 0 of the 7 pages. The plan's next work is on `s59-t77` to `s59-t81`.
- The auto-memory note `traxgen-pstack-runs.md` says worktree agents "branch from origin/main", which trails until Colby pushes.
- A pointer followed from such a worktree finds no file.
- Fix: land and push before any helper starts; merge main into the s59 branches first (none touches the moved files, checked); have each brief name the pages by full path.

**8. The rev-tag rule is filed under claude.ai, but it also governs the global-preferences row. Hurts: Cowork and claude.ai chats, where Custom Instructions are injected.**
- Words: "**Compare the rev tag before diffing any body — the check has a blind spot it cannot see from inside.**" and "sees both sides stale, agreeing with each other, and reports a false PASS".
- The pointer describes the page as about the two claude.ai fields. No trigger names `global_preferences.md`, Custom Instructions, or another conversation reporting PASS or FAIL.
- Fix: add that trigger, or keep the bold sentence in view.

**9. The `tools.md` trigger fires on nearly every command, and the page hides gotchas. Hurts: Claude Code, helpers.**
- "before you run or look for a script under `scripts/`" also covers `task_check`, `close_check`, `emulator` and `chime`, so it will be skipped by habit.
- The pointer says it "holds the tool lists by session". It also holds:
  - "`probe_finish_frames` has no `--help` ... it boots the emulator to try it";
  - "Agents in worktrees: add `.claude/worktrees/` to `.git/info/exclude` so `task_check` ignores them";
  - "Remove them (`git worktree remove`) once their branches are committed".
- The trigger "before you start a helper agent" leads to `task-routine.md`, which holds none of the worktree lines.
- Fix: move those three bullets back to `environment.md` *Gotchas* (about 540 bytes). Narrow the trigger to scripts no routine names.

**10. Two rules in the pages bind moments their triggers do not name. Hurts: Claude Code on the Mac.**
- `render.md`: "Bumping `android.MEASURED_APP_VERSION` is deliberate: archive the new splits beside these, re-measure the signatures and the launch timing, then change it." A question about taking the pending 2.8.1 update is not a render, a boot or an `adb` command.
- `other-surfaces.md`: "a second checkout at `~/Claude/Projects/traxgen-render` that only a human updates". It is filed for sessions not on the Mac, but the Mac session is the one that can reach that folder.
- Nothing in the new start files mentions either (searched).
- Fix: one line each in view.

**11. `allostatik/plan.md` short lines.**
- Item 16 drops "A live `run_sweep_queue --fresh` is the first proof." and "(D094's trigger: one live sweep on links)". `knowledge/docs/s59-close-notes.md` PLAN-1 says "campaigns load by link (s59-t20, t21); left: the first live sweep on links". So the line keeps what is done and drops what is left.
- Item 1: "What remains of item 1: ..." has lost its date (old: "2026-08-18 (s20)") and now reads as current.
- Item 19: "built (D093), wired (D094) and run over the record (D095)" is stitched from fragments of three sentences, not quoted. It drops "17 of 20 finish".
- Item 2 drops "Courses where a switch could see a second marble read UNMEASURED" and states nothing left.
- Item 20: "all five" has lost what it counts. Its "Left: #47 and the swap rule" is contradicted by PLAN-1; the old line had the same fault.
- Item 7 is finished on both halves and still listed. It is missing from the finished list, and (a) and (b) no longer say what they were.
- Sequencing labels are gone from items 19, 20, 2, 3, 7 and 8, against the plan's own "naming its sequencing strategy".
- "Read that section" means opening an 84 KB file for a 27 KB section. Fix: give the s61 section its own file.

**12. Panel pointer. Hurts: Claude Code, helpers.**
- The page header adds a trigger the pointer lacks: "and before you start any review by fresh agents".
- The pointer keeps one of three skips. Dropped: "mechanical refactors the suite already covers, and anything a clean revert undoes". Also out of view: "it is the session's largest single cost".

**13. The start will regrow unnoticed.**
- "New entries of this kind go here, not there" is only inside the pages; `environment.md` does not say it.
- *Settings* still records `start` as 177913 bytes, so about 75 KB can return before `check-entries.sh start` warns.
- Fix: say the routing in the `environment.md` pointer block; record a new figure at landing.

**14. Old references that now land on a pointer or on nothing.**
- On a pointer:
  - `allostatik/routines/close.md` lines 10, 59, 72;
  - `allostatik/knowledge/task_reports/README.md`;
  - docstrings in `scripts/task_check.py`, `tests/test_task_check.py`, `scripts/close_check.py`;
  - `scripts/mutation_specs/s28_measured_runs_2x2.py` and `s33_tile_kind_key.py` ("workflow.md, Working notes").
- On `environment.md`, which no longer holds the text:
  - `.devcontainer/README.md` line 11;
  - `docs/refs/android-automation.md` line 11;
  - `scripts/preflight.py` lines 103, 149, 162, 181, 224 (printed on a failed check);
  - `scripts/emulator.py` lines 46, 159; `scripts/night.py` line 10; `traxgen/android.py` line 49;
  - `allostatik/knowledge/docs/unattended-loop-proposal.md` lines 82, 84, 103, 169, 170, 187.
- Dead line numbers: `knowledge/docs/s59-lanes-readiness.md` cites `environment.md:91`, `:122`, `:126`; `s59-close-notes.md` ENV-15 cites lines 13 and 139. The file now has 56 lines.
- Inside the pages:
  - `render.md`: "(`environment.md`, Gotchas)";
  - `close-additions.md`: "The counterpart at open is in *Working notes*" and "sits in `environment.md`, read fifth";
  - `drift-surfaces.md`: "Recorded in Part 2 deliberately".
- Kept in `plan.md`: "the next trims are `environment.md`'s dated tool lists and `workflow.md` Part 2's dated notes".

## Triggers, per pointer

- Visible events: `close-additions.md` (both pointers); `render.md` (both, though the `workflow.md` copy omits "kill" and "read or report a render's result"); `panel.md`; `plan-parked.md`; three of four for `task-routine.md`.
- Not events: `other-surfaces.md` (a state); `tools.md` (too broad to be obeyed); the fourth `task-routine.md` trigger (circular); the first `drift-surfaces.md` trigger (a capability).

## Checked and found no worse

- Part 1 of `workflow.md` and `allostatik/routines/` are byte-identical. `sentence_check.py` re-run: 482 lines, 0 missing.
- Drift-check 2 looks only at the top of `allostatik/`, so the pages are not orphans. No script or test parses the moved text.
- Handoffs cannot be committed by accident: `.gitignore` holds `Claude outputs/`.
- Item 3's dropped sentence about branch `s58-t63` was stale; it merged in s59-t25. The finished-item list matches the struck items. Items 9 and 24 are exact prefixes of the old text.
- "above" and "below" inside `other-surfaces.md` still resolve.
- `AGENTS.md`, `.cursorrules` and the auto-memory notes name no moved section.

## Could not check

- Which `CLAUDE.md` a worktree agent is given (the lead's or its own checkout's). Finding 7 bites either way, in different forms.
- What Claude Code restores after a summary; I took "path only" as given.
- Whether sessions obey the pointers. I read text and ran no sessions.
- The live claude.ai fields and Cowork itself.
- `session-check.sh open` on NEW; I read it, not ran it, to avoid git writes.

---

## The lead's answer to each finding, in the second build

| # | Answer | Where |
|---|---|---|
| 1 | Taken. The *Continuity* paragraph stays in view, as a marked second copy. | `workflow.md`, *Task routine* |
| 2 | Taken. The stop lead and its four lines stay in view, and the pointer says a page counts as unread after a summary. | `workflow.md`, *Task routine* |
| 3 | Taken for the bundle in `project-instructions.md`: it lists the five pages a chat used to get through `workflow.md` and `plan.md`. The plan's items have their own page. Not taken here: the deployed copy under `allostatik/deployed/`, which is Colby's paste. | `project-instructions.md` |
| 4 | Not in the copy. It is a code change with tests: add the three pages to `CLOSE_ONLY` and `ENTRIES_CANONICAL`. It lands as a task with rows C, D and E. Each page's header says only the close writes it. | landing |
| 5 | Taken. The pointer carries the command and "never by killing the process directly". | `workflow.md` |
| 6 | Taken: a third line in *Working notes*. The stale citation in the kept Cowork note is left for the reword pass. | `workflow.md` |
| 7 | A landing rule, not a text change: land and push before any helper starts, and merge main into a parked branch before work resumes on it. | landing |
| 8 | Taken. The pointer names the rev tag, every row and a long-open conversation. | `workflow.md` |
| 9 | Taken. The `--help` gotcha and the two worktree lines stay in `environment.md`. The trigger is narrowed. | `environment.md` |
| 10 | Taken. The render pointers name an app update and `MEASURED_APP_VERSION`. The container note stays in `environment.md`. | both files |
| 11 | Taken. Each short line is now cut from the old item's own words, with its sequencing word. Item 7 is listed as finished. The items have their own page, `knowledge/docs/plan-items-s61.md`. Not fixed: where the old item itself was stale (items 16 and 20 against `s59-close-notes.md`). That is the close's to update. | `plan.md` |
| 12 | Taken. The panel's opening sentences stay in view, all three skips with them. | `workflow.md` |
| 13 | Half taken: the routing sentence is in `environment.md`. The `start` figure is Colby's to record at landing. | landing |
| 14 | Not fixed. A word-for-word move keeps its old references. Each page's header says where the words may have gone. The list is the input to a later reword pass. | later |
