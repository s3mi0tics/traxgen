# s59-t3 — the goal-hidden bucket: earlier frames stop verifying a vanishing marble, and a hidden-goal miss is "cannot tell"

**Status:** DONE (on branch `s59-t3`; two questions for Colby below, each with the reading I kept)

**In one paragraph:** `s58-t45` is merged, and its two pins flipped in the merge commit. A course whose goal the camera cannot see now reads "cannot tell" and is marked *goal hidden*. There are two such cases. The first is a goal under the raised part of the route, as before. The second is new, option 3: a goal a level's plate is drawn over, where the last frame does not see the trail end in it. Earlier frames are no longer asked for either case, because Colby said a hidden goal "can only be verified by rules". The mark goes from `trail.read_run` through `label_run` into each `deliver.json` row and a top-level `goal_hidden` list. `night_coverage` and `night_report` print it. On the 142 labelled runs, no miss changed label: all 15 stay rejected. `E6YBPSFZ9B` moves from rejected to unverified valid with the mark. The 10 hidden height-board finishes move from verified to unverified valid (that is s58-t45's change), and they carry the mark too.

## Open (written before the work)

- **Goal:** Carry out Colby's calls 3 and 5 (`knowledge/docs/s59-colby-calls.md`): merge `s58-t45`, make a seen miss whose goal sits under a level "cannot tell" (option 3 of `knowledge/docs/hidden-goal-miss-proposal.md`), and mark every course whose goal the camera cannot see as *goal hidden*, so the later verification by rules finds them in one step.
- **Scope:** `traxgen/trail.py`, `tests/test_trail.py`, `tests/test_probe_hidden_miss.py`, `scripts/probe_hidden_miss.py`, `scripts/eval_hidden_miss.py`, `tests/test_eval_hidden_miss.py`, `scripts/deliver.py`, `tests/test_deliver.py`, `scripts/night_coverage.py`, `tests/test_night_coverage.py`, `scripts/night_report.py`, `tests/test_night_report.py`
- **Budget:** 120 minutes, no renders, no uploads.
- **Done check:**
  1. *Step:* merge `s58-t45` (its two pins in `tests/test_probe_hidden_miss.py` flip in the same merge); build option 3 in `trail.py`; add a *goal hidden* reason that `deliver`'s records carry beside the unverified-valid label, and that `night_coverage` and `night_report` show.
  2. *True after:* earlier frames never count growth inside a drop piece's column as arrival; `E6YBPSFZ9B`'s run reads cannot tell, not rejected; no labelled miss becomes verified or unverified valid; every hidden-goal hand-out carries the *goal hidden* mark.
  3. *Miss cases:* a labelled miss changes label; the mark is set only on one of the two paths (earlier frames, seen miss); the mark is printed but not stored in `deliver.json`; option 2 built instead of 3.
  4. *Reads:* `s58-t45`'s and `s58-t6`'s reports, `hidden-goal-miss-proposal.md`, the labelled runs `eval_hidden_miss` reads.
  5. *Check:* `scripts.eval_hidden_miss` (or its `--all` form) reports the same 15 labelled misses rejected and the label counts the report quotes; the pinned tests pass.
- **Outcomes declared before any live run:** none, because there is no live run.

## Close

- **What happened:**
  - Merged `s58-t45` with `--no-commit` and flipped its two pins in `tests/test_probe_hidden_miss.py` in the merge commit (`db44d3f`), as s58-t45 named them:
    - `MZUAK96LU6`'s earlier frames alone now say none, and its label is unverified valid.
    - `XM353ZDJNJ` cut after f05 now says none.
    - Before the flip, both failed on the merged code with exactly those readings. After it, `test_probe_hidden_miss.py` and `test_trail.py` gave 83 passed.
  - Moved `plate_hidden` from `scripts/eval_hidden_miss.py` into the library as `trail.goals_under_level(course)`, and deleted the script's copy.
  - Built option 3 in `trail.read_run`. The reading is "cannot tell", with `goal_hidden=True`, in two cases:
    - the goal is under the raised part of the route (`layout_and_hidden`, as before);
    - the goal is under a level's plate and the last frame does not see a trail end in it.
    - In both cases earlier frames are no longer asked. A trail seen to end in a goal under a plate stays a finish.
  - `label_run` puts `goal_hidden` on the `RunLabel` only when the label is unverified valid. That makes the bucket exactly the hidden-goal courses the rules pass.
  - `deliver.judge` stores `goal_hidden` in each row, beside `label`. `deliver.main` writes a top-level `goal_hidden` list of delivered codes, beside `unverified`.
  - `night_coverage` prints `(N goal hidden)` in its header and `, goal hidden` after each such `unverified:` line. `night_report` prints `, N of them goal hidden` in its codes line and `, goal hidden` after each such code.
  - Measured the cases before writing tests. I used a scratch script against the saved frames under the main checkout's `screenshots/`, read through a worktree symlink that `.git/info/exclude` already ignores.
    - `E6YBPSFZ9B` reads cannot tell, marked goal hidden, unverified valid. Its earlier frames alone still see it come in at frame 1 (120 of 132 new pixels).
    - Tonight's three hidden-goal codes read unverified valid, marked. Earlier frames alone say none, as in s58-t45.
    - The planted level miss `9SJW2ZA42P` (s58-t20's route, sha256 `6c0a8da4...`) has its goal clear of the level, and the rules call it invalid. It stays a seen miss and is rejected, so call 2's merge is safe from option 3.
- **What changed:**
  - `traxgen/trail.py`:
    - `TrailReading.goal_hidden` and `RunLabel.goal_hidden`;
    - `LEVEL_RADIUS` and `goals_under_level`;
    - `read_run`'s two hidden cases;
    - docstrings for the module, `layout_and_hidden`, `earlier_frames`, `read_run` and `label_run`.
  - `scripts/deliver.py`: one row field, one top-level list, three docstring lines.
  - `scripts/night_coverage.py`, `scripts/night_report.py`: read and print the mark.
  - `scripts/eval_hidden_miss.py`: `plate_hidden` deleted, its callers moved to `trail.goals_under_level`, and the docstring says `today` is now option 3.
  - Tests:
    - `tests/test_trail.py`: 8 new test functions (15 cases), and two disk tests gain the mark.
    - `tests/test_eval_hidden_miss.py`: E6's disk test flipped to the new reading.
    - `tests/test_deliver.py`, `tests/test_night_coverage.py`, `tests/test_night_report.py`: one new test each.
    - `tests/test_probe_hidden_miss.py`: the two pins, in the merge.
- **Evidence:**
  - `scripts.eval_hidden_miss --all` over the 142 labelled runs, given as verified / unverified valid / rejected:

    | Code | 127 finished | 15 missed | Misses handed out | Misses caught only by the rules |
    |---|---|---|---|---|
    | Before: `3cb76ac` (main at the open) | 124 / 2 / 1 | 0 / 0 / 15 | 0 | 5 |
    | After `s58-t45` alone (its own report, not re-run here) | 114 / 12 / 1 | 0 / 0 / 15 | 0 | not reported |
    | After: this branch | 114 / 13 / 0 | 0 / 0 / 15 | 0 | 5 |

    - The "before" row ran on `git archive 3cb76ac`'s `traxgen/` and `scripts/` with the same frames. It matches s58-t6's table exactly.
    - A `diff` of the two outputs shows 11 labels moved, all of them finishes:
      - 10 hidden height boards moved from verified to unverified valid: drop_side2_adjacent, spiral_side2_adjacent, three_entrance_funnel_side2_adjacent, three_entrance_funnel_side4_adjacent, and the six `_fall1` and `_fall2` boards. This is s58-t45's change.
      - `E6YBPSFZ9B` moved from rejected to unverified valid.
    - No miss moved, and the same 5 misses are caught only by the rules.
    - `goals_under_level finds the same goals on 5 of the 5 it reads, and flags 0 labelled runs level_hidden does not`.
  - Scratch reads of saved runs with this branch's `trail.py`:
    - `E6YBPSFZ9B`: reading `None`, `goal_hidden` true, label unverified valid with the mark.
    - `MZUAK96LU6`, `TV7WBR7QUI` and `XM353ZDJNJ`: the same, with the raised-route reason.
    - `9SJW2ZA42P`: seen miss, the rules say invalid, label rejected, no mark.
  - The merge's pins, before the flip: `2 failed` on the merged code, with `earlier frames alone none` and `'cut after f05: none'`. After the flip: `83 passed` (`test_probe_hidden_miss.py`, `test_trail.py`).
  - The changed test files: `193 passed in 198.68s`.
  - `affected_tests --base 3cb76ac` named 67 files. `pytest -n 2` on all 67 gave `1726 passed in 851.82s`, junit `errors="0" failures="0" skipped="0" tests="1726"`. The saved-run tests ran rather than skipped, reading the main checkout's `screenshots/`.
  - `ruff check` is clean on all 11 changed source and test files.
  - A `/deslop` pass took out one cast, one pair of parentheses and two comments. After it, `test_deliver.py`, `test_night_coverage.py` and `test_night_report.py` gave `73 passed`, and ruff was clean.
  - `task_check`: `s59-t3: in scope -- 13 files changed since open commit 3cb76ac, all declared`. The screenshots symlink was removed before this check.
- **Decisions made inside the task:**
  - Earlier frames are not asked where the goal is hidden, in either case. This is call 3's "it can only be verified by rules", and it is the conservative reading of the open case below. On the 142 labelled runs it changes one label beyond s58-t45: `E6YBPSFZ9B` is unverified valid, not verified.
  - A goal under a plate whose last frame reads "no verdict" also goes in the bucket, for the same reason. No labelled run has this shape.
  - The mark sits on the label, not the course. A hidden-goal course that the rules reject carries no mark, because it is not waiting for rule verification.
  - `played.json` carries no mark. It is written before judging and holds no label, so the mark lives in `deliver.json` only.
  - `deliver`'s stdout is unchanged (`CODE unverified valid`). Each row's stderr line already shows the reason, which names the hidden goal. This also keeps my `deliver.py` edits to three small hunks, for s59-t1 and s59-t2's merges.
  - The goal-hidden reason text for the raised route is unchanged word for word, so older records and tests still match it.
- **Questions for Colby (the reading I kept is first):**
  1. **Should earlier frames ever verify a course whose goal is hidden?** `E6YBPSFZ9B`'s earlier frames see the trail come into the goal at frame 1 and stop. Its goal is under a level's plate and clear of any drop piece. s58-t6's option 3 text said earlier frames "may verify it". Your call 3 says a hidden goal "can only be verified by rules".
     - Kept: never. It goes in the bucket, unverified valid, marked goal hidden.
     - The other reading would make `E6YBPSFZ9B` verified. On the 142 labelled runs nothing else changes.
  2. **Should a goal under a level's plate go in the bucket even when the last frame sees the trail end in it?** Option 3 touches only a miss, and the 4 such runs on disk all finished.
     - Kept: option 3 as written. Those runs stay verified, with no mark.
     - The other reading would move those 4 labelled finishes to unverified valid, marked.
- **For the record:**
  - **D134 amendment (calls 3 and 5):** where the camera cannot see the goal, the trail reading is "cannot tell", marked *goal hidden*, and earlier frames are not asked. That covers a goal under the raised part of the route, and (option 3) a goal under a level's plate whose last frame does not see the trail end in it. Such a course is unverified valid when the rules call it VALID and the button is active, stored with `goal_hidden` in its `deliver.json` row and in the top-level `goal_hidden` list. That list is the bucket the later rules verification starts from (s59-t3).
  - **D134 amendment (s58-t45, merged here):** growth in a drop piece's column is never arrival.
  - `plan.md` #44: answered by call 5, built in s59-t3. `E6YBPSFZ9B` is unverified valid in the goal-hidden bucket. Colby's idea for later: verify such a course by moving it to where the camera sees the goal.
  - `plan.md` #47: with s58-t45 and s59-t3, CATCH r4 courses go out unverified valid, marked goal hidden. `night_coverage` counts them as `~`, per call 4.
  - Named, not fixed (outside this task's scope):
    - `night.py` writes `night.json`'s `handed_out` without the mark. `night_report` reads the mark from each round's `deliver.json`, so a code whose round folder is gone loses it. `night.py` is in s59-t1 and s59-t2's scope.
    - `render_course`'s sidecar keeps the label but not the mark.
    - `scripts/occlusion_census.py` keeps its own `LEVEL_RADIUS`, which `trail.LEVEL_RADIUS` now duplicates.
    - `eval_hidden_miss`'s two wrapper rules now change nothing, because `today` is option 3. The script stays as the before/after scorer.
- **Friction:**
  - The worktree has no `screenshots/`, so every saved-run test skips there silently. I linked the main checkout's folder for reading. The repo's `.git/info/exclude` already ignores `/screenshots`, so `task_check` never sees the link.
  - Each Bash call starts in the main checkout. `uv run --directory <worktree>` was needed on every command, or it would have run main's code.
  - Scoring "before" needed main's code beside this branch's. I exported `3cb76ac`'s `traxgen/` and `scripts/` with `git archive` into the scratchpad and ran it with the worktree's venv. I checked `__file__` first, so the export's modules were the ones imported.
- **Next:** Colby's answers to the two questions. Merge order with s59-t1 and s59-t2 (both edit `scripts/deliver.py`): see the merge notes in the handback.
