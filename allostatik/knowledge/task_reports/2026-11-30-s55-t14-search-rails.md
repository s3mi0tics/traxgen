# s55-t14 — the search places a raised launch pad and a rail (`--rails`)

**Status:** DONE

**In one paragraph:** with `--rails`, the route search starts routes from a raised launch pad down a STRAIGHT rail. Only length and drop pairs a rail board played are used. The rail lands only on a GOAL_BASIN or CURVE, the pieces a rail has been played into. A deliver run of 6 rail-start courses had drops of 0, 7 and 8 and continued through curves, crosses and switches. **All 6 finished by trail**, and `HLFYXTIIE4`, `F4HQS4QT8Q` and `IXHEUT6GJI` were handed out. Without the flag every output is unchanged, and the default course comes first even with it. The full suite is green: 1485.

## Open (written before the work)

- **Goal:** with `rails=True` (`generate --search --rails`, `deliver --rails`), a route may start with the launch pad on stackers and a STRAIGHT rail from its port to the first piece at ground. The rail's length and drop are pairs the rail boards measured: length 2 with drops 0, 2 and 5; length 3 with 0, 4 and 7; length 4 with 0, 5 and 8. The cells under the rail stay empty. Rails are opt-in, so every pinned output without the flag is unchanged.
- **Scope:** `traxgen/route_search.py`, `tests/test_route_search.py`, `traxgen/__main__.py`, `tests/test_main.py`, `scripts/deliver.py`, `tests/test_deliver.py`.
- **Budget:** one hour of building; one deliver boot with 6 rail candidates.
- **Done check:**
  1. *Step:* `Route.rail`; the walk's rail start; `course_of` raises the pad and writes the rail; `order_key` puts rail routes after flat ones of the same length; the flag.
  2. *True after:* every rail route the search keeps is VALID by the checker (t12's rule) and strictly valid against the set (stacker budget included). The full suite is green. A deliver run with `--rails` hands out codes finished by trail.
  3. *Miss cases:*
     - A rail over a used cell.
     - A drop outside the measured pairs.
     - The default `--search` course changes.
     - The full suite is not run.
  4. *Reads:* tests, and the deliver manifest.
  5. *Check:* the tests and the full suite, then the live manifest.
- **Outcomes declared before any live run:** `deliver --rails --with-rail --count 3 --candidates 6`: at least 5 of 6 finish by trail, as the rail boards predict.

## Close

- **What happened:**
  - `Route.rail`. A rail start in `_candidates`: the cells under the rail must be usable and stay empty, and the first step may only use `RAIL_LANDINGS`.
  - `course_of` raises the pad and writes the rail (`_raised`, `_rail_end`).
  - `order_key` puts a rail route after a flat route of the same length.
  - The flags: `generate --search --rails`, `deliver --rails` and `deliver --with-rail`.
- **What changed:** `traxgen/route_search.py`, `tests/test_route_search.py`, `traxgen/__main__.py`, `tests/test_main.py`, `scripts/deliver.py`, `tests/test_deliver.py`.
- **Evidence:**
  - `task_check`: in scope.
  - Full suite: 1485 passed, 0 failed.
  - Rail routes at depth 2 (max_middle=2): 85,214 VALID. By first landing: CURVE 83,456, GOAL_BASIN 1,758.
  - Live, `screenshots/deliver/20261130-231220/deliver.json`: c1 to c6 all finished by trail. Sparkles: 32, 7, 29, 9, 23, 33.
- **Declared outcome:** at least 5 of 6 finish: met, 6 of 6.
- **Decisions made inside the task:**
  - Rails are opt-in.
  - The search lands rails only on measured kinds. The **checker still allows a rail into any ruled piece** (s55-t12's generalisation). A rail into a GOAL_RAIL reads VALID there, though the corpus has none and no run measured one. That should be tightened, or measured: s55-t15.
- **For the record:**
  - `vision.md` and `plan.md`: the generator builds vertical courses (raised pad and rail) that finish in the app.
  - `decisions.md`, amend D118: `--rails`.
- **Friction:** none.
- **Next:** s55-t15. Either the checker refuses (UNMEASURED) a rail end at a piece no run has measured, or a rail board measures GOAL_RAIL, CROSS and the switches as rail landings. Measuring is better: it widens the search.
