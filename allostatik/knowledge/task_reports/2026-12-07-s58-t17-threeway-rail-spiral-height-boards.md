# s58-t17 — boards for a STRAIGHT rail into a THREEWAY, and a SPIRAL 6 above its CATCH

**Status:** OPEN

**In one paragraph:** (written at close)

## Open (written before the work)
- **Goal:** Build the two measurement boards s58-t10 ranked cheapest and most useful (20 and 23 corpus courses blocked on them), for live runs later tonight.
- **Scope:** `scripts/probe_threeway_rail.py`, `tests/test_probe_threeway_rail.py`, `scripts/probe_spiral_height.py`, `tests/test_probe_spiral_height.py`.
- **Budget:** 90 minutes; uploads allowed (at most 8), no renders.
- **Done check:**
  1. *Step:* one board per question from Colby's set, each with a manifest that states what the frames show if the rule holds and if it does not, written under `screenshots/`, uploaded with `--upload`.
  2. *True after:* each board has a code, a sha256 and two declared readings that differ in a named cell or trail.
  3. *Miss cases:* a board both readings would draw the same; a rail past its drop limit (the app draws none, s55-t11); a level tile on a pillar's top cell (#43).
  4. *Reads:* the manifests, the course files, s58-t10's report, `scripts/height_pieces.py` and `scripts/rail_board.py`.
  5. *Check:* the tests rebuild each board to its sha256 and confirm the two readings differ.
- **Outcomes declared before any live run:** none here; the live half is a later task.

## Close

- **What happened:**
- **What changed:**
- **Evidence:**
- **Decisions made inside the task:**
- **For the record:**
- **Friction:**
- **Next:**
