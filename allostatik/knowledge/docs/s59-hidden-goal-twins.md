# Can a hidden-goal course be checked through a turned twin? (s59-t55)

Written 2026-12-19. Nothing here is decided. The proposal at the end is for Colby.

Update 2026-12-20 (s59-t62): the plan played on 2026-12-19. The results are in the last section, *What the plan showed*. Everything above that section stands as it was written before the play.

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

## What the plan showed (played 2026-12-19)

Written 2026-12-20 (s59-t62). Nothing here is decided. The proposal at the end is for Colby. The labels are the same as above: *measured*, *inferred*, *guess*. *Seen* means a saved crop shows it.

### In short

The plan played on 2026-12-19 from 22:37, night `20261219-223734`. All 46 plays loaded. 34 of the 37 twins read as declared. Three twins read missed. In all three the marble reached the goal, and the reader misread the picture. It misread it in two different ways. One of the three is a control pair, so by the outcome declared before play, twins verify nothing as the reader stands.

### The four rounds

Counted with `grep -c` from `screenshots/night/20261219-223734/round_01_judge.txt` to `round_04_judge.txt`.

| Round | Plays | Pairs | What the judge printed |
|---|---|---|---|
| `twins-controls-flat` | 10 | 5 | 5 of 5 SAME as the original. |
| `twins-controls-level` | 11 | 7 | 6 of 7 SAME. 1 DIFFERENT: `AMZOSGFDGO`, the funnel course turned 180 degrees. |
| `twins-bucket` | 12 | 12 | 10 twins read finished. 2 read missed: `YT4A9TV4UK` and `NXES54XAFM`. |
| `twins-height` | 13 | 13 | 13 of 13 SAME. The 10 known finishes read finished and the 3 known misses read missed. |

No pair was VOID and no twin was NO READING. The three level twins at 180 degrees all played, so the app accepts a level standing on its other three corners.

The 30 twins that read finished all say "1 of 1 trails end in a goal". The 4 twins of known misses say "1 of 1 trails end outside a goal". Only the three below say "1 of 2".

### The 10 bucket courses whose twin read finished

From `round_03_judge.txt`. Every twin is turned 120 degrees. The shape column is measured from the pinned courses.

| Original | Twin | Drop piece |
|---|---|---|
| `WRHWR4OWJN` | `SI7CVUGE7F` | SPIRAL |
| `5G54M37F4X` | `KEFKLJ7PWO` | SPIRAL |
| `AE9JFGXT6M` | `HVJME5FVCV` | SPIRAL |
| `FJ3Q3YSONC` | `EBR8M8C8LL` | SPIRAL |
| `E6YBPSFZ9B` | `AQNBHFD6BM` | DROP |
| `MZUAK96LU6` | `YISEUA96ZJ` | funnel |
| `XTXHVSYP2F` | `BWZO2ENQ9T` | DROP, fed by a rail |
| `GMLEHTJNTT` | `TN8JZOT7SO` | funnel, fed by a rail |
| `XM353ZDJNJ` | `RIC8GKOU9D` | funnel, fed by a rail |
| `ASIDD278PF` | `48OQNACVA2` | DROP |

The 12 bucket courses are 10 different builds (measured: two pairs are equal but for the title). `GMLEHTJNTT` and `XM353ZDJNJ` are one build. `VJ4CM76ARU` and `TV7WBR7QUI` are one build, the only SPIRAL fed by a rail. That build is the one that read missed, both times.

These 10 readings are the reader's alone. This task did not look at their frames.

### The three that read missed

The judge's lines, cut to the twin's part:

```
level_funnel_switch@180: [...] twin AMZOSGFDGO: missed (1 of 2 trails end outside a goal; burst finished, 9 sparkles [AMZOSGFDGO]) -> DIFFERENT from the original
bucket_VJ4CM76ARU: [...] twin YT4A9TV4UK: missed (1 of 2 trails end outside a goal; burst finished, 10 sparkles [YT4A9TV4UK]) -> the twin MISSED: the rules pass a course whose twin misses
bucket_TV7WBR7QUI: [...] twin NXES54XAFM: missed (1 of 2 trails end outside a goal; burst finished, 30 sparkles [NXES54XAFM]) -> the twin MISSED: the rules pass a course whose twin misses
```

**Why two trails on a course with one marble.** A level course draws its marble's path in two stretches. The first is on top of the level, from the launch pad into the drop piece. Then the marble falls out of sight. The second is on the ground, from the CATCH to the goal. The reader is built to leave the first stretch unjudged: a trail that ends at a drop piece has handed its marble on. In these three runs it judged the first stretch as a trail of its own. That stretch never ends in a goal, so the run read missed. No launch pad sent out two marbles, and no piece drew a forked trail.

The burst is not used as evidence below (D117). The evidence is the reader's own numbers for the second stretch, and the saved frames.

#### `AMZOSGFDGO`: the funnel course turned 180 degrees

What the reader walked in the last frame (measured):

| Stretch | Pixels | Starts | Ends |
|---|---|---|---|
| On top of the level | 1,913 | (1568, 520), 38.5 px from the pad's point. The pad's raised top hides the first part (seen). | (1657, 517), in the funnel's bowl, 14.0 px from the funnel's column. |
| On the ground | 1,313 | (1651, 563), 16.6 px from the CATCH's point, at the edge of the level's plate (seen). | (1749, 472), on the basin's floor, 16.3 px from where the basin is drawn. The in-goal cut is 45 px. |

What `read_run` returned: two ends, both given to the pad. One is (1749, 472), in the goal. The other is (1568, 520), 181.7 px from the goal. The CATCH got no trail. So the run read "1 of 2 trails end outside a goal".

The end at (1568, 520) is where the first stretch *starts*. The reader read that stretch backwards. Three things had to be true together (measured):

1. The two stretches are drawn 27.2 px apart. The reader joins pieces up to 12 px apart (`GAP_PX`), so it walked two trails.
2. The ground stretch starts 108.4 px from the pad. That is inside 140 px (`NEAR_PX`), and `trail.read` asks the pads before the CATCHes (lines 390-399). So the pad got the CATCH's trail.
3. With no trail left for the CATCH, `trail.read` lines 400-414 look for a pad's trail that is joined to the CATCH's: one that ends in a drop piece's column and starts more than 31.2 px (`HANDOFF_PX`) from every pad and CATCH. That rule (s55-t70) is meant for one trail that runs pad, drop piece, goal. The first stretch here ends in the column and starts 38.5 px from the pad. The rule took it for a joined trail and moved its end to its other end.

`trail.judge_trail` lines 582-586 then counted that end as a trail outside a goal.

The check that these lines alone make the miss (measured, nothing on disk changed): with `NEAR_PX` set to 100 in memory, the CATCH keeps its trail, and the same frames read "1 of 1 trails end in a goal".

**By eye.** In `AMZOSGFDGO_goal_07_08_09_10_last.png` the marble rolls into the basin in frame 07. It rests against the basin's far rim in frames 08, 09 and 10. In the last frame the trail ends on the basin's green floor. `AMZOSGFDGO_before_08_last.png` shows both stretches. Between them a faint strip runs from the bowl's hole to the plate's edge, where the marble fell. The reader does not count the faint strip as trail.

**The same reading on the original and on the 120-degree twin** (measured; crops `3QVD26IUAY_before_09_last.png` and `WWJ8OBU9EK_before_08_last.png`):

| Run | The marble leaves the CATCH heading | Gap between the stretches | Trails walked | Reading |
|---|---|---|---|---|
| `3QVD26IUAY`, the original, replayed | left across the screen | 8.1 px | 1, of 3,492 px | finished, 8.2 px from the basin |
| `WWJ8OBU9EK`, 120 degrees | up the screen | none, one piece | 1, of 2,675 px | finished, 18.5 px from the basin |
| `AMZOSGFDGO`, 180 degrees | right across the screen | 27.2 px | 2 | missed |

The funnel's bowl is drawn 50 px up the screen from its CATCH. At 120 degrees the marble leaves the CATCH up the screen, behind the bowl, so the two stretches touch. At 0 degrees it leaves 8 px under the bowl's trail, inside the joining gap. At 180 degrees it leaves to the right, and the solid trail starts at the plate's edge, 27 px from the bowl's trail. With one trail the reader takes the end far from the pad, which is the goal. With two trails it has to tell the stretches apart, and here it got that wrong.

The 180-degree turn is not the cause by itself. The DROP and SPIRAL twins at 180 degrees read finished, one walked trail each.

**Verdict: the marble reached the goal.** Measured: the ground stretch ends 16.3 px from the basin. Seen: the marble at rest in the basin in three frames. Inferred: nothing leads out of a GOAL_BASIN.

#### `YT4A9TV4UK` and `NXES54XAFM`: the SPIRAL fed by a rail, turned 120 degrees

The originals `VJ4CM76ARU` and `TV7WBR7QUI` are the same course but for the title, and both twins use the same turn: 120 degrees, slide (-3, 5) (measured, `tests/test_probe_twins.py`). So this is one picture, played twice.

What the reader walked in the last frame (measured):

| Twin | Stretch | Pixels | Starts | Ends |
|---|---|---|---|---|
| `YT4A9TV4UK` | On top | 2,215 | (1801, 472), 47.5 px from the pad's point | (1607, 522), the left rim of the SPIRAL's bowl, 36.2 px from its column |
| | On the ground | 918 | (1632, 561), 24.9 px from the CATCH's point | (1718, 603), 21.2 px from the goal rail's point |
| `NXES54XAFM` | On top | 2,304 | (1801, 472), 47.5 px from the pad's point | (1601, 515), the left rim of the bowl, 41.6 px from its column |
| | On the ground | 984 | (1633, 559), 25.8 px from the CATCH's point | (1725, 607), 13.9 px from the goal rail's point |

Here the reader gave each stretch to its right owner. The ground stretch is the CATCH's, and it reads in the goal. The miss comes from one rule, `trail.judge_trail` lines 567-573. A pad's trail counts as handed on only when it ends within 31.2 px (`HANDOFF_PX`) of the drop piece's column. The column is the piece's screen point and one cell step straight up the screen (`drop_column`, lines 273-277). In this picture the marble comes in along the rail from the right. Its trail ends at the far rim of the bowl, on the left, 36.2 and 41.6 px from the column. That is 5 and 10 px outside the band. So the first stretch is not handed on, and lines 582-586 judge it as a trail that ends 158.1 and 167.1 px from the goal.

The check (measured, nothing on disk changed): with `HANDOFF_PX` set to 45 in memory, both runs read "1 of 1 trails end in a goal".

**By eye.** In `YT4A9TV4UK_before_03_05_last.png` the marble sits at the closed end of the goal rail in frames 03 and 05, and the last frame's trail ends there. In `NXES54XAFM_before_03_06_last.png` the marble sits at the closed end of the rail in frame 03, and the trail ends there in the last frame.

**The original's own runs** (`screenshots/deliver/20261207-224309/VJ4CM76ARU` and `20261207-231939/TV7WBR7QUI`, measured). The goal is hidden there, so both are no verdict. The reader walked one trail in each: the ground stretch is under the level's plate. The rail comes in from the upper left. The first stretch ends 13.5 and 12.5 px from the column, inside the band.

**Other legal turns of this build** (computed with `probe_twins.visible_twins`; nothing was uploaded). The build has a legal twin with its goal in view at 60, 120, 180 and 240 degrees, and none at 300.

| Turn | The marble enters the SPIRAL heading | Pad to CATCH on screen | What a played run says |
|---|---|---|---|
| 0, the original | right and down | 214 px | The first stretch ends 13 px from the column, inside the band. The goal is hidden. |
| 60 | down the screen | 173 px | Not played. |
| 120, played | left | 216 px | The first stretch ends 36 and 42 px from the column, outside the band. |
| 180 | left and up | 164 px | Not played. |
| 240 | up the screen | 80 px | Not played. |

Whether 60 or 180 degrees would be read right cannot be computed. The band is fixed on the screen. Where the trail ends in the bowl depends on the side the marble comes in by, and only two sides have been played. At 240 degrees the pad stands 80 px from the CATCH and 78 px from the goal, inside 140 px. Inferred: the pad would get the CATCH's trail there, which is the first half of `AMZOSGFDGO`'s misread. Guess: 240 degrees trades one misread for the other.

**Verdict for `YT4A9TV4UK`: the marble reached the goal. Verdict for `NXES54XAFM`: the marble reached the goal.** Measured for each: the CATCH's trail ends 21.2 px and 13.9 px from the goal rail, travelling in direction 2, the direction that rail catches. Seen for each: the marble at rest at the rail's closed end.

### What it means

**By the declared outcome.** `twins-controls-level` declared that a twin that reads missed beside an original that finished means no level twin verifies anything. One control pair differs. So, as the reader stands, twins verify nothing. None of the 10 bucket twins that read finished is verified by it. This analysis does not soften that.

**What the frames add.**

- The declared failure named two possible causes: a turn changes what the app plays, or what the reader reads. It is the second. The app played all three marbles into their goals. Of the 25 pairs with a known ending, 24 read the same turned, and the 25th twin is seen to finish.
- The bucket round was declared to count only if every level control at the twin's angle passed. At 120 degrees all three passed. The bucket still misread at 120 degrees, on the one shape the controls lacked: a level fed by a rail. *The boards* above named that gap before the play.
- The judge's line "the rules pass a course whose twin misses" is wrong for both bucket twins. Nothing here is a reason to reject `VJ4CM76ARU` or `TV7WBR7QUI`.
- The reader erred toward missed three times. It read no known miss as finished: the 4 twins of known misses all read missed.

**Other readings held by a pixel** (measured; named here, not fixed).

- `WWJ8OBU9EK`, the 120-degree control that passed. Its trail breaks where it passes behind the switch. The two pieces are 12.0 px apart, and the reader joins pieces up to 12 px apart.
- `YAKZK3KVA9` and `F5WFRCWE6I`, two of the height round's three known misses. They read missed because the reader read the pad's trail backwards, by the same lines 400-414. Their trails end inside the column's band by less than half a pixel (31.19 and 30.75 px, against 31.23). Inferred: without those lines they would read cannot tell, which the declaration also allowed.
- The two original runs of the rail-fed SPIRAL build, under the codes `VJ4CM76ARU` and `TV7WBR7QUI`. The reader read `VJ4CM76ARU`'s trail backwards and not `TV7WBR7QUI`'s. The trail starts 35.7 px from the pad in the first and 27.4 px in the second, either side of 31.2. Both runs are no verdict anyway, because the goal is hidden.

The reader tells the two stretches apart by three fixed screen distances: 12, 31.2 and 140 px. They were set on courses in the one orientation the search builds. A turn draws the same pieces from another side, and the distances stop fitting.

### The proposal, for Colby

Not decided here.

1. **For now.** Count the bucket round as sightings. 10 twins read finished, and 2 more are seen to finish in the crops. Label nothing *verified by twin*.
2. **To make twins usable, change how the reader tells the two stretches apart.** This is a future task, and it changes the grader, so it is your gate. Two rules would change.
   - *Who owns a trail.* A trail that starts in a CATCH's own cell belongs to that CATCH, before any pad is asked. The three ground stretches here start 16.6, 24.9 and 25.8 px from their CATCH. Then lines 400-414 do not fire on the pad's trail.
   - *What counts as handed on.* When the CATCH has a trail of its own, the pad's trail is the stretch before the drop, wherever in the bowl it ends. The other way is to measure each drop piece's bowl on `before.png` and make the band that wide.
   - The change is held to three things. Every labelled run on disk reads as it does today. The 4 known misses in this plan still do not read finished. The three tests added by this task fail, and are then pinned to the new reading.
3. **Then play new controls, with the outcomes declared first.** Reading these same frames again after the change is the weaker proof, because the change would be made with these frames in view. The new controls need a level fed by a rail, and each drop piece at 120, 180 and 240 degrees.
4. **Without a reader change, no list of safe turns exists.** The misreads come from where the trails fall on the screen, and the layout does not predict that. One narrower rule is possible in `probe_twins.pair_verdict`: count a twin only when it reads "1 of 1 trails end in a goal", and call a missed reading with more trails than marbles NO READING. It would remove these three false misses. It would leave the readings that hold by a pixel.

The pick: 2, then 3. Both misreads are one fault, the reader guessing which stretch is which from fixed distances. Option 4 hides that fault and leaves it in every level reading, turned or not.

### How to check this

- `uv run pytest -n 0 tests/test_probe_twins.py -k "read_missed or one_build"` runs four tests. Three are *characterization tests*: each pins what the reader says today about one saved run, right or wrong. Here the pinned reading is wrong, and each test says so. When the reader changes and reads these runs finished, the tests fail. That failure is the cue to pin the new reading. The fourth test checks that the two bucket originals are one build. The three skip on a machine without the frames.
- The frames are in `screenshots/finish_frames/<twin code>/`: `before.png`, `after_NN.png` and `frames.json`.
- The crops and the scripts that printed these numbers are in `/private/tmp/claude-501/s/526551741206/scratchpad/t62/`. That folder is temporary. Each crop is one box cut from the named frames, drawn three times larger:
  - `AMZOSGFDGO_before_08_last.png`: x 1500 to 1820, y 430 to 620; `before`, frame 08, frame 19.
  - `AMZOSGFDGO_goal_07_08_09_10_last.png`: x 1620 to 1820, y 430 to 620; frames 07 to 10 and 19.
  - `YT4A9TV4UK_before_03_05_last.png` and `NXES54XAFM_before_03_06_last.png`: x 1570 to 1880, y 440 to 660; `before`, frames 03 and 05 (03 and 06 for `NXES54XAFM`), frame 13.
  - `WWJ8OBU9EK_before_08_last.png`: x 1450 to 1700, y 250 to 470; `before`, frame 08, frame 19.
  - `3QVD26IUAY_before_09_last.png`: x 1060 to 1380, y 530 to 780; `before`, frame 09, frame 19.
