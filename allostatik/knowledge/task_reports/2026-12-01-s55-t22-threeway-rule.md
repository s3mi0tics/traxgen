# s55-t22 — THREEWAY into the checker and the search

**Status:** DONE

**In one paragraph:** the checker and the search now know the THREEWAY (`THREEWAY_TRACKS = {1: 5, 2: 5, 3: 5, 5: 2}`, s55-t21). Every ring of the THREEWAY ring board, rebuilt alone with its goals, reads as the app played it. A deliver run of six THREEWAY routes: **6 of 6 finished by trail**, and `RXRJOZUNO5`, `VL3G5TK4N2` and `4BNMKP9Q3Z` were handed out. Colby's set now has a measured rule for every passive flat piece. The default search course is unchanged, and the full suite is green, 1524. The suite now takes 16.6 minutes, against 7 at the session's start, because the rail-search tests list large route sets.

## Open (written before the work)

- **Goal:** `track_graph.PIECE_RULES[THREEWAY]` is `tracks_rule({1: 5, 2: 5, 3: 5, 5: 2})` (s55-t21), and the route search places it as a middle piece. Tests that used THREEWAY as "a piece with no rule" switch to SPIRAL, which still has none.
- **Scope:** `traxgen/track_graph.py`, `tests/test_track_graph.py`, `traxgen/route_search.py`, `tests/test_route_search.py`.
- **Budget:** 45 minutes, then one deliver boot with THREEWAY routes.
- **Done check:**
  1. *Step:* the rule, the registry entries and the kind rank.
  2. *True after:*
     - The THREEWAY ring board, rebuilt one ring at a time, reads in the checker as the app played it.
     - The search finds THREEWAY routes, all VALID.
     - The default search course is unchanged.
     - The full suite is green.
     - A deliver run with `--with THREEWAY` hands out codes finished by trail.
  3. *Miss cases:* the swapped tests lose their meaning; the default course changes.
  4. *Reads:* the ring board manifest, the tests, and the deliver manifest.
  5. *Check:* the tests, the full suite, the live manifest.
- **Outcomes declared before any live run:** `deliver --with THREEWAY --count 3 --candidates 6`: at least 5 of 6 finish by trail.

## Close

- **What changed:**
  - `traxgen/track_graph.py`: `THREEWAY_TRACKS`, `threeway_rule`, registered.
  - `traxgen/route_search.py`: THREEWAY in `MIDDLE_TRACKS`, `KIND_RANK` 7.
  - Tests: 7 new. Five older tests that used THREEWAY as the unruled piece now use SPIRAL.
- **Evidence:**
  - `task_check`: in scope. Full suite: 1524 passed, 0 failed, 997 s.
  - Live, `screenshots/deliver/20261201-005256/deliver.json`: c1 to c6 all finished by trail. Sparkles: 31, 30, 6, 29, 28, 32.
- **Decisions made inside the task:** SPIRAL replaces THREEWAY as the test suite's "piece with no rule".
- **For the record:**
  - `decisions.md`: the THREEWAY row (s55-t21's measurement, this task's encoding).
  - `plan.md`:
    - The pieces in Colby's set without a rule are SPIRAL, CANNON, THREE_ENTRANCE_FUNNEL, CATCH and DROP. All of them involve height or energy.
    - Suite time 16.6 min. Mark the heavy search tests `slow`, or shrink their fixtures.
- **Friction:** a 10-minute shell timeout cut off the suite run; it finished in the background.
- **Next:** shrink the slow tests, then the session close at the deadline.
