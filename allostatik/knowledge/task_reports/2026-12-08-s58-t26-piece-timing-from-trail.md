# s58-t26 — piece timing from the trail, not the stop square

**Status:** OPEN

**In one paragraph:** (written at close)

## Open (written before the work)
- **Goal:** s58-t18 found the stop square ends 4.0 to 4.8 s after the marble rests in its goal, so `piece_timing`'s fit mostly measures the wait after a finish; refit it on finish times read from the trail.
- **Scope:** `scripts/piece_timing.py`, `tests/test_piece_timing.py`.
- **Budget:** 90 minutes, no renders.
- **Done check:**
  1. *Step:* use `scripts/race_result.py`'s finish reader (the trail's far end stops moving) on every tap-timed run on disk, and fit per-kind times on those.
  2. *True after:* `piece_timing` reports both fits, stop-square and trail, with their held-out errors, and the replay plan (`--plan`) uses the trail fit.
  3. *Miss cases:* runs the trail cannot time dropped without a count; a finish time taken from the burst; the held-out error computed on the training runs.
  4. *Reads:* the tap-timed runs on disk, `scripts/race_result.py`, `scripts/piece_timing.py`.
  5. *Check:* the test pins the trail finish time on two saved runs, and the real run prints both fits with how many runs each used.
- **Outcomes declared before any live run:** none, because there is no live run.

## Close

- **What happened:**
- **What changed:**
- **Evidence:**
- **Decisions made inside the task:**
- **For the record:**
- **Friction:**
- **Next:**
