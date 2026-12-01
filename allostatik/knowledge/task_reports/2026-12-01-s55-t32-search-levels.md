# s55-t32 — the search places a level: launch pad, drop piece, catch below, ground route

**Status:** DONE

**In one paragraph:** with `--levels` (`generate --search --levels`, `deliver --levels`), the search starts routes on a transparent level, in the layout s55-t26 played:

- the launch pad one cell out from the level's centre;
- a DROP or SPIRAL beside it at the level's edge;
- a CATCH 6 below in the same cell;
- then the ground route, kept out from under the level and its pillars.

16,584 level candidates at depth 3, every sampled one VALID and strictly valid against Colby's set. Live: 4 generated level courses (3 DROP, 1 SPIRAL), **4 of 4 finished by burst** (29-32 sparkles): `FTYBCZW3HO`, `NLMMMXSPWR`, `FEQPDCR5RO`, `DTSNF9C6FW`. None was handed out, because deliver hands out only trail finishes and the trail reader refuses these pieces (#42). The run found a deliver bug, fixed here: its judge crashed on a course the trail reader refuses. Now the burst answers, labelled a guess, and the course is never handed out. The full suite is green: 1590.

## Open (written before the work)

- **Goal:** with `levels=True` (`generate --search --levels`), a route may start on a transparent level, as s55-t26 measured:
  - the launch pad at the level's centre;
  - beside it, on the level, a DROP or SPIRAL turned to take the marble from the pad;
  - a CATCH 6 below in the same cell, out by its side 2;
  - then the ground route as before.

  The ground route stays out from under the level and its pillars. Opt-in, so every pinned output stays.
- **Scope:** `traxgen/route_search.py`, `tests/test_route_search.py`, `traxgen/__main__.py`, `tests/test_main.py`, `scripts/deliver.py`, `tests/test_deliver.py`.
- **Budget:** 75 minutes of building; one probe boot of 4 level courses, judged by burst and frames. The trail reader refuses them (s55-t27), and `deliver` hands out only trail finishes (#42), so this is a measurement, not a delivery.
- **Done check:**
  1. *Step:* `Route.level`, the level candidates, `course_of` building the level and pillars, the flags.
  2. *True after:* level routes exist; each is VALID by the checker and strictly valid against Colby's set; pinned outputs are unchanged; the full suite is green; the live level courses finish by burst.
  3. *Miss cases:* a ground piece under the level; a pillar on a used cell; the pad off the level's footprint.
  4. *Reads:* tests, and the frames and bursts of the live run.
  5. *Check:* tests and the full suite, then bursts plus one frame.
- **Outcomes declared before any live run:** at least 3 of 4 finish by burst.

## Close

- **What changed:**
  - `traxgen/route_search.py`: `Route.level`, `level_routes`, `_with_level`, the level constants, `KIND_RANK` for the level kinds, `levels` through `search`, `_candidates` and `generate_routes`.
  - `traxgen/__main__.py`: `--levels`, and the searched-kinds note now depends on it.
  - `scripts/deliver.py`: `--levels`, and the TrailUnreadableError fix.
  - Tests in `tests/test_route_search.py`, `tests/test_main.py`, `tests/test_deliver.py`.
- **Evidence:**
  - `task_check`: in scope. Full suite: 1590 passed, 314 s.
  - 302 of 302 sampled level candidates VALID, with no validator ERROR.
  - Live run `screenshots/deliver/20261201-025512/`: four codes. The burst was read from the saved frames, since the crash came before the manifest was written. That is why no deliver.json exists for this run.
- **Declared outcome:** at least 3 of 4 finish by burst: met, 4 of 4.
- **Decisions made inside the task:**
  - Only the measured layout: the pad's port pointing straight out at the drop, the drop at the level's edge, the funnel included (it is not in Colby's set, so his palette never places it).
  - The ground route stays out from under the level.
- **For the record:**
  - `vision.md`: the generator builds courses with a transparent level, a drop or spiral and a catch, and the app plays them to the goal (by burst).
  - #42 decides whether deliver may hand them out.
  - `observations.md`: the first live run of a new kind of course found a crash in the harness that every offline test missed, because the tests' fake player never produced a refused layout.
- **Friction:** a crash after the boot cost the manifest, but the frames survived it. Deliver could write its manifest before judging. A cheap follow-up.
- **Next:** the session close.
