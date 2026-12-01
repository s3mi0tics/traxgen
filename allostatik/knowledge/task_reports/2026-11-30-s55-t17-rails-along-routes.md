# s55-t17 — rails along a route: out of a raised curve, onto a cross or a switch

**Status:** DONE

**In one paragraph:** a route may now take rails out of its launch pad and out of any CURVE along it, up to `max_rails` (`generate --search --rails --max-rails N`, `deliver --max-rails N --min-rails N`). Rails land on a curve, a cross, a switch or a goal basin, and each piece stands at the drops still ahead of it. A live run of six two-rail courses: **5 played, 5 finished by trail.** One pad stood 16 small stackers up with two drops of 8 (`RDTYHUVNK5`). The sixth never loaded: the app showed its build tutorial (#21), and the guard refused it. Handed out: `7ZBO4PM4N3`, `KFNPKD9N75`, `YABWZ6MQQL`. Cost: at depth 2 with two rails there are 1.19 million VALID routes, about 6 minutes to list.

## Open (written before the work)

- **Goal:** with rails on, a route may take a rail out of the launch pad **or out of any CURVE along it**, as measured in s55-t15's out_of_curve and flat_between, up to `max_rails` rails. A rail may land on a CURVE, CROSS, SWITCH_LEFT, SWITCH_RIGHT or GOAL_BASIN (s55-t10, t11, t15). Each piece stands at the sum of the drops still ahead of it. Pieces side by side share a height, which the checker requires.
- **Scope:** `traxgen/route_search.py`, `tests/test_route_search.py`, `scripts/deliver.py`, `tests/test_deliver.py`, `traxgen/__main__.py`, `tests/test_main.py`.
- **Budget:** one hour of building; one deliver boot of 6 two-rail candidates.
- **Done check:**
  1. *Step:* `Route.rails` (with `Route.rail` kept for the launch rail); heights from the drops ahead; a rail branch after each CURVE; `max_rails`.
  2. *True after:*
     - every rail route the search keeps is VALID and strictly valid against the set;
     - routes with two rails exist and are VALID;
     - without rails, every output is unchanged;
     - the full suite is green;
     - a deliver run of two-rail courses hands out codes finished by trail.
  3. *Miss cases:*
     - A rail out of a piece no run has measured a rail leaving (anything but STARTER and CURVE).
     - Heights that do not add up, so neighbours differ and the checker says UNMEASURED, filtered silently: count them.
     - A search too slow to use.
  4. *Reads:* tests, timing and the deliver manifest.
  5. *Check:* the tests, the full suite and the live manifest.
- **Outcomes declared before any live run:** `deliver --with-rail --max-rails 2`, with candidates holding two rails: at least 4 of 6 finish by trail. A rail out of a raised curve was measured once, so this is the first time a stack of two drops is tried.

## Close

- **What happened:**
  - `Route.rails` replaces the single launch rail, and `Route.rail` stays as the launch rail's view. `Route.heights` gives each piece's height.
  - `_candidates` gains a `rail_out` branch after every RAIL_SOURCES piece (STARTER, CURVE), plus `max_rails` and `min_rails` (the latter drops candidates before they are checked).
  - `RAIL_LANDINGS` widened to CROSS and both switches (s55-t15).
- **What changed:** `traxgen/route_search.py`, `tests/test_route_search.py`, `scripts/deliver.py`, `tests/test_deliver.py`, `traxgen/__main__.py`, `tests/test_main.py`.
- **Evidence:**
  - `task_check`: in scope. Full suite: 1500 passed, 0 failed.
  - Search size at depth 2, with rails:
    - candidates: 299,759 with max_rails 1 (16.8 s), 1,265,999 with max_rails 2 (101 s);
    - VALID at max_rails 2: 1,186,417 (356 s), of which 917,616 have two rails.
  - Live, `screenshots/deliver/20261130-235554/deliver.json`, each with its rails, the pad's height, then its verdict:
    - c1: no run (refused, build tutorial).
    - c2: rails 4 + 7, pad at 11; finished, 32 sparkles.
    - c3: rails 7 + 0, pad at 7; finished, 28.
    - c4: rails 0 + 4, pad at 4; finished, 33.
    - c5: rails 8 + 8, pad at 16, through a SWITCH_RIGHT; finished, 37.
    - c6: rails 0 + 5, pad at 5; finished, 33.
- **Declared outcome:** at least 4 of 6 finish: met, 5 of 6. The sixth was not a course failure.
- **Decisions made inside the task:**
  - The default `max_rails` stays 1.
  - `--with-rail` now means any rail, not only a launch rail.
- **For the record:**
  - `vision.md`: the generator builds multi-level courses (raised pad, rails out of raised curves) that finish.
  - `plan.md`: search cost grows about 4x per extra rail, so the next scaling step is sampling candidates rather than listing them all.
  - #21 fired once more (1 of 6 loads; the guard caught it).
- **Friction:** none.
- **Next:** pick candidates by sampling rather than listing everything; or the next piece family (THREEWAY, the funnel, the spiral), measured on ring boards. Then the session close at the deadline.
