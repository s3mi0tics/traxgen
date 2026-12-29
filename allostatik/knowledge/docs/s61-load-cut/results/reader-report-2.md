# The second fresh reader's report, on the third build (2026-12-28)

A second fresh agent, which did not build the copy and had not seen the first reader's work beyond its report, read the third build. It was given three jobs: check each claimed repair, read the new words, and look for more facts filed away from the moment that needs them. The report is as received. The lead's answer to each point, in the fourth build, follows it.

---

Paths are relative to the new copy's `allostatik/`. The move is clean: all 450 old lines are in NEW; Part 1, routines and code are unchanged.

## Job 1: the 14 repairs

1. Holds, but no test keeps the two copies in step.
2. Partly. The four stop lines are in view, but the copy ends before "To stop: put the question in the report's status line, then close the task as `STOPPED` ... commit included". No trigger names the moment one fires, so a session stops with work uncommitted. Fix: keep the "To stop:" paragraph in view too.
3. Partly. Five pages are in the bundle. `knowledge/render.md` also took 2.3 KB from `workflow.md` and is not listed, and the pasted `workflow.md` now sends a chat to `render.md` and `other-surfaces.md`, which it cannot open.
4. Open, as stated. But three headers say "Like `environment.md`, only the session close writes this page", and nothing enforces it: `CLOSE_ONLY` and `ENTRIES_CANONICAL` still name `environment.md` only.
5. Holds. `kill_emulator` never kills the process itself.
6. Holds, loosely. "the mount" is undefined in view, and the trigger also takes in Cursor and the container.
7. Nothing in the copy to check.
8. Partly: Job 2, no. 1. Its first trigger is still a capability.
9. Partly: Job 2, no. 3 and Job 3, no. 3.
10. Holds.
11. Partly. Every short line is cut from old words (script-checked; only "[decisions]" is new). But `plan.md` item 24 keeps "(b) is now the deciding check", with the letters' meanings now on the page. Fix: "(b), where the trail ends (standard square only), is now the deciding check".
12. Holds.
13. Holds as stated. `start` still reads 177913, and about 69 KB can return unwarned.
14. Not fixed, as stated.

## Job 2: faults in the new words

1. `workflow.md`: "On every row, the global preferences included, compare the rev tag before diffing any body." Wrong for three of four rows. The page says "The claude.ai fields have no such stamp yet", and no `Rev:` is in `deployed/` or `project-instructions.md`. A session will hunt for a tag that is not there. Fix: "On the global-preferences row, compare the `Rev:` tag first; the claude.ai fields have none."
2. `knowledge/render.md`, the s61 fact. True of the `finish:` line (`decide_finish` returns "by burst, a guess"). It is silent on the `label:` line printed next, which for the control reads `rejected (no track rules checked; ...)` without `--course`, `rejected (play button not read; ...)` with `--course` alone, and `unverified valid` only with `--course` and `--detect-placement` (run offline on OLD). "with or without `--course`" hides that. Fix: add "Its `label:` line is never `verified`; a control fails only on `CONTROL FAILED`. A burst reading is a guess: `finished` is strong, `not_finished` is weak."
3. `knowledge/environment.md`: "The scripts that `workflow.md` and this file name need no look." This file names `scripts.night_tokens` and `probe_finish_frames`; `workflow.md` names `render_course`. `tools.md` holds a caveat for each: "run it from the main repo, not a worktree", "plays them all in one boot", the sidecar line. Fix: cut the sentence.
4. `workflow.md`: "After a long session is summarized, a page read earlier counts as unread: open it again at its next moment." It sits inside the task-routine paragraph, so it reads as about that page. And the moment of `other-surfaces.md` is "before the first shell command", which never comes again, so on Cowork that page stays unread after a summary. Fix: its own line in *Working notes*, plus "a page whose moment is the session's start, at once".

## Job 3: facts out of view at the moment that needs them

1. Moment: reading a render's result. Now in `knowledge/docs/plan-items-s61.md`, item 24: `"finished" is strong and "not finished" is weaker: a gap can straddle the burst`, and "`OGIVHBFRK7` run 1 read not finished at 0 sparkles, frames 2.06 s apart, with all six trails in their goals." `judge_finish` has no guard on frame spacing, and the s61 fact now sends every one-plate reading to the burst. Cost: a finish reported as a miss. Fix: Job 2, no. 2.
2. Moment: the close. Now only in `knowledge/task-routine.md`: "The close folds every item in every report's *For the record*, or says in the log why one was left out." Neither `routines/close.md` nor `close-additions.md` holds it, and the close is not one of that page's moments. Cost: tasks' notes for the record are lost. Fix: add "and at the close, before the log entry" to the task-routine pointer.
3. Moment: calling a code change done. Now only in `knowledge/tools.md`: "`scripts.affected_tests` ... run it before calling a change done". The narrowed trigger never fires there. Fix: one line in `environment.md` Gotchas.
4. Moment: a render, or reading its result. Now only in `tools.md`: "`<name>.json` is where to read a run's verdict back"; "pads closer than two cells claim each other's trails"; and "`probe_finish_frames --link CODE ...` plays them all in one boot ... `render_course --fresh` died before loading in 3 of 5 boots." Cost: a misread trail, or boots spent. Fix: copy the three to `render.md`.

## Could not check

- Whether sessions obey any pointer. I ran no session, render or emulator.
- `session-check.sh open` on NEW.
- The live claude.ai fields, Cowork, the container, and whether `global_preferences.md` carries `Rev:`.
- That `KN6F459ZR3` is the course `generate_minimal()` builds; I took the plan's word and tested that layout.

---

## The lead's answer to each point, in the fourth build

| Point | Answer |
|---|---|
| Job 1, 1 | Taken. `sentence_check.py` now compares the kept lines with the page and fails on a difference. Wiring it into the close's own check is part of the landing task. |
| Job 1, 2 | Taken. The "To stop:" paragraph stays in view with the four stop lines. |
| Job 1, 3 | Not taken. A claude.ai chat cannot render and has no shell, so neither moment comes in it. The bundle keeps its five pages. Named for Colby. |
| Job 1, 4 | Open until the landing task adds the three pages to `CLOSE_ONLY` and `ENTRIES_CANONICAL`. The headers are true only once it has. Rows C, D and E do not land before it. |
| Job 1, 6 | Taken. The line names Cowork, the bridge VM and a claude.ai cloud session, and says "the mounted repo". |
| Job 1, 8 and Job 2, 1 | Taken. The pointer now says: "On the global-preferences row, compare the `Rev:` tag before diffing any body; the claude.ai fields have no such stamp yet." The first trigger names open step 5. `global_preferences.md` does carry a `Rev:` line (checked). |
| Job 1, 9 and Job 2, 3 | Taken. The sentence is cut. |
| Job 1, 11 | Taken, with a marked insert: "(b) [where the trail ends; standard square only] is now the deciding check". |
| Job 1, 13 | Colby's call at landing: the `start` figure. |
| Job 2, 2 and Job 3, 1 | Half taken. The render page now quotes item 24's own sentence: "finished" is strong and "not finished" is weaker. The `label:` line claim is not added: the lead did not run it, and a new fact about the code goes in only when checked. Named for a later pass. |
| Job 2, 4 | Taken. The rule has its own line in *Working notes*, with "a page whose moment was the session's start at once". |
| Job 3, 2 | Taken. The task-routine pointer adds "at the close, before you write the log entry". |
| Job 3, 3 | Taken. The `affected_tests` line stays in `environment.md`. |
| Job 3, 4 | Taken. The sidecar line and the `probe_finish_frames` line move to the render page, and the render page quotes the `read_trail_ends` caveat from the s52 note. |

The fourth build is tested on all eight situations, two tries each (`retest-4/`).
