# s55-t70 — The spiral courses whose CATCH trail reads unread (s55-t64).

**Status:** DONE

**In one paragraph:** the CATCH's ground trail was there all along. On both runs the launch pad stands beside its CATCH, so the pad's trail (up onto the level and round the spiral's bowl) and the CATCH's trail (seen faintly through the transparent level, from the CATCH to the goal) touch and join into **one** trail. Its two ends are the spiral's column and the goal, 18.1 and 17.5 px from the goal rail's point. The reader gave that trail to the pad, took the end farther from the pad (the spiral's column) as its end, called it handed on, and found no trail of the CATCH's own: unread. Now, when no trail leaves any CATCH on its own, a pad's trail ending in a drop column whose other end lies in no pad's or CATCH's cell ends at that other end, and its heading and length are read from its pixels outside those cells and columns, which are the pad trail's. Both runs read **finished by trail** (heading 5, the way each rail catches). Every other labelled reading is unchanged.

## Open (written before the work)

- **Goal:** Make the reader find the CATCH's ground trail on s55-t64's two unread spiral runs without any false finish. Fifth wave, hard deadline 07:25.
- **Scope:** traxgen/trail.py, tests/test_trail.py.
- **Budget:** 30 minutes, no renders by the agent.
- **Done check:**
  1. *Step:* as the goal.
  2. *True after:* as the goal, with the full suite green.
  3. *Miss cases:* a claim without evidence; anything fitted to the cases it explains.
  4. *Reads:* named in the close.
  5. *Check:* `task_check` in the worktree, and the suite after merge.
- **Outcomes declared before any live run:** none.

## Close

- **What happened:** read the two runs' last frames. One trail each, 1689 and 1444 px: the pad's raised part and the CATCH's ground part joined (no gap, the CATCH sits one cell from the pad). The joined trail's ends: the spiral's column (8.7 and 9.3 px from it) and a point 18.1 and 17.5 px from the goal. A further 31 px and 9 px blob sits just past each goal point, under MIN_PIECE_PX (the trail broken by the rail itself). The first rule (swap the end whenever the other end lies outside every origin's cell) turned 2 of s55-t37's true finishes into misses: there the CATCH has its own trail, and the raised pad's trail starts 40.4 and 47.8 px from the pad's point, outside HANDOFF_PX. So the swap applies only when no CATCH has a trail of its own. With the swap alone the two runs read unread again, "against its catching direction": the final stretch's mean was pulled toward the pad's blob (heading 4, 176-178 deg). Restricting the stretch to pixels outside the pad's and CATCH's cells (HANDOFF_PX) and the drop columns gives -150 and -148 deg, direction 5, as each rail catches.
- **What changed:** `traxgen/trail.py` (`read` takes `drops`; the joined-trail rule), `tests/test_trail.py` (a synthetic joined trail that misses reads a miss; the four s55-t64 runs read finished).
- **Evidence:** before: c1 `AE9JFGXT6M` unread, "1 trails end in a drop piece and no trail leaves its CATCH"; c3 `FJ3Q3YSONC` the same. After: both `finished`, "1 of 1 trails end in a goal" (18.1 px and 17.5 px, heading 5). c2, c4 unchanged (finished). `tests/test_trail.py` 42 passed with the data on disk: s54-t7's table, s55-t40's level table `{(True,True):8,(True,None):12,(False,None):3}` (the three flat-rail bounces never finished) and s55-t53's four finished all unchanged. Suite and `task_check` lines below.
- **Decisions made inside the task:** the swap needs "no CATCH trail of its own" because a raised pad's trail can start 48 px from its point (s55-t37), so pad-cell distance alone cannot tell a pad's start from a CATCH trail's end. No constant was added: HANDOFF_PX and the drop column come from the screen map.
- **For the record:** `plan.md`: s55-t64's two unread spiral runs were a pad beside its CATCH, whose two trails join into one; read since s55-t70, both finished by trail. The level reader now reads 4 of 4 of s55-t64's runs.
- **Friction:** none.
- **Next:** a live spiral/level deliver run with the pad beside the CATCH, to see the rule on runs it was not built from (it was built on 2).
