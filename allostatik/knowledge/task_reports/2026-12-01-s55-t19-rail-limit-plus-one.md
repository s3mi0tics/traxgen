# s55-t19 — a rail one past its limit (#40), and the rail board's test under RAIL_DROP_LIMIT

**Status:** DONE

**In one paragraph:** #40 is answered. **A rail one past its limit is not drawn either** ((2,6), (3,8), (4,9): no rail on screen). With no launch pad connected, the play button reads inactive. So the limits are exactly the rail specs' 5, 7 and 8, and `track_graph.RAIL_MAX_DROP` was right. RAIL_DROP_LIMIT's WARNING at limit+1 should become an ERROR. The 6 app-saved corpus rails at limit+1 are then rails the app saved and does not draw, or heights this repo misreads (#39). `test_rail_board` now expects RAIL_DROP_LIMIT only where a rail is past its limit, and the full suite is green.

## Open (written before the work)

- **Goal:** two parts.
  - `tests/test_rail_board.py` expects RAIL_DROP_LIMIT ERRORs on the negatives board and no ERROR anywhere else. Since s55-t18 it fails.
  - Answer #40: a new board, `plus_one`, with (2,6), (3,8) and (4,9), each one past its limit, played once.
- **Scope:** `scripts/rail_board.py`, `tests/test_rail_board.py`.
- **Budget:** one probe boot.
- **Outcomes declared before any live run:** no prediction for any of the three. The rail specs say they are over, and 6 app-saved courses hold such rails.
- **Done check:**
  1. *Step:* the test fix, the board, the run, then `--judge`.
  2. *True after:*
     - The full suite is green.
     - Each plus_one test is either drawn and finished, drawn and not finished, or not drawn (no trail), with the frame looked at.
     - The existing four boards keep their bytes and codes.
  3. *Miss cases:* a no-trail test counted as "not drawn" without looking at the frame.
  4. *Reads:* frames and the manifest.
  5. *Check:* `rail_board --judge`, plus a cropped last frame for any no-trail test.

## Close

- **What happened:**
  - Added the `plus_one` board, `YHWJHU98OG`, and played it in one boot on the first attempt. The load is the board itself (`screenshots/rail_board/plus_one_rendered.png`): three raised pads, three basins, and no rails.
  - The test now counts RAIL_DROP_LIMIT ERRORs and WARNINGs per board against each test's drop.
- **What changed:** `scripts/rail_board.py`, `tests/test_rail_board.py`.
- **Evidence:**
  - `task_check`: in scope. Full suite: 1513 passed, 0 failed.
  - The first four boards keep their sha256s and codes (diff against the manifest saved before).
  - `--judge`: placement inactive. L2d6, L3d8 and L4d9: no trail.
- **Decisions made inside the task:** none.
- **For the record:**
  - `decisions.md`, the rail rule: the limits are exact; limit+1 and limit+2 are both not drawn (s55-t11, t19).
  - #40 is answered.
  - #22: the play button reads inactive when no launch pad has a valid connection, not only when a piece is misplaced.
- **Friction:** none.
- **Next:** s55-t20, RAIL_DROP_LIMIT is an ERROR from limit+1.
