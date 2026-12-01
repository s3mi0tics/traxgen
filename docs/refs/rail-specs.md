# Rail specifications — Core Starter-Set (22410)

Source priority: **physical manual + physical test > Ravensburger website > GraviTrax Fandom wiki**.

The Fandom wiki lists long rails as max 3.5 full-tiles Δheight; the
starter-set manual and physical testing both show 4 full-tiles. The
manual wins.

Heights below are in small-stacker units. Conversions:

- 1 full stacker = 2 small-stacker units
- 1 half stacker = 1 small-stacker unit

## Starter-Set rails (all `RailKind.STRAIGHT`)

| Name   | Count | Cells spanned (empty between ends) | Cell distance in the format | Max Δheight (small-stacker units) | Max Δheight (human) |
|--------|-------|------------------------------------|-----------------------------|-----------------------------------|---------------------|
| Short  | 9     | 1                                  | 2                           | 5                                 | 2 full + 1 half     |
| Medium | 6     | 2                                  | 3                           | 7                                 | 3 full + 1 half     |
| Long   | 3     | 3                                  | 4                           | 8                                 | 4 full              |

**Corrected 2026-11-24 (s52-t11).** This column used to read "Max hex distance
1 / 2 / 3", and the validator took that as the hex distance between the two end
cells. The format's distance is one more: across 640 app-saved corpus courses no
STRAIGHT rail joins adjacent cells (distance 1), and 2,522 join cells 4 apart. A
short rail crosses one empty cell, so its ends are 2 apart. Walls follow the
same count: all 1,161 corpus walls have towers 2, 3 or 4 cells apart.

## Notes

- All starter rails share `RailKind.STRAIGHT` (value 0). Rail length is
  inferred from the world hex distance between the end cells (2 / 3 / 4),
  not stored on the rail itself.
- Δheight is the absolute difference between the two endpoints, not a
  signed value. **Corrected 2026-12-01 (s55):** "rails work up or down" is
  true of *placement* only. The app draws a rising rail, but the marble
  does not climb it (see *Measured in the app* below). Only a cannon's
  rail has been seen to lift a marble.
- "Max" is the manufacturer-documented maximum. The validator treats
  exceeding it as an ERROR (`RAIL_DROP_LIMIT`, s55-t18, t20), because the
  app does not draw the rail.

## Measured in the app (s55, 2026-11-30 to 12-01)

Locked as D123 in `allostatik/decisions.md`; the cannon's climb is D126.

Live runs on the Android emulator. Each claim names the task report under
`allostatik/knowledge/task_reports/` that holds its evidence. Heights are in
small stackers. Every rail end here sits at a piece's ground port
(y = 0.27 in the file, s55-t10).

**The limits are exact.**

- 14 of 14 rails within the limits carried the marble from a launch pad
  into a goal basin. That covered lengths 2, 3 and 4, drops from 0 up to
  each limit (5, 7, 8), and all six directions (s55-t11).
- One past the limit, (2,6), (3,8) and (4,9): the app draws no rail
  (s55-t19).
- Two past the limit, (2,7) and (3,9): the app draws no rail (s55-t11).
- With no rail drawn, the launch pad has no connection and loads no
  marble. On a board where no pad is connected, the play button reads
  inactive (s55-t19). On a board where other pads are connected, it stays
  white (s55-t11).

**A rising rail is placement, not a path.** A rail rising 2 toward the goal
is drawn and loads a marble, and the marble does not finish. Its trail ended
64.6 px from the basin (s55-t11).

**What a rail can end at.**

| Rail into | Result | Report |
|---|---|---|
| GOAL_BASIN | carries | s55-t10, t11 |
| CURVE | carries | s55-t10 |
| CROSS | carries | s55-t15 |
| SWITCH_LEFT | carries | s55-t15 |
| SWITCH_RIGHT | carries | s55-t15 |
| GOAL_RAIL | **not drawn**; the pad loads no marble | s55-t15 |

Rails also carried *out of* a CURVE: down 4 from a raised curve, and flat
between two ground pieces (s55-t15). A flat rail over 2 cells carried the
marble (s55-t10, t11).

**Onto a piece on a transparent level, a rail must fall at least 1.** A flat
rail from a pad at the level's nominal height (`layer_height` / 0.36 = 6)
into a DROP, SPIRAL or funnel bounced the marble back: 0 sparkles, 3 of 3
(s55-t26). The same rails falling 1 or 2 finished, 6 of 6 by burst (s55-t28).
So a piece on a level stands a little above `layer_height` / 0.36. The exact
offset is not measured. See `height-pieces.md`.

**A cannon's rail can climb.** A rail out of a CANNON's side 5 lifted a lone
marble 6 over 3 cells, trail and burst agreeing (s55-t26). Generated
climbing courses finished 4 of 4 by trail (s55-t33). No other climb out of a
cannon has been played, and no rail *into* a cannon.

**Still open.**

- 8 app-saved corpus courses hold rails past these limits (s55-t18, t20).
  Either the app saved rails it does not draw, or this repo misreads some
  heights. One such course, `2JCPSXVBWQ`, loads and plays, but its flagged
  rail could not be singled out on screen (s55-t21). Open question #39,
  worked in s55-t39.
- Every claim above rests on one run per case. Rails ending above a piece's
  ground port, rails on pillars or balconies, and other rail kinds are not
  measured.

## Non-starter rails (not yet cataloged)

- Bernoulli (left/right): span 1, Δheight 3-4 full
- Short Bernoulli: span 1, Δheight 2.5-3.5 full
- Slow, Fast (spans 4): specs TBD when we expand past starter

Add rows here when those rails enter scope.
