# Can a hidden-goal course be checked through a turned twin? (s59-t55)

Written 2026-12-19. Nothing here is decided. The proposal at the end is for Colby.

Update 2026-12-20 (s59-t62): the plan played on 2026-12-19. The results are in the section *What the plan showed*. Everything above that section stands as it was written before the play.

Update 2026-12-20 (s59-t63): the two reader rules proposed in *What the plan showed* are built on branch `s59-t63`, not merged. What they change is in the section *The reader fix*. It ends on a question for Colby.

Update 2026-12-21 (s59-t68): a reviewer read that branch and found the second rule too wide. The rule now has a limit, on branch `s59-t68`, not merged. The last section, *What a reviewer found, and the guard*, says what it is, what it costs and what stays open. Three sentences of *The reader fix* are corrected in place and marked, and one edge is added to it.

Update 2026-12-23 (s59-t78): a second reviewer read branch `s59-t68` and found a drawn miss the guard still read finished, and four false or stale statements in this note. The reader changed in three places on branch `s59-t78`, not merged. The last section, *What a second reviewer found*, says what closed, what stays open and what no saved run can show. The sentences it corrects in the two sections before it are marked in place. A mutation review of `s59-t68` and a finding about the planted level miss arrived during the task and are folded into that section.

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

## The reader fix, on branch s59-t63 (for Colby)

Written 2026-12-20 (s59-t63). Nothing here is merged. The change is on branch `s59-t63` only, in `traxgen/trail.py`. The labels are the same as above: *measured*, *inferred*, *guess*. *Seen* means a saved crop shows it.

### In short

The two rules proposed above are built. With them the three twins read finished. Every run on disk with known course bytes was read by the old reader and by the new one: 773 runs, 736 of them with frames. Seven readings moved, all from missed to finished, and seven labels with them. Three are the twins. The other four are courses deliver rejected on ordinary rounds, never turned: `T4345FD3PA`, `K2VFHAFPEO`, `3OF3VHZCM5` and `MH33G5AEOQ`. In each the frames show the marble in its goal.

Those four are a finding, not a pass. The change was expected to move the three twins and nothing else. All four are also on the list of labelled misses, and this task's contract said a labelled miss that reads finished means the change is wrong, and to stop. So the task stopped on one question. It is the first item under *The decisions* below.

A fifth rejected course, `UYKOZ983K9`, also looks like a false miss. The fix does not move it. Its cause is a different one, and it is under *What is still not shown*.

### The two rules, in plain words

A level course draws its marble's path in two stretches. One is on top of the level, from the launch pad into the drop piece. The other is on the ground, from the CATCH to the goal. Only the second says where the marble ended.

1. **Who owns a trail.** A trail that starts at the CATCH belongs to the CATCH, even when a launch pad stands close by. "At the CATCH" means within 31.2 px of where the CATCH is drawn. The reader already uses that measure for "inside a piece's cell". Before, a pad within 140 px took the trail. The CATCH then had no trail, and an older rule (s55-t70, for a pad standing beside its CATCH) read the stretch on top backwards. (Corrected in s59-t78: this holds only where no launch pad is drawn over the CATCH. Where one is, the pad's own trail starts at the CATCH too, and the pad keeps the trail. See the last section.)
2. **What is handed on.** When a trail leaves the CATCH and exactly one trail leaves the launch pads, the pad's trail is the stretch on top. It is not judged, wherever on the drop piece it ends. Before, it had to end within 31.2 px of the drop piece's column. The reason is that a marble that left the CATCH came down the drop piece. With two or more pad trails on screen the rule does nothing, so a second pad trail is always judged. (Corrected in s59-t68. This said a second marble's trail is always judged. That is false when two marbles' trails are drawn as one. And "wherever it ends" now has a limit. See the section on the guard. Corrected again in s59-t78: the limit is 50 px, and the trail must also have come within 20 px of the column. And "the rule does nothing" does not mean every pad trail is judged: one that ends inside the column's 31.2 px band is still handed on, by the older rule. See the last section.)

No distance was added or changed (measured: `git diff 51de336 s59-t63 -- traxgen/trail.py` touches no constant). The change is 1 line of code in `trail.read` and 5 in `trail.judge_trail`, with their comments.

**One difference from the proposal above.** It said the CATCH is asked "before any pad". Built that way, four runs that read finished today read missed (`J3SD8BBGEF`, `VH7HQDYHX7`, `XTXHVSYP2F`, `EATCBT7X7G`), and `K2VFHAFPEO` and `MH33G5AEOQ` stay missed (measured on the saved last frames of the 163 level runs). A drop piece is drawn 43 to 50 px above its CATCH (inferred from the reader's 7.15 px per small stacker). So the stretch on top can *end* inside the CATCH's cell on screen: on `K2VFHAFPEO`'s DROP it ends 20.9 px from the CATCH. "Before any pad" then reads that stretch backwards. The rule as built keeps the reader's old way of telling a trail's start from its end: the start is the end nearer the pad. It gives the trail to the CATCH only when that start is at the CATCH.

### What moved on disk

The scan reads every run folder under `screenshots/deliver` and `screenshots/finish_frames` whose course bytes are known, the twins' included. It ran in two parts. Each part ran once with the old reader and once with the new, over the same folders (measured).

- **The first part:** the 579 runs on disk when the task began, 542 of them with frames after play. The rules were chosen on these frames.
- **The second part:** the 194 runs the night wrote after that, all with frames. They were read only after the reader's bytes were final (measured: `traxgen/trail.py` has the same sha256 in both parts).

| Both parts | Old reader | New reader |
|---|---|---|
| Reads finished | 551 | 558 |
| Reads cannot tell | 109 | 109 |
| Reads missed | 76 | 69 |
| Label verified | 512 | 519 |
| Label unverified valid | 32 | 32 |
| Label rejected | 192 | 185 |
| Goal hidden | 26 | 26 |

Seven runs moved (measured). Each went from "1 of 2 trails end outside a goal" to "1 of 1 trails end in a goal". `label_run` now says verified for each, where it said rejected. No other label changed. No frame number and no goal-hidden mark moved. No end point moved in any of the 736 runs but `AMZOSGFDGO`'s, whose stretch on top is no longer read backwards.

| Run | What it is | The stretch on top ends | The trail on the ground | Rule it needs | By eye |
|---|---|---|---|---|---|
| `AMZOSGFDGO` | Twin, the funnel course, 180 degrees | 14.0 px from the column | Starts 16.6 px from the CATCH and 108.4 px from the pad. Ends 16.3 px from the basin. | 1 | The marble rests in the basin in frames 08 to 10 (seen, s59-t62). |
| `YT4A9TV4UK` | Twin, the SPIRAL fed by a rail, 120 degrees | 36.2 px | Starts 24.9 px from the CATCH. Ends 21.2 px from the goal rail. | 2 | The marble rests at the rail's closed end in frames 03 and 05 (seen, s59-t62). |
| `NXES54XAFM` | Twin, the same build | 41.6 px | Starts 25.8 px from the CATCH. Ends 13.9 px from the goal rail. | 2 | The marble rests at the rail's closed end in frame 03 (seen, s59-t62). |
| `T4345FD3PA` | Deliver `20261218-125727`, c4: a SPIRAL beside its pad, a switch, a goal rail | 36.8 px | Starts 25.1 px from the CATCH and 125.9 px from the pad. Ends 15.0 px from the goal rail. | 1 and 2 | The marble rests at the rail's closed end in frames 01, 02 and 03, and the last frame's trail ends there (seen). |
| `K2VFHAFPEO` | Deliver `20261220-034421`, c3: a DROP beside its pad, a switch, a goal rail | 31.5 px | Starts 21.5 px from the CATCH and 122.8 px from the pad. Ends 23.5 px from the goal rail. | 1 and 2 | The marble rests at the rail's closed end in frame 01, and the last frame's trail ends there (seen). |
| `3OF3VHZCM5` | Deliver `20261220-053000`, c1: a SPIRAL beside its pad, a curve, a basin | 35.3 px | Starts 54.5 px from the CATCH and 143.4 px from the pad, so the CATCH owned it already. Ends 17.9 px from the basin. | 2 | The marble rests in the basin in frames 02, 03 and 04, and the last frame's trail ends there (seen). |
| `MH33G5AEOQ` | Deliver `20261220-053000`, c2: a DROP beside its pad, a crossing, a goal rail | 31.6 px | Starts 19.7 px from the CATCH and 120.6 px from the pad. Ends 11.1 px from the goal rail. | 1 and 2 | The marble rests at the rail's closed end in frames 01, 02 and 03, and the last frame's trail ends there (seen). |

The *rule it needs* column is measured. Each rule was removed alone, and the tests that pin these runs failed as the column says.

**The four deliver courses are the same misread, on courses that were never turned.** Deliver rejected each as "seen to miss: 1 of 2 trails end outside a goal". The rules call each VALID. The burst said finished for each (14, 6, 31 and 29 sparkles) and is not the evidence (D117). The evidence is the crops: the marble rests in the goal, and the trail ends there. `K2VFHAFPEO` and `MH33G5AEOQ` were rejected by less than half a pixel. Their stretch on top ends 31.5 and 31.6 px from the column, against a band of 31.2 px. So the misread is not only a twins problem. The reader has rejected four good courses in the orientation the search builds, on 2026-12-18 and 2026-12-20.

Three of the four are the better evidence. `K2VFHAFPEO`, `3OF3VHZCM5` and `MH33G5AEOQ` are in the second part of the scan. The rules were not chosen with them in view.

17 more runs changed only the name of the origin that owns a trail (measured). Their readings, end points and labels are the same. They are of two kinds.

- **7 runs: the name is now right.** The trail on the ground starts at the CATCH and the pad stands 99 to 116 px away. The CATCH now owns it (seen for `EATCBT7X7G`; inferred for the other six from the same numbers). `OQHA62UO8K`, `AQNBHFD6BM`, `EATCBT7X7G`, `EBR8M8C8LL`, `L8QWW8JVYF`, `WDME4JSK3N`, `XM4SVIB2YN`.
- **10 runs: the launch pad is drawn over its CATCH.** In `C4ATDCL6V2` the pad's raised top is 24 px from the CATCH's point on screen. The pad's own trail then starts inside the CATCH's cell (18 to 29 px from the CATCH, 32 to 50 px from the pad), and the reader now calls it the CATCH's. In three of them it is one trail from pad to goal, so the name matters little (seen for `C4ATDCL6V2`): `C4ATDCL6V2`, `I4TPQYCJZO`, `WWJ8OBU9EK`. In the other seven it is the stretch on top. It ends in the column and is handed on as before, so the name is wrong and the reading is the same: `5G54M37F4X`, `WRHWR4OWJN`, `ASIDD278PF`, `E8ZP22PJBI`, `NNWMTSWNJV`, `B2KXH9WIXV`, `6357KV53OY`. (Changed in s59-t78: the reader no longer gives a trail to a CATCH that a pad is drawn over. All ten runs read as main reads them again, names and end points included (measured). The wrong names were not harmless: see the last section.)

**Known misses** (measured). 113 of the runs are runs of a known miss.

| Kind | Runs | Old reading | New reading |
|---|---|---|---|
| The planted misses, `NEJM79WSO7` and `9SJW2ZA42P`, every grader run | 89 | 41 missed, 48 cannot tell; all rejected | The same |
| Twins of known misses: `3H7NIDBHPC`, `OCAU7YPZEU`, `YAKZK3KVA9`, `F5WFRCWE6I` | 4 | Missed | The same |
| The three height-board misses | 3 | Cannot tell (goal hidden), rejected | The same |
| The other labelled misses, 10 courses | 17 | 15 missed, 2 cannot tell | 13 the same. Four read finished: `T4345FD3PA`, `K2VFHAFPEO`, `3OF3VHZCM5`, `MH33G5AEOQ`. |

The label "miss" on those four is the old reader's own reading. `score_trail_maps.labelled_runs()` copies it from `deliver.json`. No one had looked at their frames before 2026-12-20. The same list holds `E6YBPSFZ9B` as a miss, a course known to have finished (s58-t6).

**The levels rounds of the last three nights** (measured, from each round's `deliver.json`). Nights `20261219-215728`, `20261220-021158` and `20261220-033440` hold five rounds named *levels*, 40 rows. Every course has one launch pad. Six rows store two trails.

| Row | Round | Stored label | With the fix |
|---|---|---|---|
| `K2VFHAFPEO` | `20261220-034421` | Rejected | Verified |
| `B2KXH9WIXV` | `20261220-043634` | Verified. Its stretch on top ends in the column and was handed on. | The same |
| `3OF3VHZCM5` | `20261220-053000` | Rejected | Verified |
| `MH33G5AEOQ` | `20261220-053000` | Rejected | Verified |
| `6357KV53OY` | `20261220-053000` | Unverified valid, goal hidden | The same |
| `UYKOZ983K9` | `20261220-053000` | Rejected | Rejected. See below. |

### The twins plan, read again with the fix

From the saved frames of night `20261219-223734`, by `scripts.probe_twins --judge` (measured).

| Round | As played | With the fix |
|---|---|---|
| `controls-flat` | 5 of 5 SAME | 5 of 5 SAME |
| `controls-level` | 6 of 7 SAME | 7 of 7 SAME |
| `bucket` | 10 of 12 read finished | 12 of 12 read finished |
| `height` | 13 of 13 SAME | 13 of 13 SAME |

All 25 pairs with a known ending read the same turned. All 12 bucket twins read finished. The 4 twins of known misses still read missed.

This is the weaker proof, as the proposal above said. The fix was made with these frames in view.

### What is still not shown

- **`UYKOZ983K9`: a second cause, not fixed.** Deliver rejected it as "1 of 2 trails end outside a goal", and it reads the same with the fix (measured). It is a DROP beside its pad, then a CANNON, then a goal rail. A cannon holds a marble of its own. The pad's marble stops in the cannon, and the cannon's marble goes on to the goal (seen: a marble sits at the cannon in `before`, and one sits at the goal rail's closed end in frame 00). So this course has two marbles and two trails by design. The cannon stands where the level's plate ends. The first marble's trail is drawn faint under the plate, and the reader loses it 39 px short of where the second trail starts. It joins pieces up to 12 px apart. So it walks two trails and judges the first one's end, 105.4 px from the goal, as a miss. Neither rule applies: no trail starts at the CATCH, and two trails leave the pad. Inferred: the course finished, and this is a fifth false miss. A fix would be a different rule, about a trail that ends at a cannon. That is a new task. A test now pins this run's reading as it is.
- **Nothing was played.** The rules were chosen on saved frames, `T4345FD3PA`'s and the twins' among them. The seven runs that moved are the only ones on disk where the fix changes a reading.
- **No control has a level fed by a rail.** `YT4A9TV4UK` and `NXES54XAFM` are the only rail-fed level twins, and they are one build.
- **A second marble from the launch pad.** All 98 level course files under `screenshots` have one launch pad, one CATCH and one goal (measured). The reviewer counts 122 level courses with a saved run, the twins among them, and finds no pad with two connected ports in any (measured by the reviewer; this sentence said "98 level courses on disk", corrected in s59-t68). Two pad trails switch the second rule off, and a test on drawn frames holds that. Not shown: a pad with two connected ports whose first marble's two stretches are drawn as one trail. Inferred: the second marble's trail would then be the only pad trail, and it would be handed on. If that marble missed, the trail reading could say finished. `label_run` would still need the rules to call the course VALID. (Corrected in s59-t78: that is no protection. The rules call a course whose pad has two connected ports VALID when each route ends in a goal, and nothing at the label counts marbles. See the last section.)
- **A launch pad drawn over its CATCH**, the 10 runs above. Inferred: there the two names can be the wrong way round, the stretch on top called the CATCH's and the trail on the ground called the pad's. If the stretch on top ended at the bowl's far rim, it would be judged and read missed, as today, so the fix does not help that shape. For it to read finished wrongly, the stretch on top would have to end inside a goal's circle, with the goal about 63 to 87 px from the drop piece, and the marble would then have to miss on the ground. No run on disk has that. (Corrected in s59-t78: no saved run has it, but the shape is not far-fetched. A second reviewer drew it on the layout of a course deliver played, `JQAOFUC5K8`, and the reader of `s59-t68` read it finished. The reader no longer renames a trail there. See the last section.)
- **The stretch on top still read backwards.** With no trail leaving the CATCH, the s55-t70 rule fires as before. `YAKZK3KVA9` and `F5WFRCWE6I` still read missed only through it, by 0.04 and 0.48 px. `WWJ8OBU9EK` still passes with its trail's pieces 12.0 px apart against a 12 px joining gap. This task changed none of that.
- **Edges of the two rules** (measured, over the 163 level runs). The first rule adds one edge, the CATCH's cell at 31.2 px. The trail starts inside it are at most 28.6 px from the CATCH, and the nearest start outside is 40.8 px away. The second rule takes an edge away. Where a trail leaves the CATCH, the 31.2 px band no longer decides. Four runs that read finished with the pad's trail 28.4 to 29.0 px from the column no longer depend on it: `EATCBT7X7G`, `AQNBHFD6BM`, `J3SD8BBGEF`, `VH7HQDYHX7`. A fifth, `XTXHVSYP2F` at 28.1 px, reads cannot tell either way, its goal hidden (corrected in s59-t68: this counted it as a finish). One more edge, found by the reviewer: `3OF3VHZCM5`'s trail on the ground starts 143.4 px from the pad, against the pad's 140 px reach. Under 140 px the pad would claim it, two pad trails would be on screen, the second rule would do nothing, and the course would read missed as before. That is the safe side.

### The decisions

Four calls, each yours. The second waits on the first.

1. **Are `T4345FD3PA`, `K2VFHAFPEO`, `3OF3VHZCM5` and `MH33G5AEOQ` known misses?** This is the question the task stopped on. The pick: no. Each finished, by its crop, and each label was the misread this fix removes. If you agree, their stored labels are stale. They say rejected, and the fixed reader with the rules says verified. Corrections would go in `scripts/label_corrections.py`, as in your call 15. That file is outside this task. If you know one of them missed, by something these frames do not show, the fix is wrong and must not merge.
2. **Merge the reader fix, or not.** For: seven false misses go, four of them courses deliver would have handed out. Three of those four were not in view when the rules were chosen. No planted miss, height-board miss or twin of a known miss reads finished. 729 of 736 readings are the same. Against: it is the grader, nothing new was played, and the shapes under *What is still not shown* are argued, not measured. The pick: merge, then play the controls in call 3 before any label rests on a twin.
3. **May a hidden-goal course be labelled verified through a twin?** Not yet, with or without the merge. On the saved frames the declared outcome is now met: every control reads the same turned. But the fix was made with those frames in view. The proposal's step 3 stands: play new controls with the outcomes declared first, a level fed by a rail among them, and each drop piece at 120, 180 and 240 degrees. Until then the 12 bucket twins are sightings.
4. **`UYKOZ983K9` and the cannon.** Not part of this fix. It needs its own task and its own rule, and it is the grader again, so it is your gate. Until then deliver rejects a level course whose cannon stands at the plate's edge.

### How to check this

- The change: `git diff 51de336 s59-t63 -- traxgen/trail.py`.
- The seven runs: `uv run pytest -n 0 tests/test_probe_twins.py -k read_missed` and `uv run pytest -n 0 tests/test_trail.py -k deliver_rejected`. Each pins what the fixed reader says about a saved run, and skips on a machine without the frames. With a rule removed, the runs that need it fail.
- `UYKOZ983K9`: `uv run pytest -n 0 tests/test_trail.py -k cannon_at`. It pins the reading as it is today, which looks wrong. A reader that reads the run finished fails it.
- The rules' edges, on drawn frames: `uv run pytest -n 0 tests/test_trail.py -k "beside or catch or second_trail or two_marbles"`. A second pad trail is still judged. A CATCH with no trail of its own changes nothing. A trail that starts at the CATCH and ends outside every goal is still a miss.
- The twins plan: `uv run python -m scripts.probe_twins --judge controls-level`, and the same with `controls-flat`, `bucket` and `height`.
- The frames of a deliver run are in `screenshots/deliver/<round>/<code>/`, and its course is `c<n>.course` beside that folder. Each crop is one box cut from the named frames, drawn three times larger:
  - `T4345FD3PA`: x 1040 to 1360, y 540 to 800 on `before` and frame 12; x 1050 to 1210, y 650 to 800 on frames 00, 01, 02, 03 and 06.
  - `K2VFHAFPEO`: x 840 to 1120, y 520 to 700 on `before` and frame 12; x 1000 to 1150, y 510 to 690 on frames 01, 08, 09, 10 and 12.
  - `3OF3VHZCM5`: x 740 to 1110, y 480 to 640 on `before` and frame 13; x 720 to 860, y 510 to 640 on frames 02, 03, 04 and 13.
  - `MH33G5AEOQ`: x 920 to 1290, y 570 to 740 on `before` and frame 12; x 1170 to 1310, y 590 to 730 on frames 01, 02, 03 and 12.
  - `UYKOZ983K9`: x 1150 to 1430, y 380 to 580 on `before` and frame 11; x 1150 to 1330, y 370 to 500 on frames 00, 01, 04 and 11.
- The scans, the script that compares them, the script that tried the other wordings of the first rule, and the crops are in `/private/tmp/claude-501/s/526551741206/scratchpad/t63/`. That folder is temporary. `scan_old.json` and `scan_new.json` are the first part, `scan_old2.json` and `scan_new2.json` the second. `diff.txt` and `diff2.txt` list the moved runs. `variants.txt` and `variants2.txt` hold the wordings.

## What a reviewer found, and the guard (s59-t68)

Written 2026-12-21 (s59-t68). On branch `s59-t68`, which is branch `s59-t63` and this. Not merged. The labels are the same as above. *Drawn* means a made-up picture put through the reader, not a saved run.

### In short

A second agent read branch `s59-t63` cold and tried to break it. It confirmed the scan and the seven runs. It found the second rule too wide. The rule handed the launch pad's one trail on wherever that trail ended, and on four drawn pictures that turned a miss into a finish. The rule now has a limit: the pad's trail is handed on only when it ends within one cell step, 62.5 px, of the drop piece's column. The limit changes no saved reading and closes the four pictures. One hole stays open, and it is older than this fix. The reader does not count marbles.

(Corrected in s59-t78. Three things in that paragraph are wrong or out of date. The limit closed c3 and c5 only as they were drawn, with the marble stopping far from the column: drawn nearer, both read finished. The open hole is only half older than the fix. And the limit is now 50 px, with a second condition beside it. See the last section, *What a second reviewer found*.)

### What the reviewer confirmed

Measured by the reviewer, with its own scan.

- The same seven readings move, and only those, over 839 runs read by both readers.
- In each of the seven the marble is at rest in its goal for three frames.
- No run the old reader read finished reads differently. Every known miss reads as before.

### What it found

**The second rule had no test of where the pad's trail ends.** Each row is a drawn picture, read by the old reader, by `s59-t63`'s and by the guarded one (measured on the reviewer's pictures, in this task).

| Case | The picture | Old | `s59-t63` | With the guard |
|---|---|---|---|---|
| c2 | Two launch pads. A's marble finishes through the CATCH, and its stretch on top is not on screen. B's marble stops in the open. | Missed | Finished | Missed |
| c2real | The saved frames of `C4ATDCL6V2`, with a second pad added and a drawn trail from it that stops in the open | Missed | Finished | Missed |
| c3 | The pad drawn over its CATCH. The stretch on top is called the CATCH's and ends inside a basin's circle. The marble then misses on the ground. | Missed | Finished | Missed |
| c5 | The marble stops halfway across the level. A small changed patch runs from the CATCH's cell into a goal one cell away. | Missed | Finished | Missed |
| c1a | One pad, two marbles, their trails touching at the pad. Marble 1 finishes, its stretch ending beside the column. Marble 2 stops on the level. | Missed | Finished | Finished |
| c1c | As c1a, with marble 1's stretch ending inside the column | Finished | Finished | Finished |

c2real rests on a real state: under the `s59-t63` reader five saved runs have a trail from the CATCH and none from the pad (measured by the reviewer). c3 rests on a common shape: 24 of the 122 level courses with a saved run have the pad drawn 24.4 px from its CATCH (measured by the reviewer).

**Known misses said nothing about the second rule.** No known miss can set it off. Each has one trail and no trail from the CATCH. The rule decides six saved runs, all finishes: the seven less `AMZOSGFDGO`, whose pad trail ends inside the column's band (measured by the reviewer).

**What limited the damage before the guard.** A course is labelled verified only when the rules also call it VALID. The checker refuses more than one launch pad, and no level course with a saved run has a pad with two connected ports. But three places use the bare reading with no rules beside it: `render_course`'s finish line, deliver's check of its grader, and the probe judges (the reviewer's reading of the code). (Corrected in s59-t78, from a search of the code for every caller. There are more than three, and the checker is no guard against two marbles. The bare reading also feeds `traxgen.android`'s `_read_trail`, which is the `finish` a render reports, and the `verdict` deliver stores in each row of `deliver.json` beside the label. The checker refuses a second launch pad, but it passes one pad with two connected ports when each route ends in a goal.)

**Two wrong versions of the rules passed every test**, and three more were caught only by tests that need the saved frames. They are in the table under *The tests* below.

### The guard

When a trail leaves the CATCH and exactly one trail leaves the launch pads, the pad's trail is handed on only if it ends within 62.5 px of a drop piece's column. Farther off, it is judged where it ends. 62.5 px is one cell step on screen, the yardstick the reader already uses for the column's height and for a hidden goal. It is in `traxgen/trail.py` as `ON_DROP_PX`. (Changed in s59-t78: `ON_DROP_PX` is 50 px, and the trail must also have come within 20 px of the column, `INTO_DROP_PX`. One cell step is also the distance between two cells, so real trails end right at it. The numbers in this section are for the 62.5 px limit as it stood.)

It is not a measured boundary. This is what it rests on (measured, over the 163 saved level runs).

- **The side it must keep.** On 17 runs the second rule's condition holds. Their pad trails end 2.1 to 41.6 px from the column. The largest is `NXES54XAFM`, at a SPIRAL's far rim. The limit is 20.9 px beyond it. The seven that moved: `AMZOSGFDGO` 14.0, `K2VFHAFPEO` 31.5, `MH33G5AEOQ` 31.6, `3OF3VHZCM5` 35.3, `YT4A9TV4UK` 36.2, `T4345FD3PA` 36.8, `NXES54XAFM` 41.6 px.
- **The side it must refuse.** No saved run is on that side: the guard changes no saved reading. It rests on drawn pictures. A pad trail drawn 69 px from the column is judged, and one drawn 56 px from it is handed on (two tests). In c5 the marble stops 103 px from the column. In c2, c2real and c3 the trail that must be judged ends more than 150 px from it. The nearest saved thing is the planted level miss `9SJW2ZA42P`, a marble that stops on the level: over 41 runs its trail ends 102.9 to 118.8 px from the column. No trail leaves its CATCH, so the rule never meets it. (Corrected in s59-t78: that marble does not stop on the level. It drops, leaves its turned CATCH away from the goal, and stops on the ground one cell out. Its two stretches are drawn as one trail, which the reader gives to the pad. The distances are right, and so is the last sentence: no trail is *named* the CATCH's, so the rule never meets it. See the last section.)
- **What the distance cannot tell.** A marble can miss at the drop piece itself. Three saved misses end inside the limit: `OFCZ3TSZ3I` at 32.6 px and `OCAU7YPZEU` at 35.4 px, where the marble bounces back off a rising rail, and `VPV5546NC4` at 56.0 px. In none does a trail leave the CATCH, and that is what keeps them judged. The limit is not what protects them. (Corrected in s59-t78: six saved misses end inside 62.5 px, not three. The three left out are the height-board rail misses `EPDEPL3OVW` at 42.6 px, `ZIA4EWLDNG` at 45.6 px and `OCZBOT8AJ9` at 49.5 px, their goals hidden. Six more pad trails of other runs end 59.4 to 62.4 px out. The full list is in the last section.)

**What it costs: nothing on the saved runs** (measured). The scan of `s59-t63` was run again with the guarded reader over the same 773 runs with course bytes, 736 of them with frames.

| 773 runs | Old reader | `s59-t63` | With the guard |
|---|---|---|---|
| Reads finished | 551 | 558 | 558 |
| Reads cannot tell | 109 | 109 | 109 |
| Reads missed | 76 | 69 | 69 |
| Label verified | 512 | 519 | 519 |
| Label unverified valid | 32 | 32 | 32 |
| Label rejected | 192 | 185 | 185 |
| Goal hidden | 26 | 26 | 26 |

Against the old reader the same seven runs differ, and no other: `AMZOSGFDGO`, `YT4A9TV4UK`, `NXES54XAFM`, `T4345FD3PA`, `K2VFHAFPEO`, `3OF3VHZCM5`, `MH33G5AEOQ`. Against the `s59-t63` reader no run differs, in reading, frame, goal-hidden mark, end points, owner names or label.

**What it closes:** c2, c2real, c3 and c5. Each reads missed again. (Corrected in s59-t78: c3 and c5 only as drawn here. With the marble stopping 59 px from the column in c3, or 35 or 56 px back from the drop piece in c5, the guarded reader read finished (drawn, measured). Both are closed in s59-t78 by other means.)

### What stays open

**The reader does not count marbles.** It reads trails, and two marbles from one launch pad whose trails touch are drawn to it as one trail. In c1a it takes the second marble's end for that trail's start and never judges it. So a reader verdict of "finished" says that every trail it could tell apart ends in a goal. It does not say that every marble did. A launch pad that launches two marbles is outside what this reader can vouch for.

- The hole is older than the fix. c1c reads finished under the old reader too. (Corrected in s59-t78: half of this is false. c1c, where marble 1's stretch ends inside the column's band, reads finished under the old reader. c1a, where it ends beside the band, reads *missed* under the old reader and finished under this branch (drawn, measured). So the second rule widens the hole, from a stretch that ends within 31.2 px of the column to one that ends within the rule's limit.)
- The guard does not close it. In c1a the pad's one trail ends 37 px from the column, well inside the limit.
- What stands in front of it today is the rules, not the reader. Deliver labels a course verified only when the checker calls it VALID, and no level course played so far has a pad with two connected ports. (Corrected in s59-t78: the rules do not stand in front of it. The checker calls a course whose pad has two connected ports VALID when each route ends in a goal, and nothing at the label counts marbles. What is true is narrower: no *level* course with a saved run has such a pad.)
- A test now pins c1a and c1c as they read, under a name that says *open hole*. A reader that reads them missed fails it, and that is the cue. (s59-t78: it is two tests now, one for each case, and each says which reader opened it.)
- One way to close it, not built: the app draws each marble's trail in its own colour, and `scripts/probe_second_marble.py`'s judge already reads by colour (s59-t59). The trail reader looks only at what changed, not at its colour.

**The other things under *What is still not shown* in the section above** stand as written: nothing was played, no control has a level fed by a rail, and `UYKOZ983K9`'s cannon is its own task.

### The board that would test it

Specified here, not built. Nothing was uploaded.

- **The course.** A level as the search builds it, with a launch pad on it that uses two of its three ports.
  - Port one faces a DROP on the level, over a CATCH on the ground. The CATCH leads through a CURVE to a goal rail. The goal stands clear of the raised route and of the level's plate, so the camera sees it. This is `T4345FD3PA`'s shape with a DROP for the SPIRAL and a CURVE for the switch.
  - Port two faces a CURVE on the level whose other side faces an empty cell. That marble has nowhere to go: a dead end.
  - The third port faces an empty cell.
- **Two boards.** On one the two used ports are next to each other, so the trails leave the pad's top touching, as in c1a. On the other they are on opposite sides, so the trails are apart. (Corrected in s59-t78: no such pair of ports exists. A launch pad's ports are its sides 0, 2 and 4, turned with the pad, so any two are 120 degrees apart on the board. What can differ is the angle on screen, because the screen squashes the board: two ports are drawn 99, 118 or 143 degrees apart, by which pair is used (computed from the reader's screen map). So the two boards are the pair drawn 99 degrees apart, the nearest the trails can leave the pad's top, and the pair drawn 143 degrees apart. Read "the touching board" below as the first of these.)
- **Controls in the same round:** `T4345FD3PA`, one marble that finishes, and the planted level miss `9SJW2ZA42P`.
- **Declared before play.** Both marbles launch together (D106). Marble one comes to rest in the goal. Marble two stops on the level. The rules call both boards INVALID, a dead end, so no label is at stake: the question is the bare reading.
- **What each reading would mean.** Missed on both boards: the reader told the two marbles apart on a played run, and c1a is a drawing only. Finished on the touching board: the hole is real, and the reader must count marbles before any course with a two-port pad is read without the rules. A pale play button or no second marble: the app does not play this shape, and the board says nothing.
- **Cost:** two uploads and about six plays.

### What now bears on the question for Colby

The question from `s59-t63` stands and is yours: are `T4345FD3PA`, `K2VFHAFPEO`, `3OF3VHZCM5` and `MH33G5AEOQ` known misses?

One thing is new (measured by the reviewer). A second reader of the frames, working apart from the first, saw the marble at rest in its goal in three frames of each: `T4345FD3PA` frames 01 to 03, `K2VFHAFPEO` 01 to 03, `3OF3VHZCM5` 02 to 04, `MH33G5AEOQ` 01 to 03. That makes two readings by eye of each run, and they agree. Nothing was added to `scripts/label_corrections.py`. That waits for your answer.

The guard does not change the answer either way. All four read finished with it, their pad trails 31.5 to 36.8 px from the column.

### The tests

Every test named here is drawn. None needs the saved frames.

(s59-t78: this table is as it stood on branch `s59-t68`. Three of its tests have new names, the limit's two cases moved from 56 and 69 px to 47 and 52 px, and every wrong version was run again with more beside them. The table that matches the code is in the last section.)

| Wrong version | The test that fails |
|---|---|
| Rule 1 with the CATCH's cell 62.5 px wide. It passed every test before. | `test_the_catchs_cell_ends_half_a_cell_step_from_its_point`, the trail that starts 38 px out |
| Rule 1 with the cell 45 px wide | The same |
| Rule 1 with the cell 20 px wide | The same test, the trail that starts 27 px out |
| Rule 1 looking at either end of the trail. Only saved-run tests caught it before. | `test_a_stretch_on_top_that_ends_in_the_catchs_cell_below_a_drop_is_still_the_pads` |
| Rule 1 looking at any pixel in the cell. Only saved-run tests caught it before. | The same, and the 38 px trail above |
| Rule 2 also handing on a second CATCH trail that misses. It passed every test before. | `test_two_trails_out_of_the_catch_are_both_judged` |
| Rule 2 counting a CATCH trail that itself ends in a column. Only saved-run tests caught it before. | `test_a_catch_trail_that_ends_in_the_column_does_not_hand_the_pads_trail_on` |
| The guard removed, which is `s59-t63`'s rule 2 | Four tests: the 69 px trail of `test_the_pads_one_trail_is_handed_on_only_within_a_cell_step_of_the_column`, and the tests of c2, c3 and c5 |
| The guard's limit at 45 px | The same limit test, the 56 px trail |
| The guard's limit at 80 px | The same limit test, the 69 px trail |
| Rule 1 removed | Five tests, `test_a_trail_starting_in_the_catchs_cell_is_the_catchs_however_near_the_pad_stands` among them |
| Rule 2 removed | Five tests, `test_a_pad_trail_ending_beside_the_drop_piece_is_handed_on_when_a_trail_leaves_the_catch` among them |

### How to check this

- The guard: `git diff s59-t63 s59-t68 -- traxgen/trail.py`.
- The drawn cases and the edges: `uv run pytest -n 0 tests/test_trail.py -k "cell_step or second_pads or patch_at or wrong_way_round or ends_in_the_column or two_trails_out or catchs_cell_ends or below_a_drop or open_hole"`. (On branch `s59-t78` two of these names are gone. Use the command in the last section.)
- The reviewer's pictures and scripts are in `/private/tmp/claude-501/s/526551741206/scratchpad/review-t63/`, and this task's scan, comparison and mutant runs in `/private/tmp/claude-501/s/526551741206/scratchpad/t68/`. Both folders are temporary. `scan_guarded.json` is the scan, `diff_old.txt` and `diff_t63.txt` the two comparisons, `mutants.txt` the wrong versions, `synth.txt` the drawn cases under the three readers.

## What a second reviewer found (s59-t78)

Written 2026-12-23 (s59-t78). On branch `s59-t78`, which is branch `s59-t68` and this. Not merged. The labels are the same as above. *Drawn* means a made-up picture put through the reader, not a saved run. Nothing in this section was played.

### In short

A second reviewer read branch `s59-t68` cold. Its four findings held when measured again here.

- The guard did not close the drawn miss c3 when the marble stops near the drop piece.
- The drawn miss c5 stayed open near the drop piece too.
- The limit of 62.5 px told no saved miss from a saved finish.
- This note called the two-marble hole older than the change. Half of it is not.

The reader changed in three places. No saved reading moved (measured). Over the 860 saved runs that all three readers read, this reader and `s59-t68`'s differ in no reading, and this reader and main's differ in the same seven. Two holes stay open, each pinned by a test whose name starts `test_open_hole`. And one thing no saved run can show: a miss that the second rule meets. The saved misses that dropped are each drawn as one trail, which the reader judges without that rule.

A mutation review of `s59-t68` came in while this was being built. It is folded in below, under *What a mutation review found*.

### What changed in the reader

**1. A launch pad drawn over its CATCH keeps its own trail** (the first rule).

- *What went wrong.* On 24 of the 114 saved level courses the pad's raised top is drawn 24.4 px from the CATCH's point (measured). The pad stands on the level beside the drop piece, and the screen puts it over the CATCH below. The marble's stretch on top then starts inside the CATCH's cell, and the first rule called it the CATCH's trail. The marble's trail on the ground was left as the pad's one trail, and the second rule handed it on if it ended near the column. The run then read finished whenever the stretch on top ended inside a goal's circle.
- *The change.* Where a launch pad is drawn within 95 px of a CATCH, a trail that starts in that CATCH's cell stays with the pad. There the start cannot say which piece the trail left.
- *The cut, 95 px* (`PAD_OVER_CATCH_PX`). It is chosen from the saved courses. It is not a measured boundary.
  - Nearer than the cut: 24.4 px (24 courses), 74.6 px (5), 80.4 px (4) and 86.4 px (4). The last is 8.6 px inside.
  - Farther: 109.4 px (`AMZOSGFDGO`), 14.4 px outside. Then 110.7 to 218.9 px (76 courses).
  - Why 95. A pad's own trail has started up to 63.8 px from the pad's point on the saved runs (measured: one run of the planted miss `9SJW2ZA42P`; every other within 50.3 px). The CATCH's cell reaches 31.2 px from its point. So a pad up to 95.0 px from a CATCH can start its own trail inside the CATCH's cell.
  - Why not higher. `AMZOSGFDGO`'s pad is 109.4 px from its CATCH, and that twin needs the first rule to read finished.
  - How much the exact number matters. For a pad 6 to 8 small stackers up and within three cells of the drop piece, the screen map draws it 23.1 to 86.4 px from the CATCH, or 103.7 px and more, and nothing between (computed from the reader's screen map). Any cut in that gap parts the same layouts. A pad on taller stacks can fall in the gap: one 14 up is drawn 95.3 px away.
- *What it does to the names.* Where a pad is drawn over its CATCH the reader names every trail as main's reader does, because the rename is all the first rule does (inferred from the code, and measured on the ten saved runs it had renamed).
  - The reviewer's own patch cut at 31.2 px. Any cut from 24.4 to 109.4 px gives the same saved readings and names (measured by the reviewer for 31.2 px, here for 95 px). 95 px also covers the 13 saved courses at 74.6 to 86.4 px, should a pad's trail there ever start nearer the CATCH than it has.

**2. The pad's one trail must have gone into the drop piece** (the second rule). When a trail leaves the CATCH and one trail leaves the pads, the rule hands the pad's trail on. It now asks two things of that trail, where it asked one.

- *It comes within 20 px of the drop piece's column somewhere along it* (`INTO_DROP_PX`, new). On the 17 saved runs where the rule's condition holds, the trail comes within 0.0 to 10.1 px of the column (`AQNBHFD6BM`), 9.9 px inside. A marble that bounces back off the drop piece comes no nearer than 30.9 px (`OCAU7YPZEU`), 10.9 px outside.
- *It ends within 50 px of the column* (`ON_DROP_PX`, was 62.5 px). On those 17 runs it ends 2.1 to 41.6 px out (`NXES54XAFM`), 8.4 px inside. The nearest saved trail that ran through a drop piece and ended beyond is a miss, `VPV5546NC4`, 56.0 px out, 6.0 px outside.
- Neither number is a measured boundary. Both are chosen between saved numbers.
- Both conditions only take trails away from the rule. So against `s59-t68` this change can turn a finish into a miss, never a miss into a finish (inferred from the code: the new terms are joined to the old one by *and*).

**Every saved launch-pad trail that ends 31.2 to 70 px from a drop piece's column** (measured: 28 ends on the 159 saved level runs with a readable layout). Nearer than 31.2 px a trail ends inside the column's band and is handed on by the older rule. "Comes within" is the nearest any pixel of the whole trail comes to the column.

| Run | Ends, px from the column | Comes within, px | What the run is | The second rule |
|---|---|---|---|---|
| `K2VFHAFPEO` | 31.5 | 3.7 | Finish. A trail leaves the CATCH. | Hands the trail on |
| `MH33G5AEOQ` | 31.6 | 5.2 | The same | Hands it on |
| `3OF3VHZCM5` | 35.3 | 0.0 | The same | Hands it on |
| `YT4A9TV4UK` | 36.2 | 0.0 | The same | Hands it on |
| `T4345FD3PA` | 36.8 | 0.0 | The same | Hands it on |
| `NXES54XAFM` | 41.6 | 0.0 | The same | Hands it on |
| `OFCZ3TSZ3I` | 32.6 | 32.6 | Miss: the marble bounced back. No trail leaves the CATCH. | Not asked. It would refuse: the trail never came near the column. |
| `OCAU7YPZEU` | 35.4 | 30.9 | The same | The same |
| `EPDEPL3OVW` | 42.6 | 42.6 | Miss on a height board, its goal hidden. No trail leaves the CATCH. | The same |
| `ZIA4EWLDNG` | 45.6 | 45.4 | The same | The same |
| `OCZBOT8AJ9` | 49.5 | 49.1 | The same | The same |
| `KYDMT9PMV7`, `9BSC9K42AV`, `8SFIY9OLFT`, `7JOAGFVDRQ`, `E9DENXBUH4`, `HXWKNEYZMK`, `MZUAK96LU6` | 33.4 to 38.3 | 0.0 | Cannot tell, goal hidden. No trail leaves the CATCH. | Not asked |
| `I4TPQYCJZO` | 48.2 | 0.0 | Finish: one trail from the pad to the goal, and its end is in the goal | Not asked |
| *The limit, 50 px* | | | | |
| `VPV5546NC4` | 56.0 | 0.0 | Miss: the trail runs down through the drop piece and ends 16 px from the CATCH's point. No trail leaves the CATCH. | Not asked. It would refuse: the trail ends too far out. |
| `JQAOFUC5K8`, two runs | 59.4 and 61.7 | 0.0 | Finish: one trail from the pad to the goal | Not asked |
| `AE9JFGXT6M`, `FJ3Q3YSONC` | 60.9 and 61.6 | 0.0 | Cannot tell, goal hidden | Not asked |
| `UYKOZ983K9` | 61.8 | 6.7 | Miss as read (the cannon, above). Two pad trails. | Not asked |
| `E6YBPSFZ9B` | 62.4 | 7.4 | Cannot tell, goal hidden. Two pad trails. | Not asked |
| `YR55HFT2AX`, `EASUO3IQKQ` | 65.2 and 69.3 | 0.1 and 7.4 | Finish: one trail from the pad to the goal | Not asked |

What the table says (measured):

- Where a trail *ends* tells no saved miss from a saved finish. Five misses end 32.6 to 49.5 px out, among the six finishes at 31.5 to 41.6 px. No limit on the end can part them.
- How near the trail *comes* does part them. The six finishes come within 5.2 px, and those five misses no nearer than 30.9 px.
- The sixth miss, `VPV5546NC4`, went through its drop piece, so only the end's distance can refuse it. It ends 56.0 px out. That is inside the old limit of 62.5 px and outside the new one.
- Six more ends sit 59.4 to 62.4 px out. 62.5 px is the distance between two cells, so a trail that ends in the next cell ends there. The old limit sat on that cluster.
- What kept every one of these misses judged, before and now, is that no trail leaves their CATCH. The second rule was never asked about them. The two numbers matter only for a run no one has saved yet: a miss on top with something at the CATCH that reads as a trail.
- For six of the runs the reader reads the end from part of the trail (the older s55-t70 rule), and the `column_px` it stores is of that part, 31.2 px or more. The table gives the whole trail.

### What it closes

Each row is a drawn picture, read by main's reader, by `s59-t68`'s and by this one (measured).

| Case | The picture | Main | `s59-t68` | `s59-t78` |
|---|---|---|---|---|
| A | On the course bytes and saved `before.png` of `JQAOFUC5K8`, a course deliver played, with two drawn trails. The pad is over its CATCH. The stretch on top ends at the bowl's rim, inside the basin's circle. The marble stops on the ground one step out of the CATCH, 56 px from the column. The rules call the course VALID. | Missed, label rejected | Finished, label verified | Missed, label rejected |
| c3 near | As c3 above, with the marble stopping 59 px from the column | Missed | Finished | Missed |
| c3 nearer | The same, 42 px from the column | Missed | Finished | Missed |
| H1 | c3 again, from the mutation review: the marble stalls just out of the CATCH, 51 px from the column | Missed | Finished | Missed |
| c5 near | As c5 above, with the marble stopping 56 px back from the drop piece | Missed | Finished | Missed |
| H2 | c5's patch, from the mutation review: the marble bounced back at the drop piece and stops 37 px from the column, on the pad's side | Missed | Finished | Missed |
| c5 nearer | The same as c5 near, 35 px back | Missed | Finished | Missed |

Case A is also drawn on a blank frame with that course's layout, so that its test runs on a machine without the saved frames. It reads the same there.

Five of the seven are closed more than once (measured, by switching each change off on the loaded reader and reading the pictures again).

| Left switched on | A | c3 near | H1 | c3 nearer | c5 near | H2 | c5 nearer |
|---|---|---|---|---|---|---|---|
| The first rule's change alone | Missed | Missed | Missed | Missed | Finished | Finished | Finished |
| The 50 px limit alone | Missed | Missed | Missed | Finished | Missed | Finished | Finished |
| The 20 px condition alone | Missed | Missed | Missed | Missed | Missed | Missed | Missed |
| None, which is `s59-t68`'s reader | Finished | Finished | Finished | Finished | Finished | Finished | Finished |

So H2, and c5 with the marble stopping 35 px back, rest on the 20 px condition alone. The first rule's change moves no reading in these pictures while the 20 px condition is on. It is kept because it puts the owner names right, and the second rule should not be handed a wrongly named pair to judge.

### What stays open

**1. Two marbles from one launch pad, drawn as one trail** (c1a and c1c). The reader reads trails, not marbles. Where two marbles' trails touch at the pad it walks them as one trail, takes the second marble's end for that trail's start, and never judges it.

- *Which reader opened it.* Half is older than these branches. With marble 1's stretch ending inside the column's band (c1c), main reads finished too. Half is this branch's. With the stretch ending beside the band (c1a, 37 px from the column), main reads missed and this branch reads finished (drawn, measured). The second rule widens the hole, from a stretch that ends within 31.2 px of the column to one that ends within 50 px of it. On `s59-t68` it was 62.5 px.
- *The rules do not stand in front of it.* The checker passes a course whose pad has two connected ports when each route ends in a goal (read from `track_graph`, and measured on the course below). `label_run` counts no marbles. One saved row shows it. `PVILXO5GEU`, a flat course in deliver round `20261220-042016`, has a pad with two connected ports. The rules call it VALID, and its stored label is verified, on the reading "1 of 1 trails end in a goal" (measured). It was not handed out: the round's hand-out list holds one other code (measured). Whether its second marble finished is not known here.
- No level course with a saved run has a pad with two connected ports (measured by the reviewer, 122 courses).
- Two tests pin it, one for each half. Each says which reader opened it.
- The board that would test it is specified in the section above, with its ports corrected. It is not built.

**2. A marble that reaches the drop piece, stays up, and stops beside it, while a changed patch at the CATCH reaches a goal** (what is left of c5). The pad's trail comes within 20 px of the column and ends within 50 px of it. The second rule takes it for the stretch on top of a marble that dropped, and hands it on. The patch is read as the CATCH's trail, in the goal. The run reads finished (drawn, measured). Main reads it missed.

- *What it takes.* Two things in one run. A marble that goes right up to the drop piece's column, within 20 px, stays up, and stops 31 to 50 px from it. And something else that changes the picture from the CATCH's cell into a goal's circle. On a course with one marble nothing else moves (inferred). A second marble, a cannon's marble or a lever could do it (guess).
- *Which half the saved runs hold* (measured). Neither as drawn, and never both. For the first half the nearest are the marbles that bounced back off a drop piece: five of them, none nearer the column than 30.9 px. That is the mutation review's H2, and the reader now judges it. One more, `VPV5546NC4`, went into its drop piece, and its trail ends 56.0 px out, at the CATCH. For the second half there is one: `XTXHVSYP2F` has a patch of 55 pixels that the reader takes for a CATCH trail, ending 35.6 px from a goal. Its goal is hidden, so the run reads cannot tell.
- *A lead, measured and not built.* Such a patch is small. On the saved runs a real trail out of a CATCH has 719 pixels or more and is at least 68 px long. The one saved patch read as a CATCH trail has 55 pixels and is 15 px long (`XTXHVSYP2F`; its goal is hidden, so it reads cannot tell). A rule that asked for a trail one cell step long, 62.5 px, would have 5.5 px to spare on the saved side. That is too little to adopt without a played control.
- One test pins it.

**3. The older hand-off is as it was.** A trail that ends inside the column's 31.2 px band is handed on, whoever owns it and however it got there. This task did not change it. The two new conditions apply only to the second rule.

### What no saved run can show

- **A miss the second rule meets.** The rule needs a trail the reader names the CATCH's. This reader reads 51 saved level runs missed, over 11 courses, and in none is a trail named the CATCH's (measured). So the rule has never met a saved miss, and every miss it has been shown to judge is drawn.
- **That is not for want of marbles that dropped and then missed.** The saved runs do hold them. The planted level miss `9SJW2ZA42P` drops its marble. The marble leaves the turned CATCH away from the goal and stops on the ground one cell out (measured here on its 39 grader runs under `screenshots/deliver`: the trail's end lies 3.7 to 5.7 px off the line out of the CATCH on the ground and 26.4 to 34.0 px off the line over the level's top; on 7 of them, 586 to 591 px of trail lie on the first ground cell out of the CATCH. The builder of s59-t79 found it first, over all 41 runs). Its two stretches are drawn as one trail. The reader gives it to the pad and judges it at its far end, 102.9 to 118.8 px from the column: a miss. Four more misses have one long trail that ends 75 to 180 px from their CATCH, so they probably dropped too (inferred): `3H7NIDBHPC`, `YPMGLTUFEB`, `CW3BIWSK74`, `NZUU3NTSFF`. Earlier sentences in this note and in the reader's comments said the planted marble "stops on the level". That was wrong, and is corrected where it stood.
- **What no saved run has:** a marble that dropped and missed on the ground with its trail on the ground read apart from its stretch on top. Named the CATCH's, the reader judges it, a miss (drawn tests only). Left with the pad, where the pad is drawn over its CATCH, it is case A (drawn only). A played control is being built in another task, s59-t79. Its boards are uploaded, `VLVMWG9JOP`, `VAH3HF75RD` and `9YRNE5D4AI`, and not yet played. It is owed. Its result is not known here, and nothing in this section rests on it.
- **Two marbles on a level.** No saved level course has a pad with two connected ports (above).
- **Whether the three numbers are right.** 95 px, 20 px and 50 px were chosen with the saved runs in view, so the saved runs cannot test them (inferred). Each is on the side that reads a doubtful run as a miss.

### What the scan says

Every run folder under `screenshots` was read by three readers: main's, `s59-t68`'s and this one (measured). The list of folders was fixed first, so the three read one set: 1012 folders. 860 were read. 113 have no course bytes on disk and 39 have no frames after play. Of the 860, 163 are level runs, over 118 courses, and 697 are flat runs, over 500 courses.

| 860 runs | Main | `s59-t68` | `s59-t78` |
|---|---|---|---|
| Reads finished | 623 | 630 | 630 |
| Reads cannot tell | 157 | 157 | 157 |
| Reads missed | 80 | 73 | 73 |
| Goal hidden | 26 | 26 | 26 |

- **Against `s59-t68`'s reader:** no reading differs, no reason text, no frame number, no goal-hidden mark and no end point. Ten runs differ in owner names only. They are the ten above with the pad drawn over its CATCH, and each now reads exactly as main reads it.
- **Against main's reader:** seven readings differ, each from "1 of 2 trails end outside a goal" to "1 of 1 trails end in a goal". They are the same seven: `AMZOSGFDGO`, `YT4A9TV4UK`, `NXES54XAFM`, `T4345FD3PA`, `K2VFHAFPEO`, `3OF3VHZCM5`, `MH33G5AEOQ`. `label_run` says rejected for each under main's reader and verified under the other two. Seven more runs differ in owner names only: the seven listed under *The reader fix* where the trail on the ground starts at the CATCH, the pad stands clear, and the CATCH now owns it. `AMZOSGFDGO` differs in one end point, as before.
- **The flat runs:** all 697 read the same under the three readers, in every field.
- **The planted misses:** 89 runs with frames, 48 of `NEJM79WSO7` and 41 of `9SJW2ZA42P`. All 89 read the same under the three readers, in every field: 48 cannot tell and 41 missed.

These totals are larger than the 773 runs of the earlier scans. This scan takes every run folder and finds the course bytes of more of them, with the second reviewer's finder.

### What a mutation review found

A third reviewer put 71 wrong versions of the two rules into branch `s59-t68` and ran its tests against each (measured by that reviewer). 54 failed a test. 17 passed every test. It also drew two misses that `s59-t68`'s reader read finished, H1 and H2 in the tables above. All of it is folded into this branch.

- **H1 and H2 read missed here** (measured). H1 is c3 once more and is closed three times over. H2 rests on the 20 px condition alone.
- **12 of the 17 now fail a test** (measured: each was put into this branch's reader, the named test was run and failed, and the file was put back and checked). These are the ones that could read a miss as finished.
  - *The count of pad trails* (2). Only the wording of a reason held "exactly one pad trail". Two tests now hold it by a reading: `test_a_second_pad_trail_stopped_beside_the_column_is_judged_though_the_first_is_in_it` and `test_a_second_pads_marble_stopped_beside_the_column_is_judged_though_the_first_dropped`. In each the trail that must be judged goes into the column and stops 37 px beside it, so only the count keeps it judged.
  - *The limit measured from the wrong thing* (4): from the drop piece's point alone, or from a column that stands on the ground. `test_the_limit_on_the_end_is_measured_from_the_whole_column_all_round_it`, six cases, at the column's top, above it and below its foot.
  - *Two drop pieces* (4): the wrong column, or the wrong CATCH's name. `test_the_pads_one_trail_is_handed_on_beside_the_second_of_two_drop_pieces` and `test_a_trail_starting_in_a_catchs_cell_is_named_for_that_catch_among_two`.
  - *The limit 4 px short or long* (2). The limit test's two cases end 47 and 52 px from the column. The reviewer's own test for this pinned 62.5 px, so its numbers moved with the limit.
- **Five are left** (measured for the first two, inferred for the rest). The first rule's cell 4 px smaller or larger: both pass the cell's tests, which hold it at 27 and 38 px. A 5 px wide drawn line cannot pin it nearer. `<=` for `<` in the first rule and in the limit: they differ only at one exact distance. And "at most one pad trail" for "exactly one": with no pad trail there is nothing to hand on, so no reading can change.
- **A CATCH's trail is never handed on by the second rule.** `test_a_catch_trail_that_stalls_beside_the_column_is_judged_never_handed_on` draws one that comes within 13 px of the column and stalls 43 px from it. The wrong version that hands on any trail near the column fails both its cases.
- **The open-hole tests hold nothing in place.** The reviewer found that the test of two marbles drawn as one trail catches no wrong version, and hides every wrong count of pad trails, because the touching trails read as one pad trail whatever the count says. Their docstrings now say so.

### The tests

Every test named here is drawn and needs no saved frames. Each wrong version was put into the reader, the tests named for it were run, and the file was put back (measured). The first two rows, and the cut at 31.2 px, met every drawn test there was at the time. The others met only the tests named, so a row proves that the wrong version fails, not which other tests it fails.

| Wrong version | Tests that fail |
|---|---|
| The first rule removed | Five, `test_a_trail_starting_in_the_catchs_cell_is_the_catchs_however_near_the_pad_stands` among them |
| The first rule's guard removed, which is `s59-t68`'s rule | Six, each by an owner's name: case A on the blank frame, three stops of c3, `test_a_pad_drawn_over_its_catch_keeps_its_stretch_on_top_and_the_marbles_stop_is_judged`, and the 79 px case below |
| The cut at 31.2 px (the design reviewer's patch), or at 75 px | `test_a_start_in_the_catchs_cell_names_the_catch_only_where_no_pad_is_drawn_over_it`, the pad 79 px from the CATCH |
| The cut at 120 px | The same test, the pad 109 px from the CATCH |
| The first rule's cell 62.5, 45 or 20 px wide | `test_the_catchs_cell_ends_half_a_cell_step_from_its_point` |
| The first rule looking at the far end, at either end, or at any pixel | `test_a_stretch_on_top_that_ends_in_the_catchs_cell_below_a_drop_is_still_the_pads` |
| The second rule removed | `test_a_pad_trail_ending_beside_the_drop_piece_is_handed_on_when_a_trail_leaves_the_catch` |
| The second rule without a CATCH trail, or with a CATCH that has no trail | `test_a_pad_trail_ending_beside_the_drop_piece_with_no_trail_leaving_the_catch_is_a_miss` |
| The second rule counting a CATCH trail that itself ends in a column | `test_a_catch_trail_that_ends_in_the_column_does_not_hand_the_pads_trail_on`, redrawn in this task |
| The second rule also handing on a CATCH trail that misses | `test_two_trails_out_of_the_catch_are_both_judged` |
| A CATCH trail that misses no longer a miss | `test_a_catchs_trail_that_misses_is_a_miss_whatever_the_pads_trail_did` |
| The second rule handing on any trail near the column | `test_a_catch_trail_that_stalls_beside_the_column_is_judged_never_handed_on` |
| Any number of pad trails; one or two; no count at all; a pad trail the band handed on not counted | Both tests of a second pad trail stopped beside the column |
| "One pad has trails" for "one pad trail" | The first of those two tests |
| "No pad has two trails" for "one pad trail" | The second of them |
| Both distances removed, which is `s59-t63`'s rule | Ten cases: the limit's, the 20 px condition's, c5 at its three stops and H2 among them |
| The limit at 62.5 px again | The limit's 52 px case, and the three 56 px cases all round the column |
| The limit at 45 or 46 px | The limit's 47 px case |
| The limit at 54 or 56 px | The limit's 52 px case |
| The limit measured from the piece's point, or from a column on the ground | `test_the_limit_on_the_end_is_measured_from_the_whole_column_all_round_it` |
| The 20 px condition removed | `test_the_pads_one_trail_is_handed_on_only_when_it_came_near_the_column` at 28 px, c5 at 35 px, and H2 |
| The 20 px condition at 31.2 px | The same test, at 28 px |
| The 20 px condition at 10 px | The same test, at 12 px |
| The nearest approach taken at the trail's end only | `test_a_pad_trail_ending_beside_the_drop_piece_is_handed_on_when_a_trail_leaves_the_catch` |
| The nearest approach taken to any drop column | `test_a_trail_through_one_drop_piece_that_stops_short_of_another_is_judged` |
| Every drop column for any; the first column only; the first or the last CATCH's name | `test_the_pads_one_trail_is_handed_on_beside_the_second_of_two_drop_pieces`, `test_a_trail_starting_in_a_catchs_cell_is_named_for_that_catch_among_two` |

Not failing any test: the five wrong versions listed under *What a mutation review found*.

### How to check this

- The change: `git diff s59-t68 s59-t78 -- traxgen/trail.py`.
- The drawn cases and the edges: `uv run pytest -n 0 tests/test_trail.py -k "case_a or drawn_over or names_the_catch_only or came_near or ends_near or patch_at or open_hole or ends_in_the_column or below_a_drop or catchs_cell_ends or second_pad or two_trails_out or short_of_another or bounced_back or stalls_beside or all_round_it or second_of_two or among_two"`.
- Case A on the saved course and frame: `uv run pytest -n 0 tests/test_trail.py -k played_courses_own_bytes`. It skips on a machine without `screenshots/deliver/20261218-142035`.
- The three open holes: `uv run pytest -n 0 tests/test_trail.py -k open_hole`. Each passes while the hole is open. A reader that closes one fails its test, and that is the cue to pin the new reading.
- The saved runs that moved: the commands under *The reader fix* still hold.
- This task's scripts and their output are in `/private/tmp/claude-501/s/526551741206/scratchpad/t78/`. That folder is temporary. `scan3.py` reads every run with one reader, and `diff3.py` compares the three; `diff3.txt` is its output. `approach.py` walks every trail on the level runs, and `approach_report.txt` and `ends_table.txt` hold the distances quoted here. `repro_before_fix.txt` and `repro_after_fix.txt` are the drawn cases under the three readers. `ablate.txt` is each change switched off alone. `kill_proofs.py` puts each wrong version into the reader and runs the tests named for it; `mutants_first_run_partial.txt` and the four `kill_*.txt` files are its output. `planted_check.txt` and `planted_lines.py` are the planted level miss. The second reviewer's own scripts are in `/private/tmp/claude-501/s/526551741206/scratchpad/panel-t68-design/`, and the mutation reviewer's in `/private/tmp/claude-501/s/526551741206/scratchpad/mut-t68-work/`.
