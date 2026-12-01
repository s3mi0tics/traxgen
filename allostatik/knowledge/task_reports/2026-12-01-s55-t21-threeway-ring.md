# s55-t21 — the THREEWAY's tracks on a goal-less ring board; and #39's first look

**Status:** OPEN

**In one paragraph:** _written at close_

## Open (written before the work)

- **Goal:** measure the THREEWAY, the last passive piece in Colby's set with no rule. The corpus pairing is contradictory (s52-t13). The goal-less ring board (D098, D100) has one ring per rotation, so the marble enters each piece side once. A new reader, `scripts/read_ring_exits.py`, reads each ring's exit side from the trail through the fixed screen map. In the same boot, load `2JCPSXVBWQ` (#39), a corpus course whose short rail RAIL_DROP_LIMIT flags, and look at that rail.
- **Scope:** `scripts/read_ring_exits.py`, `tests/test_read_ring_exits.py`. Boards and frames go to gitignored `screenshots/`.
- **Budget:** one probe boot, two codes.
- **Done check:**
  1. *Step:* build and upload the board (`scripts.ring_board THREEWAY --no-goals`), play it with 2JCPSXVBWQ, then read the exits.
  2. *True after:* each of the six rings has an exit, "no marble", or "held". The reader reproduces the CURVE ring board's known exits (s46-t3, frames on disk) before it is trusted on THREEWAY.
  3. *Miss cases:*
     - A reader never checked against a known piece.
     - A ring whose trail spills into a neighbour.
  4. *Reads:* CURVE ring frames (`TKLKNFJGT3` or the goal-less curve board), the THREEWAY frames, `2JCPSXVBWQ`'s rendered frame.
  5. *Check:* the reader's CURVE output equals `CURVE_TRACKS` for the entered sides, then the THREEWAY table.
- **Outcomes declared before any live run:** none for THREEWAY. The corpus saw rail ends on sides 1, 2, 3 and 5. For 2JCPSXVBWQ: none.
