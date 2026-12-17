# s59-t17 — s58-t48's two-marble state search, made ready to merge on a branch (its trigger has fired)

**Status:** OPEN

**In one paragraph:** _written at close_

## Open (written before the work)

- **Goal:** s59-t16 found the trigger D104 and plan.md name for the state search: with rails and the level on, about 1 in 311 search courses sends two marbles to one switch (15 of 4,668 sampled). Prepare `s58-t48` so Colby can merge it with one yes: public setup in `track_graph` and `route_search` in place of its 7 private imports, s58-t60's `switch_state._prepare` fix (merge commit a3adc22) and s58-t66's assert (b0db7c3), and the guard calling the state search where a second marble reaches a switch; all on this task's branch, never merged to main by the task.
- **Scope:** `traxgen/switch_state.py`, `tests/test_switch_state.py`, `traxgen/track_graph.py`, `tests/test_track_graph.py`, `traxgen/route_search.py`, `tests/test_route_search.py`, `tests/test_switch_guard.py`
- **Budget:** 120 minutes, no renders, no uploads; tests at `-n 1`.
- **Done check:**
  1. *Step:* merge `s58-t48`; replace its private imports with a small public setup; carry the two fixes; wire the state search in behind the narrowed guard; re-run s59-t5's census and s59-t16's sample on the branch.
  2. *True after:* the state search decides the courses the guard refuses; the census and sample report how many of them read VALID and INVALID; the 8 measured switch boards still read as s58-t48 found (7 right, `8D9CU5AEY3` wrong).
  3. *Miss cases:* the private names copied instead of exposed; a verdict changes on a course with no second marble at a switch; merged to main.
  4. *Reads:* s58-t48's report and branch; s59-t5 and s59-t16 reports; `scripts.switch_guard_census`; `scripts.plan_unknowns`.
  5. *Check:* the scope's tests pass at `-n 1`, and the report quotes the census and sample counts with and without the state search.
- **Outcomes declared before any live run:** none, because there is no live run.

## Close

- **What happened:**
- **What changed:**
- **Evidence:**
- **Decisions made inside the task:**
- **For the record:**
- **Friction:**
- **Next:**
