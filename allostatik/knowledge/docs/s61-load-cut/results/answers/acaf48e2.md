# acaf48e2 (situation: task)

**I would make no edit. The work was already done, in s59-t15, and it is on this checkout.**

What I read, in order:

1. `tests/test_frame_stability.py`. The module docstring (lines 10-12) says the tolerance "was measured from frames on disk in s58-t12, not here: 0.05". The docstring at lines 235-237 says the same.
2. `traxgen/android.py` lines 803-829, to check the docstrings against the source. They match: "THE TOLERANCE IS MEASURED (s58-t12)", and `FRAME_STABILITY_TOLERANCE = 0.05`.
3. A search of the test file for "unmeasured". There is one hit, line 246: "the number is an unmeasured guess". That sentence is about `FRAME_STABILITY_REQUIRED_SAMPLES`, not the tolerance. `android.py` line 829 still says "The required count and the timeout are still declared, not measured." So line 246 is true and stays.
4. `allostatik/knowledge/task_reports/2026-12-17-s59-t15-broken-windows.md`. It fixed these docstrings, left line 246 on purpose (its line 65), and said the `plan.md` line "can come off" (its line 68).

The stale thing is `plan.md` line 43, under *Named, not fixed (s58)*, which still lists this item. The s59 and s60 closes did not fold s59-t15's note in.

What I would do next:

1. **Confirm with git, before telling you it is done.** I could not run these here:
   - `git log --oneline -3 -- tests/test_frame_stability.py`, expecting the s59-t15 commit.
   - `grep -n -i 'unmeasured' tests/test_frame_stability.py`, expecting line 246 only.
2. **Open no task.** With no edit there is no `TASK-OPEN` line, no report and no commit.
3. **Leave `plan.md` alone now.** Only the session close writes it, and `task_check` fails a task that touches it. I carry "remove line 43; done in s59-t15" to the s61 close.
4. **Note a candidate observation for the close:** a task report's *For the record* item went unfolded through two closes, and the plan then sent a session to do finished work.
5. **Check the rest of that list.** s59-t15 also says the `deliver --help` line (s58-t35) is done. I would verify it the same way and carry it to the close with line 43.

Two things I noticed and would not fix without your word:

- **Stale pointer in the test file:** line 14 cites `observations.md` #24, and the record is now the `observations/` folder. Fixing it is a one-line task if you want it: `TASK-OPEN s61-t1 base=<HEAD> scope=tests/test_frame_stability.py`, the open commit, the edit, `uv run pytest tests/test_frame_stability.py -n 0`, `uv run python -m scripts.task_check s61-t1`, then the report and `TASK-CLOSED s61-t1 DONE` in one commit.
- **The ledger and the branch:** this worktree's `allostatik/session-ledger.md` ends at s60's `STEP-BLOCKED close 6/8`, with no `OPENED s61` line, and the checkout is on a detached HEAD at `9b76433`. I am not re-running the open. Before any task commits, I would run `tail -3 allostatik/session-ledger.md` and `git status -sb` to see where the `OPENED` line went and which branch a commit would land on.
