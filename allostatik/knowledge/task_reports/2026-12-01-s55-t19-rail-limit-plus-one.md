# s55-t19 — a rail one past its limit (#40), and the rail board's test under RAIL_DROP_LIMIT

**Status:** OPEN

**In one paragraph:** _written at close_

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
