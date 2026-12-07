# s57-t2 — why E6YBPSFZ9B reads not finished (#44)

**Status:** DONE

**In one paragraph:** `E6YBPSFZ9B` is a false miss because its trail breaks, not because its goal is out of sight. The marble's path from the CATCH to the goal runs on the ground under the see-through level. Where it passes under the level's frame (the rims between its holes), the trail shows only faintly, below the reader's cut. So the trail breaks into three pieces. The piece that reaches the goal is too far from the launch pad for the reader to claim it, and the two pieces it does claim end 119.5 and 56.8 px from the goal. Colby's lead is half right: the goal is drawn under the level on screen, but the marble's finish is not hidden. Its trail ends 20.8 px from the goal, heading the way the rail catches. Across 43 level runs on disk, 5 have their goal drawn under a level, and this is the only one misread. Pick: widen the gap the reader bridges, on level courses only.

## Open (written before the work)

- **Goal:** Explain `E6YBPSFZ9B`'s false miss (#44) from its last frame, its course and the trail reader's own steps, and test Colby's lead that the level hides the goal.
- **Scope:** none (report only)
- **Budget:** 2 hours, no renders, no library edits (a scratch script in the scratchpad if needed).
- **Done check:**
  1. *Step:* as the goal.
  2. *True after:* the report names which step of `trail.read` turns this run into not finished, with the numbers, and says whether the goal's cell is drawn under the level; it states whether other handed-out or labelled level courses share the shape, and proposes a rule (generator avoids, reader refuses, or reader fixed) with its cost.
  3. *Miss cases:* a cause asserted from the picture without the reader's intermediate numbers; Colby's lead confirmed by eye without locating the level's drawn outline over the goal cell; one course explained and the class left uncounted.
  4. *Reads:* `screenshots/deliver/*` for `E6YBPSFZ9B` (frames and manifest), its `.course` file, `traxgen/trail.py`, s55-t69's report.
  5. *Check:* the report quotes the reader's trail ends and distances for this run, the pixel test of the level over the goal cell, and a count of how many level runs on disk have a goal cell under a level.
- **Outcomes declared before any live run:** none, because there is no live run. Expectation stated: Colby's lead holds (the goal cell sits under the level's drawn footprint).

## Close

- **What happened:**
  - Course (`screenshots/deliver/20261201-065004/c3.course`, sha256 `bc2750ce...`): STARTER (-2,1) and DROP (-2,2) on a LARGE_LAYER at (-2,0), surface 6 small stackers, standing 7. CATCH (-2,2), SWITCH_LEFT (-1,2) and GOAL_RAIL (0,1) rot 5 (catches direction 4) are on the ground. Frames: `.../E6YBPSFZ9B/before.png` and `after_12.png` (13 frames, burst 33 sparkles).
  - `trail_layout` accepts the course: the goal is more than one cell step from the raised route.
  - Step by step on the last frame (`DIFF_MIN` 60, `GAP_PX` 12, `NEAR_PX` 140, `IN_GOAL_PX` 45):

    | piece | pixels | ends | nearest origin | to goal | what the reader does |
    |---|---|---|---|---|---|
    | 2 | 937 | (1471,461), (1416,455) | pad 50.0 px | 119.5 px | pad's; end (1416,455) |
    | 3 | 68 | (1387,457), (1351,457) | pad 90.6 px | 56.8 px | pad's; end (1351,457) |
    | 1 | 120 | (1322,455), (1288,463) | pad 149.0 px | **20.8 px** | nobody's: past NEAR_PX |

    The CATCH claims no trail. The s55-t70 join rule does not fire, because piece 2's chosen end is 62.4 px from the drop column (HANDOFF_PX 31.2). `judge_trail`'s rule `out = [e for e in seen if not e.in_goal]` then gives `False, "2 of 2 trails end outside a goal"`.
  - Why it breaks: the two gaps are x 1325-1349 (25 px) and x 1388-1415 (28 px). Every pixel along the trail in both gaps sits on the level's tinted frame (25/25 and 28/28). In the trail's darkest row there, the change is median 36 and 60 (max 52 and 66), against the cut of 60. In the level's holes it is median 87-235. Example pixel (1337,458): before (170,209,233), after (169,188,235): the pink trail barely shows through the frame. GAP_PX bridges 12 px.
  - Re-run with the pieces joined (`GAP_PX` 30): `True, "1 of 1 trails end in a goal"`, end (1288,463), 20.8 px from the goal, heading 4 = the rail's catching direction. GAP_PX 20 is not enough (56.8 px, not finished). GAP_PX must be even (the filter size is GAP_PX+1).
  - The pixel test for the level: the level's frame has its own tint (blue minus red > 35, blue > 190, red > 100). Against a board with no level (`PVMJ8LLZXC/before.png`), that rule covers 55% of the changed level area and 0.2% of the unchanged board. It hits 0.06% of the board with no level. Closing the tint mask over its holes (41 px) gives the level's drawn area. The goal's screen point (1299.2,480.5) is inside it. The level's edge is 17 px above the point and 84 px to its left. At the goal point, the 31x31 box differs from the no-level board by a mean of 207.
  - In the world, the goal is **not** under the level. (0,1) is 3 cells from the level's centre (-2,0), outside its 19 cells. It is drawn under the level only because the level is raised and the camera looks down at an angle.
  - Census (`census.py` in the scratchpad; all 15 non-cannon height_pieces cases, plus every deliver row with a DROP, SPIRAL, funnel or CATCH: 43 runs):
    - Goal drawn under the level on screen: **5 of 43.** `WRHWR4OWJN`, `5G54M37F4X`, `AE9JFGXT6M`, `FJ3Q3YSONC` read finished (burst agrees). `E6YBPSFZ9B` reads not finished (burst: finished). So 1 false miss in 5.
    - Goal inside a level's world cells: 0 of 43.
    - The 15 height_pieces runs are all refused by `trail_layout` (13 for a goal under the raised route, 2 for a CATCH fed from beside). The tint test called none of their goals under a level. It was not checked that the test finds their levels at all, so read their "no" as unchecked.
    - The 4 runs in `20261201-035316` have no trail and an unjudged burst.
  - Gap sweep over the 28 deliver level runs: GAP_PX 30 changes no verdict except `E6YBPSFZ9B` (False -> True). It drops 3 stray second ends (`J3SD8BBGEF` 117.2, `VH7HQDYHX7` 115.2, `OQHA62UO8K` 211.5) because their pieces now join.
- **What changed:** this report only. Scratch scripts (`step.py`, `crop.py`, `level.py`, `tint.py`, `gaptint.py`, `census.py`, `gapsweep.py`) and crops are in the scratchpad folder `s57t2/`, not kept.
- **Evidence:** reader output above, from `uv run python step.py` on the frames on disk. `task_check`: "s57-t2: in scope -- 7 files changed since open commit d4bdc40, all declared" (the 7 include the s57-t3 to t7 open commits this branch sits on; this task changed only its report).
- **Decisions made inside the task:**
  - I used the level's own tint as the pixel test, rather than eyeballing or drawing a geometric outline. My geometric outline (convex hull of raised cell points) sits about 40 px off the drawn level, so the census uses the tint.
  - The census checks each goal's ground screen point against the level's drawn area. That is the question Colby's lead asks.
- **The three fixes, with cost:**
  1. *Generator avoids goals drawn under a level.* Cost: a screen-geometry check in the search (the tint shows where the level is drawn, and the geometric outline is off by ~40 px, so it needs a measured outline first). It throws away 5 of 28 delivered-type courses, and 4 of those read correctly today. It hides the bug, and it would still bite any trail that passes under a level on the way.
  2. *Reader refuses such courses as unread.* Cost: small (a rule in `trail_layout`, like the s55-t40 hidden-goal rule). It loses the same 4 good readings, and deliver would skip them. The trail under the level is readable, so refusing it is the wrong answer.
  3. *Reader fixed: bridge a wider gap on level courses.* Use `GAP_PX` 30 when the layout has drops (a level course), and keep 12 elsewhere. Cost: one constant and a branch in `_trails`/`read`, a test pinning `E6YBPSFZ9B` as finished, and the suite's labelled tests (the PROBOOK12 set, the level table, s55-t64/t70) as the gate. Risk: a wider gap joins trails that only pass near each other, which could merge two pads' trails on a multi-pad board. That is why it is limited to level courses. The narrower form joins across a gap only where the gap lies on the level's tint, which is what the evidence shows. It costs about twice the code. Measured: no flip on the 28 deliver level runs.
  - **Pick: 3, limited to level courses.** It fixes the cause measured here, keeps the 4 good readings, and is cheap to test. If the suite's labelled tests flip anything, fall back to the tint-gated join.
- **For the record:**
  - `plan.md` #44: answered (s57-t2). Not a hidden finish. The CATCH-to-goal trail runs under the see-through level, and where it crosses the level's frame it shows below DIFF_MIN (median 36 and 60 against 60). So the trail breaks into three pieces with 25 and 28 px gaps (GAP_PX 12). The goal-side piece, ending 20.8 px from the goal and heading the way it catches, is 149 px from the pad, past NEAR_PX 140, so no one claims it. Joined (GAP_PX 30), it reads finished.
  - `plan.md`, *What is true now*: 5 of 43 level runs on disk have their goal drawn under a level on screen, none in the world. 4 read correctly, and `E6YBPSFZ9B` is the one false miss.
  - Sequenced work: a task to make the level-only gap fix, gated on the suite's labelled tests.
  - `observations.md` candidate: a transparent level hides a trail by degrees (its frame dims it, its holes don't). A threshold reader breaks at the frame, not at the goal.
- **Friction:**
  - Running `uv run` in a fresh worktree builds a `.venv` there first (gitignored, harmless).
  - `trail.GAP_PX` must be even, or PIL's MaxFilter raises "bad filter size". Nothing in the code says so.
  - The census takes about 4 minutes, past the 2-minute shell default. I ran it in the background.
- **Next:** s57-tN: level-only `GAP_PX` 30 in `traxgen/trail.py`, with a test on `E6YBPSFZ9B` and the full suite as the gate.
