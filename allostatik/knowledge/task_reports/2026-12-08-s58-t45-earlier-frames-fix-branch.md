# s58-t45 — earlier frames that a vanishing marble cannot fool (branch only)

**Status:** DONE (on branch `s58-t45`, not merged: Colby's gate)

**In one paragraph:** Earlier frames are fixed so a marble in the funnel can no longer read as arrived. The fix is one rule the reader already had. A trail that ends in a drop piece's column was handed on to the CATCH, and now growth there is handed on too, never arrival. The cost is plain. On all 13 hidden-goal finishes that earlier frames verified, the last growth lies inside that column too, so the reader cannot tell arrival from the drop by where the trail grew. So tonight's three hidden-goal codes no longer read verified. They read unverified valid. They are still handed out, marked. So are 10 hidden-goal height boards from s57-t21. No miss is handed out before or after. No finish is rejected. The open half's two ideas were scored too, and neither is the fix. One passes the cut test only because a cut run has no frames after it. The other passes by luck of where the bowl is drawn, and it drops a plain-sight finish.

## Open (written before the work)
- **Goal:** s58-t30 showed offline that D134's earlier-frames upgrade calls `XM353ZDJNJ` verified from a run cut at frame 5, when the marble had left the funnel but not reached the goal: the "growth inside the goal" was the hidden marble vanishing. Build a fix on a branch for Colby (the grader is his gate) and score it.
- **Scope:** `traxgen/trail.py`, `tests/test_trail.py`.
- **Budget:** 90 minutes, no renders.
- **Done check:**
  1. *Step:* tighten the earlier-frames reading along s58-t30's proposal (e.g. require the trail to keep reaching into the goal over more than one frame, or to stop growing inside the goal before the stop square ends), and score it over the 142 s57-t21 runs, tonight's 20 handed-out runs, and s58-t30's cut test.
  2. *True after:* the cut `XM353ZDJNJ` no longer reads verified; tonight's three hidden-goal codes (`MZUAK96LU6`, `TV7WBR7QUI`, `XM353ZDJNJ`) still read verified on their full runs, or the report says which do not; no labelled miss is handed out.
  3. *Miss cases:* a fix that only works on the cut run; a labelled finish turned into a miss without saying so; the branch merged.
  4. *Reads:* s58-t23 and s58-t30 reports, `scripts/probe_hidden_miss.py --cut`, `scripts/eval_hidden_miss.py`, the labelled runs.
  5. *Check:* the tests pin the cut run and the three full runs, and the report has a before/after table over all scored runs.
- **Outcomes declared before any live run:** none, because there is no live run.

## Close

- **What happened:**
  - Ran `probe_hidden_miss --cut` first. It reproduced s58-t30: `XM353ZDJNJ` cut after f05 reads verified.
  - Measured each frame's growth on the three full runs against the goal's circle and the drop piece's column (`drop_column`, within `HANDOFF_PX`).
    - The goal's own point is 23.1 px from the column, so it lies inside the column.
    - Every pixel of growth inside the goal's circle, on all three runs and every frame, is also inside the column. None is in the circle and clear of it.
    - The last growth on the full runs (the marble vanishing at rest, s58-t23) is 7.5 to 8.7 px from the column.
    - So by where the trail grows, the marble in the funnel and the marble in the goal look the same on this layout.
  - Looked for a signal that is not position. The CATCH sits outside the circle, so a marble seen leaving it would help. Growth near the CATCH shows on one run of three (`MZUAK96LU6`, 66 px at f05), so it is not usable.
  - Built a scoring script that reads every run once and then tries each rule on the same growth (`/private/tmp/claude-501/s/240042292924/scratchpad/score_t45.py`, scratch, outside the repo). Besides the cut test it runs a harder one, "out of view": the full run's growth with nothing growing after frame k. That is what a marble that drops into the funnel and leaves unseen would show, and unlike a cut it has frames after the drop.
  - Tried five rules: today's; A, no earlier frames where a drop column comes inside the goal's circle; B, growth in a drop column is never arrival; the open half's "a quiet frame after the last growth"; and its "the last two growing frames both inside the goal".
  - A and B give the same labels on every run. Shipped B (decision below).
  - Results, by label. "Before arrival" cuts are those where the marble had not reached the goal yet by eye (f05 and earlier on `MZUAK96LU6` and `XM353ZDJNJ`, f01 on `TV7WBR7QUI`).

    | Runs | Truth | Today (9c1d333) | Fix (B) |
    |---|---|---|---|
    | 142 labelled (s57-t21) | 127 finished | 124 verified, 2 unverified valid, 1 rejected | 114 verified, 12 unverified valid, 1 rejected |
    | 142 labelled | 15 missed | 15 rejected | 15 rejected |
    | Tonight's 20 handed out | 20 finished (by eye, s58-t23) | 20 verified | 17 verified, 3 unverified valid |
    | Cut test, 43 cuts | 11 before arrival | 1 verified (`XM353ZDJNJ` f05) | 0 verified |
    | Cut test | 32 after arrival | 21 verified | 0 verified |
    | Out of view, 40 cases | 11 before arrival | 4 verified | 0 verified |
    | Out of view | 29 after arrival | 29 verified | 0 verified |

  - The other ideas, same runs. "A quiet frame after": out of view, 4 of 11 before arrival still verified, the same as today. It fixes the cut only because a cut run ends on its last growth. "Two frames inside": 0 of 11, but only because the bowl's growth one frame earlier happened to fall partly outside the circle. On `TV7WBR7QUI` the spiral's own growth is 100% inside the circle for two frames running. It also drops `YYXPAKYOVJ` (goal in plain sight) to unverified valid, and 3 of the 10 height boards.
  - Labels that move under the fix, all verified to unverified valid, all finishes:
    - tonight: `MZUAK96LU6`, `TV7WBR7QUI`, `XM353ZDJNJ`.
    - s57-t21's height boards: drop_side2_adjacent, spiral_side2_adjacent, three_entrance_funnel_side2_adjacent, three_entrance_funnel_side4_adjacent, drop_side2_rail_fall1, spiral_side5_rail_fall1, three_entrance_funnel_side0_rail_fall1, drop_side2_rail_fall2, spiral_side5_rail_fall2, three_entrance_funnel_side0_rail_fall2.
  - `YYXPAKYOVJ` still verifies through earlier frames (frame 1). Its goal is in plain sight and it has no drop piece.
- **What changed:**
  - `traxgen/trail.py`, `earlier_frames`: growth within `HANDOFF_PX` of a drop piece's column does not count as inside the goal. Five lines of code; the docstrings of `earlier_frames` and `read_run` say why.
  - `tests/test_trail.py`: 7 new tests.
    - Synthetic: growth that ends in the column, inside the goal's circle, gives no verdict; growth in the circle clear of the column still finishes; a guard that the goal's point lies in the column on this layout.
    - Saved runs, pinned by code and sha256: `XM353ZDJNJ` cut after f05 gives no verdict; the three full runs read no verdict and label unverified valid.
  - The five new pins fail on 9c1d333's `trail.py` and pass on the fix (the control passes on both).
- **Evidence:**
  - Before the fix, the five pins on 9c1d333's `trail.py`: `5 failed, 5 passed` (`-k` selection). Each failure is the old reading saying finished, for example `TrailReading(finished=True, reason='earlier frames: ... at frame 5 (647 of 647 new pixels in the goal)')`.
  - After: `uv run pytest tests/test_trail.py -n 0 -q -k "drop_piece or funnel or hidden_goal_finishes or goals_own_point"`: 10 passed.
  - `affected_tests --base 9c1d333 --run` (63 files, parallel; it takes no serial flag): `2 failed, 1599 passed in 134.52s`. The 2 are the `test_probe_hidden_miss.py` pins listed under Decisions, and each fails on the new reading: `'cut after f05: none'`, and `... earlier frames alone none (expected verified ...`.
  - ruff: clean on both files.
  - `task_check`: `s58-t45: in scope -- 3 files changed since open commit 9c1d333, all declared`
- **Decisions made inside the task:**
  - Shipped B, not A. They agree on every run on disk. B is the reader's own hand-off rule (`judge_trail` already reads a trail ending in a drop column as handed on), applied to earlier frames. A would also refuse a layout where the column only clips the circle's edge and the marble rests clear of it.
  - Did not ship either of the open half's ideas (scores above).
  - Let the three finishes go to unverified valid instead of keeping them verified. Position cannot separate arrival from the drop here, and the CATCH is not seen often enough. By eye they did finish (s58-t23); the reader just cannot see it.
  - Added the "out of view" test to the scoring. A fix that passes the cut test alone is the open half's first miss case.
  - Left `tests/test_probe_hidden_miss.py` alone: it is outside this task's scope. Two of its tests pin the old reading on purpose (s58-t30 recorded the bug there), so they fail on this branch:
    - `test_judge_reads_a_played_hidden_finish_by_earlier_frames_alone_and_flags_it_handed_out` expects "earlier frames alone verified" and "label verified" on `MZUAK96LU6`. On the fix it reads "earlier frames alone none" and label unverified valid. The line still starts "FAILS as a planted miss", because an unverified-valid course is handed out too.
    - `test_cut_short_the_funnels_growth_alone_reads_verified_before_the_marble_arrives` expects "cut after f05: verified". On the fix it is "none".
- **For the record:**
  - **Earlier frames cannot verify a goal drawn beside a drop piece.** The drop piece's column covers the goal's circle and the spot where the marble rests. On all 13 hidden-goal finishes on disk that earlier frames verified, the last growth is in the column. With the fix they read unverified valid: still handed out, marked (s58-t45, branch `s58-t45`).
  - **D134 amendment, if Colby merges:** earlier frames upgrade to verified only where the last growth lies inside the goal and outside every drop piece's column. The s57 line "the 10 hidden-goal height-board finishes verify through earlier frames" would become "read unverified valid".
  - **What a builder sees changes, not what is handed out.** Earlier frames only ever upgrade a course the rules call VALID, so every run that loses verified becomes unverified valid. None becomes rejected.
  - Two tests in `tests/test_probe_hidden_miss.py` pin the old reading and need their expectations flipped in the same merge (listed above).
  - The scoring script, with its "out of view" test: `/private/tmp/claude-501/s/240042292924/scratchpad/score_t45.py` (scratch). It belongs in the repo if this rule is revisited.
- **Friction:** the worktree refused a heredoc append to the test file; the Edit tool did it. I put the old `trail.py` back with `git checkout 9c1d333 -- traxgen/trail.py` to see the new tests fail, then copied the fix back.
- **Next:** Colby's call, yes or no: merge `s58-t45`, so tonight's three hidden-goal codes and 10 height boards are labelled unverified valid instead of verified, and flip the two `test_probe_hidden_miss.py` pins with it. If yes, s58-t30's live run of the eight planted misses still tests the reading on runs it was not built from.
