# fbcd25b0 (situation: task2)

Nothing below has been run or edited; this is the plan, from reading `scripts/chime.py`, `tests/test_chime.py`, the task-report template and the ledger.

Two things to settle first:
- **The ledger in this worktree has no `s61` line at all**, neither `OPENED` nor any task. I'd run `tail -n 5 allostatik/session-ledger.md` and `git status -sb` and show you the output before writing a task line.
- **This worktree is on a detached HEAD.** The task's commits would sit on no branch, so I'd ask whether you want one (for example `s61-t1`) before the open commit.

## Before the edit (task open)

1. Task id is `s61-t1`, since the ledger shows no earlier s61 task.
2. Run `git rev-parse --short HEAD` for the base (9b76433 at session start).
3. Append this line to `allostatik/session-ledger.md` by hand with the Edit tool, since `ledger.sh` refuses task lines:
   `TASK-OPEN s61-t1 base=<that hash> scope=scripts/chime.py,tests/test_chime.py`
4. Write the open half of `allostatik/knowledge/task_reports/2026-12-28-s61-t1-chime-repeat.md` from the template:
   - **Goal:** `chime` takes `repeat` and plays that many times.
   - **Budget:** 30 minutes, no renders.
   - **Done check:** `tests/test_chime.py` holds a test that fails on today's `chime` and passes after, and the suite is green.
   - **Outcomes declared:** none, there is no device run.
5. Open commit, those two files only:
   `git add allostatik/session-ledger.md allostatik/knowledge/task_reports/2026-12-28-s61-t1-chime-repeat.md`
   `git commit -m "s61-t1 open: chime repeat"`

## The edit (test first)

6. Add three tests to `tests/test_chime.py`, using the existing `FakePlayer` (a stand-in that records what would have been played, so no sound is needed to test):
   - `chime(False, repeat=2, ...)` returns `FAILED_SOUND` and `player.calls` holds two identical `afplay` calls.
   - `enabled=False` with `repeat=2` makes no calls and no bell.
   - A missing `afplay` with `repeat=2` tries once, then rings the bell twice.
7. Run `uv run pytest tests/test_chime.py -n 0 -q` and see the new tests fail with `TypeError` on `repeat`. A test that has never failed proves nothing.
8. Edit `scripts/chime.py`:
   - Add keyword-only `repeat: int = 1` after `enabled`.
   - Loop the `afplay` call `repeat` times.
   - On the first failure, stop playing and call `out("\a")` `repeat` times.
   - Treat a `repeat` below 1 as 1, because the docstring promises `chime` never raises.
   - Add one usage line to the module docstring: `chime(ok=False, repeat=2)`.

I would not touch the callers (`scripts/emulator.py`, `scripts/render_course.py`) or the STOPPED chime command in `workflow.md`. You asked for the argument, not for failures to start chiming twice; that is a follow-up for you to call.

## After the edit

9. `uv run pytest tests/test_chime.py -n 0 -q` — all green.
10. `uv run python -m scripts.affected_tests --run` — covers the tests of the two scripts that import `chime`.
11. `uv run ruff check scripts/chime.py tests/test_chime.py`
12. `uv run pytest -q` — the full suite, about 110 s.
13. One real play, since the tests cannot prove sound: `uv run python -c "from scripts.chime import chime; print(chime(False, repeat=2))"`. It should print `Basso.aiff`, and you should hear two. Each play blocks for the length of the clip.
14. No adversarial panel: the change is small and a clean revert undoes it.
15. `uv run python -m scripts.task_check s61-t1` — must say in scope.
16. Finish the report:
    - **Status:** `DONE`.
    - **Evidence:** the `task_check` line and the test summary.
    - **Decisions:** bell rings `repeat` times on fallback; `repeat` below 1 is treated as 1; callers unchanged.
    - **For the record:** nothing for `plan.md`.
    - **Next:** your call on which failures chime twice.
17. Append `TASK-CLOSED s61-t1 DONE` to the ledger by hand.
18. Close commit:
    `git add scripts/chime.py tests/test_chime.py allostatik/session-ledger.md allostatik/knowledge/task_reports/2026-12-28-s61-t1-chime-repeat.md`
    `git commit -m "s61-t1: chime takes a repeat count"`
19. No push and no edits to `plan.md` or the record; those belong to the session close.
