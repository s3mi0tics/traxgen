# s55-t26 — the height pieces, live: drop, spiral, funnel, catch, cannon

**Status:** DONE

**In one paragraph:** the five height pieces' first live runs, 11 courses in one boot, all loaded with placement active (one after a refused first attempt). **The trail reader cannot be trusted on these courses.** The marble's path after a DROP, SPIRAL or funnel runs under the transparent level, and a CATCH curls the trail. `trail_layout` refuses a CATCH for exactly that reason, and this task's judge called `read` directly, skipping that guard. So the reading that counts here is **the burst**, where trail and burst disagree:

- **Finished, burst and trail agreeing:** a CATCH fed by a curve 6 higher by its side 5 (33 sparkles); a CANNON out by side 5 along a flat rail (30) and **up a rail rising 6 over 3 cells** (36), so the cannon lifts a lone marble.
- **Finished by burst, trail unreadable:** DROP, SPIRAL and the funnel (sides 2 and 4) fed by a launch pad beside them on the level (11, 9, 29 and 32 sparkles); a CATCH entered by side 3 (29).
- **Not finished by burst, 0 sparkles each, the trail's 'finished' false:** the same three level pieces fed by a flat 2-cell rail. The frame shows the rail ending beside the basin; why the marble stops there is open (#41).

No checker rule is written from this. Every reading is one run, and the rail-fed failure is not understood.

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

## Close

- **What happened:** the read-only height research's prototype went into `scripts/height_pieces.py` with `--upload` and `--judge`. All 11 were uploaded and played in one `probe_finish_frames --link` boot. NNWMTSWNJV's first attempt was refused (build tutorial, #21); its second worked.
- **What changed:** `scripts/height_pieces.py`, `tests/test_height_pieces.py`.
- **Evidence:**
  - `task_check`: in scope. `tests/test_height_pieces.py`: 19 passed.
  - Per test: the trail judge (distance), then the burst (sparkles), then the declaration:

    | test | trail | burst | declared |
    |---|---|---|---|
    | drop_side2_adjacent | finished (28.6) | finished (11) | any |
    | drop_side2_rail | finished (30.2), false | not_finished (0) | finished: **NO** |
    | spiral_side2_adjacent | finished (29.1) | finished (9) | any |
    | spiral_side5_rail | finished (28.2), false | not_finished (0) | finished: **NO** |
    | funnel_side2_adjacent | finished (8.5) | finished (29) | any |
    | funnel_side4_adjacent | finished (8.5) | finished (32) | any |
    | funnel_side0_rail | finished (32.4), false | not_finished (0) | finished: **NO** |
    | catch_side5 | finished (33.4) | finished (33) | any |
    | catch_side3 | not finished (56.6), misread | finished (29) | any |
    | cannon_up6_len3 | finished (30.7) | finished (36) | any |
    | cannon_up0_len2 | finished (33.0) | finished (30) | finished: yes |

  - Frames: `screenshots/height_pieces/drop_rail_pair.png`, `drop_adjacent_pair.png`, `catch_side3_pair.png`.
- **Declared outcomes:** 3 of 4 failed. The three rail-fed level tests did not finish. The cannon matched.
- **Decisions made inside the task:** no checker rule from single runs with an unreadable trail.
- **For the record:**
  - `plan.md`, new #41: why does a flat rail from a raised launch pad into a DROP, SPIRAL or funnel on a transparent level not finish, when the same piece fed from a pad beside it on the level does? *Cheap test:* the same rail-fed course with the rail's level end one cell nearer the level's centre, plus a frame taken mid-run.
  - The CANNON lifts a single marble up a rail rising 6 over 3 cells. That is the first energy-adding edge measured, and the checker has none (`RAIL_MAX_DROP` is downhill only).
  - `observations.md`: a judge that bypasses the layout guard reproduced the exact failure the guard exists for. Judges call `trail_layout`, never `read` on a course it refuses.
  - The trail reader needs a rule for transparent levels before any course with one is judged by trail.
- **Friction:** I built my own judge for convenience and lost the guard. #36's rule (s54-t7) and the D117 caveats exist for this reason.
- **Next:** the session close is near: it is 02:15 and the deadline is 08:00. Use what's left on #41 and the cannon only if the close can still run in full.
