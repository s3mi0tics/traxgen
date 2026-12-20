# s59-t30 — a seen finish whose goal sits under a level goes in the goal-hidden bucket (morning item 6b, on a branch for Colby's yes)

**Status:** DONE (on branch `s59-t30`; it changes the grader, so it merges only on Colby's yes)

**In one paragraph:** A goal under a level's plate is now goal hidden whatever the last frame sees. Before, a trail the last frame saw ending in such a goal was verified on sight, without asking the rules. Now the rules alone decide, as for a goal under the raised part of the route: unverified valid with the *goal hidden* mark when they call the course VALID and the button is active, rejected when they don't. On the 142 labelled runs exactly the 4 finishes s59-t3 named move, from verified to unverified valid: `WRHWR4OWJN`, `5G54M37F4X`, `AE9JFGXT6M` and `FJ3Q3YSONC`. No miss moves. The reviewer's case, `E6YBPSFZ9B`'s route with its goal rail turned, now reads rejected on synthetic frames, not verified. The planted level miss `9SJW2ZA42P` stays a seen miss, rejected. One thing the goal line above says is still not true: in clear view a seen finish is verified without asking the rules (see *For the record*).

## Open (written before the work)

- **Goal:** Build the AI's pick for morning item 6(b) on branch `s59-t30`: where a goal sits under a level's plate and the last frame sees the trail end in it, the course is no longer verified on sight; it reads like every other hidden goal (unverified valid with the *goal hidden* mark when the rules call it VALID), so verified always means the camera saw it and the rules agree. It merges only on Colby's yes.
- **Scope:** `traxgen/trail.py`, `tests/test_trail.py`, `tests/test_probe_hidden_miss.py`, `scripts/eval_hidden_miss.py`, `tests/test_eval_hidden_miss.py`
- **Budget:** 90 minutes; no renders, no uploads; tests with `-n 1` (a night is running on the emulator).
- **Done check:**
  1. *Step:* change `trail.read_run`/`label_run`'s goal-under-plate path so a seen trail end there is goal hidden, not a verified finish; flip the test that pins today's behaviour; add the reviewer's case (E6YBPSFZ9B's route with its goal rail turned, a dead end by the rules, must not read verified).
  2. *True after:* the 4 labelled finishes s59-t3 named move from verified to unverified valid, marked goal hidden; no labelled miss changes; the reviewer's dead-end case reads not verified; a goal clear of any level is unchanged.
  3. *Miss cases:* a goal clear of the level moves too; the planted level miss `9SJW2ZA42P` changes reading (it must stay a seen miss, rejected); a rules-INVALID course gets the goal-hidden mark (the mark is only for courses waiting on rule verification).
  4. *Reads:* `traxgen/trail.py`; s59-t3's report (questions for Colby, 2); the morning report item 6; `scripts/eval_hidden_miss.py --all` as the before/after scorer over the labelled runs.
  5. *Check:* affected tests pass with `-n 1`; `eval_hidden_miss` before/after counts quoted, showing exactly the 4 moves.

## Close

- **What happened:**
  - `trail.read_run` asked `goals_under_level` only when the last frame did not read a finish. It now asks it always. A goal under a level's plate gives the goal-hidden reading in every case, as a goal under the raised route already did. `label_run` is unchanged: it already puts the mark only on an unverified-valid label, and rejects a hidden goal the rules don't pass.
  - Flipped the test that pinned the old behaviour on purpose. `test_a_trail_seen_to_end_in_a_goal_under_a_level_stays_a_finish` is gone, and its case is now the `True` case of `test_under_a_level_every_reading_is_goal_hidden_and_asks_no_earlier_frames`. Its docstring says it pinned a finish until s59-t30.
  - Built the reviewer's case as a test on synthetic frames. A trail runs from beside E6's CATCH into its goal, with its final stretch the way the rail catches. With the rail turned to rotation 0 the rules say `dead end: GOAL_RAIL has no way in here`, and the last frame alone still reads a finish. Rotations 1 and 4 read a finish too. I picked 0.
  - Before writing the tests, I checked the old rule by putting its line back in `trail.py` and running the new tests. The 3 new or flipped cases failed with `assert (True is None)`. Then I restored the line.
  - Scored before and after with `scripts.eval_hidden_miss --all`. "Before" ran on `git archive b810121`'s `traxgen/` and `scripts/` with the worktree's venv. The runner printed each run's `trail.py` path first, so each run imported the code it was meant to.
  - The scorer's `last frame` column now calls `trail.judge_trail` on the last frame itself. Before, it read `read_run`'s result, so every goal-hidden run printed "cannot tell", whatever the frame saw. After this change that would have hidden the 4 seen finishes.
- **What changed:**
  - `traxgen/trail.py`: one condition in `read_run`, and the docstring's second hidden case.
  - `scripts/eval_hidden_miss.py`: `last_frame` reads the last frame itself; the docstring names s59-t30.
  - `tests/test_trail.py`: the flipped pin; `test_a_seen_finish_under_a_level_is_left_to_the_rules` (rail rotation 5, VALID, unverified valid with the mark; rotation 0, INVALID, rejected, no mark); the clear-view test now covers a seen finish as well as a seen miss.
  - `tests/test_eval_hidden_miss.py`: the disk test now says all 5 readable runs under a level are goal hidden and unverified valid, the 4 seen finishes included.
  - `tests/test_probe_hidden_miss.py`: not changed. Nothing in it pins a seen finish under a level, and it passes as it is.
- **Evidence:**
  - `scripts.eval_hidden_miss --all` over the 142 labelled runs, as verified / unverified valid / rejected:

    | Code | 127 finished | 15 missed | Misses handed out | Misses caught only by the rules |
    |---|---|---|---|---|
    | Before: `b810121` | 114 / 13 / 0 | 0 / 0 / 15 | 0 | 5 |
    | After: this branch | 110 / 17 / 0 | 0 / 0 / 15 | 0 | 5 |

    - "Before" matches s59-t3's "after" row exactly, so nothing merged since s59-t3 moved a label.
    - A `diff` of the two outputs shows 4 labels moved, all from verified to unverified valid: `WRHWR4OWJN`, `5G54M37F4X`, `AE9JFGXT6M`, `FJ3Q3YSONC`. Their `last frame` column reads `finished` in both runs. No miss moved, and the same 5 misses are caught only by the rules.
    - The other diff lines are the `last frame` column's fix. On the 13 runs whose goal is under the raised route, the last frame alone now prints what it saw: 3 misses read `finished`, 8 finishes read `seen miss` and 2 read `cannot tell`. That matches s57-t21's numbers quoted in `read_run`'s docstring (8 of 10 finishes end outside the goal on screen, and all 3 misses inside it). `E6YBPSFZ9B` reads `seen miss`.
  - Mutant check: the old condition back in `read_run` gives `3 failed, 4 passed` on the new and flipped tests; restored, they pass.
  - The changed test files (`test_trail.py`, `test_eval_hidden_miss.py`, `test_probe_hidden_miss.py`): `123 passed in 135.39s`, with no skips. The saved-run tests read the main checkout's `screenshots/` through the worktree's link, `9SJW2ZA42P` and `E6YBPSFZ9B` included.
  - `affected_tests --base b810121` named 68 files. `pytest -n 1` on all 68 gave `1844 passed in 455.96s`, junit `errors="0" failures="0" skipped="0" tests="1844"`.
  - `ruff check` is clean on the 4 changed files.
  - `task_check`: `s59-t30: in scope -- 5 files changed since open commit b810121, all declared`.
- **Decisions made inside the task:**
  - Any goal under a level puts the whole course in the bucket, even when the trail ends in a different goal in clear view. That matches the raised-route case, and it is one line rather than a check of which goal each trail reached. On the labelled runs the narrower rule would move the same 4: each has one pad and one goal, and that goal is under the level (checked with a scratch read of their layouts).
  - `label_run` stays as it is. The mark already goes only on an unverified-valid label, so a rules-INVALID course under a level is rejected with no mark (the test's rotation 0 case).
  - The scorer's `last frame` column is fixed in this task, because after the change it would have printed "cannot tell" for the 4 runs whose move this task measures.
- **For the record:**
  - **D134 amendment (morning item 6b, s59-t30, if Colby says yes):** a goal under a level's plate is goal hidden whatever the last frame sees, a seen finish included. Such a course is unverified valid with the mark when the rules call it VALID and the button is active, and rejected otherwise. On the 142 labelled runs: 4 finishes move from verified to unverified valid (`WRHWR4OWJN`, `5G54M37F4X`, `AE9JFGXT6M`, `FJ3Q3YSONC`); no miss moves.
  - Named, not fixed: the goal line's "verified always means the camera saw it and the rules agree" is still not true in clear view. `label_run` verifies a last-frame finish without asking the rules. Run on this branch: a seen finish with `rules=INVALID` reads `verified`, and so does one with `rules=None`. Only earlier-frame finishes wait for VALID. Whether a clear-view seen finish should also need VALID is a question for Colby. It would touch every handed-out course, not only level ones.
- **Friction:**
  - The brief said `--all` takes about 15 minutes. Each run took about 5 minutes here, with a pytest run going at the same time.
  - Agent shells can't `cd`, and the scorer reads `screenshots/` from the working directory. A small runner in the scratchpad (`t30-run.py`) changed directory, put the code under test first on the path, and printed which `trail.py` it imported.
- **Next:** Colby's yes or no on merging `s59-t30`, and his answer on whether a clear-view seen finish should also need the rules' VALID.
