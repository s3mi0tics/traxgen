# s57-t14 — join trails faded under a level, then re-score both maps

**Status:** DONE -- (B) is on the branch and ready to ship: the shipped map plus level-only joining, zero wrong verdicts, gap +10.1 px, suite green. (C) does not separate, so it is not shipped.

**In one paragraph:** On a course with a drop piece, the reader now bridges a 30 px gap instead of 12 (`trail.LEVEL_GAP_PX`). Ground courses keep 12. That turns `E6YBPSFZ9B` from a false miss into a finish, 20.8 px from its goal, and changes no other verdict on 142 labelled runs. The gap between the widest finish and the nearest miss stays +10.1 px. The spiral finishes are a different story. Their last stretch under the level is not just broken, it is too faint to see at all (diff about 33 against a cut of 60). So joining does not reach it, and the piece-centre map with a point per (kind, rotation) still puts them 42 px from their goal against a miss at 26 px. (C) is not clean. (B) is on the branch.

## Open (written before the work)

- **Goal:** Test whether joining trail pieces across the gap a see-through level leaves (s57-t2: GAP_PX 30 on courses with drop pieces) makes the spiral finishes and E6YBPSFZ9B read to their goals, and then whether the piece-centre map with per-(kind, rotation) goal points (s57-t1) separates every labelled finish from every labelled miss.
- **Scope:** traxgen/trail.py,tests/test_trail.py,scripts/score_trail_maps.py,tests/test_score_trail_maps.py
- **Budget:** 3 hours, no renders.
- **Done check:**
  1. *Step:* as the goal.
  2. *True after:* the report gives, for the shipped reader, the shipped reader plus level joining, and the piece-centre per-rotation reader plus level joining: widest finish, nearest miss, gap and flips over all labelled runs (score script plus the suite's labelled sets); the branch holds the best variant behind the suite, and says plainly whether it is ready to ship.
  3. *Miss cases:* GAP_PX widened everywhere and a non-level miss turns into a finish; the gap measured on runs the joining rule was tuned on with no held-out case named; the suite's labelled tests not run; a variant called ready with any flip.
  4. *Reads:* s57-t1 and s57-t2 reports, `scripts/score_trail_maps.py`, `scripts/measure_goal_points.py`, the labelled sets on disk, the suite's output.
  5. *Check:* the three-row table in the report and the full suite line on the branch.
- **Outcomes declared before any live run:** none, because there is no live run. Expected: joining brings AE9JFGXT6M, FJ3Q3YSONC and E6YBPSFZ9B's ends inside 25 px of their goals; under the shipped map the gap stays positive with no flips; under the piece-centre per-rotation map the gap turns positive but basin r1 and rail r2 (multi-side catches) and the two level drop hand-offs (J3SD8BBGEF, VH7HQDYHX7) may still block it.

## Close

- **What happened:**
  1. Added `LEVEL_GAP_PX = 30` to `trail.py`. `read()` bridges it when the layout has drop pieces, and `GAP_PX` (12) otherwise. `_trails` now takes the gap and refuses an odd one, since PIL's MaxFilter needs an odd size (gap + 1).
  2. Scored four readers over the 142 labelled runs (the score script's sources, which include the suite's level and spiral sets), with `measure_goal_points`' margin for the gap. The scratch scripts are `t14/variants.py` and `t14/wide.py` in the agent scratchpad.
  3. Looked at the two spiral runs pixel by pixel. From the trail's end toward the goal, the largest change in a 9x9 box runs 82, 68, then 33-49 for about 20 px, then 0. Only 31 (AE9JFGXT6M) and 9 (FJ3Q3YSONC) loose pixels pass the cut near the goal, all in specks under 40 px, and the nearest is 35-37 px from the trail's end. So there is nothing for a 30 px join to reach. A 40 px gap with 20 px specks kept rescues AE9JFGXT6M (7.9 px from its per-rotation point) but not FJ3Q3YSONC (42.2).
  4. The score script now scores three readers: the shipped map without level joining, the shipped map with it (what ships), and the piece-centre map with it. It prints each reader's wrong verdicts, and E6YBPSFZ9B is a labelled finish in its sources (the suite holds it so now).
- **The table** (142 labelled runs, 17 unread by every reader; gap = nearest miss minus widest finish; "wrong" = verdict against the label; flips are against A):

  | reader | widest finish | nearest miss | gap | wrong | flips vs A |
  |---|---|---|---|---|---|
  | (A) shipped, ring centroid, no level join | 38.9 (`NXRDV4EKOK`) | 49.0 (`8I8EVU4NCU`) | +10.1 | `E6YBPSFZ9B` (false miss) | - |
  | (B) shipped + level join, **on the branch** | 38.9 (`NXRDV4EKOK`) | 49.0 (`8I8EVU4NCU`) | +10.1 | none | `E6YBPSFZ9B` False -> True (the fix) |
  | (C) piece centre + point per (kind, rotation) + level join, held out | 42.4 (`AE9JFGXT6M`); infinite counting `6ZX7WEFRTJ` | 26.1 (`I4BA3N5V6Y`) | -16.3 (finite); -inf | `AE9JFGXT6M`, `FJ3Q3YSONC` (false misses) | those two, and `E6YBPSFZ9B` |

  - (C) fitted on all runs (not held out): widest finish 41.8, nearest miss 26.1, gap -15.7.
  - (C) with one point per cell instead: widest 33.8, nearest miss 33.7, gap -0.2.
  - Too few runs for a per-rotation point: basin rotations 3 and 5 have one run each, so held out they have no point (`6ZX7WEFRTJ` reads infinite). Basin 2 and 4 have none. Basin 1 and rail 2 spread about 30 px because they catch from more than one side (s57-t1).
  - The level join helps (C) where s57-t1 saw it fail: `J3SD8BBGEF` and `VH7HQDYHX7` read finished under the piece-centre map now (their stray second ends join, as s57-t2 found), and `E6YBPSFZ9B` drops to 17.4 px.
- **Held-out cases:** none for a verdict change. The one run the join flips, `E6YBPSFZ9B`, is the run 30 px was chosen on (s57-t2). The other 27 deliver level runs were swept in s57-t2 too, so none of them is held out for the gap's value. The cases the rule was not tuned on are the suite's height boards and every ground run: on ground runs the gap is unchanged by construction, and no level run changed verdict.
- **What changed:** `traxgen/trail.py` (`LEVEL_GAP_PX`, `_trails(mask, gap)`, docstrings), `tests/test_trail.py` (3 tests: the level gap bridges only on a level course, both gaps are even, `E6YBPSFZ9B` reads finished; the level fixture test now guards `LEVEL_GAP_PX`), `scripts/score_trail_maps.py` (`level_gap_px` on `ReaderMap`, `RING_CENTROID_NO_LEVEL_JOIN`, `wrong()`, `E6YBPSFZ9B` labelled finished, docstring), `tests/test_score_trail_maps.py` (the shipped map's level gap pinned, `wrong()` tested).
- **Evidence:**
  - Suite: `1816 passed, 1 deselected in 594.75s`; junit: tests 1816, failures 0, errors 0, skipped 0.
  - Mutation: with `LEVEL_GAP_PX = 12`, the two new level tests fail.
  - Score script: `ring centroid, no level join: ... wrong: [('E6YBPSFZ9B', True)]`; `ring centroid (ships): ... finished_max 38.9, missed_min 8.4 ... wrong: none`; `piece centre: ... finished_max 23.2, missed_min 20.4 ... wrong: [('AE9JFGXT6M', True), ('FJ3Q3YSONC', True)]`; `level join flips: [('E6YBPSFZ9B', False, True)]`. (`missed_min` there is each run's nearest end, not the critical distance the table uses.)
  - ruff check clean on the four files. `ruff format --check` flags `trail.py` and `test_trail.py`, and `trail.py` was already flagged at the base; not reformatted, to keep the diff to the change.
  - `task_check`: `s57-t14: in scope -- 4 files changed since open commit a58e391, all declared` (run before the report was filled; the report is always in scope). No `TASK-CLOSED` line: this task was told not to edit the ledger, so the close owns it.
- **Declared outcomes:**
  - Joining brings AE9JFGXT6M, FJ3Q3YSONC and E6YBPSFZ9B within 25 px of their goals: **met for E6YBPSFZ9B only** (20.8 px shipped map, 17.4 per-rotation). The spirals already read 18.1 and 17.5 under the shipped map; under the piece-centre map they stay at 33.8 and 33.3, unjoined.
  - Shipped map, gap positive, no flips: **met**, +10.1, and the one flip is the intended fix.
  - Piece-centre per-rotation map, gap positive: **not met**, -16.3 held out. Basin r1 and rail r2 do sit about 31-33 px; the two level hand-offs no longer block it.
- **Decisions made inside the task:**
  - A plain wider gap on level courses, not the tint-gated join. It flipped nothing, so the narrower and costlier form was not needed (s57-t2's fallback).
  - The odd-gap guard raises `ValueError` in `_trails` instead of leaving PIL's "bad filter size".
  - `E6YBPSFZ9B` is labelled finished in the score script, as the suite now holds it. Its manifest says not finished, which was the old reader's verdict.
  - Did not try to ship (C). It needs the piece-centre map in `ring_board.py`, which is outside scope, and it fails anyway.
- **For the record:**
  - `plan.md`, #44: fixed (s57-t14). On a course with a drop piece the reader bridges 30 px (`trail.LEVEL_GAP_PX`), so `E6YBPSFZ9B` reads finished, 20.8 px from its goal. No other labelled verdict changes; the gap stays +10.1 px.
  - `plan.md`, *What is true now*: the spiral finishes `AE9JFGXT6M` and `FJ3Q3YSONC` are not a broken trail but a missing one. Their last ~20 px under the level changes by about 33 against a cut of 60, so no join reaches it. The piece-centre map, with one point per cell or per (kind, rotation), cannot separate them from `I4BA3N5V6Y` (gap -0.2 and -16.3). The ring-centroid map stays.
  - `plan.md`, order line: step (1) of s56's order is closed as "not shippable as measured". The next attempt at the piece-centre map needs either a lower cut under the level's tint (a level-aware mask) or Colby's call from s57-t1's status line (refuse or avoid goals drawn under a level).
  - `observations.md` candidate: a level dims a trail by degrees. Its frame breaks it (25-28 px gaps, s57-t2); over a goal rail under the level it can vanish for 20 px. A gap rule fixes the first and not the second.
- **Friction:**
  - Full readings of the 142 runs take 3-4 minutes per reader, so the variant scripts ran in the background.
  - Shell heredocs that write a file and then run Python were refused in the worktree, as in s57-t1; a Write call, then a Bash call, worked.
- **Next:** if the piece-centre map is still wanted: a task that lowers DIFF_MIN only inside the level's tinted area (s57-t2's tint rule), scored on the two spiral runs with `I4BA3N5V6Y` as the guard. It needs `ring_board.py` in scope.

## Not merged (orchestrator note, s57)

The branch's library change (LEVEL_GAP_PX 30) was not merged. Colby decided (s57) that a course the rules call valid but the camera cannot verify is handed out as *unverified valid*, and that an earlier-frames check upgrades what it can. That replaces this join, whose 30 px was chosen on the one run it fixes. Branch `s57-t14` at `1940a4f` was deleted; this report is the record.
