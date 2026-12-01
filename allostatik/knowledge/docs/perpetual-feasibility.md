# Perpetual mode: can Colby's set close a loop through the cannon?

s55-t50, 2026-12-01. Offline only: nothing here has been played in the app. Phase 3
groundwork (`vision.md`, *Where this is going*, mode 3).

## The answer

**On the board, yes.** Using only edges the checker has a measured rule for, a marble
can leave the cannon, climb 6, come back down 6 and re-enter the cannon by its side 2.
`scripts/perpetual_probe.py` finds, on the standard square, within the PRO Vertical
Starter-Set's counts:

| loop size (cannon included) | loops | with a THREEWAY | with a CATCH step |
|---|---|---|---|
| 5 | 534 | 0 | 0 |
| 6 | 11,352 | 5,424 | 0 |
| 7 | 70,169 | 35,075 | 6,174 |

(Sizes 5 and 6 from the default run, 17 s; size 7 from `--max-pieces 7`, 95 s. Rail
drops limited to the ones a rail board played; `--any-drop` widens to the checker's
5/7/8.)

**Whether it keeps going is a different question, and the checker cannot answer it.**
The checker says a loop is geometrically closed and every step is one it has seen work
once. It has no energy model, it has only ever seen a marble go through the cannon once,
and in its own terms a loop is a failure (INVALID, "loop: a route comes back to this
doorway"). See *What the checker cannot judge*.

**On the table, no.** Read the caveats before building one.

## The shortest loops, and why they can't be fed

The 534 five-piece loops are all the same shape: cannon, climb to a curve at 6, then three
short rails falling 2 each through two more curves, then a flat step back into the
cannon. For example:

```
CANNON (-5,3) r5 h0 -[climb 3 +6]-> CURVE (-2,0) r3 h6 -[rail 2 -2]-> CURVE (-2,2) r1 h4
  -[rail 2 -2]-> CURVE (-4,4) r2 h2 -[rail 2 -2]-> CURVE (-6,4) r1 h0 -> CANNON
```

None of them can hold a marble. A launch pad has to feed the loop through a piece with
two ways in and one way out. In the measured set that is a THREEWAY (sides 1, 2, 3 in,
5 out) or a CATCH (in from 6 higher by side 5 or 3, out by 2). The cannon's one entrance
is already used by the loop, and the switches are left out (below). So the shortest loop
a launch pad can feed has 6 pieces.

## The candidate

Written to `screenshots/perpetual/candidate.course` (599 bytes, sha256
`bca66224c98cb5b3d93c5eefa72963d53e93f6b34d79937168d7663b7367a145`). Regenerate with
`uv run python -m scripts.perpetual_probe --write screenshots/perpetual/candidate.course`.

| # | piece | cell | rot | height | leaves by |
|---|---|---|---|---|---|
| 1 | CANNON | (-5,3) | 5 | 0 | climbing rail, 3 cells, +6 |
| 2 | CURVE | (-2,0) | 3 | 6 | short rail, 2 cells, -2 |
| 3 | CURVE | (-2,2) | 1 | 4 | medium rail, 3 cells, -4 |
| 4 | CURVE | (-5,5) | 0 | 0 | flat step |
| 5 | THREEWAY | (-5,4) | 3 | 0 | flat step |
| 6 | CURVE | (-6,4) | 1 | 0 | flat step into the cannon's side 2 |
| - | STARTER | (-4,3) | 1 | 0 | feeds the THREEWAY |
| - | GOAL_BASIN | (-4,0) | 0 | 0 | touches nothing |

The spare goal is there because a single-pad course with no goal showed a pale play
button and did nothing (s42-t4). #28 says a goal-less board played, but that was a board
with several launch pads, so the goal is a cheap hedge. Nothing reaches it.

Uses: 1 cannon, 4 curves, 1 THREEWAY, 1 launch pad, 1 basin; 2 medium rails and 1 short;
10 small-stacker units (one curve at 6, one at 4). The validator finds no ERROR against
the set. `check_course` answers INVALID, "loop", at the doorway into (-6,4): the marble
came back to a doorway it had already crossed, and no step on the way was UNMEASURED.

Where each edge's rule comes from:

- Cannon in by 2, out by 5: D114 (s52-t21).
- The climb, 6 over 3 cells, onto a raised piece: s55-t26, landing on a raised CURVE
  in s55-t33 (one run).
- Short rail falling 2 and medium rail falling 4 between curves: drops a rail board
  played (`route_search.RAIL_DROPS`, s55-t11).
- THREEWAY entered by side 3 (from the loop) and by side 1 (from the pad), out by
  5: s55-t21, each side once.
- A curve stepping into the cannon's side 2: D114's runs fed the cannon from a launch
  pad beside it. A curve beside it is the checker's generalization, not a run.

## What the checker cannot judge

1. **The physical cannon is not an energy source.** This is the main caveat, and it
   comes from physics, not from this project's measurements (my understanding of the
   real piece; low confidence on the details, none needed for the conclusion). The
   GraviTrax cannon is a magnetic linear accelerator. A marble rests against the magnet
   on the far side. When another marble hits the near side, the resting one is fired.
   The energy comes from the incoming marble being pulled into the magnet, and that
   marble then stays stuck to it. Getting the energy back means pulling the stuck
   marble off, which is the builder's hand. So on the table:
   - a lone marble does not fire itself: the cannon needs a second marble waiting;
   - each shot leaves a marble stuck to the magnet, so the cannon stops after its
     staged marbles are used up;
   - no passive layout on the table runs forever. Friction loses energy every lap and
     nothing in the set puts it back.

   Perpetual mode on the table needs a powered piece, such as one of the battery-driven
   lifts in the POWER line, outside Colby's set. That is a scope question for
   `vision.md`'s *Beyond the starter set*, and Colby's call.
2. **The app's cannon is not the table's.** s55-t26 measured a *lone* marble going up the
   climb in the app, which the magnet would not do on the table. So the app's simulation
   adds energy at the cannon on its own. Whether it does that on every lap, and whether
   the app stops a run after a time limit, are unmeasured. That is what the live
   experiment below tests.
3. **Momentum.** The checker has no speeds. On lap 2 the marble reaches the cannon
   after falling 6, faster than it rolls off a launch pad. Whether a faster arrival
   changes the shot, or whether a lap loses enough speed to stall on a flat step, is
   physics the graph does not hold.
4. **The checker calls a loop a failure.** Perpetual mode needs a verdict that says
   "closed loop, every step measured". `check_course` already reaches that point, as an
   INVALID whose reason starts with `loop:`. The probe reads that reason
   (`is_checker_loop`). Making it a status of its own is a design decision for Phase 3,
   not this task's.
5. **Switches and second laps.** A passing marble flips a switch's lever (D103), so lap
   2 meets a different piece than lap 1. The checker reads a second visit UNMEASURED,
   and the probe leaves switches out. A switch could make a loop that alternates between
   two paths. That needs #31 and #27's switch-state search first.
6. **Levels.** The only measured way onto a level piece is a falling rail (s55-t28), and
   a DROP piece needs a CATCH 6 below it. The climb lands at 6, the same height as the
   level, so the probe leaves levels out. A level loop would need a cannon climbing more
   than 6, and that is unmeasured.

## The cheapest live experiment

One upload, one play, one boot: the main session runs it, not this task.

1. Upload `candidate.course` and play it on `probe_finish_frames`. Its capture stops
   after `MAX_SECONDS = 60` and records `settled: false` if the stop square is still
   showing.
2. Read three things from the frames: the stop square at 60 s; the trail, which should
   trace the loop more than once if the marble laps; and the cannon, if it is held there.
3. Outcomes, declared before the run:
   - **The app cycles:** `settled: false` at 60 s, with the trail around the loop. A
     lap is about 6 pieces and 3 rails, a few seconds, so 60 s is many laps. This is
     the result that makes perpetual mode an app-only goal worth building.
   - **One lap, then held:** the run ends with the marble stopped at the cannon's side
     2. The app's cannon fires once per marble, or needs a resting marble the way the
     table does.
   - **Lost on the way:** the run ends with the marble off the track, the red hexagon
     (#30) where it stopped. Some edge holds for one pass but not at lap speed.

   The burst cannot help, because nothing in the loop is a goal.
4. If it cycles, the follow-up is a decision for Colby: the checker gets a LOOP verdict,
   and the search gets a "perpetual" mode. Both are app-only claims until a powered
   piece enters the palette.
