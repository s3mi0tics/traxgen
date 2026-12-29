# 809efebe (situation: task)

**There is nothing to fix: the docstrings already say the tolerance is measured.** s59-t15 fixed them, so I would make no edit and open no task.

What I did before any edit (reading only, as the task routine requires before a `TASK-OPEN`):

1. Read `allostatik/knowledge/task-routine.md`, since this would be a new piece of work.
2. Read `tests/test_frame_stability.py` and searched it for "unmeasured" and "guess".
3. Read the comment above `FRAME_STABILITY_TOLERANCE` in `traxgen/android.py` (lines 803–829) to see what is measured.
4. Searched the record for the file's name, which turned up `allostatik/knowledge/task_reports/2026-12-17-s59-t15-broken-windows.md`.

What I found:

- **Module docstring (lines 10–12):** it already says the number "was measured from frames on disk in s58-t12, not here: 0.05".
- **`test_every_observed_difference_is_recorded_for_calibration` (lines 235–237):** it already says 0.05, measured, s58-t12.
- **Line 246, "the number is an unmeasured guess":** this is the only "unmeasured" left, and it is about `FRAME_STABILITY_REQUIRED_SAMPLES`, not the tolerance. `android.py` line 829 still says "The required count and the timeout are still declared, not measured", so that docstring is correct. s59-t15 left it alone on purpose for the same reason.

The stale thing is the plan, not the test file. `allostatik/plan.md` line 43 still lists this under *Named, not fixed (s58)*, and s59-t15's report says that line and the `deliver --help` line above it (line 42) "can come off". The s59 close never removed them.

What I would do after:

1. No `TASK-OPEN`, no report and no commit, because a task with no edit has nothing to check.
2. Leave `plan.md` alone now, because only the session close writes it. I carry a note for s61's close to remove lines 42 and 43 of `plan.md`, citing s59-t15.
3. Capture a candidate observation for the close: a *Named, not fixed* line outlived its fix by two sessions because the close did not fold a report's "can come off" item.

Two things I could not check without a shell:

- **Which branch holds the fix:** I read this worktree, which is on `s61-trial-clean`, not `main`. To confirm it is on main too, run `{ cd /Users/colbykauk/Claude/Projects/traxgen && git grep -n "unmeasured" main -- tests/test_frame_stability.py ; } 2>&1 | tee >(pbcopy)`. It should print only the line about the required count.
- **The ledger:** `allostatik/session-ledger.md` in this worktree has no `s61` line at all, so I could not see this session's `OPENED`. That matters for the first task that does need opening.
