# s55-t60 — the level trail rule's false misses on spiral courses

**Status:** DONE

**In one paragraph:** the two false misses were the SPIRAL's own bowl. The pad's trail runs onto the spiral and circles inside its bowl, which is drawn above the piece's screen point, so the trail's end sat 35-37 px up the screen from that point, just outside HANDOFF_PX (31.2). Not being handed on, it was judged as a route end 110-122 px from the goal. The CATCH's ground trail was there too, ending in the goal (21.6, 32.9 px). The hand-off is now a **column**: within HANDOFF_PX of the segment from the drop piece's screen point one cell step (STRETCH_PX) straight up the screen, along RAISE_PX's direction. Both constants come from the screen map, not from the runs. All four s55-t53 runs now read **finished by trail**. s55-t40's level table and the s54-t7 dataset are unchanged, and the three bounced flat-rail courses stay unread.

## Open (written before the work)

- **Goal:** s55-t53 found two false misses, both SPIRAL courses (`WRHWR4OWJN`, `5G54M37F4X`). The reader saw a second trail, owned by the pad, ending 110-122 px from the goal: very likely the spiral's own descent, drawn beside the level. Fix it so those two read finished, with no false finish anywhere and every other label unchanged.
- **Scope:** `traxgen/trail.py`, `tests/test_trail.py`.
- **Budget:** 40 minutes, no renders.
- **Done check:**
  1. *Step:* treat the trail drawn by a drop piece's descent as part of the handoff, not a route end.
  2. *True after:* both s55-t53 spiral runs read finished. s55-t40's level table and the s54-t7 dataset are unchanged. The three bounce courses still read not finished or unread.
  3. *Miss cases:* a constant fitted to the two runs; any false finish.
  4. *Reads:* the frames under `screenshots/deliver/20261201-055747/`.
  5. *Check:* tests pinning all of the above, and the full suite.
- **Outcomes declared before any live run:** none.

## Close

- **What happened:**
  - Crops of `WRHWR4OWJN`'s last frame: the pink trail is a tangle inside the white SPIRAL's bowl, plus a short trail on the ground from the CATCH to the goal rail.
  - The tangle's end along the trail is (1411, 322). The spiral's screen point at height 6 is (1413.6, 357.5): 35 px straight up the screen. For `5G54M37F4X`, 37 px, 15 px off the vertical.
  - Both trails belonged to the pad, because the CATCH's ground trail starts within NEAR_PX of the pad. So the old relay check ("a trail leaves its CATCH", by owner) would have read the pair as unread even once the bowl was handed on.
  - I tried the obvious ownership fix first: nearest end across pads and CATCHes. It gave the spiral tangle to the CATCH, read it backwards and broke s55-t40's table, so it was reverted.
- **The rule** (`traxgen/trail.py`):
  - `drop_column(cell, height)`: the drop piece's screen point, and that point moved one cell step (STRETCH_PX, 62.5 px) up the screen along RAISE_PX's direction.
  - `judge_trail`: a trail is handed on when its end is within HANDOFF_PX of that segment (was: of the point).
  - A hand-off with no other trail on screen is unread, as before. The check no longer asks that the other trail be owned by a CATCH, since a CATCH beside its pad has its trail claimed by the pad. The trail is judged the same way whoever owns it.
- **Before and after** (`judge_trail` on the saved frames):

  | run | burst | before | after |
  |---|---|---|---|
  | c1 P5X6ED4FYH (DROP) | 30 | finished | finished |
  | c2 WRHWR4OWJN (SPIRAL) | 33 | not finished (121.9 px) | finished |
  | c3 NKTHN5GQFC (DROP) | 34 | finished | finished |
  | c4 5G54M37F4X (SPIRAL) | 21 | not finished (109.6 px) | finished |
  | s55-t40 level table, 23 runs | | {(T,T): 8, (T,None): 12, (F,None): 3} | same |
  | s54-t7 dataset, 29 runs | | {(fin,T): 17, (miss,F): 10, (miss,None): 2} | same |
  | the three flat-rail bounces | | unread (refused) | unread (refused) |

  The bowl ends sit 0.7 and 14.8 px from the column, and 35-37 px along it. The column is 62.5 px long and 31.2 wide either side.
- **What changed:**
  - `traxgen/trail.py`: COLUMN_PX, `drop_column`, the column test in `judge_trail`, docstrings.
  - `tests/test_trail.py`: two synthetic tests (a pad trail ending up the column is handed on; the same distance across it is a miss), and `test_s55_t53s_four_level_runs_read_finished_by_trail` (skips without data).
- **Evidence:** `task_check`: s55-t60: in scope -- 3 files changed since open commit d608e71, all declared. Full suite with the data symlinked in: 1680 passed, 1 failed, 1 deselected, 396 s. The one failure is `test_analyze_run_times.py::test_runs_the_table_uses_have_a_clock`, which reads the shared `screenshots/`: deliver run `20261201-054524/L7V5EGGF6V` (another task's, not s55-t53's) has a 1.11 s frame bracket. It does not touch `trail`, and is for the main session. `tests/test_trail.py`: 40 passed with data.
- **Decisions made inside the task:**
  - The column's length is one cell step, the hidden-goal rule's yardstick. The spiral's drawn height is not measured. A taller column would hand on trails that stopped high on the level beside a drop piece, which today read as misses. That is why it is not unbounded.
  - Ownership was left as it was. Only the hand-off's need for a CATCH-owned trail was dropped.
- **Risk named:** the relay check is weaker now. A level course whose pad hands on and also leaves some unrelated trail reads that trail as the route. It cannot read finished unless that trail ends in a goal, so this is not a false-finish path on one-pad courses. On a two-pad level course (none generated today) a second pad's trail could stand in for a missing CATCH trail.
- **For the record:**
  - `plan.md`: s55-t53's two false misses fixed offline (s55-t60). The level trail rule reads 4 of 4 of t53's runs finished. The column hand-off is derived, not fitted. A live `deliver --levels` run on fresh courses is still the test it has not met.
  - D125/D117 amendment line: a drop piece's hand-off is a column up the screen from its point, one cell step long (s55-t60).
- **Next:** a live `deliver --levels --with SPIRAL` run, declared outcome: every SPIRAL course the burst calls finished reads finished by trail, and none the burst misses does.
