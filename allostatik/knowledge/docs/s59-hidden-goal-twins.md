# Can a hidden-goal course be checked through a turned twin? (s59-t55)

Written 2026-12-19. Nothing here is decided. The proposal at the end is for Colby.

Each claim carries a label. *Measured* means a command printed it today. *Inferred* means it follows from the code or from a measured fact. *Guess* means neither.

## In one paragraph

Every goal-hidden course on disk, and every one in a sample of the search, has a twin whose goal the camera can see. A twin is the same course turned on the board. Turning by 120, 180 or 240 degrees always worked. Sliding the course without turning it never did. Nothing has been played yet. 37 twins are uploaded and a night plan is ready. It plays known courses beside their twins first, because this project has twice assumed a symmetry and been wrong.

## The question

A course whose goal the camera cannot see goes in the goal-hidden bucket. It is labelled unverified valid, never verified. Colby's idea (call 5): "verify those courses by moving the course where we can see it".

Two questions follow.

1. If the course is turned on the board, can the camera see the goal?
2. Does the app play a turned course the same way?

The first is answered below, offline. The second cannot be answered offline. The boards measure it.

## What a twin is

A twin is the same pieces, rails, level and pillars, moved together. The whole course turns by a multiple of 60 degrees and slides to a new place. Each piece's rotation and each rail's side turn with it. Heights stay. The plates do not move.

The camera does not move either. It draws higher things further up the screen. A level's see-through plate is drawn over whatever sits just up the screen from it. Turn the course and the goal comes round to another side of the level.

A twin counts only if three things hold.

- **Legal.** Every cell the twin touches is a cell the search itself builds on: buildable (D066) and clear of the toolbar. The validator finds no error.
- **The same course to the checker.** `check_course` gives the same answer, and asks every piece the same questions with the same answers, each turned. Measured for all 37 pairs in `tests/test_probe_twins.py`.
- **In view.** The trail reader's own test says the goal is not hidden. This is `trail.layout_and_hidden` and `trail.goals_under_level`, the two tests `read_run` uses.

A mirror image is not a twin. The set has no mirror-image CURVE or CATCH, and a left switch's mirror image is a right switch (measured from the checker's piece tables, `probe_twins.chiral_kinds`). A course file stores each tile as a kind and a rotation. So a mirrored course would be built from different pieces.

## The counts

Both counts ask the reader's own test, never a stored label.

**On disk.** `uv run python -m scripts.probe_twins`, a few minutes. Measured 2026-12-19, while a night was adding runs.

- 306 courses have a judged run. The reader reads 304 of them.
- The goal is hidden on 25. 7 are under a level's plate. 18 are under the raised part of the route.
- 22 of the 25 are VALID by the rules. Those are 12 deliver courses and 10 height boards. The other 3 are height boards known to miss.
- The 12 deliver courses are the 10 the task named plus `XTXHVSYP2F` and `ASIDD278PF`.

| Turned by | Hidden courses with a visible twin |
|---|---|
| 0 degrees (a slide alone) | 0 of 25 |
| 60 degrees | 13 of 25 |
| 120 degrees | 25 of 25 |
| 180 degrees | 25 of 25 |
| 240 degrees | 25 of 25 |
| 300 degrees | 17 of 25 |

**In the search.** `uv run python -m scripts.probe_twins --search 7`, a few minutes. Measured.

- The search walks 73,896 level routes at deliver's depth (3 pieces, 1 rail). The command checked every 7th: 10,557, all VALID.
- The goal is hidden on 1,883 of them, about 18%. 928 are under a level's plate. 955 are under the raised route.
- A visible twin exists for 1,883 of 1,883. At 120, 180 and 240 degrees: all 1,883. At 60 degrees: 1,108. At 300 degrees: 1,060. With a slide alone: 0.

Two limits on that count.

- It samples the routes the search walks, evenly. It does not sample what deliver picks.
- It leaves out flat and rail routes. Inferred from the reader's code: without a level and a drop piece, neither test can call a goal hidden.

## What a turn changes that no course built here has had

These are why the second question needs boards.

- **The launch pad's rotation.** The search always builds the pad at rotation 0. Turned 120 or 240 degrees, the pad points its three ports the same three ways. Turned 60, 180 or 300, it points them the other three ways.
- **The level's corners.** Every level the search and the height boards build stands on pillars at its NE, W and SE corners (inferred from `route_search.LEVEL_PILLARS` and the measured twins). Turned 120 or 240 degrees it keeps those corners. Turned 60, 180 or 300 it stands on SW, E and NW. A pillar left behind would stand under the drop piece, which the checker refuses.
- **Which plate each piece is addressed on,** and where the route crosses from plate to plate.

All 25 hidden-course twins on the boards are turned 120 degrees. That is the turn that changes least. Guess: the app does not care about any of the three. The project has guessed that way about symmetry twice and been wrong twice.

## The boards

`scripts/probe_twins.py` holds 37 pairs in four boards. Each pair is one original and one twin. The 37 twins are uploaded and their codes are pinned in the script. `uv run python -m scripts.probe_twins --boards` lists them.

`scripts/night_plans/s59-twins.json` plays one board per round, 46 plays in all, about an hour by the runner's estimate. It uploads nothing.

| Round | Plays | What it holds |
|---|---|---|
| `twins-controls-flat` | 10 | 5 verified flat and rail courses, each replayed just before its twin. One twin at each of 60, 120, 180, 240 and 300 degrees. |
| `twins-controls-level` | 11 | 3 verified level courses (DROP, SPIRAL, funnel), each replayed before its twins at 120 and 180 degrees. And deliver's planted level miss `9SJW2ZA42P` before its twin at 240. |
| `twins-bucket` | 12 | The 120-degree twin of each of the 12 deliver courses in the bucket. |
| `twins-height` | 13 | The 120-degree twin of each of the 13 hidden-goal height boards. 10 are known finishes and 3 are known misses. |

A **control** is a course whose ending is already known. It is there so a surprising twin can be told from a broken method. The outcomes were written into the plan before any play. In short:

- **Pass.** A control pair reads the same both ways. The verified courses finish and so do their twins. The planted miss misses and so does its twin.
- **Fail.** The original reads as known and its twin reads the other way, or the twin's play button is pale. Then a turn changes what the app plays, or what the reader reads. Twins of that kind verify nothing.
- **Void.** The original itself does not read as known this time. That pair says nothing about the twin. Replay it.
- **No reading.** The reader cannot tell on the twin. That is not a pass.

After a round, `uv run python -m scripts.probe_twins --judge controls-level` (or `controls-flat`, `bucket`, `height`) prints one line per pair: the original, the twin, and SAME, DIFFERENT, VOID or NO READING.

The height round is the sharpest test of the idea. Its 13 originals have hidden goals and known endings. If the 10 finishes' twins read finished and the 3 misses' twins do not, a twin tells a hidden finish from a hidden miss. If a known miss's twin reads finished, twins are not safe.

One gap in the controls. No control is a level fed by a rail, where the pad stands off the level. No such course on disk is verified by trail, so there is no known original to pair. 5 of the 12 bucket courses and 9 of the 13 height boards have that shape (measured from the pinned courses). The height round's known endings are the only check on it.

The bucket round is what the idea is for. With the controls passed, a twin read finished is the first time anyone sees that course end in its goal. A twin read missed says the rules pass a course that does not finish.

## Layered runs

Colby's second idea: "multiple layered runs to verify". The cheap form is the lower layer alone. Take away the level, its pillars and the pad. Put a launch pad where the CATCH stood, pointing the way the CATCH lets the marble out. The goal is then in plain view.

Measured, by the same two commands: the lower layer alone is a VALID course in view for 25 of 25 hidden courses on disk and 1,883 of 1,883 in the search sample.

It is the weaker check. The 25 include the 3 height boards known to miss. Their lower layer is fine. Their fault is upstairs: a rail that rises 1, and the marble bounces back. A lower-layer run would have passed all three. It also starts the marble from a pad, not from a fall through a drop piece. So it shows the ground route is joined up. It does not show this course finishes.

No turn failed anywhere in these counts, so nothing needs the lower layer yet. No boards were built for it.

## The proposal, for Colby

Not decided here. Both parts wait on the control rounds.

1. **For courses already in the bucket.** If every control pair passes at an angle, a goal-hidden course whose twin at that angle is read finished by the trail reader could be labelled *verified by twin*. The label would name the twin's code and angle. Cost: one upload and one play per course.
2. **For new courses.** deliver could turn a candidate whose goal is hidden before it uploads it, and hand out the twin. The twin is then verified by its own run, like any other course. This needs less from the controls. It needs only that the app plays turned levels at all. Inferred from the counts: it would keep nearly every level course out of the bucket. It would change `scripts/deliver.py`, which this task did not touch.

## What stays unverifiable

- A twin's finish is a second run of the same build from another side. It is not the original run. If the controls show any difference at an angle, no twin at that angle counts.
- A twin the reader cannot tell verifies nothing. A goal rail reached against the way it catches is one such case, on a twin as on any course.
- Every count here is for one level over one CATCH, at deliver's depth, on the standard square. A bigger course may fit nowhere once turned. `turn_course` refuses walls, and no twin was tried with stacker towers or a small level.
- A course with no visible twin at any angle would stay in the bucket. None was found on disk or in the sample.

## Before playing it

- A night was running when this was written (`s59-overnight.json`, until 07:00). The twins plan is not part of it.
- Dry run first: `uv run python -m scripts.night --plan scripts/night_plans/s59-twins.json --until HH:MM --dry-run`. It accepted the plan on 2026-12-19: 4 rounds, 0 uploads.
- Play the two control rounds before reading anything into the other two.
