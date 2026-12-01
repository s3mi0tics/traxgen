# s55-t50 — Phase 3 groundwork: can Colby's set build a perpetual loop now that the cannon climbs?

**Status:** DONE

**In one paragraph:** on the board, yes. Every step can be one the checker has measured, within Colby's set: the cannon, its climb of 6, curves, a THREEWAY, a CATCH and falling rails at drops a rail board played. `scripts/perpetual_probe.py` finds 534 five-piece loops through the cannon, 11,352 of six and 70,169 of seven on the standard square. The five-piece loops can't hold a marble, because nothing in them lets a launch pad merge in. The shortest loop a pad can feed has six pieces and a THREEWAY. It is written as `screenshots/perpetual/candidate.course`, and `check_course` reads it as "loop" with no unmeasured step. On the table it will not run forever: the magnetic cannon is not an energy source, and nothing else in the set adds energy. In the app, a lone marble already went up the climb (s55-t26), so the app adds energy at the cannon. Whether it does that lap after lap is what one live run would show. The answer, the candidate and that experiment are in `allostatik/knowledge/docs/perpetual-feasibility.md`.

## Open (written before the work)

- **Goal:** Offline: with the measured rules (cannon climbs 6 over 3 cells; rails fall up to 5/7/8; flat pieces), search for a closed loop that returns a marble to a cannon, and write down what blocks one (energy, the cannon needing a second marble, rail counts). Second wave of parallel tasks after Colby's "use it all"; own worktree, disjoint scope.
- **Scope:** scripts/perpetual_probe.py, tests/test_perpetual_probe.py, allostatik/knowledge/docs/perpetual-feasibility.md.
- **Budget:** 60 minutes, no renders by the agent.
- **Done check:**
  1. *Step:* as the goal.
  2. *True after:* A stated answer with the loop candidates found or the blocking facts, each cited.
  3. *Miss cases:* a claim without its evidence; a file outside scope touched.
  4. *Reads:* named in the close.
  5. *Check:* `task_check` in the worktree before merge, plus the full suite after merge.
- **Outcomes declared before any live run:** none by the agent.

## Close

- **What happened:** a depth-first search from every cannon placement on the standard square (the cannon at ground, its climbing rail first), over flat steps, catch steps and falling rails, closing on a flat step into the cannon's side 2. Each found loop is then fed: a launch pad is tried beside each THREEWAY or CATCH in it, and the course is kept only if `check_course` answers INVALID with reason `loop:` and the validator finds no ERROR against the set, the goal rules aside. The checker is the referee for "every edge measured": an UNMEASURED step anywhere on the walk would have ended the walk before the loop was found.
- **What changed:** `scripts/perpetual_probe.py` (new), `tests/test_perpetual_probe.py` (new, 11 tests), `allostatik/knowledge/docs/perpetual-feasibility.md` (new). Also, outside the repo's tracked files: `screenshots/perpetual/candidate.course` (gitignored), 599 B, sha256 `bca66224c98c...`.
- **Evidence:**
  - Probe, default run (`--max-pieces 6`, 17 s): 534 loops of 5 pieces, 11,352 of 6. `--max-pieces 7` (95 s, scratch run): 82,055 total, 6,174 of them using a CATCH step.
  - Candidate: `check_course` returns INVALID, `loop: a route comes back to this doorway`, at (-6,4) side 5. `validate` against PRO_VERTICAL_STARTER_SET returns nothing.
  - `tests/test_perpetual_probe.py`: 11 passed. The tests check net height 0, that heights follow edges, that every edge is a measured kind with a played drop, that no two pieces share a cell, the set's counts, and no loops without a cannon or a medium rail. They also check that a fed loop is a checker loop that round-trips, and that the spare goal keeps the loop. A mutation test lifts the climb's landing piece by 1, and the checker then reads "climbing 7 over 3" as UNMEASURED. On its first try that mutation tripped a different UNMEASURED reason; asserting on the reason caught it.
  - ruff: clean. `task_check`: in scope, 4 files changed since open commit 2570908, all declared. Full suite: 1564 passed, 53 skipped, 1 deselected, 310 s.
- **Decisions made inside the task:**
  - The probe uses only the rail drops a rail board played (2, 5 / 4, 7 / 5, 8, nonzero). `--any-drop` gives the checker's wider range.
  - Switches are left out, because a lap flips the lever (D103). Levels are left out, because the climb lands at the level's own height.
  - A rail into the cannon is unmeasured, so the loop closes on a flat step.
  - The written candidate gets a spare GOAL_BASIN that touches nothing, as a hedge against the pale button s42-t4 saw on a goal-less single-pad course.
  - The cannon always stands at ground. A raised cannon only spends stackers.
  - The script reuses `route_search`'s private `_steps`, `_raised` and `_rail_end` rather than copying them, the same way `height_pieces` imports `_steps`.
- **For the record:**
  - `vision.md`, Perpetual: the set can close a measured loop through the cannon (6 pieces at the shortest that a pad can feed). The table cannot run one forever: the magnetic cannon is not an energy source. So perpetual mode on Colby's set is an app-only goal unless a powered piece joins the palette. That is Colby's scope call, under *Beyond the starter set*.
  - `plan.md`, new open question: does the app's cannon fire a marble on every lap? *Cheap test:* the experiment in `perpetual-feasibility.md`. Upload `candidate.course`, play it on `probe_finish_frames`, and read `settled` at its 60 s cap, plus the trail. Declared outcomes are in the doc.
  - `plan.md` or a decision row, when Phase 3 starts: the checker's `loop:` INVALID is what a perpetual verdict would be built on. A LOOP status is a design decision, not made here.
- **Friction:**
  - The first full run took 7 minutes. Nearly all of it went to `is_buildable` recomputing half-hole cells on every call. Caching the usable cells once brought it to 17 s.
  - A compound shell command was refused by the worktree guard. Splitting it worked.
- **Next:** the main session runs the live experiment, or Colby decides the powered-piece scope question first.
