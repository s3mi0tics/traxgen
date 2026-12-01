# s55-t29 — the checker: a drop, spiral or funnel on a level, into a catch below

**Status:** OPEN

**In one paragraph:** _written at close_

## Open (written before the work)

- **Goal:** `check_course` models exactly what s55-t26 and t28 measured, by burst and frames. Only the measured cases are allowed:
  - **Levels and pillars:** a transparent level (LARGE_LAYER) on pillars; pillars are structure only.
  - **Level pieces into a catch:** a DROP (in by 2), a SPIRAL (in by 2 or 5) or a THREE_ENTRANCE_FUNNEL (in by 0, 2 or 4) on it drops the marble into a CATCH 6 small stackers below in the same cell.
  - **The CATCH:** takes the marble from above, or from a piece 6 higher beside it by its side 5 or 3, and lets it out only by side 2.
  - **Rails onto a level piece:** must fall at least 1. A flat one bounces the marble back, a connection that dead-ends (s55-t28).

  Anything else with these pieces stays UNMEASURED: another gap, nothing below, other layer kinds, a catch entered another way.
- **Scope:** `traxgen/track_graph.py`, `tests/test_track_graph.py`.
- **Budget:** 75 minutes, with no renders.
- **Done check:**
  1. *Step:* tiles keyed by cell and height; the drop and catch rules; the level allowance; the rail-fall rule.
  2. *True after:*
     - every s55-t26 and t28 course reads as the burst said: VALID where it finished, INVALID where it did not, the cannon courses UNMEASURED (no rule);
     - every earlier live record still reads as it did;
     - the full suite is green.
  3. *Miss cases:*
     - The flat rail-fed courses read VALID.
     - A level course with a gap other than 6 reads anything but UNMEASURED.
  4. *Reads:* `height_pieces`' rebuilt courses and their burst verdicts (s55-t26, t28 reports).
  5. *Check:* a parametrised test over all 17 height-piece courses against their live verdicts.
- **Outcomes declared before any live run:** none, because there is no live run.
