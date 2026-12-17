# s59-t5 — narrow D104's guard to a switch a second marble can reach, with a *switch, one marble* mark

**Status:** OPEN

**In one paragraph:** _written at close_

## Open (written before the work)

- **Goal:** Carry out Colby's call 8, option 1 (`knowledge/docs/s59-colby-calls.md`): `check_course` refuses a two-marble switch only when a second marble can reach it, and every course the narrower guard lets back in carries a *switch, one marble* mark.
- **Scope:** `traxgen/track_graph.py`, `tests/test_track_graph.py`, `tests/test_switch_guard.py`, `scripts/switch_guard_census.py`, `tests/test_switch_guard_census.py`
- **Budget:** 120 minutes, no renders, no uploads.
- **Done check:**
  1. *Step:* narrow the guard; add the mark to the check's result; write a census script that re-counts deliver's default-depth candidates the guard used to refuse.
  2. *True after:* the census says how many of s58-t48's 2,584 refused candidates now read VALID (s58-t48 predicted 1,346) and how many INVALID; every one of them carries the mark; a course where a second marble does reach a switch is still refused.
  3. *Miss cases:* the guard dropped rather than narrowed; the mark set on courses with no switch; the census quotes s58-t48's figure instead of re-running.
  4. *Reads:* `s58-t48`'s report and branch (the state search, for comparison only, not merged), D104.
  5. *Check:* the new tests pass and the report quotes the census's counts beside s58-t48's.
- **Outcomes declared before any live run:** none, because there is no live run.

## Close

- **What happened:**
- **What changed:**
- **Evidence:**
- **Decisions made inside the task:**
- **For the record:**
- **Friction:**
- **Next:**
