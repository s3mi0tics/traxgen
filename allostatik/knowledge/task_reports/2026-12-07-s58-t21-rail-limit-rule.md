# s58-t21 — what the app's rail limit measures (#39)

**Status:** DONE

**In one paragraph:** The limit is most likely a length, not a height. A straight rail comes in three fixed lengths. The app draws one wherever the straight-line distance between its two ends matches one of those lengths. A rail's ends sit on the facing edges of their cells, so a rail whose cells are 2 apart spans 1 cell flat. With a cell 12 small stackers across, a short, medium and long rail are 12, 24 and 36 long, plus about 1. That one rule gives the measured limits of 5, 7 and 8 at each rail's own span. It also lets a medium rail hang between cells 2 apart when the drop is 21 or 22, and a long rail at 34 or 35, or at 27 or 28 over 3 cells. EC5F4HNDRB's two drawn rails drop 22 over 2 cells. The corpus' 14 far-past rails drop 21, 22, 34 (over 2 cells) and 27, 28 (over 3): every one sits on a drop the rule allows. Counting drops up to 40, the rule allows 6 of the 100 far-past (cells, drop) pairs, and the 14 rails fill 5 of those 6 and nothing else. The rule is right on all 24 rails with a live outcome; the validator's height rule is wrong on 2 (EC5F4HNDRB's). Three other candidates also fit every known rail, so I built two boards where they disagree: `5WJPCP7SHX` and `QUQF9P52HG`, uploaded, not played.

## Open (written before the work)
- **Goal:** Find a rule for which STRAIGHT rails the app draws that fits both facts: rails one or two past the validator's limit are not drawn (s55-t11, t19), and `EC5F4HNDRB`'s rails 5 and 14, 16 to 29 past, are (s58-t15); then build a board that tests it.
- **Scope:** `scripts/probe_rail_limit.py`, `tests/test_probe_rail_limit.py`.
- **Budget:** 90 minutes; uploads allowed (at most 6), no renders.
- **Done check:**
  1. *Step:* compare the drawn far-past rails with the not-drawn near-past rails (heights at each end, what each end sits on, horizontal length, layer kinds), state one or more candidate rules, and build a board whose rails the candidates disagree about.
  2. *True after:* each candidate rule is checked against every rail with a known live outcome, and the board's manifest says which rails each candidate predicts drawn.
  3. *Miss cases:* a rule fitted to EC5F4HNDRB alone; a board on which every candidate predicts the same; rails past the limit built from pieces Colby's set lacks without saying so.
  4. *Reads:* `scripts/probe_corpus_rails.py` (the 14 flagged rails, s57-t9), `screenshots/corpus_rails/pairs.json`, s55-t11, t19, t71, t72 and s58-t15's reports, `traxgen/validator.py`'s RAIL_DROP_LIMIT and `traxgen/heights.py`.
  5. *Check:* the tests rebuild the board to its sha256, and the report's table lists every known rail with each candidate's prediction and the live outcome.
- **Outcomes declared before any live run:** none here; the live half is a later task.

## Close

- **What happened:**
  - **The premise under test** was that the limit is a height difference. The two facts compared: the near-past rails not drawn were launch pad to basin, 6 to 9 up, on traxgen-written v4 files. The far-past rails drawn were curve and cross ends, 7 to 30 up, in an app-saved v3 file. Both kinds are root tiles on baseplates, raised by their own stacker count, with ground ports (y 0.27). No towers, levels or pillars at any end.
  - **Five candidate rules**, each in `scripts/probe_rail_limit.py`:
    - *height*: the validator's rule. The ends differ by at most 5, 7 or 8 for cells 2, 3 or 4 apart.
    - *length*: the rule above. A cell is CELL = 12 small stackers across. A rail fits when its end-to-end distance is within [k × 12, k × 12 + 1.08] for k = 1, 2, 3.
    - *provenance*: the height rule binds only files traxgen writes. The app draws its own saves as saved.
    - *pieces*: the height rule binds only rails that touch a launch pad or a goal. All 14 corpus far-past rails join curves, crosses, cannons and junctions.
    - *gap*: fitted to the corpus alone. A rail is drawn within the limit, or 16 or more past it.
  - **Known rails:** 24 have a live outcome. 20 are on s55-t11's and s55-t19's rail boards, 2 are s55-t52's level repro and its control, and 2 are EC5F4HNDRB's (s58-t15). Every one is a ground-port rail between root tiles. The table is below.
  - **The fit:** the length rule's two numbers come from the 24 live rails. With COMPRESS at most STRETCH, they allow CELL from 11.97 to 13.37. Adding the 14 corpus far-past rails, which the app's editor placed, narrows it to 11.97 to 12.42. At CELL 12, STRETCH lies from 1.060 to below 1.108. Nothing undrawn sits just short of a rail length, so only the stated assumption bounds COMPRESS.
  - **The board:** 15 tests on two boards, a launch pad to a goal basin each, direction E. A trail from a pad means its rail was drawn, because with no rail the pad loads no marble (s55-t11).
    - `5WJPCP7SHX` (rail_limit1): controls (2, 5) and (2, 6). Then (2, 21), (2, 22), (3, 27), (3, 28), (2, 34), (2, 35), which length draws and height does not.
    - `QUQF9P52HG` (rail_limit2): (2, 23), (2, 28), (3, 31), (4, 24), which gap draws and length does not. (2, 20) and (3, 26) sit at length's lower edge: the fit cannot say, so they measure COMPRESS. Control (2, 4).
    - The pairs are (cells apart, drop). Every test's prediction under all five candidates is in `screenshots/rail_limit/boards.json`, written before any run.
  - **Rails with a live outcome**, from `uv run python -m scripts.probe_rail_limit`. Port length is in small stackers at CELL 12. Off is the distance from the nearest rail length.

    | Code, test | Rail | Cells | High end | Low end | Drop | Port length (nearest, off) | Live | height | length | provenance | pieces | gap |
    |---|---|---|---|---|---|---|---|---|---|---|---|---|
    | 5H4CGGT7HI L2d0 (s55-t11) | 0 | 2 | STARTER on baseplate, 0 | GOAL_BASIN on baseplate, 0 | 0 | 12.00 (short, +0.00) | **drawn** | drawn | drawn | drawn | drawn | drawn |
    | 5H4CGGT7HI L2d3 (s55-t11) | 1 | 2 | STARTER on baseplate, 3 | GOAL_BASIN on baseplate, 0 | 3 | 12.37 (short, +0.37) | **drawn** | drawn | drawn | drawn | drawn | drawn |
    | 5H4CGGT7HI L2d5 (s55-t11) | 2 | 2 | STARTER on baseplate, 5 | GOAL_BASIN on baseplate, 0 | 5 | 13.00 (short, +1.00) | **drawn** | drawn | drawn | drawn | drawn | drawn |
    | 5H4CGGT7HI L3d0 (s55-t11) | 3 | 3 | STARTER on baseplate, 0 | GOAL_BASIN on baseplate, 0 | 0 | 24.00 (medium, +0.00) | **drawn** | drawn | drawn | drawn | drawn | drawn |
    | 5H4CGGT7HI L3d4 (s55-t11) | 4 | 3 | STARTER on baseplate, 4 | GOAL_BASIN on baseplate, 0 | 4 | 24.33 (medium, +0.33) | **drawn** | drawn | drawn | drawn | drawn | drawn |
    | 5H4CGGT7HI L3d7 (s55-t11) | 5 | 3 | STARTER on baseplate, 7 | GOAL_BASIN on baseplate, 0 | 7 | 25.00 (medium, +1.00) | **drawn** | drawn | drawn | drawn | drawn | drawn |
    | L4WY6HNPG3 L4d0 (s55-t11) | 0 | 4 | STARTER on baseplate, 0 | GOAL_BASIN on baseplate, 0 | 0 | 36.00 (long, +0.00) | **drawn** | drawn | drawn | drawn | drawn | drawn |
    | L4WY6HNPG3 L4d5 (s55-t11) | 1 | 4 | STARTER on baseplate, 5 | GOAL_BASIN on baseplate, 0 | 5 | 36.35 (long, +0.35) | **drawn** | drawn | drawn | drawn | drawn | drawn |
    | L4WY6HNPG3 L4d8 (s55-t11) | 2 | 4 | STARTER on baseplate, 8 | GOAL_BASIN on baseplate, 0 | 8 | 36.88 (long, +0.88) | **drawn** | drawn | drawn | drawn | drawn | drawn |
    | YDKAQDKQ4J L2d2 dir 1 to 5 (s55-t11), five rails | 0-4 | 2 | STARTER on baseplate, 2 | GOAL_BASIN on baseplate, 0 | 2 | 12.17 (short, +0.17) | **drawn** | drawn | drawn | drawn | drawn | drawn |
    | IIXUX5QEWB L2d7 (s55-t11) | 0 | 2 | STARTER on baseplate, 7 | GOAL_BASIN on baseplate, 0 | 7 | 13.89 (short, +1.89) | **not** | not | not | not | not | not |
    | IIXUX5QEWB L3d9 (s55-t11) | 1 | 3 | STARTER on baseplate, 9 | GOAL_BASIN on baseplate, 0 | 9 | 25.63 (medium, +1.63) | **not** | not | not | not | not | not |
    | IIXUX5QEWB L2d-2 (s55-t11) | 2 | 2 | GOAL_BASIN on baseplate, 2 | STARTER on baseplate, 0 | 2 | 12.17 (short, +0.17) | **drawn** | drawn | drawn | drawn | drawn | drawn |
    | YHWJHU98OG L2d6 (s55-t19) | 0 | 2 | STARTER on baseplate, 6 | GOAL_BASIN on baseplate, 0 | 6 | 13.42 (short, +1.42) | **not** | not | not | not | not | not |
    | YHWJHU98OG L3d8 (s55-t19) | 1 | 3 | STARTER on baseplate, 8 | GOAL_BASIN on baseplate, 0 | 8 | 25.30 (medium, +1.30) | **not** | not | not | not | not | not |
    | YHWJHU98OG L4d9 (s55-t19) | 2 | 4 | STARTER on baseplate, 9 | GOAL_BASIN on baseplate, 0 | 9 | 37.11 (long, +1.11) | **not** | not | not | not | not | not |
    | 38OYU2XAEC (s55-t52) | 0 | 2 | STARTER on baseplate, 12 | GOAL_BASIN on level, 7 | 5 | 13.00 (short, +1.00) | **drawn** | drawn | drawn | drawn | drawn | drawn |
    | PZXTMLLHVZ (s55-t52) | 0 | 2 | STARTER on baseplate, 11 | GOAL_BASIN on level, 7 | 4 | 12.65 (short, +0.65) | **drawn** | drawn | drawn | drawn | drawn | drawn |
    | EC5F4HNDRB (s58-t15) | 5 | 2 | CURVE on baseplate, 30 | CROSS on baseplate, 8 | 22 | 25.06 (medium, +1.06) | **drawn** | **not** | drawn | drawn | drawn | drawn |
    | EC5F4HNDRB (s58-t15) | 14 | 2 | CURVE on baseplate, 29 | CURVE on baseplate, 7 | 22 | 25.06 (medium, +1.06) | **drawn** | **not** | drawn | drawn | drawn | drawn |

  - **The corpus' 14 far-past rails** (live outcome unknown except EC5F4HNDRB's two), at CELL 12:
    - (2, 21), three rails: medium, +0.19.
    - (2, 22), six rails: medium, +1.06.
    - (2, 34), one rail: long, +0.06.
    - (3, 27), one rail: long, +0.13.
    - (3, 28), three rails: long, +0.88.

    The pairs are (cells apart, drop). Every one fits a rail length within its tolerance. Over 15,793 corpus rails, height calls 14 not drawn, and the other four candidates call none.
  - **Where each candidate stands:**
    - *height*: wrong on EC5F4HNDRB's two rails.
    - *length*: right on every known rail. It also predicts the corpus' far-past drops exactly, and the gap below them (nothing 1 to 15 past).
    - *provenance*, *pieces* and *gap*: right on every known rail, but none says why far-past rails cluster at 21, 22, 27, 28 and 34.
- **What changed:** `scripts/probe_rail_limit.py` (new) and `tests/test_probe_rail_limit.py` (new, 16 tests). Also this report. Course files and the manifest are in `screenshots/rail_limit/` (gitignored).
- **Evidence:**
  - `s58-t21: in scope -- 3 files changed since open commit 6ccf652, all declared`
  - `tests/test_probe_rail_limit.py`: 16 passed. The two corpus tests are among them.
  - Full suite, 2 workers: `2077 passed in 291.20s`.
  - `ruff check` on both files passed.
  - Board sha256s, pinned by test:
    - rail_limit1 `17c293adcf5e…`, code `5WJPCP7SHX`.
    - rail_limit2 `1ffef1b0c98d…`, code `QUQF9P52HG`.
  - Two uploads of the six allowed. No renders.
- **Decisions made inside the task:**
  - Rail ends are read the validator's way. A test pins my heights to `validator_reads`.
  - CELL 12, STRETCH 1.08 and COMPRESS 0 are the stated point. Every known rail gets the same verdict anywhere in the fitted region.
  - COMPRESS is assumed at most STRETCH for the board's edge flags, and the manifest says so. Without the assumption, CELL is open above 11.97.
  - The board reuses `scripts.rail_board`'s pack and build, so its tests differ from the s55 boards only in drop. That leaves pieces, file version and layout as they were in s55.
  - `pieces` and `provenance` predict the same as `height` on this board. If length's rails are drawn here, all three are refuted at once, because they predict not drawn on a traxgen-written launch-pad board. If they are not drawn, separating pieces from provenance is a next board.
  - Each board carries a control every candidate draws, (2, 5) and (2, 4), so a board where nothing loads is a failed load, not a reading.
  - The boards hold 8 and 7 launch pads and basins, with up to 35 small stackers under a pad, more than Colby's set: they are app-only, like s55's rail boards. Each test alone fits his set (a pad, a basin, one rail, at most 49 small stackers of height from his 20 + 9). A test pins that.
- **For the record:**
  - `plan.md` #39: the far-past rails fit a length rule. A rail is drawn where its end-to-end distance fits a short, medium or long rail: cells 12 small stackers apart, each rail about 1 longer than its flat span. It explains the 5/7/8 limits and all 14 corpus far-past rails (drops 21, 22, 34 over 2 cells, 27, 28 over 3), and it is right on all 24 live rails. Not yet live-tested on a board it was not fitted to: boards `5WJPCP7SHX` and `QUQF9P52HG` (s58-t21).
  - Proposed validator change, not made: RAIL_DROP_LIMIT becomes a length check. With CELL 12, compute the port distance as hypot((cells - 1) × 12, drop) and accept it when it is within [k × 12, k × 12 + 1.08] for k = 1, 2, 3. The error says which rail length it would need. Hold it until the boards are played.
  - Second consequence, for D111: a rail's kind is not set by how far apart its cells are. EC5F4HNDRB's rails 5 and 14 are medium rails over 2 cells. The validator's `_STRAIGHT_DISTANCE_TO_LENGTH` counts them as short, so a straight-rail budget check miscounts the 14 steep corpus rails. The fix rides with the one above.
  - The checker (`track_graph.RAIL_MAX_DROP`) should keep the height rule for now. Whether a marble rides a 60-degree rail into a goal is unmeasured; the boards' trails will say.
  - `observations.md` candidate: attack the premise paid. Three tasks (s55-t39, t71, s57-t9) read #39 as a height problem and looked for a height reading. The answer was a different quantity. The clue was in s55-t71's own numbers: the far-past rails cluster at a few exact drops.
- **Friction:** none. The worktree guard refused nothing; every command ran on its own.
- **Next:** a live task plays `5WJPCP7SHX` and `QUQF9P52HG` with `uv run python -m scripts.probe_finish_frames --link 5WJPCP7SHX QUQF9P52HG`, then reads them with `uv run python -m scripts.probe_rail_limit --judge`, and looks at the before-play frame for any pad with no trail. The tall pads (21 to 35 up) may hide other pads' trails, so check the frames before reading "no trail" as not drawn. If length's tests are drawn and gap's are not, the validator change above follows.
