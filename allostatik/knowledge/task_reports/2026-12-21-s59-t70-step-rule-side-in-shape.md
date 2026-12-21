# s59-t70 — the narrowed step rule counts the lower piece's side as part of a played shape (after s59-t69's plays; on a branch for Colby's call)

**Status:** open

## Open (written before the work)

- **Goal:** s59-t69 played one board for each open side below a raised pad that no play had held: 30 of the one-rail search's 32 shapes now rest on plays, and GOAL_BASIN with its side 2 to the pad (280 courses) has none. On branch s59-t70, cut from s59-t67, make which of the lower piece's own sides faces the pad part of the played shape, so that side reads UNMEASURED, add the 18 new plays to the tests and the played table, and bring the note's counts up to date. It merges only on Colby's yes.
- **Scope:** `traxgen/track_graph.py`, `tests/test_track_graph.py`, `scripts/plan_unknowns.py`, `tests/test_plan_unknowns.py`, `tests/test_probe_step_sample.py`, `allostatik/knowledge/docs/s60-unknowns.md`
- **Budget:** 90 minutes; saved frames and course bytes only; no emulator, no uploads; one niced process at a time
- **Done check:**
  1. *Step:* the open-side shape the rule reads becomes (lower piece kind, its own side facing the pad, fall) for exactly the 30 played shapes; every other open side below a pad reads UNMEASURED; the 18 side-board courses join the tests from their uploaded bytes; the note says what was played and gives Colby one choice with the counts
  2. *True after:* over the one-rail search: against s59-t67, exactly the GOAL_BASIN side 2 courses change, VALID to UNMEASURED (280 expected; say the measured number), and nothing else; against main, the rest of the 14,868 turn INVALID to VALID; each of the 18 side-board courses and the 12 sample courses reads VALID from its uploaded bytes; a made-up course with an unplayed side of a played kind reads UNMEASURED; the played set in the code is derived from, or held by a test to, the played records
  3. *Miss cases:* a side counted in board directions and not as the piece's own face, so a turned piece changes shape; the played set typed from the brief and held to nothing; a count taken from s59-t69's report and not re-run; a one-rail verdict other than the 280 changed and not named; the note still saying 5,564 or 'which side is not part of the shape'
  4. *Reads:* branch s59-t67's code and note; scripts/probe_step_sides.py on main for the shape key and the 18 picks; screenshots/step_sides/manifest.json and screenshots/step_sample/manifest.json with their course files; the night records 20261221-030840 and 20261221-014707; s59-t69's and s59-t67's reports
  5. *Check:* a count line for the one-rail search against s59-t67 and against main; plan_unknowns --played and --shapes printing the 18 new plays; the wrong rule 'side ignored' failing a named test; task_check says in scope
- **Outcomes declared before any live run:** none, because there is no live run
