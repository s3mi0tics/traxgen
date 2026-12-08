# s58-t56 — a route back into a switch by its first side (branch only)

**Status:** OPEN

**In one paragraph:** (written at close)

## Open (written before the work)
- **Goal:** s58-t48 found `check_course` checks for a loop before its switch rule, so a route that comes back into a switch by the side it first entered reads INVALID although the lever has flipped. Fix it on a branch for Colby (the track rules are his gate, D134).
- **Scope:** `traxgen/track_graph.py`, `tests/test_track_graph.py`.
- **Budget:** 60 minutes, no renders.
- **Done check:**
  1. *Step:* make the loop check aware of lever state for switches (or defer to the switch guard), with a test built from s58-t48's documenting case.
  2. *True after:* the documented case no longer reads INVALID for the wrong reason; every search route and labelled run keeps its verdict.
  3. *Miss cases:* a real loop now passing; verdicts changed elsewhere without a count; the branch merged.
  4. *Reads:* s58-t48's report and its test, `scripts/audit_checker_corpus.py --generated`.
  5. *Check:* the tests pin the case, and the report states how many search routes and labelled runs change (expected none).
- **Outcomes declared before any live run:** none, because there is no live run.

## Close

- **What happened:**
- **What changed:**
- **Evidence:**
- **Decisions made inside the task:**
- **For the record:**
- **Friction:**
- **Next:**
