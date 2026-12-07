# s57-t18 — deliver aims its picks at the placements coverage says are missing

**Status:** DONE

**In one paragraph:** `deliver --cover` reads the placements no handed-out course holds and picks routes that hold them. A dry run over today's `screenshots/deliver` finds the same 20 missing placements `night_coverage` prints. Its picks cover 19 of them. The 20th, CATCH r4, has 1,362 VALID routes at the searched depth, and the trail reader refuses every one: the goal is drawn under the level. Without `--cover`, deliver's picks hash the same as before the change.

## Open (written before the work)

- **Goal:** `deliver --cover` reads `night_coverage`'s missing placements and spends its candidates on routes that hold them, so a limits night's coverage finish line (D132) is reachable without a human choosing `--with` flags.
- **Scope:** scripts/deliver.py,tests/test_deliver.py,scripts/night_coverage.py,tests/test_night_coverage.py,traxgen/route_search.py,tests/test_route_search.py
- **Budget:** 3 hours, no renders, no uploads.
- **Done check:**
  1. *Step:* as the goal.
  2. *True after:* `night_coverage` exposes the missing set as data; `deliver --cover --count N` (offline with `--no-upload` or a dry-run mode if one exists, else via tests) picks routes such that each pick covers at least one missing placement while any remain reachable, and falls back to today's spread sampling when none do; a dry run over today's screenshots/deliver picks routes covering every one of the 20 missing placements the search can reach, or names the ones it cannot.
  3. *Miss cases:* picks that cover a missing placement in the search's model but are refused later by `trail_readable` (so they cannot be handed out); the funnel still never picked because the search orders it last; today's default behaviour changed when `--cover` is absent; coverage read from played-but-not-handed-out rows.
  4. *Reads:* `scripts/night_coverage.py` and the s57-t3 report, `scripts/deliver.py`, `route_search.sample_routes` (D130), the real `screenshots/deliver/`.
  5. *Check:* tests for: covering picks, fallback, default unchanged (same picks with and without the code path when `--cover` is off, by hash); and the dry run's list of picks against the 20 missing placements, quoted.
- **Outcomes declared before any live run:** none, because there is no live run.

## Close

- **What happened:**
  - `night_coverage` now gives the missing set as data: `seen_placements`, `missing`, `cover_pool`, `greedy_cover` and `label`.
  - `cover_pool` walks the search once, with rails and levels on, at night_coverage's depth (2 middle pieces, 1 rail). It finds the missing set and, per missing placement, up to 3 routes that pass the checker, the validator, deliver's filters and the trail reader. A route is checked only while it can add something, so the walk is bounded.
  - `deliver --cover` picks from that pool by greedy set cover: the route holding the most still-uncovered placements first, walk order breaking ties. Slots left over go to today's spread sampling. With nothing missing, all slots do.
  - `deliver --dry-run` prints the picks (and with `--cover`, what each covers) and stops before any upload or boot.
  - The real dry run, `uv run python -m scripts.deliver --cover --dry-run --count 10 --candidates 20`, 43 s:

```
missing: 20 placement(s) no handed-out course holds
c1 ecc096a65ca0 STARTER@(-3,3)r0 THREE_ENTRANCE_FUNNEL@(-3,4)r1 CATCH@(-3,4)r5 GOAL_RAIL@(-4,5)r2 covers: CATCH r5, THREE_ENTRANCE_FUNNEL no rail, THREE_ENTRANCE_FUNNEL r1, THREE_ENTRANCE_FUNNEL raised
c2 ab85ee443ae2 ... SWITCH_RIGHT@(-4,2)r1 CANNON@(-5,3)r2 ... rails=[(0, 0, 0)] covers: CANNON r2, SWITCH_RIGHT rail end
c3 7184f2d0eecf ... SPIRAL@(-1,0)r2 CATCH@(-1,0)r2 ... covers: CATCH r2, SPIRAL r2
c4 c6d32f87e59a ... covers: THREEWAY r4
c5 ba06ffc52d73 ... covers: SWITCH_LEFT r0
c6 d361735f7dcf ... covers: CANNON r0
c7 929a2552107d ... covers: THREEWAY raised
c8 db4e1e6ad63a ... covers: CROSS raised
c9 411b73b5950b ... covers: SWITCH_RIGHT raised
c10 538bf79abe9c ... covers: CANNON raised
c11 3ed03ad61930 ... covers: CANNON r4
c12 f3a9720b41d8 ... covers: DROP rail end
c13 c9f9bdab1d27 ... covers: SPIRAL rail end
c14 50a1567b3e59 ... covers: THREE_ENTRANCE_FUNNEL rail end
c15-c20 ... covers: nothing missing (spread fill)
covered by these picks: 19 of 20
no route deliver would play (filters or trail reader refuse every one tried): CATCH r4
```

  - Reachable, 19: THREE_ENTRANCE_FUNNEL r1, no rail, rail end, raised; CATCH r2, r5; CANNON r0, r2, r4, raised; THREEWAY r4, raised; SPIRAL r2, rail end; DROP rail end; CROSS raised; SWITCH_LEFT r0; SWITCH_RIGHT rail end, raised.
  - Not reachable, 1: CATCH r4. At depth 2 with 1 rail, 1,362 candidate routes hold it, all 1,362 are VALID, and `trail_layout` refuses all 1,362 ("goal ... is drawn under the raised part of the route"). A CATCH at r4 sends the marble back under its own level. So deliver could never hand it out.
- **What changed:** `scripts/night_coverage.py`, `scripts/deliver.py`, `tests/test_night_coverage.py` (8 new tests), `tests/test_deliver.py` (6 new tests). `traxgen/route_search.py` is unchanged.
- **Evidence:**
  - Default unchanged. A scratch script hashed the bytes of `deliver.candidates(...)` before the change (at 068b26a) and after: `default 6 8f4db681b57d...` and `rails-levels 8 e5a4c1785f23...`, identical both times. A test also checks the factored filter answers as the old inline one on every route of a small walk, under each flag.
  - Full suite: `1847 passed in 118.04s`; junit `errors="0" failures="0" skipped="0" tests="1847"`.
  - `ruff check` clean on all four files; `ruff format --check` clean on the two night_coverage files (deliver.py was not ruff-formatted before, and is left in its own style).
  - `s57-t18: in scope -- 5 files changed since open commit 068b26a, all declared`
- **Decisions made inside the task:**
  - Greedy set cover, largest gain first, walk order breaking ties. It is deterministic and needs no seed.
  - `--cover` walks at night_coverage's depth (2 middle, 1 rail), not `--max-pieces`. Depth 2 is 440,475 routes and about 100 s to walk unchecked; depth 3 is 4,654,469 and about 320 s. The same depth also means the picks aim at the same wanted set the table counts.
  - `--cover` searches with rails and levels on, whatever `--rails` and `--levels` say, because the missing set is defined with them on. `--with`, `--with-rail`, `--with-climb` and `--min-rails` still filter the cover picks. The spread fill uses the flags as given.
  - Up to 3 good routes per placement, and up to 200 failed tries before a placement is called refused. `accept` failures are cheap and not counted as tries.
  - Cover picks come first, spread fill-ins after. With more missing placements than slots, the picks cover the biggest groups first.
  - `--dry-run` works with or without `--cover`.
- **For the record:**
  - plan.md, item 20's "Left before a first night": the coverage script can now aim the night. `uv run python -m scripts.deliver --cover --count N` picks routes holding the placements no handed-out course has held. On 2026-12-07 a dry run covered 19 of the 20 missing placements in 14 picks.
  - plan.md or night_coverage's wanted set: CATCH r4 can never be handed out by trail at this depth. All 1,362 VALID routes put the goal under the level. Either the wanted set should drop placements the trail reader refuses on every route, or the finish line counts it as unreachable. Colby's call, since it changes what "met" means for D132's line.
  - environment.md, s57 tools: `uv run python -m scripts.deliver --cover [--dry-run]`, about 45 s for the cover walk.
- **Friction:**
  - The worktree's sandbox refused compound shell commands (`cd ... && ...` with heredocs) as unverifiable. Separate plain commands and the file tools worked.
  - `timeout` is not installed on this Mac; long measurements ran in the background instead.
- **Next:** a live `deliver --cover` run on the Mac, which would fill 19 of the 20 placements if every pick finishes. Then Colby's call on CATCH r4.
