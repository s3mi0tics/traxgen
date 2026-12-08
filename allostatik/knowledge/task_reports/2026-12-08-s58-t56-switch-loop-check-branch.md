# s58-t56 — a route back into a switch by its first side (branch only)

**Status:** DONE (branch `s58-t56`, unmerged, waiting for Colby)

**In one paragraph:** `check_course` called a route INVALID "loop" when it came back into a switch by the side it first took. But the lever has flipped by then, so the marble does not have to go round the same way. D104 already says a route that comes back into a switch reads UNMEASURED; the loop check simply answered first. The same mistake also fired one step earlier: when the circle closes at a piece before the switch, the loop check sees the repeat there and never reaches the switch. The fix: when a doorway repeats, look at the circle since its first crossing. If the circle passes a switch, the answer is D104's UNMEASURED, at the switch's doorway. If not, it is still a loop. No search route and no labelled run changes verdict: the old checker called none of them a loop, so the new branch never fires on them.

## Open (written before the work)
- **Goal:** s58-t48 found `check_course` checks for a loop before its switch rule, so a route that comes back into a switch by the side it first entered reads INVALID although the lever has flipped. Fix it on a branch for Colby (the track rules are his gate, D134).
- **Scope:** `traxgen/track_graph.py`, `tests/test_track_graph.py`.
- **Budget:** 60 minutes, no renders.
- **Done check:**
  1. *Step:* make the loop check aware of lever state for switches (or defer to the switch guard), with a test built from s58-t48's documenting case.
  2. *True after:* the documented case no longer reads INVALID for the wrong reason; every search route and labelled run keeps its verdict.
  3. *Miss cases:* a real loop now passing; verdicts changed elsewhere without a count; the branch merged.
  4. *Reads:* s58-t48's report and its test, `scripts/audit_checker_corpus.py --generated`.
  5. *Check:* the tests pin the case, and the report states how many search routes and labelled runs change (expected none).
- **Outcomes declared before any live run:** none, because there is no live run.

## Close

- **What happened:**
  - **Reproduced first.** s58-t48's case, rebuilt in `tests/test_track_graph.py`: a pad feeds a merging test piece on a SWITCH_LEFT's side 2. Out by 4, round to the merge, in by 2 again. The old code said `INVALID, loop: a route comes back to this doorway`, at the switch.
  - **The same bug one step earlier.** Put the merge two pieces before the switch and the first doorway crossed twice is the one into the piece before the switch. The old code said INVALID "loop" there, at `(-4, 2)` side 0, and never reached the switch. Checking only the switch's own doorway would have left this case wrong.
  - **The fix.** `_Walk.on_route` keeps the route in order (a dict, not a set). When a doorway repeats, the walk looks at the circle from that doorway's first crossing to now. A switch on the circle means the marble comes back to it with its lever flipped, so the answer is UNMEASURED, with the switch guard's own wording, at the switch's doorway. No switch on the circle: still INVALID "loop".
  - **Verdict changes, old code against new: none.**
    - Search, at deliver's widest default depth (3 middle pieces, one rail, levels, the standard square, as s58-t16 read it): 4,654,469 courses. All 2,127,871 that hold a switch went through both checkers, plus every 100th of the rest (25,208). Both: 2,117,813 VALID, 130 INVALID, 35,136 UNMEASURED. 0 changed in status, reason or doorway.
    - Labelled runs (`score_trail_maps.labelled_runs()`): 196 courses. Both: 173 VALID, 5 INVALID, 18 UNMEASURED. 0 changed.
    - Why none: the old checker said "loop" for none of these courses, and the fix changes only "loop" answers. The search never builds a route that circles back.
- **What changed:**
  - `traxgen/track_graph.py`: the loop check looks for a switch on the circle first; `on_route` is ordered; one `_second_visit` message shared by both switch guards; the module docstring says a circle through a switch is not a loop.
  - `tests/test_track_graph.py`: three tests and a `conveyor` test piece. s58-t48's case reads UNMEASURED at the switch. The circle closing before the switch reads UNMEASURED at the switch. Control: a marble that passes a switch and then circles a ring that never comes back to it is still INVALID "loop".
- **Evidence:**
  - Before the fix: the two new switch tests failed (`INVALID ... 'loop: a route comes back to this doorway'`, the second at `Doorway(cell=HexVector(y=-4, x=2), side=0)`); the control passed.
  - After: `uv run pytest tests/test_track_graph.py -n 0 -q`: 140 passed in 6.60 s.
  - `uv run python -m scripts.affected_tests --base ee32289 --run`: 1806 passed in 176.10 s.
  - Mutants, each killed: scanning the whole route instead of the circle (the control fails: UNMEASURED); naming the repeated doorway instead of the switch's (the before-the-switch test fails on `at`). The old code itself is the third: two tests fail.
  - The comparison (scratch script, ee32289's `track_graph.py` loaded beside the branch's), last lines: `search courses: 4654469`, `search with a switch, both checked: 2127871`, `search without a switch, sampled, both checked: 25208`, `labelled courses: 196`, `search 1051 s`, `0 changed`.
  - A first run of it listed 515 "changes". Every one had the same status and reason on both sides. The cause was the script: the two modules' `Doorway` classes never compare equal. Compared by value, the rerun found 0.
  - ruff: all checks passed on both files.
  - `task_check`: `s58-t56: in scope -- 3 files changed since open commit ee32289, all declared`
- **Decisions made inside the task:**
  - **UNMEASURED, not VALID.** D104 is locked and already says a route that comes back into a switch it passed reads UNMEASURED. The code meant that and the check order broke it. VALID would amend D104, which is Colby's gate. It would also need the walk's memory of finished doorways to know the lever's position, which is what s58-t48's prototype does. Since that prototype hands every UNMEASURED from `check_course` to its own search and keeps every decided answer, this fix is what lets the prototype decide the case at all.
  - **Any circle through a switch, not just a return by the same side.** The repeat can show at a piece before the switch (the second test). The rule is the circle's, wherever it closes.
  - **The verdict points at the switch's doorway**, where the route comes back, like the existing switch guard. The repeat doorway can be a piece before it.
  - **Comparison method.** No `--generated` flag on this base (it is on the unmerged `s58-t16` branch), so a scratch script loaded ee32289's `track_graph.py` beside the branch's. Every search course with a switch and every labelled run went through both. A course with no switch cannot change: the new branch only fires when a switch is on the circle. A sample of the switchless search courses went through both as a check on that.
- **For the record:**
  - **Proposal for Colby, yes or no:** merge `s58-t56`, so a circle through a switch reads UNMEASURED, as D104 says, instead of INVALID "loop". It changes no search route's or labelled run's verdict (0 of 2,153,079 checked, 0 of 196).
  - `plan.md` #27: the loop check no longer answers before D104's switch guard; branch `s58-t56`, unmerged.
  - If both `s58-t48` and `s58-t56` merge: s58-t48's test `test_a_route_back_in_by_the_same_side_follows_the_flipped_lever` asserts the old reason (`"loop: ..."`). Change that line to `is_switch_guard(check_course(...))`. Then `check_switches` decides that course VALID through its search, with no direct call to `search` needed.
- **Friction:** the comparison took about 18 minutes a run, and the first run had to be redone because of the class-equality mistake above. The labelled set grew from 189 to 196 between the two runs, as tonight's live runs landed. The worktree's `.venv` was built on the first `uv run` (gitignored).
- **Next:** Colby's yes or no. Nothing else waits on it: no generated course meets this case today.
