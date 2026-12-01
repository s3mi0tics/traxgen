# s55-t26 — the height pieces, live: drop, spiral, funnel, catch, cannon

**Status:** OPEN

**In one paragraph:** _written at close_

## Open (written before the work)

- **Goal:** the first live runs of the five pieces in Colby's set the checker has no rule for. There are 11 test courses from the s55 read-only height research:
  - DROP, SPIRAL and THREE_ENTRANCE_FUNNEL on a transparent level 6 small stackers up, over a CATCH in the same cell, fed from a launch pad beside them on the level or by a flat rail;
  - a CATCH fed from a raised curve beside it, by side 5 and by side 3;
  - a CANNON out by side 5, up a rail rising 6, and flat.

  Every route ends in a GOAL_BASIN at ground.
- **Scope:** `scripts/height_pieces.py`, `tests/test_height_pieces.py`.
- **Budget:** one probe boot, 11 codes.
- **Outcomes declared before any live run:**
  - `drop_side2_rail`, `spiral_side5_rail`, `three_entrance_funnel_side0_rail`: finished by trail.
  - `cannon_rail_up0_len2`: finished.
  - The level-adjacent tests (`*_adjacent`), both `catch_side*` and `cannon_rail_up6_len3`: no prediction. Nobody knows whether a level piece beside a pad counts as a connection, whether a 6-high fall overshoots a CATCH, or whether a cannon lifts a lone marble 6.
- **Done check:**
  1. *Step:* commit the builder (copied from the scratchpad prototype, with judge and upload added), build, validate against a padded set, upload, play in one boot, judge.
  2. *True after:* each test has a verdict, finished, not finished, or no trail, beside its declaration. A no-trail test is looked at in its frame before it is called anything.
  3. *Miss cases:*
     - A trail under the transparent level is unread and counted as a miss.
     - A load failure counted as no marble.
  4. *Reads:* frames, course files and the manifest.
  5. *Check:* `height_pieces --judge`, plus frames for the no-trail tests.
