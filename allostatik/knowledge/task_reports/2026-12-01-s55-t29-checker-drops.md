# s55-t29 — the checker: a drop, spiral or funnel on a level, into a catch below

**Status:** DONE

**In one paragraph:** the checker now knows the height pieces, as far as s55-t26 and t28 measured:

- **Levels and pillars:** a transparent level (LARGE_LAYER), with the pillars that hold it up.
- **Into the catch:** a DROP (in by 2), SPIRAL (2, 5) or funnel (0, 2, 4) on it drops the marble into a CATCH exactly 6 below in the same cell.
- **The CATCH:** takes a marble from above or from a piece 6 higher beside it by side 5 or 3, and lets it out by side 2.
- **Rails onto a level piece:** must fall at least 1. Flat, the marble loads and bounces back.

All 17 height-piece courses read as the app played them: 12 VALID, 3 INVALID 'must fall', 2 UNMEASURED (CANNON, no rule). Two structural changes made that possible. A piece on a level touches only level pieces, a baseplate piece only baseplate pieces. Pieces side by side at different heights are now judged where a route crosses that edge, not anywhere on the board, and still read UNMEASURED there. The full suite is green: 1580.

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

## Close

- **What changed:**
  - `traxgen/track_graph.py`:
    - `DROP_ENTRANCES`, `DROP_GAP`, `DOWN`, the CATCH constants, `LEVEL_KINDS`;
    - `drop_rule`, `catch_rule`;
    - `below`, `_beside`, `_height`, `_unmeasured_step`;
    - `_across` now returns the piece behind the doorway;
    - `_unmodelled` allows a level and its pillars.
  - `tests/test_track_graph.py`: 22 new tests. The unruled stand-in is VOLCANO, since SPIRAL now has a rule.
- **Evidence:**
  - `task_check`: in scope. `tests/test_track_graph.py`: 128 passed. Full suite: 1580 passed, 314 s.
  - Mutations:
    - `DROP_GAP` 5: 17 fail;
    - fall allowed at 0: 3 fail.
- **Decisions made inside the task:**
  - Only the measured gap (6) and sides; everything else is UNMEASURED.
  - A step to a different height is UNMEASURED at the doorway rather than refused for the whole board, because a raised launch pad beside a catch with no port facing it is no step at all.
  - A CATCH entered by another side from a piece 6 higher reads UNMEASURED, not INVALID.
- **For the record:**
  - `decisions.md`, new: the drop/catch rule as above, one run per entrance, by burst and frames.
  - `plan.md`: the search does not place levels yet. That needs a level builder in the library (the prototype's lives in `scripts/height_pieces.py`).
  - The CANNON (lifts a lone marble up 6; s55-t26) is the one piece left in Colby's set without a rule.
- **Friction:** a test stand-in for "a piece with no rule" had to move twice tonight, from THREEWAY to SPIRAL to VOLCANO. Pick a piece outside every set.
- **Next:** the session close.
