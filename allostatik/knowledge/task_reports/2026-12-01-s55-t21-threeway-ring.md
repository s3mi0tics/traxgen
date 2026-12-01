# s55-t21 — the THREEWAY's tracks on a goal-less ring board; and #39's first look

**Status:** DONE

**In one paragraph:** **THREEWAY measured.** In its own frame, a marble entering by side 1, 2 or 3 leaves by side 5. Entering by 5, it leaves by 2. Sides 0 and 4 take no marble. It merges three ways in into one way out, and 2 to 5 is a straight track both ways. That matches the corpus' rail sides (1, 2, 3, 5, never 0 or 4; s52-t13). The new reader `scripts/read_ring_exits.py` reads the measured CURVE and CROSS boards exactly (12 of 12) before reading THREEWAY. #39 stays open: `2JCPSXVBWQ` loads and plays, its placement active, but the flagged rail can't be singled out on a six-plate board with transparent levels. Its far end is on a raised level (retainer 1003), so the layer's height semantics are the likely cause.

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

## Close

- **What happened:**
  - Built and uploaded `scripts.ring_board THREEWAY --no-goals`, code `MAUP8GIGME`. Played it with `2JCPSXVBWQ` in one boot, both on the first attempt.
  - The reader: each ring's exit is the side with the most new trail pixels 35-110 px from the piece, the pad's side excluded. No trail around the piece means no marble.
  - Two earlier versions were wrong on the known boards: the entry side (5+3 instead of 5), and pad-based "no marble" (the pad's raised top hides the trail). Both were caught by the CURVE and CROSS check.
- **What changed:** `scripts/read_ring_exits.py`, `tests/test_read_ring_exits.py`.
- **Evidence:**
  - `task_check`: in scope. `tests/test_read_ring_exits.py`: 3 passed (CURVE and CROSS read as their tracks).
  - THREEWAY, by entry piece side: 5 to 2; 4 no marble; 3 to 5; 2 to 5; 1 to 5; 0 no marble.
  - Frame: `screenshots/ring_board/THREEWAY-nogoals_last.png`, four trails and two rings with no marble.
- **Decisions made inside the task:** none.
- **For the record:**
  - `decisions.md`, new: THREEWAY's tracks `{1: 5, 2: 5, 3: 5, 5: 2}`. Each side was measured once, for one marble.
  - #39: still open. The cheap test refines: compare that rail's layer end with the app's drawing in a two-plate rebuild.
- **Friction:** none.
- **Next:** s55-t22, THREEWAY into `track_graph.PIECE_RULES` and the search's `MIDDLE_TRACKS`, then a deliver run with it.
