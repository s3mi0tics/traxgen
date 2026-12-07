# s57-t14 — join trails faded under a level, then re-score both maps

**Status:** OPEN

**In one paragraph:** _written at close_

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

_written at close_
