# s58-t51 — race_search shares route_search's walk instead of copying it

**Status:** OPEN

**In one paragraph:** (written at close)

## Open (written before the work)
- **Goal:** s58-t44's `race_search.walks` copies `route_search`'s moves; expose the walk from `route_search` and have `race_search` use it, so a rule change reaches both.
- **Scope:** `traxgen/route_search.py`, `tests/test_route_search.py`, `scripts/race_search.py`, `tests/test_race_search.py`.
- **Budget:** 60 minutes, no renders.
- **Done check:**
  1. *Step:* one walk function in `route_search` that both callers use; delete the copy.
  2. *True after:* `race_search --search` prints the same boards as before; route_search's counts are unchanged.
  3. *Miss cases:* the copy left behind under another name; a count that changes without saying why.
  4. *Reads:* `affected_tests`, `race_search --search`'s output before and after.
  5. *Check:* the affected tests pass and the two `--search` outputs are identical.
- **Outcomes declared before any live run:** none, because there is no live run.

## Close

- **What happened:**
- **What changed:**
- **Evidence:**
- **Decisions made inside the task:**
- **For the record:**
- **Friction:**
- **Next:**
