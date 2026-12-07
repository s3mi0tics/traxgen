# s57-t3 — the coverage script for a limits night (D132)

**Status:** DONE

**In one paragraph:** `uv run python -m scripts.night_coverage` reads every deliver run's deliver.json and counts only the codes in its top-level `delivered` list. For each piece in the palette it prints which placements a handed-out course has held: each rotation, rail end or not, raised or on the ground. What counts as wanted comes from `route_search` itself, with one VALID route as the witness for each placement, so the line can be met. On the 50 courses handed out so far it says `coverage: 20 of 95 placements missing`, exit 1.

## Open (written before the work)

- **Goal:** A script that reads `deliver.json` files and prints, per piece in a palette, which placements (rotation, with or without rails, height) have appeared in a handed-out course, and whether a limits night's coverage finish line is met.
- **Scope:** scripts/night_coverage.py,tests/test_night_coverage.py
- **Budget:** 2 hours, no renders.
- **Done check:**
  1. *Step:* as the goal.
  2. *True after:* `uv run python -m scripts.night_coverage [--since STAMP] [--palette vertical-starter]` prints a coverage table and a one-line verdict `coverage: MET` or `coverage: N of M placements missing`, exit 0 met / 1 not met; tests on synthetic deliver.json files cover met, missing and empty cases.
  3. *Miss cases:* counts a course that was played but not handed out; counts placements the search cannot produce as missing forever, so the line can never be met; reads only one deliver.json layout when older runs wrote another.
  4. *Reads:* `screenshots/deliver/*/deliver.json` and `played.json`, `traxgen/route_search.py` for what the search can place, `knowledge/docs/unattended-loop-proposal.md` decision 4.
  5. *Check:* the test suite file passing, and the script's output over the real `screenshots/deliver/` quoted in the report.
- **Outcomes declared before any live run:** none, because there is no live run.

## Close

- **What happened:** I read the 17 run folders under `screenshots/deliver/`. Three row layouts are on disk: rows with `rails` and `heights` (newest), rows with a single launch-pad `rail` (20261130-231220), and rows with neither. One folder (20261201-025512) has no deliver.json, and one (20261201-054524) has no `palette` key. The script rebuilds each handed-out row as a `route_search.Route` and takes its heights from `Route.heights`, so all three layouts read the same way. Where a row records heights, they must match, or the script stops. The wanted set walks `route_search`'s candidates with rails and levels on, and runs the checker only when a route would add a placement not yet witnessed. That is 58 checks, none refused.
- **What changed:** `scripts/night_coverage.py` (new), `tests/test_night_coverage.py` (new, 11 tests).
- **Evidence:**
  - `s57-t3: in scope -- 7 files changed since open commit 423df2e, all declared` (the other 5 are the later tasks' open commits under this base).
  - New tests: `11 passed in 9.23s`. Full suite: `1737 passed, 1 deselected in 544.05s (0:09:04)`.
  - `ruff check` and `ruff format` clean on both files.
  - The real run, 35 s, exit 1:

```
50 handed-out course(s) from 14 deliver run(s) under screenshots/deliver
STARTER                 5/5  +r0 +no rail +rail end +ground +raised
CURVE                  10/10 +r0 +r1 +r2 +r3 +r4 +r5 +no rail +rail end +ground +raised
CATCH                   5/8  +r0 +r1 -r2 +r3 -r4 -r5 +no rail +ground
GOAL_BASIN              6/6  +r0 +r1 +no rail +rail end +ground +raised
DROP                    5/6  +r1 +r3 +r5 +no rail -rail end +raised
CROSS                   5/6  +r0 +r1 +no rail +rail end +ground -raised
THREEWAY                7/9  +r0 +r1 +r2 +r3 -r4 +r5 +no rail +ground -raised
SPIRAL                  4/6  +r0 +r1 -r2 +no rail -rail end +raised
CANNON                  6/10 -r0 +r1 -r2 +r3 -r4 +r5 +no rail +rail end +ground -raised
STACKER                the search places none
STACKER_SMALL          the search places none
SWITCH_LEFT             7/8  -r0 +r1 +r2 +r3 +no rail +rail end +ground +raised
SWITCH_RIGHT            6/8  +r0 +r1 +r2 +r3 +no rail -rail end +ground -raised
GOAL_RAIL               9/9  +r0 +r1 +r2 +r3 +r4 +r5 +no rail +ground +raised
THREE_ENTRANCE_FUNNEL   0/4  -r1 -no rail -rail end -raised
coverage: 20 of 95 placements missing
palettes: 1 other than the set with a handed-out code
  palette STARTER=1,GOAL_RAIL=1,GOAL_BASIN=1,CURVE=6,SWITCH_LEFT=2,SWITCH_RIGHT=2 on PRO Vertical Starter-Set (26832)
```

- **Decisions made inside the task:**
  - A placement is three separate axes per piece (rotation, rail end, raised), not their cross product. The cross product would need a full enumeration to know which combinations exist, and the proposal's words read as separate axes.
  - "Handed out" is the top-level `delivered` list, not the row's `delivered` flag. A row can be marked delivered and still be past `--count`. A run whose grader failed counts nothing.
  - The wanted set searches 2 middle pieces and 1 rail by default. Depth 2 with 2 rails found the same 95 placements in about 200 s against 31 s. Depth 3 would take several minutes per call. Placements only a deeper route reaches are printed on a "seen beyond the searched depth" line and never counted as missing.
  - A level route's heights come from `Route.heights` with a placeholder level centre. Only whether a level exists changes the heights.
  - The script uses `route_search`'s private `_candidates`, `_plates` and `_is_valid`. The public `search` checks every route and would take far longer.
  - `--palettes K` is optional. Without it the palettes line is information only.
- **For the record:**
  - plan.md: item 20's "Left before a first night" loses the coverage script. The command is `uv run python -m scripts.night_coverage [--since STAMP] [--palettes K]`, about 35 s. On 2026-12-07 it read 50 handed-out courses: 20 of 95 placements missing, and THREE_ENTRANCE_FUNNEL has never been handed out.
  - environment.md, s57 tools: the line above.
- **Friction:**
  - The THREE_ENTRANCE_FUNNEL is the last kind in `LEVEL_DROPS` walk order. A funnel level route passes `trail_readable` (checked offline), so the line can be met. But deliver may need `--levels --with THREE_ENTRANCE_FUNNEL` to pick one.
  - CATCH, CANNON and THREEWAY rotations are missing because deliver picks only a few routes per start. A limits night will need `--with` runs aimed at the missing kinds. The table says which.
  - A scratch file named `inspect.py` in the scratchpad shadowed the standard library and broke one run.
- **Next:** The first limits night can use this as its finish line. A small helper that turns the missing list into `deliver --with ...` calls would close the loop, if Colby wants the night to aim itself.
