# s58-t9 — race-mode candidates, offline half

**Status:** OPEN

**In one paragraph:** (written at close)

## Open (written before the work)
- **Goal:** Build boards with three launch pads, each feeding its own measured route into its own goal, with predicted run times close together, so a live run can see whether three marbles finish about together (vision.md, race mode).
- **Scope:** `scripts/probe_race.py`, `tests/test_probe_race.py`.
- **Budget:** 90 minutes; uploads allowed (at most 8), no renders.
- **Done check:**
  1. *Step:* from the search's VALID routes on the standard square, pick three that share no cell and no neighbouring doorway, place them on one board, predict each route's run time from `scripts/piece_timing.py`'s fit (piece count and rail cells), and write the boards, a manifest and their sha256 under `screenshots/race/`.
  2. *True after:* at least three candidate boards exist, each with three routes whose predicted times differ by at most 0.5 s, each route checked on its own and the board checked as a whole where the checker can.
  3. *Miss cases:* two routes touching, so one marble can enter another's route; a board the app would draw empty (#43); predicted times copied without the model that made them; the checker's verdict on the whole board not reported.
  4. *Reads:* the manifest, the course files, `check_course` on each route alone and on the board.
  5. *Check:* the tests rebuild each board to its sha256 and confirm no cell or doorway is shared; the manifest lists each route's predicted time and verdict.
- **Outcomes declared before any live run:** none here; the live half is a later task.

## Close

- **What happened:**
- **What changed:**
- **Evidence:**
- **Decisions made inside the task:**
- **For the record:**
- **Friction:**
- **Next:**
