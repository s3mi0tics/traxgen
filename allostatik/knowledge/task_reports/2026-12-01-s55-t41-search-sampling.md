# s55-t41 — The route search picks candidates by sampling while walking, not listing everything.

**Status:** OPEN

**In one paragraph:** _written at close_

## Open (written before the work)

- **Goal:** A sampling API in `route_search` that picks n routes spread over launch pads without materialising and sorting every candidate. Run in parallel with s55-t39 to t45 after Colby's "use it all" (05:30), each task in its own worktree with a disjoint scope; only the main session writes the ledger and the shared record.
- **Scope:** traxgen/route_search.py, tests/test_route_search.py.
- **Budget:** 60 minutes, no renders.
- **Done check:**
  1. *Step:* as the goal.
  2. *True after:* Picks for two-rail depth 2 in under 30 s (s55-t36: 121 s); every pick VALID; every pinned output unchanged.
  3. *Miss cases:* A slower path; picks that are all on one pad.
  4. *Reads:* named in the close.
  5. *Check:* `task_check` in the task's worktree before merge, plus the full suite after merge.
- **Outcomes declared before any live run:** none, no live run.
