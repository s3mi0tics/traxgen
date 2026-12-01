# s55-t36 — deliver checks only the routes it picks

**Status:** DONE

**In one paragraph:** `deliver` now spreads its picks over the unchecked candidates and checks only from each pick's place forward. Picking 8 two-rail courses at depth 2 took 121 s, against the full checked search's 356 s (s55-t17's measurement). All 8 were VALID, on 8 different launch pads. The full suite is green: 1595.

## Open (written before the work)

- **Goal:** `deliver.candidates` runs `search`, which checks every route (`check_course` plus `validate`, the cost), and only then spreads `n` picks. At two rails that is about 6 minutes for 1.2 million routes. Instead, spread over the unchecked candidates, which almost all pass (route_search's own docstring), and check from each pick's place forward until one passes. The picks then cost `n` checks plus the misses.
- **Scope:** `scripts/deliver.py`, `tests/test_deliver.py`.
- **Budget:** 30 minutes, with no renders.
- **Done check:**
  1. *Step:* `spread` takes a validity check and skips forward; `candidates` feeds it unchecked routes.
  2. *True after:* every pick is VALID and strictly valid; the picks still reach `n` different pads; the two-rail candidate time drops by at least half; the full suite is green.
  3. *Miss cases:* an invalid pick slips through; two picks are the same route.
  4. *Reads:* tests, and timings before and after.
  5. *Check:* tests, plus `time` on the same call before and after.
- **Outcomes declared before any live run:** none, because there is no live run.

## Close

- **What changed:** `scripts/deliver.py` (`spread(routes, n, valid)` skips forward from each pick; `candidates` uses `_candidates` and `_is_valid`), `tests/test_deliver.py` (1 test).
- **Evidence:** `task_check`: in scope. Full suite: 1595 passed. Timing: `candidates(S, 8, 2, rails=True, max_rails=2, min_rails=1)` 120.7 s, 8 picks, 8 pads, all VALID.
- **Decisions made inside the task:** spacing is over unchecked candidates. Almost all pass, so the spread barely moves.
- **For the record:** the remaining cost is listing and sorting the candidates, about 100 s at two rails. Sampling while walking would remove it, and is the next scaling step.
- **Friction:** two heredocs collided in one command (`EOF` inside `EOF`) and wrote shell lines into a test file. ruff caught it. Use distinct delimiters.
- **Next:** the session close.
