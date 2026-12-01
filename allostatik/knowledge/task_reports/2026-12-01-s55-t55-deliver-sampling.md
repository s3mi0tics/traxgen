# s55-t55 — deliver picks with `sample_routes`, spread over kinds too.

**Status:** DONE

**In one paragraph:** `deliver.candidates` now picks with `route_search.sample_routes` instead of listing every route and spacing picks through the list. The sampler also spreads picks over middle kinds: each start's pick is its deepest VALID route holding the kind the picks so far use least. `deliver.candidates(PRO_VERTICAL_STARTER_SET, 8, 3, rails=True)` takes 26.4 s, on 8 pads, with all 6 middle kinds the set has (CURVE, CROSS, SWITCH_LEFT, SWITCH_RIGHT, THREEWAY, CANNON). s55-t51's sample had curves only. The trail reader's check moved out of the cheap per-route filter into a new `check` argument, asked only of routes considered as picks. Inside `accept` it doubled the time (53.9 s). `search`, `generate_routes` and their pins are untouched.

## Open (written before the work)

- **Goal:** Wire s55-t41's `sample_routes` into `deliver.candidates`, keeping t40's `trail_readable` filter, and make the sampler vary the kinds it picks (s55-t51: 8 of 8 picks were curves only). Third wave of parallel work after Colby's "use it all".
- **Scope:** scripts/deliver.py, tests/test_deliver.py, traxgen/route_search.py, tests/test_route_search.py.
- **Budget:** 45 minutes, no renders.
- **Done check:**
  1. *Step:* as the goal.
  2. *True after:* deliver candidates in seconds at depth 3 with rails; picks spread over pads and kinds; pinned outputs unchanged.
  3. *Miss cases:* a claim without evidence; a file outside scope touched.
  4. *Reads:* named in the close.
  5. *Check:* `task_check`, and the full suite after merge.
- **Outcomes declared before any live run:** none.

## Close

- **What happened:**
  - Wired `sample_routes` into `deliver.candidates` with every filter: `readable`, `--with`, `rail_only`, `climb_only` through `accept`, and t40's `trail_readable` through the new `check`.
  - Changed the sampler's choice within a start. Before, it took the first VALID route by `order_key`. Now it takes the first by (deepest, `kind_spread_key`, `order_key`).
  - `kind_spread_key(used, kinds)` ranks a route by how often the picks so far used its least-used middle kind (`KIND_RANK` breaks ties), then by its kinds' uses added up. A route with no middle piece ranks last.
  - With nothing picked yet, the first pick is the one `order_key` gives, so only later picks change. Depth still comes first, so a pick is still the deepest its start reaches.
  - Removed `deliver.spread`, which nothing else used, and its two tests.
- **What changed:** `traxgen/route_search.py` (`sample_routes` gains `check` and the kind spread; new `kind_spread_key`), `scripts/deliver.py` (`candidates` calls `sample_routes`; `spread` removed), `tests/test_route_search.py` (+4 tests), `tests/test_deliver.py` (spread tests replaced by 6 candidate tests, including the target test).
- **Evidence:**
  - Timings on this Mac:
    - `deliver.candidates(PRO_VERTICAL_STARTER_SET, 8, 3, rails=True)`: 26.4 s, 8 picks, 8 pads, 6 middle kinds, all depth 3.
    - The same with trail_readable inside `accept`: 53.9 s.
    - `deliver.candidates(..., 6, 2)`: 0.2 s, 6 pads, 6 kinds.
    - `sample_routes` at depth 2 with two rails (`min_rails=1`): 10.2 s, 8 pads (t41: 9.6 s).
    - `sample_routes` at depth 3 with one rail (`min_rails=1`): 22.5 s, 8 pads (t41: 22.1 s).
  - Kinds of the 8 depth-3 picks with rails: CURVE+CURVE+CURVE, CROSS+CROSS+CROSS, SWITCH_LEFT+SWITCH_LEFT+THREEWAY, SWITCH_RIGHT+SWITCH_RIGHT+CANNON, CURVE+CURVE+CURVE, CROSS+CROSS+CROSS, THREEWAY+SWITCH_LEFT+SWITCH_LEFT, SWITCH_RIGHT+SWITCH_RIGHT+CANNON. All 8 end in a GOAL_RAIL, and none has a rail: flat depth-3 routes exist on every pad, and depth comes first.
  - Kinds of the 8 depth-3 picks with `min_rails=1`: CURVE x3, CROSS+CROSS+CANNON, SWITCH_LEFT+SWITCH_LEFT+THREEWAY, CURVE+CURVE+SWITCH_RIGHT, CROSS x3, SWITCH_LEFT+SWITCH_LEFT+THREEWAY, SWITCH_RIGHT+SWITCH_RIGHT+CANNON, CURVE x3. One ends in a GOAL_BASIN.
  - Full suite: 1608 passed, 57 skipped, 1 deselected in 327.93s. The data tests skip in a worktree with no `screenshots/`.
  - `task_check`: s55-t55: in scope -- 5 files changed since open commit 4c9a7a4, all declared.
  - ruff clean on all four files.
- **Decisions made inside the task:**
  - Kind spread over middle kinds only, not goals, as the brief's target says. Goals still vary a little through `order_key` and the rails.
  - The kind key ranks below depth and above `order_key`'s rail count. A route with more rails can win a pick for its kind, inside the walk's `max_rails`.
  - A costly filter gets its own `check` argument rather than going into `accept`. `accept` sees every route of a visited start and `check` only the routes considered as picks. That is the same split `spread` had with its `valid` argument (s55-t36).
  - `spread` was deleted rather than kept unused.
  - `--candidates` is now capped at one pick per start: 104 usable pads on the standard square, plus level centres with `--levels`. `spread` could hand out several routes from one pad.
- **For the record:**
  - `plan.md`'s s55 order step (4), sampling while walking, is done in `deliver` too (s55-t41, t55).
  - `environment.md`'s s55 tools line "A two-rail depth-2 pick takes about 2 minutes to search" is out of date. `deliver.candidates` at depth 3 with rails takes about 26 s, and two-rail depth 2 takes about 10 s.
  - `deliver`'s picks now cover the set's kinds: 6 of 6 middle kinds in 8 depth-3 picks, where s55-t51 had curves only.
- **Friction:** the first wiring put `trail_readable` in `accept`, as t41's suggested call did, and that doubled the time. t41's note did not say `accept` sees every route of a visited start.
- **Next:** a live `deliver --count 4 --candidates 8 --max-pieces 3` run, so the switches, threeway and cannon picks meet the app. Declared outcome to write before it runs: at least 6 of 8 finish by trail.
