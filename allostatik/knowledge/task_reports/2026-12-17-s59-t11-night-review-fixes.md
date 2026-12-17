# s59-t11 — the night's stop rules, after review: dead boots that are not swap, the plan's last round, the cap before the wait

**Status:** DONE

**In one paragraph:** The review's five findings are fixed in `scripts/night.py`. Colby's swap wait still runs after three dead boots. But if three more dead boots come after a wait resumed the night, with no round played in between, the night stops as dead boots (exit 4) with no second wait. A plan that ends on three dead boots also stops as dead boots, exit 4, with no wait. The window and the upload cap are checked before a wait starts. The time estimate counts the grader's three plays, not two. An hour of unreadable swap says "unreadable", and a resume closes a wait the runner crashed in. Each fix has a test, and each test fails when its fix is broken.

## Open (written before the work)

- **Goal:** Fix what the adversarial review of s59-t1 found in `scripts/night.py`: low-swap dead boots that never stop the night, a plan that ends on three dead boots exiting 0, the swap wait running before the upload-cap check, and `GRADER_PLAYS` still 2 now that each boot plays three grader codes.
- **Scope:** `scripts/night.py`, `tests/test_night.py`, `scripts/night_report.py`, `tests/test_night_report.py`
- **Budget:** 90 minutes, no renders, no uploads.
- **Done check:**
  1. *Step:* (1) a second swap wait with no played round since the first stops the night as dead boots (D132's stop, kept for dead boots the wait did not cure; Colby's rule still gets its one wait); (2) three dead boots at the plan's end stop as dead boots, exit 4, not "plan finished"; (3) the upload cap and window are checked before a wait starts; (4) `GRADER_PLAYS` = 3; the stop text for a wait whose swap was unreadable says unreadable; a resumed night closes a wait a crash left open.
  2. *True after:* the reviewer's scripts in `/private/tmp/claude-501/s/526551741206/scratchpad/review-t1/` (scenario E of `night_resume.py`, `plan_once_old_vs_new.py`, `night_wait.py`'s upload-cap-after-dead, `grader_plays.py`) give the expected outputs, and tests pin each.
  3. *Miss cases:* the second-wait guard fires after a wait that was followed by a played round; the wait skipped when swap is over 10 GB; Colby's resume path broken; exit codes renumbered.
  4. *Reads:* the reviewer's scripts and their outputs, s59-t1's report, `tests/test_night.py`.
  5. *Check:* `tests/test_night.py` and `tests/test_night_report.py` pass at `-n 2`, and the report quotes each reviewer script's output after the fix.
- **Outcomes declared before any live run:** none, because there is no live run.

## Close

- **What happened:**
  - I ran the reviewer's `night_resume.py` on the open commit first. Scenario E matched the review: 93 rounds, all dead, 744 uploads, 31 swap waits, exit 0.
  - I changed the stop rules in `run_night`, the wait's stop text and the resume repair in `main`, then set `GRADER_PLAYS` to 3.
  - I re-ran all four reviewer scripts on the fixed code. Their outputs are under Evidence.
  - I pinned each fix with a test, then broke each fix on purpose (11 mutants) and checked a test failed every time.
- **What changed:**
  - `scripts/night.py`:
    - New `dead_boots_stop`: three dead boots in a row stop the night with no wait when the plan has no round left, or when a wait already resumed the night and no round has played since.
    - `run_night` checks those first, then the window and the cap, then starts the wait. After a wait resumes, the loop starts over, so the window is checked again.
    - `Stop.DEAD_BOOTS` now reads "dead boots". The detail says which case it was. Exit 4 is unchanged.
    - The hour's stop text says "over 10 GB", "unreadable", or "over 10 GB or unreadable", from what the checks read.
    - `main` closes any wait whose `result` is still None as "interrupted" before it carries on.
    - `GRADER_PLAYS` is 3. The comment and the dry-run rule line are updated. So is the module docstring (stop rules, resume, exit codes).
  - `tests/test_night.py`: 10 new tests; the plan's-end test rewritten (exit 4, not 0); 6 updated for the new texts and the 13-minute estimate.
  - `tests/test_night_report.py`: the stop text in one wait line is now "dead boots".
- **Evidence:**
  - Tests: `uv run pytest -n 2 tests/test_night.py tests/test_night_report.py`: `122 passed in 1.65s` (the last line of the mutation run, unmutated). Every file `scripts.affected_tests --base 5f968d4` names (`test_night`, `test_night_report`, `test_deliver`, `test_palette_survey`, `test_probe_pillar_curve`) at `-n 2`: `178 passed, 1 skipped in 59.60s`.
  - Mutation check: 11 of 11 mutants caught, night.py restored byte for byte (scratch script `/private/tmp/claude-501/s/526551741206/scratchpad/s59-t11/mutate.py`). The 11: the second-wait guard removed; the guard firing after a played round; a no-route round counted as a play; a resume not restarting the guard; plan's end back to "plan finished"; cap and window not checked before the wait; window not checked again after it; `GRADER_PLAYS` back to 2; the unreadable text; the mixed text; a crashed wait left open.
  - `ruff check` and `mypy scripts/night.py`: clean.
  - The reviewer's scripts after the fix:
    - `night_resume.py`, scenario E: `exit 4; deliver calls 6; stopped='dead boots'`, `rounds 6, all dead: True; uploads 48; handed out 0; swap waits 1`. Scenario B (crash mid-wait), after resume: `waits [([1, 2, 3], 2, 'interrupted')]`.
    - `plan_once_old_vs_new.py`: `new, swap 12 GB: exit 4; stopped 'dead boots'; swap waits 0`. Unreadable all hour: `detail: rounds 1, 2, 3; swap unreadable at every check for an hour (13 checks, the last unreadable at 23:30)`.
    - `night_wait.py`, upload-cap-after-dead: `exit 0; deliver calls 3; stopped='upload cap'`, no wait, `slept total 0.0 min`. Its drop-then-dead-again now stops as dead boots at the second wait: `exit 4; deliver calls 6`.
    - `grader_plays.py`: `night.DeliverRound.plays = 7 (GRADER_PLAYS = 3)`, `estimate_seconds = 540 s; with the boot's real play count it would be 540 s`.
  - The dry run's rule line: `swap: read before each boot, never a stop there; after 3 dead boots in a row, read every 5 min for up to 1 h: 10 GB or less resumes the night, still over 10 GB at the hour stops it; 3 more dead boots before a round plays stop it with no second wait`
  - task_check: `s59-t11: in scope -- 3 files changed since open commit 5f968d4, all declared`
- **Decisions made inside the task:**
  - "A played round" means a round whose outcome is `played`, deliver or probe. A no-route round, an error and an interrupted round are not plays.
  - The rule against a second wait counts only waits since the night started or was resumed. A resume restarts it, like the other counts, so a resumed night gets Colby's wait again.
  - The two no-wait dead-boot stops come before the window and cap checks. Both exit 4, and dead boots are the more useful thing to read in the morning. When the first wait is due, the window and cap come first, as the review asked.
  - `Stop.DEAD_BOOTS`'s text is now "dead boots". The old text said "swap still over 10 GB an hour later", which was wrong for three of the four cases. No night has run on the old text.
  - A crashed wait is closed as "interrupted", the word Ctrl-C writes. A crashed round gets the same word.
  - `GRADER_PLAYS` stays a number in `night.py`. A test now drives deliver's real `play_and_judge` and fails if deliver plays a different number of grader codes. Taking the count from deliver would need a new constant in `deliver.py`, which is outside this task's scope.
- **For the record:**
  - s59-t1's question for Colby (dead boots that swap does not cause) is settled inside the s59 plan: a second swap wait with no played round since the first stops the night as dead boots. This is D132's three-dead-boots stop, kept for dead boots Colby's wait does not cure.
  - A plan run once that ends on three dead boots now exits 4, so a second night chained with `&&` does not start.
  - The window and the upload cap are checked before a swap wait starts.
  - A deliver round's estimate counts three grader plays. An 8-candidate round is about 13 minutes, not 12, so a dry run fits fewer rounds in a window.
  - The night's dead-boot stop reason is "dead boots", and its detail says which case.
- **Friction:** `uv run` from the worktree needed `--directory` so the reviewer's scripts imported the worktree's `scripts.night`, not the main checkout's.
- **Next:** The main session merges `s59-t11`. Note for tonight's `&&` chain: a night that ends on the window or the cap right after three dead boots still exits 0, so the second night starts and gets its own wait. s59-t2 edits `night.py`'s round seeding. This task touched the module docstring (stop rules, resume, exit codes), `GRADER_PLAYS`, `Stop`, `dead_boots_stop`, `wait_out_swap`, the top of `run_night`'s loop and `main`'s resume repair, so a merge conflict would most likely be in the docstring.
