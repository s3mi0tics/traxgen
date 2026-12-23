# The next unknowns, for the s60 night

Written by s59-t16, 2026-12-17. Every count in the ranking is printed by `uv run python -m scripts.plan_unknowns`. s59-t18 added the paragraph on rails falling into a catch. s59-t32 added the day night's results (2026-12-18) and the follow-up boards. s59-t38 added the follow-up results and the step rule built from them. s59-t42 added the boards that test how far the step rule reaches. s59-t43 added their results, on the branch that merges the rule. s59-t44 added boards for the last 8 shapes. s59-t45 added their results. s59-t64 added the played sample of 2026-12-20 and the corrected step rule, on branch `s59-t64`. s59-t67 narrowed that rule to the shapes the app has played, on branch `s59-t67`. s59-t70 made the lower piece's side part of a played shape, after s59-t69's side boards, on branch `s59-t70`. s59-t77 held a played shape to the pad form its plays had, after a reviewer's finding, on branch `s59-t77`.

## What the day night found

The four boards played on 2026-12-18, in `screenshots/night/20261218-120339`. Each control finished.

- **step-down.** Both tests were refused. The play button stayed pale: the app would not play the layout. No marble moved.
- **rail-over.** The rail carried the marble over the curve into the basin.
- **catch-rail.** A flat rail carried the marble out of the catch into the basin.
- **bernoulli.** The right rail carried the marble down 6. The left rail gave two answers. The trail ended outside the basin, but the burst said finished, by its glow, on 5 sparkles. That one plays again.

One thing the step-down board got wrong. This page said its shape was the search's commonest: a pad 2 up beside a basin, 13 of the 65. That count did not say which side of the basin faces the pad. Counted again with the side, those 13 turn the basin's closed side to the pad. The board turned the basin's open side to it. Only 3 of the 65 do that. So the refusal is real, but it covers 3 courses, not 13. The follow-up boards below test the closed sides.

Each answer becomes a rule in its own task, after you say yes. The step answers are the first: the rule is built on branch `s59-t38` (below). It waits for your yes.

## The step rule (s59-t38)

Built on branch `s59-t38`. Branch `s59-t45` is main with it merged (through `s59-t43`), and with every step board below played. It merges only when you say yes.

**Corrected by s59-t64.** The second bullet below is wrong: the app does not refuse an open side below a pad. The next section says why the boards misled and gives the corrected rule. This section stays as the record of the first rule, and its counts are the first rule's.

The rule, in plain words. A launch pad stands higher than the piece beside one of its ports, and no rail joins them. Look at the lower piece's side that faces the pad.

- That side takes no marble in. The pad sends no marble there. The checker reads it as if the two stood at one height: no connection.
- That side takes a marble in. The app refuses the layout: the play button stays pale. The checker calls the course invalid.

The rule was built on 22 boards, all played on 2026-12-18, each once. They cover less than this section first said. The 13 closed boards cover a pad that also has a rail out: a closed side below it makes no connection (measured). The 9 open boards cover only a pad whose one neighbour is the lower piece: the app refuses that layout (measured). No board put an open side below a pad that had another way out. The sample of 2026-12-20 did, and the app played it (next section). The rule came from the first six boards (s59-t32). The other sixteen tested how far it reaches: eight from s59-t42, then eight from s59-t44 for the shapes those left. Each one played as the rule predicted.

| Lower piece, side to the pad | Pad | Code | What the app did | Board |
|---|---|---|---|---|
| Basin, open | 2 up | `UZZS7P4JUP` | refused | step-down |
| Basin, open | 5 up | `G8N55XYU7J` | refused | step-down |
| Curve, open | 2 up | `UNFJB7TCKU` | refused | step-open |
| Basin, closed | 2 up | `FAMAHTUWHZ` | finished | step-closed |
| Curve, closed | 5 up | `JEQ3HSZ7WB` | finished | step-closed |
| Goal rail, closed | 2 up | `MEQGF78C5P` | finished | step-closed |
| Switch (right), closed | 2 up | `W7TBQ9GM7M` | finished | generalize-closed |
| Switch (right), closed | 5 up | `XI2C68LFDJ` | finished | generalize-closed |
| Curve, closed | 2 up | `6DYRBP6KTV` | finished | generalize-closed |
| Basin, closed | 5 up | `UI3EYKFXGP` | finished | generalize-closed |
| Goal rail, closed | 5 up | `PNY899VFEK` | finished | generalize-closed |
| Threeway, open | 2 up | `A4Y7IGZ9TA` | refused | generalize-open |
| Cross, open | 5 up | `Z63IVUZ72I` | refused | generalize-open |
| Curve, open | 5 up | `CCAUOMFJ2F` | refused | generalize-open |
| Basin, closed | 7 up | `K28BJ44OCN` | finished | remaining-closed |
| Switch (left), closed | 2 up | `KIQDVEVEX3` | finished | remaining-closed |
| Basin, closed | 4 up | `2QMB978F6H` | finished | remaining-closed |
| Cross, closed | 2 up | `GIV24FTLQL` | finished | remaining-closed |
| Goal rail, closed | 4 up | `RV2467HHTB` | finished | remaining-closed |
| Switch (right), open | 5 up | `PIKFZA3HCV` | refused | remaining-open |
| Threeway, open | 5 up | `PB58NQFKR8` | refused | remaining-open |
| Cross, open | 2 up | `IVT28AQ8HT` | refused | remaining-open |

Every control finished. The checker reads all 43 courses, the 22 tests and their 21 controls, as the app played them. Each test's expected reading in `scripts/plan_unknowns.py` (`Case.reads`) is copied from its play, not from the rule.

The two right-switch tests (s59-t42) finished by their trails, each ending in the route's goal. Their bursts showed 4 sparkles, under the burst's own count of 6. The trail is the deciding check (D117).

What stays as it was. A catch 6 below any piece beside it, entered by its side 5 or 3, is still a step into the catch. Any other piece higher than the one beside it is still unmeasured. So is a pad lower than its neighbour.

What it changes:

- **The search sample** (every 997th of 4,654,469 courses: 4,668). Before: 4,574 valid, 14 invalid, 80 unmeasured. After: 4,635 valid, 33 invalid, 0 unmeasured. All 80 moved: 61 to valid, 19 to invalid. No course that was valid or invalid changed. Re-run on the merged branch (s59-t43): the same 4,635 valid, 33 invalid, 0 unmeasured. Re-run on `s59-t45`, with s59-t44's boards in: the same.
- **The 65 step courses.** 48 had a closed side to the pad. All 48 turn valid. 17 had an open side. All 17 turn invalid.
- **The 15 switch courses.** Each had a switch below a raised pad, beside its port. The old checker counted that as a second marble reaching the switch. 13 turn the switch's closed side to the pad, and turn valid. 2 turn an open side to it, and turn invalid.
- **The tracks saved in the app.** As the checker reads them, the rule touches none of the 674, and no verdict changes. Read through the tower census's what-if, with towers flattened, it touches 4. Each has a closed side below a raised pad, and these saved tracks work, which fits the rule. One turns valid (`4QYNXE8XPG`). Three stop on a later unknown instead. None turns invalid. Re-run on the merged branch: the audit's output is main's, line for line, plus the line that says the rule touches none.
- **The labelled runs** (244 on disk, played in the app). The rule touches none. No verdict changes. Re-run on the merged branch, with 291 on disk: the rule still touches none.
- **Every search course** (4,654,469). The rule touches 70,904 and changes every one of them, all unmeasured before: 56,036 turn valid, 14,868 turn invalid. No course that was valid or invalid changes. Re-run on the merged branch: the same counts.

How far the boards reach. Each of the 80 sample courses the rule reads holds one launch pad above one lower piece. A shape is that piece, its side open or closed, and how high the pad stands. The first six boards held the shapes of 33 of the 80. The eight reach boards held the shapes of 33 more, and the last eight boards (s59-t44) the other 14. So all 80 match a played board exactly: every shape in the sample is played.

The last eight closed a gap of 14 courses. Five of their shapes, 8 courses, were a played piece and side at a height no board had used: the basin's wall 7 and 4 up, the goal rail's wall 4 up, the threeway's opening 5 up and the cross's opening 2 up. The other three, 6 courses, were sides no board had played at any height: the left switch's wall, the right switch's opening and the cross's wall. Each played as the rule predicted (*What the app did with the last eight*, below).

`uv run python -m scripts.plan_unknowns` prints the shapes as its last table, "pad steps in the sample". Each shape names the test that played it, and none says "no board".

`uv run python -m scripts.audit_checker_corpus --generated` prints the rule's changes over every search course. The plain audit prints them for the saved tracks.

## The step rule against its played sample (s59-t64)

Built on branch `s59-t64`. It merges only when you say yes. Each claim below is marked measured, inferred or guess.

### What was played

s59-t60 picked 36 search courses the step rule had changed. The night of 2026-12-20 played each once (`screenshots/night/20261220-023305`). 24 had a closed side below the pad: the rule called them valid. 12 had an open side: the rule called them invalid, and said the app would refuse them.

- **The 12 open ones.** The app played all 12. Measured: 12 white play buttons, and play started on each. 11 trails were read into a goal. One was read ending outside it: `PNDV98O5I7`.
- **The 24 closed ones.** The app played all 24. Measured: 22 trails were read into a goal. Two were read ending outside it: `PJ3DLR5LS2` and `7JYKF7CBWR`, both with the pad 7 up.
- **The three read outside a goal.** The app's finish burst fired on all three (measured). I read them as finishes the camera could not follow (inferred). The evidence, and the boards that would settle it, are under *What the corrected rule cannot explain*.

### What the first rule got wrong

It said an open side below a raised pad makes the app refuse the layout. That is wrong. The app played all 12 (measured).

The mistake was the cautious kind. The rule called 12 courses invalid that the app plays. Of the 24 it called valid, 22 were seen to finish. The other 2 are the pad-7-up pair: the burst says finished and the trail says not. So the sample shows the first rule handing out nothing that was seen to miss in clear view.

### Why the boards misled

On each of the 9 boards the app refused, the lower piece was the only thing beside the pad. No rail left the pad. No piece stood at the pad's height. (Measured: the column "the pad's other ways out" of `--played`, below.)

On each of the 12 sample courses, the pad also had a piece at its own height beside another port. The marble left that way.

So the 9 refusals were pads with no way out. A pad with no way out loads no marble at any height. That was measured long before these boards: a pad beside a goal turned away shows a pale play button (the first placement sweeps, `graph.MEASURED_RUNS`). The open side had nothing to do with it. (Inferred: it is the one difference between the 9 boards and the 12 courses, and it is a rule already measured.)

| | The pad has another way out | The pad has none |
|---|---|---|
| Open side below the pad | 12 sample courses: all played, 11 read finished | 9 boards: refused |
| Closed side below the pad | 13 boards: finished. 24 sample courses: all played, 22 read finished | no course played |

The boards filled two cells and the rule spoke for all four. The sample filled a third.

One of each, side by side. `UNFJB7TCKU` is a refused board. `FEUOKUC8CP` is a played sample course. Both have a CURVE on the plate with an open side to a pad 2 up.

| | `UNFJB7TCKU` (refused) | `FEUOKUC8CP` (played, finished) |
|---|---|---|
| Launch pad | cell (-5, 2), 2 up | cell (0, 4), 2 up |
| Lower piece beside a port | CURVE at (-5, 3), on the plate, its side 2 (open) to the pad's east port | CURVE at (1, 3), on the plate, its side 2 (open) to the pad's south-west port |
| The pad's other ports | nothing beside either | north-west: a CURVE at (-1, 4), 2 up, which takes the marble in. East: nothing |
| Other pieces | GOAL_BASIN at (-6, 4) | CURVE at (-1, 3), 2 up; GOAL_BASIN at (1, 2) |
| Rails | none | one, 2 cells, falling 2: from the CURVE at (-1, 3) down to the lower CURVE at (1, 3) |
| Where the marble goes | nowhere: none loads | pad, CURVE, CURVE, down the rail, the lower CURVE, the basin |

The basin pair is the same: `UZZS7P4JUP` (refused) has a pad and a basin and nothing else. `K4J6Q3VABF` (played) has a CURVE at the pad's height beside the pad's east port, then a rail down to a CURVE and into the basin, which stands beside the pad's south-west port.

In `before.png`, the refused board shows the pad, the curve and the basin alone. The played course shows the pad with a curve at its height on one side and the lower curve on another. (Seen in the frames, by eye.)

### The corrected rule

A launch pad stands higher than the piece beside one of its ports, and no rail joins them. The pad sends no marble there, whichever way the lower piece's side faces.

- Measured for a closed side: 13 boards and 24 sample courses. The app played all 37, and 35 trails were read into a goal.
- Measured for an open side: 12 sample courses, all played, 11 trails read into a goal. In each last frame there is one trail, and it leaves the pad by the other port. None runs from the pad into the lower piece. (By eye, 12 of 12.) In 4 of the 12 a marble stepping down would have rolled off the far end of a track into an empty cell, in plain view (`PNDV98O5I7`, `FEUOKUC8CP`, `DFSLMAX4OK`, `CAWDCMAF2D`). In 2 more it would have been held in a switch (`RHU398QGP8`, `E2EM8FJWG4`), which may not show. In the other 6 it would have rejoined the route or dropped into the goal, so those 6 rest on the frames alone.
- Inferred: any shape the one-rail search does not hold, such as an open side below a pad 4 or 7 up. The two-rail search does hold such shapes, and s59-t67 narrowed the rule so it no longer answers for them (*What a reviewer found, and the narrower rule*, below).

Nothing else changes. A pad with no way out is still invalid, as it always was: "no marble loads". So the 9 refused boards still read invalid. The reason is now the true one.

The change to the checker is small. The first rule's refusal is deleted. A step below a pad is read as no connection for both kinds of side, where before it was only for a closed one.

### Every played course against the checker

`uv run python -m scripts.plan_unknowns --played` prints one row per played course, 99 rows:

- the seven step boards: 22 tests and their 21 controls, each read from its saved frames since s59-t67;
- the 36 sample courses, read from the uploaded files and the saved frames;
- the record's 20 finishes (`graph.MEASURED_FINISHES`), a pad and a goal rail each.

It needs `screenshots/` on this Mac, and takes about a minute and a half. A row says "as played" when the checker reads valid and the course finished, or reads invalid and the course was refused or missed. For the sample, finished or missed is the trail's reading, as the night's judge takes it. Its last two lines, on branch `s59-t64` (since s59-t67 the table has a row per play, and the first play's line still reads 96 of 99 with these three named):

```
99 courses: 96 as played, 3 not, 0 with no reading; not as played: PJ3DLR5LS2; not as played: 7JYKF7CBWR; not as played: PNDV98O5I7
58 hold a pad step; by the pad's other ways out and the checker's reading: 0, INVALID: 9; 1, VALID: 49
```

So the corrected rule reads 96 of 99 as played (measured). The 3 it does not are the three whose trail was read outside a goal. It calls them valid.

For comparison, the night's judge held main's rule to what main said would happen. It marked 14 of the 36 sample courses as disagreeing: all 12 open ones, and the same pad-7-up pair (measured: `round_01_judge.txt`, `round_02_judge.txt`).

Beyond the 99: there are 488 labelled runs on disk. None holds a pad step, and none reads differently on the branch than on main (measured, a scratch comparison of the two checkers).

### What the corrected rule cannot explain

**First, `PJ3DLR5LS2` and `7JYKF7CBWR`** (closed side, pad 7 up). The trail says they missed. The rule says they are valid. Main's rule says valid too, so this is not about which step rule is right.

- The rail is not the cause. Each rail is 3 cells long and falls 7. That is its length's limit, not past it (`RAIL_MAX_DROP`). The sample's other course with a pad 7 up, `5YNXU4UOI9`, has the same rail into a basin, and its trail was read into the goal. So was the board `K28BJ44OCN`'s. (Measured.)
- In both, the goal stands one cell east of the pad. A pad 7 up is drawn 21 px and 24 px from that goal's place on screen. Every goal the reader read right in the sample is more than 51 px from any raised piece. (Measured from the screen map.) In `before.png` the goal is not in the picture: the pad covers it. (By eye.)
- The app's finish burst fired on both: 24 and 20 sparkles. (Measured.) In `PJ3DLR5LS2` the sparkles rise from behind the pad. (By eye.)
- The reader put the trail's end 229 px and 82 px from the goal. (Measured.) The trail curls back behind the pad, and I think the reader took a point far round the curl as its end. (Guess.)
- What I conclude: the marble finished out of sight. (Inferred, from the burst and the hidden goal. Not measured: no trail was read into these goals.)

**Then `PNDV98O5I7`** (open side, pad 5 up). The trail says it missed. The rule says valid.

- The marble did not step down into the open CURVE. It left the pad by its south-west port into a THREEWAY at the pad's height, went on to a CURVE, down a 2-cell rail falling 5 into the lower CURVE, and into the basin. (By eye, from the frames.)
- The burst fired, 30 sparkles, and it starts over the basin. The last frame shows a trail ending in the basin. (Measured burst; the rest by eye.)
- The lower CURVE stands one cell east of the pad. The pad, 5 up, is drawn over it and hides part of the trail. The reader put the end 97 px from the basin. (Measured end; the cause is inferred.)

**The boards that would settle it.** The same three courses turned half round, so the goal stands in front of the pad on screen. Each is checked here and not uploaded: it passes the set check, the checker reads it valid with the same pad step, the reader has its goal in view, and no lower piece is drawn within 96 px of a higher one. As search rows (tiles in walk order, then the rail):

```
PJ3DLR5LS2 turned: STARTER (5,-5) r3; CANNON (6,-5) r0; CURVE (7,-5) r2; CURVE (8,-6) r4; GOAL_BASIN (5,-6) r3; rail from tile 3, direction 2, falling 7
7JYKF7CBWR turned: STARTER (-4,3) r3; CURVE (-3,3) r5; CURVE (-3,0) r3; CURVE (-4,1) r4; GOAL_RAIL (-4,2) r1; rail from tile 1, direction 3, falling 7
PNDV98O5I7 turned: STARTER (3,-4) r3; THREEWAY (2,-3) r3; CURVE (1,-3) r1; CURVE (3,-5) r4; GOAL_BASIN (2,-5) r3; rail from tile 2, direction 4, falling 5
```

If a turned course's trail is read into its goal, the first reading was the camera. If it misses in clear view, a pad that high over that route has a fault no rule holds yet, and those courses should not be handed out. Turning a course is assumed not to change how it plays (inferred: the rail boards played the same in every direction, s55-t11).

**The reader's gap.** The trail reader asks whether a goal is hidden only on courses with a drop piece (`trail.layout_and_hidden`). A goal behind a pad raised on stackers is read as in view. That is a fault in the reader, not in a rule. It errs the cautious way: deliver would label such a finish rejected. It is not fixed here: `traxgen/trail.py` is outside this task.

How common the shape is, in every 97th search course (47,984 checked). The branch reads 60 valid courses whose goal is drawn under 31 px from a higher piece's place: about 5,800 of the whole search. 32 of the 60 hold a pad step and 28 do not. Another 175 have a goal 31 to 62 px away: about 17,000. (Measured counts. The 31 px cut is a guess: the two lost goals were at 21 and 24 px, and the nearest goal read right was at 52 px.)

**What the evidence does pin down.** Three step rules are possible for an open side below a pad that has another way out.

- The app refuses the layout. Ruled out: 12 white play buttons (measured).
- The marble steps down into the lower piece. Ruled out by eye: no last frame shows a trail from the pad into the lower piece, and in 4 of the 12 that marble would have rolled off the track in plain view. The reader's own trail count would not show it, because the two trails would merge into one (inferred from the reader's code).
- The pad sends no marble there. All 12 fit. This is the corrected rule.

### What moved in the search

Every one of the 4,654,469 search courses went through the branch's checker. Main's checker (7772e2f) read every course that holds a pad step, 70,904, and every 97th of the rest, 47,253. (Measured, one pass, about 21 minutes.)

- **14,868 courses change, all from invalid to valid.** Each has an open side below the pad. Main refused each one. The branch reads each by its route, and every route ends in a goal.
- **Nothing moves any other way.** No valid course turns invalid or unmeasured. The 56,036 courses with a closed side below the pad read valid on both. Of the 47,253 others checked by both, 0 differ.
- **By the lower piece:** CURVE 7,024. CROSS 2,940. THREEWAY 2,548. GOAL_BASIN 856. SWITCH_LEFT 760. SWITCH_RIGHT 740.
- **Totals.** Branch: 4,636,525 valid, 17,194 invalid, 750 unmeasured. Main: 4,621,657 valid, 32,062 invalid, 750 unmeasured. (Main's totals are the branch's with the 14,868 moved back. Main did not read every course in this pass.)

The count's script is in the session scratchpad and will be cleared. The lasting command is `uv run python -m scripts.audit_checker_corpus --generated`, which compares the checker with the pad rule lifted against the checker as it stands. Run on the branch, it printed `search: s59-t38's rule fires on 70904, changes 70904: UNMEASURED -> VALID 70904`, and no line for the 488 labelled runs: the rule fires on none of them. On main the same command printed `UNMEASURED -> INVALID 14868; UNMEASURED -> VALID 56036` (s59-t38). The two agree with the count above. It takes about 23 minutes.

### What is still unmeasured

- **Each sample course played once.** One play can mislead. The first rule also rested on single plays; its fault was the boards' design, not a chance play.
- **Open shapes.** The whole one-rail search holds 12: each of the six lower pieces, with the pad 2 up and 5 up. The sample played one course of each (measured). In every 97th search course, all 132 with an open side have the pad's marble leaving into a piece at the pad's height, as in the 12 played. None leaves by a rail from the pad. (Measured on that sample. The whole search was not counted this way.)
- **A lower piece that is not on the route.** In every search course the lower piece beside the pad is a later piece of the same route. A hand-built course could put a side piece there. The rule reads it the same way (inferred).
- **Closed shapes.** The every-97th sample held 20, each played. The whole search was not counted by closed shape here.
- **A closed side below a pad with no other way out.** No course played it. The checker reads it "no marble loads", as before the step rule and since. The search builds no such course.
- **A pad below the piece beside it, and any other piece above its neighbour.** Still unmeasured, as before.
- **Whether the three lost trails were finishes.** The turned boards above.

### Your choice

Superseded: s59-t67 narrowed this rule, and its section below ends with the choice as it now stands.

1. **Merge the corrected rule** (branch `s59-t64`). 14,868 more search courses read valid, and deliver may hand them out. It rests on 12 plays, one per open shape, each once. If one of those shapes misbehaves in a way the 12 did not show, deliver would hand out a course that misses. Deliver still plays what it calls verified.
2. **Keep main's rule.** It is known wrong, 12 of 12, in the safe direction. It withholds those 14,868 courses, 0.3% of the search, and the reason it prints for them is false.
3. **Revert the step rule** to before s59-t45. All 70,904 pad-step courses read unmeasured again, the 56,036 closed ones too. 37 plays support the closed half, so nothing here argues for this.

I would merge it. Either way, the three turned boards and the reader's gap are worth their own task: they decide whether a pad 7 up with the goal behind it can be checked by play at all.

## What a reviewer found, and the narrower rule (s59-t67)

Built on branch `s59-t67`, which is `s59-t64` with the rule narrowed. It merges only when you say yes. Each claim is marked measured, inferred or guess.

### What the reviewer found

A fresh reviewer went through branch `s59-t64`. Its main finding holds (measured again here).

- **The corrected rule answered for shapes no play held.** All 12 open-side plays had the lower piece on the plate, the pad 2 or 5 above it, and the pad's marble leaving into a piece at the pad's height. The one-rail search builds only that, so nothing showed there. The two-rail search builds more: a pad 4, or 6 to 16, above the piece; a lower piece on stackers; a pad whose marble leaves by a rail. The night's rails round (`deliver --rails --max-rails 2`) and `generate --search --rails --max-rails 2` use that search. The `s59-t64` rule called those shapes valid with no play behind them. My note said the search holds no such shapes. That was true of the one-rail search only.
- **Three wrong rules passed every test.** The tests pinned the played points and nothing past them. Each of the three now fails a named test (below).
- **Words.** The note and a comment said "finished" for all 24 closed and all 12 open sample courses. 22 and 11 were read finished. Fixed.

### What was played, as a table

`uv run python -m scripts.plan_unknowns --shapes` prints the 58 played pad steps, one row each: the lower piece, which of its sides faces the pad, its own height, the fall, and how the pad's marble left. It reads the boards from their builders and the sample from its uploaded files, and takes a few seconds. Its last lines (measured):

```
58 played pad steps; they span:
  closed side: kinds CANNON, CROSS, CURVE, GOAL_BASIN, GOAL_RAIL, SWITCH_LEFT, SWITCH_RIGHT, THREEWAY; heights 0; falls 2, 4, 5, 7; ways out a piece at its height, a rail
  open side, the pad has another way out: kinds CROSS, CURVE, GOAL_BASIN, SWITCH_LEFT, SWITCH_RIGHT, THREEWAY; heights 0; falls 2, 5; ways out a piece at its height
  open side, the pad has no other way out: kinds CROSS, CURVE, GOAL_BASIN, SWITCH_RIGHT, THREEWAY; heights 0; falls 2, 5; ways out no way
```

"Heights 0" means the lower piece stood on the plate, in all 58.

### The narrower rule

For an open side below a pad, the rule now answers only inside what was played. There, the pad sends no marble down, as `s59-t64` had it. Outside, the step reads unmeasured, as it did before any step rule.

What "inside" means, one part at a time:

- **The lower piece stands on the plate.** Every played lower piece did. No play put one on stackers below a pad.
- **The pad is 2 or 5 above it.** Those are the only two falls an open side was played at. One play each cannot show that the falls between them, or past them, behave the same.
- **No rail leaves the pad.** In all 12 open-side plays the pad's marble left into a piece at the pad's height. A pad whose marble leaves by a rail was played only above a closed side.
- **The lower piece is one of six kinds:** CURVE, CROSS, THREEWAY, both switches, GOAL_BASIN. Each was played at both falls, so all 12 pairs of kind and fall have a play. A GOAL_RAIL's way in and a CANNON's were never played below a pad.
- **What else stands at the pad's ports** was not part of the shape until `s59-t77` (the section *The pad form the plays held*, below). Until then a played shape read "no connection" whatever stood at the pad's other two ports.
- **Which open side faces the pad** was not part of the shape on `s59-t67`. It is on `s59-t70` (the section *Every open side played but one*, below). The reasoning here was: the rule says no marble leaves the pad there, so the side cannot matter, and 12 pairs of piece and side were played alike (10 in the sample, 5 on the refused boards, 3 of them the same pairs). This bullet put the cost at 5,564 of the 14,868 one-rail courses: a CURVE's side 0, 3 or 4, or a CROSS's side 5. That count took a refused board as a play of its side. Counted against plays where the pad had another way out, as it has in every one-rail course, it was 6,832: those four pairs, a CROSS's side 1 and a GOAL_BASIN's side 2 (measured again by s59-t70's pass).

How strong the played open shapes are (the reviewer's third finding, which holds):

- On the 9 refused boards the open side was the pad's only neighbour, and the play button stayed pale. So no marble loaded toward that side. If the step were a join, the pad would have had a way out. (Measured, for 5 pairs: GOAL_BASIN side 2, CURVE side 2, THREEWAY side 1 and CROSS side 1 at both falls, SWITCH_RIGHT side 4 at 5.)
- In 4 of the 12 sample plays a marble stepping down would have rolled off the track in plain view, and none did (`PNDV98O5I7`, `FEUOKUC8CP`, `DFSLMAX4OK`, `CAWDCMAF2D`: a CURVE's side 2 and a CROSS's side 4, at both falls).
- In the other 8 it would have rejoined the route, dropped into the goal, or stopped in a switch. Those rest on the frames, by eye. The two THREEWAY plays (`EOBV5LC9L8`, `BQ3UQ3ZHB8`) are the weakest: the step port is on the pad's far side, out of view. For the THREEWAY's side 1 the refused boards stand in. For its side 3 nothing does.

Closed sides read as main reads them. Main has given those verdicts since 2026-12-19, and this branch does not touch them.

### The played table, and the second plays

`--played` now reads every board course from its saved frames, not from what its case records, and prints a row per saved run. While this was written, another task's night (`screenshots/night/20261221-014707`, s59-t66) played the 36 sample courses a second time. Its last lines on this branch (measured, 2026-12-21 02:39):

```
play 1, 99 courses: 96 as played, 3 not, 0 with no reading; not as played: PJ3DLR5LS2; not as played: 7JYKF7CBWR; not as played: PNDV98O5I7
play 2, 36 courses: 34 as played, 2 not, 0 with no reading; not as played: PJ3DLR5LS2; not as played: 7JYKF7CBWR
58 hold a pad step; by the pad's other ways out and the checker's reading: 0, INVALID: 9; 1, VALID: 49
```

- The first plays read as before: 96 of 99, the same three named.
- All 36 second plays were played by the app. 34 trails were read into a goal.
- `PNDV98O5I7`'s second play was read into its goal. On the second plays all 12 open-side courses were read finished.
- `PJ3DLR5LS2` and `7JYKF7CBWR` were read ending outside the goal again, and the burst fired again (26 and 25 sparkles). Two plays agree, so that reading is steady. Whether it is the camera is s59-t66's question: its night also plays those two courses turned half round, and it reports them.

### The three wrong rules, and the tests that stop them

- **A: the rule answers only when the lower piece stands on the plate.** Fails `test_a_closed_side_below_the_pad_is_no_connection_at_every_fall_and_height`: a closed side of a piece on stackers must still read as main reads it.
- **H: the rule answers only at the falls 2, 4, 5 and 7.** Fails the same test, at the falls 1, 3, 6 and 8.
- **K: an open side is no connection at the falls 2 and 5, and a join at any other.** Fails `test_an_open_side_at_a_fall_no_play_held_is_an_unmeasured_step`: a join into a basin's open side would read valid where the rule must say unmeasured.

Each edge of the open shape has its own test with a made-up course just outside it: the fall (1, 3, 4, 6, 7, 8), a lower piece on stackers, a pad that leaves by a rail, and a GOAL_RAIL or CANNON as the lower piece. All read unmeasured.

### What it changes

**The one-rail search**, every one of its 4,654,469 courses (measured, one pass, 22 minutes):

- Against `s59-t64`: 0 courses change.
- Against main: 14,868 change, all from invalid to valid. The same 14,868 as `s59-t64`.
- Every open side in it is inside the played shapes: 0 of 14,868 outside.

**A sample of the two-rail search** (measured, one pass, about 4 minutes). Routes with exactly two rails and no level, from every 7th of the 104 launch-pad starts, at most 400,000 routes per start, every 23rd checked: 99,847 courses. It is the reviewer's sample, run again through four checkers.

- 804 hold an open side below a pad. 117 are inside the played shapes. 687 are outside.
- Against `s59-t64`: 687 change, all from valid to unmeasured. They are exactly the 687 outside, so no unplayed open shape is left valid.
- Against main: 804 change. 117 go from invalid to valid. 687 go from invalid to unmeasured.
- Why the 687 are outside: the pad's marble leaves by a rail (135), the fall is not 2 or 5 (119), both of those (335), or the lower piece stands on stackers (98). The falls run from 4 up to 16.
- Of the other 96,699 courses, every 97th went through all four checkers: 996, and 0 differ.

The sample walked 2,296,500 routes from 15 starts. The 687 stand for about 15,800 of those (times 23). All 104 starts would hold several times that. (Guess: the starts differ.)

### Closed sides outside the played shapes: counted, not changed

Main gives a verdict for a closed side below a pad at any fall and height, and has since 2026-12-19. The played closed shapes are narrower: the lower piece on the plate; a GOAL_BASIN or GOAL_RAIL 2, 4, 5 or 7 below the pad; any of the other six kinds 2 or 5 below it.

- **One-rail search:** 56,036 courses hold a closed side. 0 are outside the played shapes (measured, the full pass).
- **Two-rail sample:** 2,344 hold a closed side. 1,338 are outside: a fall no play held for that piece (1,174), the piece on stackers (159), or both (5). Main, `s59-t64` and this branch all read those 1,338 valid, with no play behind the shape (measured).

A guard that reads them unmeasured is about a dozen lines. It was tried here and is not on the branch. Against main it would turn those 1,338 from valid to unmeasured in the sample, and change nothing in the one-rail search (measured). It also breaks a test this task may not edit: `tests/test_tower_census.py::test_the_what_if_walk_gets_in_and_stops_on_an_unmeasured_step`, which pins where one saved track's what-if walk stops (a pad 33 up beside a basin's closed side). A task that may edit that test can add the guard as one commit.

### Your choice

Superseded: s59-t69 played the open sides and s59-t70 made the side part of the shape. The choice as it now stands ends the section *Every open side played but one*, below.

One choice.

1. **Merge the narrowed rule** (branch `s59-t67`). In the one-rail search 14,868 courses turn from invalid to valid, the same ones as on `s59-t64`, each with an open side in a played shape. In the two-rail sample 117 turn valid, and 687 that main calls invalid turn unmeasured, so deliver hands them out under neither. It still leans on one inference: 6,832 of the 14,868 turn a side to the pad that no play with another way out held (this said 5,564; the bullet above says why).
2. **Keep main's rule.** It refuses every open side below a pad. The app does not: 12 of 12 played. It is wrong in the safe direction. It withholds those 14,868 one-rail courses, 0.3% of the search, and prints a false reason for them.

Under either, closed sides outside the played shapes stay as main has them: valid, 1,338 of them in the two-rail sample, until a task adds the guard above.

I would merge the narrowed rule. That is a judgement, not a measurement.

### Boards that would let the rule widen

Specified here, not built and not uploaded. Each changes one thing from a played shape, so a refusal or a stray marble can be read. The test helper `pad_above` in `tests/test_track_graph.py` builds each layout.

1. **A THREEWAY with its step port in view.** A pad 2 up. Its marble leaves east into a CURVE at its height, then down a 2-cell rail into a GOAL_BASIN. A THREEWAY on the plate at the pad's north-west port, which is drawn in front of the pad, its side 3 to the pad. A marble stepping in would leave the THREEWAY by its side 5 into an empty cell, in plain view. `pad_above(TileKind.THREEWAY, 3, 2, way_out="piece")`. Declared: a white button, one trail into the basin, nothing in the THREEWAY. The checker reads it valid today. It does not widen the rule. It closes the weakest played shape, the one `EOBV5LC9L8` could not show.
2. **A pad 7 up that leaves by a rail, above an open CURVE.** The rail runs 3 cells east, falling 7, into a GOAL_BASIN. A CURVE on the plate at the north-west port, its side 2 to the pad. A marble stepping in would leave the CURVE by its side 0 into an empty cell. `pad_above(TileKind.CURVE, 2, 7, way_out="rail")`. The checker reads it unmeasured today. It changes two things at once, the fall and the way out, so a clean play widens both and a fault would not say which.
3. **One change each**, to tell them apart. A pad 5 up that leaves by a rail: `pad_above(TileKind.CURVE, 2, 5, way_out="rail")`. A pad 7 up that leaves into a piece: `pad_above(TileKind.CURVE, 2, 7, way_out="piece")`. A CURVE on 2 stackers below a pad 7 up, so the fall is 5: `pad_above(TileKind.CURVE, 2, 7, way_out="piece", low_up=2)`. The control for all three is the played shape, `pad_above(TileKind.CURVE, 2, 5, way_out="piece")`, which is `PNDV98O5I7`'s.

After a play, the shape goes into `PAD_STEP_OPEN_PLAYED` in `traxgen/track_graph.py` (since s59-t70; before it, `PAD_STEP_OPEN_KINDS` and `PAD_STEP_OPEN_FALLS`), and its edge test moves. A new piece, side or fall is one more entry in that list. A lower piece on stackers, or a rail leaving the pad, also needs that edge of the rule opened: the list alone does not do it. So does a pad form no play held, such as a second piece below the pad (s59-t77).

## Every open side played but one (s59-t69, s59-t70)

Built on branch `s59-t70`, which is `s59-t67` with one change: the rule now asks which side of the lower piece faces the pad. It merges only when you say yes. Each claim is marked measured, inferred or guess.

### What was played

A shape is three things: the lower piece, which of its own sides faces the pad, and how far the pad stands above it. The side is the piece's own face. It stays the same however the piece is turned on the board.

- **The one-rail search holds 32 open-side shapes** (measured, this task's pass). In every one the pad's marble has another way out, into a piece at the pad's height.
- **30 of the 32 have a play like that.** 12 are the sample's courses, played on 2026-12-20 and again on 12-21. 18 are s59-t69's side boards, one for each side the sample did not hold, each played twice on 2026-12-21 (`screenshots/night/20261221-030840`).
- **What the 60 runs show** (measured, read again from the saved frames in this task). Each has a white play button and one trail. 59 trails were read into the goal. The other is `PNDV98O5I7`'s first play; its second was read into the goal, and s59-t64 above says why the first was not.
- **The played sides**, each at both falls: CURVE 0, 2, 3 and 4. CROSS 1, 4 and 5. THREEWAY 1 and 3. GOAL_BASIN 0 and 4. Each switch 0 and 4. (Measured: rebuilt from the uploaded course files, and a test holds the checker's list to them.)
- **2 of the 32 have no such play:** a GOAL_BASIN with its side 2 to the pad, 2 below it and 5 below it. 140 courses each, 280 in all (measured).
- **Why no board for those two.** In all 280 the basin is drawn 29 to 58 px from the pad on screen. The trail reader lost two goals that stood 21 and 24 px from a raised pad, so s59-t66 set a guard at 62 px, and s59-t69 did not lower it for one shape. (Those tasks' measurements, not run again here.)

### The one thing the side boards' report left out

A GOAL_BASIN's side 2 was played, but only one way. On the boards `UZZS7P4JUP` and `G8N55XYU7J` the basin was the pad's only neighbour, 2 below and 5 below. The app refused both: a pale play button (measured, read again from the frames). So on those two boards no marble loaded toward that side.

What no play shows is the same side below a pad that has another way out. The 280 courses are that. Reading them from the two refused boards is an inference, and this branch does not make it.

### What the rule reads now

- **A played shape reads "no connection".** The lower piece stands on the plate, no rail leaves the pad, and the piece, its side and the fall are one of the 30. The marble leaves the pad the other way. Since s59-t77 this holds only in the pad form all 30 plays had: one piece at the pad's height taking the marble, and the pad's third port empty (*The pad form the plays held*, below).
- **A GOAL_BASIN's side 2 reads as it was played, and no wider.** With nothing else at the pad's ports, no marble loads and the course is invalid, as the app refused it. With a piece at another port, the step is unmeasured.
- **Every other open side below a pad reads unmeasured.** That includes five sides the one-rail search never turns to a pad: a CROSS's side 2, a THREEWAY's sides 2 and 5, and each switch's side 2 (measured: 0 of the 14,868).
- **Turning a course on the board changes nothing** (measured by test, at all six angles, for all 30 shapes and the unplayed ones).
- Closed sides read as main reads them. Nothing there changed.

The list is `PAD_STEP_OPEN_PLAYED` in `traxgen/track_graph.py`: 30 shapes, each with the code that played it. `PAD_STEP_OPEN_REFUSED` holds the 9 refused boards' shapes the same way.

### The two tables

`uv run python -m scripts.plan_unknowns --shapes` now prints 76 played pad steps: the 58 of before and the 18 side boards, each from its uploaded file. Its summary names each side with the falls it was played at. The two lines for an open side (measured):

```
  open side, the pad has another way out: kinds CROSS, CURVE, GOAL_BASIN, SWITCH_LEFT, SWITCH_RIGHT, THREEWAY; heights 0; falls 2, 5; ways out a piece at its height; sides CROSS 1 at 2/5, CROSS 4 at 2/5, CROSS 5 at 2/5, CURVE 0 at 2/5, CURVE 2 at 2/5, CURVE 3 at 2/5, CURVE 4 at 2/5, GOAL_BASIN 0 at 2/5, GOAL_BASIN 4 at 2/5, SWITCH_LEFT 0 at 2/5, SWITCH_LEFT 4 at 2/5, SWITCH_RIGHT 0 at 2/5, SWITCH_RIGHT 4 at 2/5, THREEWAY 1 at 2/5, THREEWAY 3 at 2/5
  open side, the pad has no other way out: kinds CROSS, CURVE, GOAL_BASIN, SWITCH_RIGHT, THREEWAY; heights 0; falls 2, 5; ways out no way; sides CROSS 1 at 2/5, CURVE 2 at 2/5, GOAL_BASIN 2 at 2/5, SWITCH_RIGHT 4 at 5, THREEWAY 1 at 2/5
```

`--played` has a row for each saved run of each side board, read from its frames: 36 rows, each valid and as played. Its last lines on this branch (measured, 2026-12-21 08:28; it took about 6 minutes):

```
play 1, 117 courses: 114 as played, 3 not, 0 with no reading; not as played: PJ3DLR5LS2; not as played: 7JYKF7CBWR; not as played: PNDV98O5I7
play 2, 54 courses: 52 as played, 2 not, 0 with no reading; not as played: PJ3DLR5LS2; not as played: 7JYKF7CBWR
76 hold a pad step; by the pad's other ways out and the checker's reading: 0, INVALID: 9; 1, VALID: 67
```

The three it does not read as played are the three s59-t64 and s59-t67 named. None is a side board.

### What it changes

**The one-rail search**, all 4,654,469 routes (measured, one pass, 11 minutes). The pass built a course only where the launch pad stands above a later piece beside it, since no other course can hold a pad step: 153,618 courses. Of the rest, every 97th went through all three checkers anyway: 46,400, and 0 differ.

- Against `s59-t67`: 280 courses change, all from valid to unmeasured. They are exactly the courses with a GOAL_BASIN's side 2 below the pad, 140 at each fall. Nothing else changes.
- Against main: 14,588 turn from invalid to valid, and the same 280 turn from invalid to unmeasured. Together they are the 14,868 courses with an open side below the pad.

**The two-rail sample** of s59-t67, run again (measured, 99,847 courses):

- 804 hold an open side below a pad, as in s59-t67's run.
- Against `s59-t67`: 18 change, all from valid to unmeasured. Each has a GOAL_BASIN's side 2 below a pad with another way out: 6 at fall 2 and 12 at fall 5.
- Against main: 99 turn from invalid to valid, and 705 from invalid to unmeasured. On `s59-t67` those were 117 and 687.
- On the other 99,043 courses the three checkers agree.

### What it leaves undecided

- **A GOAL_BASIN's side 2 below a pad with another way out.** 280 one-rail courses, unmeasured. A board the camera can follow would settle it, and none of the 280 is one (s59-t69). So would your yes to reading it from the two refused boards. Neither is asked for here.
- **The five sides no one-rail course turns to a pad.** They cost nothing until a search builds one. The two-rail sample builds none either (measured).

### Two earlier figures, corrected

- s59-t67 wrote that 5,564 of the 14,868 one-rail courses turn a side to the pad that no play held. That count took the 9 refused boards as plays of a side. Every one-rail course has a pad with another way out, and counted against plays like that it was 6,832, in six pairs of piece and side (measured: CURVE 0, 3 and 4, CROSS 1 and 5, GOAL_BASIN 2). After s59-t69's plays it is the 280 GOAL_BASIN courses alone, and those read unmeasured now.
- s59-t67 wrote that which side faces the pad is not part of the shape. It is now.

### Your choice

One choice.

1. **Merge the narrowed rule** (branch `s59-t70`). In the one-rail search 14,588 courses turn from invalid to valid, each with an open side in a shape the app played twice. 280 more turn from invalid to unmeasured: the GOAL_BASIN's side 2. Deliver hands those 280 out under neither rule. In the two-rail sample 99 turn valid and 705 turn unmeasured. One thing has to ride with the merge. s59-t69's probe module, `scripts/probe_step_sides.py`, and its tests hold each pick to main's refusal, and on this branch they fail to import (measured: 1 error when pytest collects `tests/test_probe_step_sides.py`). A small task that may edit those two files fixes it. (Done: s59-t71, on branch `s59-t71`. The choice as it now stands ends the section *The pad form the plays held*, below.)
2. **Keep main's rule.** It refuses every open side below a pad. The app does not: it played all 30 shapes, twice each, with a white play button every time. Main is wrong in the safe direction. It withholds those 14,588 one-rail courses, 0.3% of the search, and prints a false reason for them.

Under either, closed sides outside the played shapes stay as main has them (s59-t67's section above).

I would merge the narrowed rule. That is a judgement, not a measurement.

## The pad form the plays held (s59-t77)

Built on branch `s59-t77`, which is `s59-t71` with the rule held to how the launch pad stood in its plays: a played shape and a refused shape each answer only there. It answers two fresh reviewers of `s59-t71`: one read the design, one ran wrong versions of the rule against the tests. It merges only when you say yes. Each claim is marked measured, inferred or guess.

### What the design reviewer found

- **The played table was read whatever else stood at the pad.** A launch pad has three ports. On `s59-t71` a played shape read "no connection" with anything at the other two ports: a second lower piece, a wall, a second way out. No play held those.
- **23 of the 30 played shapes read invalid with the pad alone above the piece.** Only 9 boards were refused that way, and they hold 7 of the 30 shapes.
- **Two wrong rules passed every test.** One read a pad below its neighbour like a pad above it. One read a refused board's shape wherever no piece stood at the pad's height.

All three hold (measured again here, by test).

### The played pad form

Read from the bytes of the 30 uploaded courses (measured; a test holds the rule to them):

- The pad stands on a baseplate, and no rail leaves it.
- One port holds the lower piece: on the plate, its open side to the pad, 2 or 5 below.
- One port holds one piece at the pad's height, and that piece takes the pad's marble in. It was a CURVE in 26 courses, a THREEWAY in 2 and a SWITCH_LEFT in 2.
- The third port is empty.

All 30 fit. The pad's other three sides are no ports. Nothing stands beside them in 26 of the 30 courses. In 4 the route's goal stands beside one, on the plate (measured). So a piece may stand there in the played form, and the rule does not ask which.

The 9 refused boards are plainer: nothing else stands beside the pad at any of its six sides (measured, from the boards' bytes).

### What the rule reads now

- **A played shape reads "no connection" only in that form.** Besides the lower piece, the pad's ports hold exactly one piece. It stands at the pad's height, on its plate, and its side to the pad takes a marble in.
- **Any other form with an open side below the pad reads unmeasured.** A second lower piece, closed or open. A wall at the pad's height. A second way out. A piece higher than the pad.
- **The pad alone above the piece reads as the 9 refused boards did, and no wider.** Alone means nothing else beside the pad at any of its six sides, as on those boards. For their shapes no marble loads and the course is invalid, as before. For the other 23 played shapes it now reads unmeasured. No board put the pad alone above them. With a piece beside a side that is no port, and nothing at the pad's other ports, a refused shape reads unmeasured too: the second reviewer found the rule looked only at the ports there.
- Closed sides read as main reads them. Nothing there changed. Main reads crowded closed forms valid at four middle pieces, and that is older than this branch.

### What it changes

- **Three middle pieces, one rail** (the whole one-rail search, 4,654,469 routes). The reviewer found every valid open-step course in the played form: 14,588 of 14,588. After the guard (measured, one full pass, 11 minutes): against main 14,588 courses turn from invalid to valid and 280 from invalid to unmeasured. Nothing else moves. Those are the two numbers the branch gave before the guard (s59-t70's pass, and the reviewer's).
- **Four middle pieces, one rail** (the reviewer's sample: 3 of the 104 launch-pad starts, the first 400,000 routes of each, 19,055 courses built). Before the guard 5,760 courses with an open step read valid, and 184 of them stood outside the played form: 136 with a second lower piece, its side closed, and 48 with a wall at the pad's height (the reviewer's count, measured again here). After the guard those 184 read unmeasured and the other 5,576 read valid as before. No other row of the sample changes (measured). `deliver` and `generate --search` take `--max-pieces 4`, so they could build such a course.
- **Two rails** (s59-t67's sample, 99,847 courses). Against main 99 courses turn from invalid to valid and 705 from invalid to unmeasured, as on `s59-t70` (measured again here). All 99 stand in the played form.
- **The played record.** `plan_unknowns --played` and `--shapes` print the same lines as before the guard. The side probe's table does too, and its judge prints the night's judge file line for line (measured: four empty diffs).

### What the rule still takes on trust

- **Which piece takes the marble at the pad's height.** The rule asks only that one does. The plays had a CURVE's side 2, 3 or 4, a THREEWAY's side 1 and a SWITCH_LEFT's side 0 there. In the one-rail search 10,784 of the 14,588 valid courses have one of those. The other 3,804 have a CURVE's side 0 (1,004), a THREEWAY's side 3 (1,004), a SWITCH_RIGHT's side 4 (800), a SWITCH_LEFT's side 2 (500) or a SWITCH_RIGHT's side 2 (496) (measured). Reading those valid is an inference: each such piece takes a marble from a pad at one height by its own measured rule, and the step is at another port.
- **What stands beside the pad's other three sides.** The plays had nothing there, or the goal on the plate. In the one-rail search all 14,588 valid courses are like that: nothing in 12,760, the goal on the plate in 1,828 (measured). In the four-piece sample 5,192 of the 5,576 valid courses are like the plays, and 384 have another piece there: 288 on the plate and 96 at the pad's height (measured). Reading those valid is an inference. A rule that allowed only what the plays had there would turn the 384 unmeasured. It is not built.
- **Where the rail ends.** In 8 plays it ends at the lower piece, in 22 at the piece at the pad's height. 1,244 of the 14,588 have it the other way from their own shape's play (measured: the reviewer's count, the same in this pass). An inference again.

### How much each play can show

- **16 of the 30 shapes were played where a marble down the step would have missed in view** (measured: the track rules on the uploaded files; 8 CURVE, 6 CROSS and 2 THREEWAY shapes). Every one finished. That is evidence against a marble on the step. 11,238 of the 14,588 one-rail courses hold one of these shapes (measured).
- **The other 14 rest on less.** With a marble down the step the 4 GOAL_BASIN courses and 2 of the THREEWAY courses would finish anyway (1,850 one-rail courses), and the rules cannot say what the 8 switch courses would do (1,500). What those plays show is a white button, a finish, one trail by the reader, and nothing on the step by the judge's pixel count.
- **The reader's count of trails.** On the two-marble board it read two trails from one pad where the marbles ran separate ways: 6 of 6 on one saved run, 4 of 6 on the other (measured). Where a second trail would join the first it may read one (inferred, s59-t69).
- **The pixel count did not see a real crossing.** Until now it had never been shown one. The two-marble board `OGIVHBFRK7` (s50) has pads on the plate that each send a marble into the CROSS at two of their ports. At two of its pads the count's disc can reach the trail: 4 ports a marble left by, on 2 saved runs. The 8 readings are 0, 0, 0, 0, 0, 0, 3 and 4 px. The judge's mark is 20 (measured). The same disc one joint further along those routes read 4 to 233 px (measured). The third pad is left out: its disc lies beside the drawn trail and reads 0 all along both routes.
- **Why.** The app draws a trail thin at its start, and it starts about one cell from the pad. On those two pads no trail pixel lies within 30 px of the pad (measured; by eye in two crops, the trail starts as a point inside the first CROSS).
- **So "nothing on the step" is not evidence** that no marble went down (inferred). That board is flat. No saved frame shows a marble on a step between heights, so what the count reads there is still a guess.
- **The trail's colour may say how many marbles the app loaded.** A scratch reading in this task; no check uses it.
  - One marble on the board: the trail is pink. 8 runs of 8 flat courses with one pad and one connection, the Phase 1 control among them (measured).
  - Several marbles on the board: the trails are red, green and blue, and none is pink. The two-marble board, 2 runs, and five boards with several pads, 5 runs (measured).
  - The 30 played open-step courses: pink and no other colour, on 60 runs of 60 (measured).
  - So on every one of the 60 runs the app loaded one marble (inferred). It loads a marble at each port of a pad that has a connection (Colby, s44; D106). Then it counted the step as no connection for all 30 shapes, the 14 among them. That leans on a colour rule read from 15 saved runs, and on nothing the app documents.

### What the tests do not hold

- **On a machine without `screenshots/`** the tests that hold the played table to the uploaded files skip. The table is then held only to the lists of codes typed in the test file, and a code swapped between two shapes would pass. The saved courses are on this Mac only.
- **What the app did on the plays.** A test now reads the play button from each saved run's own record: white on every run of the 30 played courses, pale on every run of the 9 refused boards. It skips without `screenshots/` too. The trails of those runs, one trail into the goal, are read only by `plan_unknowns --played` and `probe_step_sides --judge`, run by hand. They take minutes, too slow for the suite.
- **The second reviewer's wrong versions.** A second reviewer ran 95 wrong versions of the rule and its two scripts against the tests of `s59-t71`: 79 failed a test and 16 passed them all (its count). Written one at a time into this branch's files, 13 of the 16 now fail a test. 2 change no answer, as the reviewer showed, and have no test. The last is now the rule: the refused table read by all six sides (measured: each written into the file, the tests run, the file restored).

### Your choice

One choice, as before, with what this task adds.

1. **Merge the narrowed rule** (branch `s59-t77`, which carries `s59-t64` to `s59-t71`). The one-rail counts are those of *Every open side played but one*: 14,588 turn from invalid to valid, 280 from invalid to unmeasured. At four middle pieces a second piece at the pad's ports now reads unmeasured.
2. **Keep main's rule.** It refuses every open side below a pad, and the app played all 30 shapes.

A narrower rule is possible and is not built: read only the 16 shapes whose play could have shown a miss. It would leave 3,350 of the 14,588 one-rail courses unmeasured (measured). Whether the other 14 shapes have earned their place is your call.

I would merge. The colour reading is what settles the 14 shapes for me, and it is an inference: a judge that reads the trail's colour on every play would make it a measurement. That is a judgement, not a measurement.

## What this page is

The checker answers valid, invalid or unmeasured. Unmeasured means no game has tested that rule yet.

This page ranks those rules. A rule ranks high when many courses wait on it.

For the top ones, it names a test board. A night plays the boards.

Nothing on this page changes a rule. The night measures them, and you decide.

## How the courses were counted

There are two piles of courses.

The search pile is what deliver can build from your set, with rails and the level both on. That is 4,654,469 courses. The script checked every 997th one, 4,668 courses. 80 of them came back unmeasured.

The saved pile is 625 tracks people saved in the app. 49 of them use only piece types from your set.

The ranking sorts by the search pile first. Those are the courses deliver would hand you once the rule is known. Then it sorts by the tracks of your piece types, then by all tracks.

## The ranking

| Rank | What is unknown | Search sample | About, of all | Your-set tracks | All tracks | Board |
|---|---|---|---|---|---|---|
| 1 | A piece beside a lower piece | 65 | 64,805 | 8 | 8 | step-down, step-closed, step-open |
| 2 | Two marbles reach one switch | 15 | 14,955 | 6 | 6 | none |
| 3 | A rail with a piece beside its end | 0 | 0 | 16 | 406 | rail-over |
| 4 | Towers | 0 | 0 | 12 | 260 | none |
| 5 | A rail out of a catch | 0 | 0 | 10 | 168 | catch-rail |
| 6 | A rail ending on a balcony | 0 | 0 | 9 | 126 | none |
| 7 | The BERNOULLI left rail | 0 | 0 | 9 | 114 | bernoulli |
| 8 | Balconies | 0 | 0 | 9 | 108 | none |
| 9 | The BERNOULLI right rail | 0 | 0 | 7 | 116 | bernoulli |
| 10 | The BERNOULLI straight rail | 0 | 0 | 6 | 156 | next in line |

"About, of all" is the sample count times 997. It is an estimate.

With the step rule (s59-t38), ranks 1 and 2 drop to 0 in the search sample. Their track counts stay. Those tracks hold other steps: a piece other than a launch pad above its neighbour.

Ranks 1 and 2 show the same number in both track columns. Only tracks whose pieces all have rules get that far, and every piece with a rule is in your set.

## The four boards

Each board is a few courses. Each course uses only your set and passes the set check.

Each test course has one unknown. The checker calls it unmeasured for that one rule. With that rule read as "it joins", the checker calls it valid.

Each board has a control. The control is the same course with the one unknown changed back to something already measured. If the control misses, blame the night, not the rule.

### step-down

A launch pad stands 2 small stackers up. A goal basin sits beside it, on the plate. Does the marble step down into the basin?

A second test does the same from 5 up. The control has the pad on the plate.

This is the most common unknown in the search. The basin turns its open side to the pad. 3 of the 65 sampled courses look like that (the count is corrected above).

Codes: step2 `UZZS7P4JUP`, step5 `G8N55XYU7J`, control `PKASEE5GTD`.

Measured 2026-12-18, as `uv run python -m scripts.plan_unknowns --judge step-down` reads it now:

```
step2 UZZS7P4JUP [UZZS7P4JUP]: placement inactive; trail no trail beside any launch pad; burst unjudged (0 sparkles); reads as: refused: a pale play button, the app refuses the layout; declared any
step5 G8N55XYU7J [G8N55XYU7J]: placement inactive; trail no trail beside any launch pad; burst unjudged (0 sparkles); reads as: refused: a pale play button, the app refuses the layout; declared any
step0 PKASEE5GTD [PKASEE5GTD]: placement active; trail 1 of 1 trails end in a goal; burst finished (32 sparkles); reads as: finished; declared finished: the trail ends in the GOAL_BASIN
```

The night's own judge printed "unread" for the two pale runs. The judge now names a pale play button as its own reading.

None of the three outcomes declared below happened. A fourth did: the app refused the layout. The rail-over board had declared that outcome; this one had not.

What each outcome teaches:

- The trail ends in the basin. A marble steps down that far into the piece beside it.
- No trail. The pad loads no marble on that side. A lower piece beside it is not a connection.
- The trail ends outside the basin. The marble loads and falls, then misses.

With the follow-up boards below, this answer is a rule now: *The step rule (s59-t38)*, above.

### rail-over

A pad stands 4 up. A rail runs 3 cells east into the basin, falling 4. A curve sits on the plate under the rail's first cell. Does the rail still carry the marble?

The control is the same course with no curve.

Codes: test `ZO4GOXNRB9`, control `3RZDMBJI54`.

What each outcome teaches:

- The trail ends in the basin. A rail carries the marble over a lower piece beside its end.
- The trail stops at the curve, or there is no trail. The piece gets in the way.
- The play button stays pale. The app refuses the layout.

Measured 2026-12-18: the first outcome.

```
rail_over_curve ZO4GOXNRB9 [ZO4GOXNRB9]: placement active; trail 1 of 1 trails end in a goal; burst finished (30 sparkles); reads as: finished; declared any
rail_clear 3RZDMBJI54 [3RZDMBJI54]: placement active; trail 1 of 1 trails end in a goal; burst finished (33 sparkles); reads as: finished; declared finished: the trail ends in the GOAL_BASIN
```

So a raised pad with a lower piece beside it is not refused as such. Here the curve's side to the pad was closed, and the rail left by that side.

### catch-rail

This is the level board already measured, with a drop. A pad sits on the level. The drop sits at the level's corner, with a catch under it. Here the catch sends the marble along a flat rail, 2 cells, into the basin. Does a rail carry the marble out of a catch?

The control puts the basin right beside the catch, with no rail.

Codes: test `IWG9UZCJCF`, control `WJEF6IGLCO`.

What each outcome teaches:

- The trail out of the catch ends in the basin. A rail carries the marble out of a catch.
- The trail stops at the catch. It does not.

Measured 2026-12-18: the first outcome.

```
catch_rail IWG9UZCJCF [IWG9UZCJCF]: placement active; trail 1 of 1 trails end in a goal; burst finished (31 sparkles); reads as: finished; declared any
catch_beside WJEF6IGLCO [WJEF6IGLCO]: placement active; trail 1 of 1 trails end in a goal; burst finished (17 sparkles); reads as: finished; declared finished: the trail ends in the GOAL_BASIN
```

### bernoulli

A pad stands 6 up. A BERNOULLI left rail, 2 cells long, falls 6 into the basin. A second test uses the right rail. The control is a straight rail falling 5, its measured limit.

Saved courses drop these rails 6 more often than any other height. That is one more than a straight rail can take.

These rails turn. Their far end is not in a straight line from the pad. The board lays each one the way most saved rails of its kind lie: 158 of 170 left rails, 137 of 151 right rails.

The fall and the turn come from a one-off read of the saved courses during s59-t16, not from the planner's printout.

Codes: left `53BGHGUWAD`, right `R4TEGL8DMT`, control `KSI4JZPSIC`.

What each outcome teaches, for each rail on its own:

- The trail ends in the basin. That rail carries the marble down 6, laid this way.
- No trail, or one that stops short. It does not, laid this way.

Measured 2026-12-18:

```
bernoulli_left 53BGHGUWAD [53BGHGUWAD]: placement active; trail 1 of 1 trails end outside a goal; burst finished (5 sparkles); reads as: not finished; declared any
bernoulli_right R4TEGL8DMT [R4TEGL8DMT]: placement active; trail 1 of 1 trails end in a goal; burst finished (34 sparkles); reads as: finished; declared any
straight5 KSI4JZPSIC [KSI4JZPSIC]: placement active; trail 1 of 1 trails end in a goal; burst finished (30 sparkles); reads as: finished; declared finished: the trail ends in the GOAL_BASIN
```

The right rail: the first outcome. The left rail: the trail says it stopped short, and the burst says it finished. The burst counted 5 sparkles, one short of a sparkle finish, and called it finished by its glow instead (`finish_reason: glow burst` in its `frames.json`). The follow-up plan plays the left rail and its control twice more.

## The follow-up boards (s59-t32)

### Which steps the search has

The script now says which side of the lower piece faces the pad, and whether that side takes a marble in. "Open" means it does. "Closed" means it is a wall. Its count of the 65, grouped by the lower piece:

| Lower piece, side to the pad | Of the 65 | Board |
|---|---|---|
| Basin, closed | 23 | step-closed: `basin_closed` |
| Curve, closed | 13 | step-closed: `curve_closed` |
| Goal rail, closed | 11 | step-closed: `goal_rail_closed` |
| Curve, open | 8 | step-open: `curve_open` |
| Basin, open | 3 | step-down (refused, 2026-12-18) |
| Threeway, open | 3 | none yet |
| Cross, open | 3 | none yet |
| Cross, closed | 1 | none yet |

48 of the 65 have a closed side to the pad. 17 have an open side. The boards cover 58 of the 65.

In all 65 the higher piece is the launch pad. The pad stands 2 up in 33, 5 up in 26, 4 up in 3 and 7 up in 3.

Each test uses its row's commonest exact shape. For the open curve, two shapes tie at 2; the board takes the one at 2 up. Its control is the same course with one height changed, so the two pieces stand at one height.

### step-closed

Three tests. In each, the pad stands up high and sends its marble east, down a straight rail, into a goal. A second piece sits on the plate beside the pad's north-west side. Its closed side faces the pad.

- `basin_closed`: pad 2 up, the basin beside it, its side 3 to the pad. The route ends in the goal rail, after a curve, because your set has one basin. 7 of the 65 have this exact shape.
- `curve_closed`: pad 5 up, a curve beside it, its side 1 to the pad. The route ends in the basin. 4 of the 65.
- `goal_rail_closed`: pad 2 up, the goal rail beside it, its side 3 to the pad. The route ends in the basin. 3 of the 65.

Each control raises the piece beside the pad to the pad's height.

| Test | Code | Control | Code |
|---|---|---|---|
| `basin_closed` | `FAMAHTUWHZ` | `basin_closed_control` | `NDE5HB6N9V` |
| `curve_closed` | `JEQ3HSZ7WB` | `curve_closed_control` | `DYF6XKBKGB` |
| `goal_rail_closed` | `MEQGF78C5P` | `goal_rail_closed_control` | `U5VXOOQ72S` |

What each outcome teaches, for each test on its own:

- A white play button and one trail, ending in the route's goal. A closed side beside a raised pad is no connection, the same as at one height. The checker could then pass courses with a closed side, if the rest of the course agrees.
- A pale play button. The app refuses a raised pad beside a lower piece, even a closed side.
- A second trail, out of the pad's north-west side. The pad sends a marble toward the closed side too.

Measured 2026-12-18, in `screenshots/night/20261218-131709`: the first outcome, for all three. Each test and each control finished, with one trail ending in the route's goal.

```
basin_closed FAMAHTUWHZ [FAMAHTUWHZ]: placement active; trail 1 of 1 trails end in a goal; burst finished (36 sparkles); reads as: finished; declared any
basin_closed_control NDE5HB6N9V [NDE5HB6N9V]: placement active; trail 1 of 1 trails end in a goal; burst finished (13 sparkles); reads as: finished; declared finished: one trail, ending in the route's goal
curve_closed JEQ3HSZ7WB [JEQ3HSZ7WB]: placement active; trail 1 of 1 trails end in a goal; burst finished (27 sparkles); reads as: finished; declared any
curve_closed_control DYF6XKBKGB [DYF6XKBKGB]: placement active; trail 1 of 1 trails end in a goal; burst finished (26 sparkles); reads as: finished; declared finished: one trail, ending in the route's goal
goal_rail_closed MEQGF78C5P [MEQGF78C5P]: placement active; trail 1 of 1 trails end in a goal; burst finished (25 sparkles); reads as: finished; declared any
goal_rail_closed_control U5VXOOQ72S [U5VXOOQ72S]: placement active; trail 1 of 1 trails end in a goal; burst finished (16 sparkles); reads as: finished; declared finished: one trail, ending in the route's goal
```

### step-open

One test. The pad stands 2 up. A curve sits on the plate beside it, its open side 2 to the pad. The curve leads on to the basin. 2 of the 65 have this exact shape, and 8 have an open curve side of any kind.

The control is the same course with the pad on the plate.

Codes: test `UNFJB7TCKU`, control `8SQ8YRC5V6`.

What each outcome teaches:

- A pale play button. The app refuses a lower open side on a curve too, as it did beside the basin. Then the rule is likely "a raised pad beside a lower open side is refused", whatever the piece.
- A white button and a trail ending in the basin. The marble steps down 2 into a curve. Then the refusal is about some pieces, not all.
- A white button and a trail ending outside the basin. The marble loads and misses.

Measured 2026-12-18, in `screenshots/night/20261218-131709`: the first outcome. The play button stayed pale.

```
curve_open UNFJB7TCKU [UNFJB7TCKU]: placement inactive; trail no trail beside any launch pad; burst unjudged (0 sparkles); reads as: refused: a pale play button, the app refuses the layout; declared any
curve_open_control 8SQ8YRC5V6 [8SQ8YRC5V6]: placement active; trail 1 of 1 trails end in a goal; burst finished (32 sparkles); reads as: finished; declared finished: the trail ends in the GOAL_BASIN
```

### The left BERNOULLI again

The follow-up plan plays `53BGHGUWAD` and its control `KSI4JZPSIC` twice more. The judge prints every run of each code, the 2026-12-18 run first.

- Both new trails end in the basin. The left rail carries the marble down 6, and the first trail read was wrong.
- Both end outside it. The left rail falls short, laid this way.
- One of each. The reading is not settled. Look at the frames by eye before writing a rule.

## What gets no board, and why

Two marbles at one switch. Which marble gets there first is the game's timing. No board turns that into a rule. The s58-t48 branch checks every order instead. That branch was waiting for a generated course to need it. s59-t16's sample found one: about 1 in 300 of the search's courses hit this, with rails and the level on. s59-t5 counted none with them off. With the step rule, none of the sample does: in all 15, the second marble came from a pad port beside a lower switch, and the rule now reads that step.

Towers. A piece on a tower, the tower's height and rails to it are three unknowns at once. No track is held back by towers alone.

Balconies, rails that end on balconies, and two tiles in one cell. Each needs a model of the pieces first, not one board.

A rail falling into a catch. s59-t16 read some saved rails as running down into a catch's way out. That read was not kept, but it probably gave two pieces of one kind in one cell the same height, even when one sat on a level above the other. Read piece by piece, 409 saved rail ends meet a catch. 328 fall away from it, 76 are flat, and 5 fall into it. All 5 are in tracks with towers. None uses only your piece types, and no search course has one. A board would also have to guess where the marble leaves the catch. So this waits for a tower model. `uv run python -m scripts.plan_unknowns --catch-rails` prints these counts.

## How far the step rule reaches (s59-t42)

### The rule, and the question

The six step boards above all played on 2026-12-18. From them, s59-t38 built a rule on its own branch. It waits for your yes. In plain words: a launch pad stands higher than the piece beside one of its sides, with no rail between them. Look at that piece's side facing the pad.

- The side is a wall. The pad sends no marble there. The two pieces are not joined.
- The side is an opening. The app refuses the layout: the play button stays pale. (Wrong, s59-t64: on these boards the pad had no other way out, and that is what the app refused.)

The boards measured only three pieces, at two heights. The rule is written for every piece and every height. These boards test whether it really reaches that far.

### Which shapes the boards never played

The search sample has 80 courses the checker cannot judge yet. Each one has exactly one launch pad standing above the piece beside it. A shape here is that piece, whether its side is a wall or an opening, and how high the pad stands. The piece always sits on the plate.

33 of the 80 have a shape a played board already had. The other 47 do not. Their shapes, most common first:

| Piece below the pad, its side | Pad | Of the 47 | Test | Control |
|---|---|---|---|---|
| Switch (right), wall | 2 up | 6 | `W7TBQ9GM7M` | `4G444Z94J7` |
| Curve, wall | 2 up | 6 | `6DYRBP6KTV` | `DEM2Q4L267` |
| Basin, wall | 5 up | 5 | `UI3EYKFXGP` | `GUUEOO84D2` |
| Switch (right), wall | 5 up | 4 | `XI2C68LFDJ` | `SHOT5RLOQL` |
| Goal rail, wall | 5 up | 4 | `PNY899VFEK` | `XCVE4C5QA8` |
| Curve, opening | 5 up | 4 | `CCAUOMFJ2F` | `L69UZODEOX` |
| Basin, wall | 7 up | 3 | `K28BJ44OCN` (s59-t44) | `5PV3FNLXPS` |
| Switch (left), wall | 2 up | 3 | `KIQDVEVEX3` (s59-t44) | `M4DALZOPY8` |
| Threeway, opening | 2 up | 2 | `A4Y7IGZ9TA` | `JWQWV22CJQ` |
| Cross, opening | 5 up | 2 | `Z63IVUZ72I` | `JRQP4DCWIK` |
| Switch (right), opening | 5 up | 2 | `PIKFZA3HCV` (s59-t44) | `7O7ATLT3EZ` |
| Basin, wall | 4 up | 2 | `2QMB978F6H` (s59-t44) | `HOTAD8ESTV` |
| Threeway, opening | 5 up | 1 | `PB58NQFKR8` (s59-t44) | `6URVD2OP24` |
| Cross, opening | 2 up | 1 | `IVT28AQ8HT` (s59-t44) | `6IJBDX49OZ` |
| Cross, wall | 2 up | 1 | `GIV24FTLQL` (s59-t44) | `YKCF66F7Z2` |
| Goal rail, wall | 4 up | 1 | `RV2467HHTB` (s59-t44) | `J2RLKWCSBC` |

The 8 boards cover 33 of the 47. Each piece and side in the sample now has a board at one height at least, except three: the left switch's wall (3 courses), the right switch's opening (2) and the cross's wall (1).

s59-t44 added boards for the last 8 rows, the 14 courses left. Every shape in the sample now has a board. See *The last eight shapes (s59-t44)* below.

How the 8 were picked. The most common shapes first, plus one board each for the three pieces no board had used: the switch, the threeway and the cross. Two choices went against the first guess:

- The cross is tested 5 up, not 2 up. The sample has 2 courses at 5 up and 1 at 2 up.
- The curve with an opening, 5 up, uses the same side as the curve board already played at 2 up. So the two differ only in height. The sample's commonest side there turns the marble sharply, which would put the next piece, the basin, right beside the pad too: a second thing beside the pad that could change the app's answer.

`uv run python -m scripts.plan_unknowns` prints this table at its end, from the search, about 5 minutes.

### The boards

Each test comes with a control. Each pair differs in one height only.

- **generalize-closed**, five tests. A piece's wall faces the pad. The pad's real route runs east, down a rail, into a goal. Each control raises the piece to the pad's height.
- **generalize-open**, three tests. A piece's opening faces the pad, and the piece leads on to the basin. Each control lowers the pad to the plate.

What the rule predicts is written down before any play, in `scripts/night_plans/s59-generalize.json`:

- A wall: the course plays, and one trail ends in the route's goal.
- An opening: the play button stays pale.

### What each outcome teaches

For the walls (both switches, the curve 2 up, the basin and the goal rail 5 up):

- Plays, one trail to the goal. The rule reaches this piece and height.
- Pale play button. The app refuses even a wall here. This is the costly miss: the rule would call such courses good, and deliver would hand out courses that do not play. The rule would need to leave this piece or height unjudged.
- A second trail, out of the pad's side toward the wall. The pad sends a marble there anyway.

For the openings (the threeway, the cross, the curve 5 up):

- Pale play button. The rule reaches this piece and height.
- White button, and the trail ends in the basin. The marble steps down into the piece. The rule would wrongly call such courses broken. That costs less: deliver just skips good courses.
- White button, and the trail ends outside the basin. The marble loads and misses.

If a control does not finish, its test says nothing. Blame the night, not the rule.

The switches matter most. A switch below a pad is 15 of the 80. Before the rule, the checker read those 15 as "two marbles at one switch".

### What the app did

Played 2026-12-18, in `screenshots/night/20261218-143110`. Every test played as the rule predicted, and every control finished. So the rule reaches these eight shapes: the right switch's closed side, the threeway and the cross for the first time, and the curve, basin and goal rail at their other height. The 8 shapes still unplayed then got boards in s59-t44, below.

```
switch_right_closed2 W7TBQ9GM7M [W7TBQ9GM7M]: placement active; trail 1 of 1 trails end in a goal; burst finished (4 sparkles); reads as: finished; declared finished: one trail, ending in the route's goal
switch_right_closed2_control 4G444Z94J7 [4G444Z94J7]: placement active; trail 1 of 1 trails end in a goal; burst finished (28 sparkles); reads as: finished; declared finished: one trail, ending in the route's goal
switch_right_closed5 XI2C68LFDJ [XI2C68LFDJ]: placement active; trail 1 of 1 trails end in a goal; burst finished (4 sparkles); reads as: finished; declared finished: one trail, ending in the route's goal
switch_right_closed5_control SHOT5RLOQL [SHOT5RLOQL]: placement active; trail 1 of 1 trails end in a goal; burst finished (27 sparkles); reads as: finished; declared finished: one trail, ending in the route's goal
curve_closed2 6DYRBP6KTV [6DYRBP6KTV]: placement active; trail 1 of 1 trails end in a goal; burst finished (24 sparkles); reads as: finished; declared finished: one trail, ending in the route's goal
curve_closed2_control DEM2Q4L267 [DEM2Q4L267]: placement active; trail 1 of 1 trails end in a goal; burst finished (33 sparkles); reads as: finished; declared finished: one trail, ending in the route's goal
basin_closed5 UI3EYKFXGP [UI3EYKFXGP]: placement active; trail 1 of 1 trails end in a goal; burst finished (32 sparkles); reads as: finished; declared finished: one trail, ending in the route's goal
basin_closed5_control GUUEOO84D2 [GUUEOO84D2]: placement active; trail 1 of 1 trails end in a goal; burst finished (34 sparkles); reads as: finished; declared finished: one trail, ending in the route's goal
goal_rail_closed5 PNY899VFEK [PNY899VFEK]: placement active; trail 1 of 1 trails end in a goal; burst finished (32 sparkles); reads as: finished; declared finished: one trail, ending in the route's goal
goal_rail_closed5_control XCVE4C5QA8 [XCVE4C5QA8]: placement active; trail 1 of 1 trails end in a goal; burst finished (23 sparkles); reads as: finished; declared finished: one trail, ending in the route's goal
threeway_open2 A4Y7IGZ9TA [A4Y7IGZ9TA]: placement inactive; trail no trail beside any launch pad; burst unjudged (0 sparkles); reads as: refused: a pale play button, the app refuses the layout; declared refused: a pale play button, the app refuses the layout
threeway_open2_control JWQWV22CJQ [JWQWV22CJQ]: placement active; trail 1 of 1 trails end in a goal; burst finished (31 sparkles); reads as: finished; declared finished: the trail ends in the GOAL_BASIN
cross_open5 Z63IVUZ72I [Z63IVUZ72I]: placement inactive; trail no trail beside any launch pad; burst unjudged (0 sparkles); reads as: refused: a pale play button, the app refuses the layout; declared refused: a pale play button, the app refuses the layout
cross_open5_control JRQP4DCWIK [JRQP4DCWIK]: placement active; trail 1 of 1 trails end in a goal; burst finished (33 sparkles); reads as: finished; declared finished: the trail ends in the GOAL_BASIN
curve_open5 CCAUOMFJ2F [CCAUOMFJ2F]: placement inactive; trail no trail beside any launch pad; burst unjudged (0 sparkles); reads as: refused: a pale play button, the app refuses the layout; declared refused: a pale play button, the app refuses the layout
curve_open5_control L69UZODEOX [L69UZODEOX]: placement active; trail 1 of 1 trails end in a goal; burst finished (27 sparkles); reads as: finished; declared finished: the trail ends in the GOAL_BASIN
```

### The last eight shapes (s59-t44)

The s59-t42 boards all played on 2026-12-18, and each agreed with the rule. So did the six step boards before them: 14 of 14. These 8 boards cover the shapes no board had played. Each one is buildable from your set.

| Piece below the pad, its side | Pad | Courses | Test | Control |
|---|---|---|---|---|
| Basin, wall | 7 up | 3 | `K28BJ44OCN` | `5PV3FNLXPS` |
| Switch (left), wall | 2 up | 3 | `KIQDVEVEX3` | `M4DALZOPY8` |
| Basin, wall | 4 up | 2 | `2QMB978F6H` | `HOTAD8ESTV` |
| Switch (right), opening | 5 up | 2 | `PIKFZA3HCV` | `7O7ATLT3EZ` |
| Cross, wall | 2 up | 1 | `GIV24FTLQL` | `YKCF66F7Z2` |
| Goal rail, wall | 4 up | 1 | `RV2467HHTB` | `J2RLKWCSBC` |
| Threeway, opening | 5 up | 1 | `PB58NQFKR8` | `6URVD2OP24` |
| Cross, opening | 2 up | 1 | `IVT28AQ8HT` | `6IJBDX49OZ` |

They are built the same way as the s59-t42 boards. **remaining-closed** holds the five walls. Each control raises the piece to the pad's height. **remaining-open** holds the three openings. Each control lowers the pad to the plate. Each pair differs in one height only.

Which side of the piece faces the pad:

- Where a board already played that piece, the test uses the same side. Then the two boards differ only in the pad's height. That covers the basin 4 and 7 up (side 3), the goal rail 4 up (side 3), the threeway (side 1) and the cross's opening (side 1).
- The left switch's wall uses side 1, the side all 3 of its courses turn to the pad.
- The cross's wall uses side 3, the side its one course uses.
- The right switch's opening uses side 4. Its other course uses side 0, but a marble that enters there stops against the lever. Then the control could not reach a goal, so it could not show that the night worked.

One change to the builder: a pad 7 up needs a longer rail. A 2-cell rail can fall at most 5, so the basin board 7 up runs its route down a 3-cell rail, which can fall 7. The other boards still build byte for byte as before.

What the rule predicts is written down before any play, in `scripts/night_plans/s59-remaining-steps.json`. Checked under the rule's own code, each wall reads good and each opening reads refused:

- A wall: the course plays, and one trail ends in the route's goal.
- An opening: the play button stays pale.

What a different result would mean:

- A wall with a pale button. The app refuses even a wall at that height, or on that piece. The rule would pass courses that do not play. This is the costly miss.
- An opening with a white button, and the trail in the basin. The marble steps down into that piece. The rule would refuse courses that play. That costs less: deliver skips good courses.
- If a control does not finish, its test says nothing.

### What the app did with the last eight

Played 2026-12-18, in `screenshots/night/20261218-150632`. Every test played as the rule predicted, and every control finished. The five walls finished, each with one trail ending in the route's goal. The three openings were refused: the play button stayed pale. So the rule reaches a pad 4 and 7 up, the left switch's wall, the cross's wall, the right switch's opening, the threeway 5 up and the cross's opening 2 up. Every shape in the search sample is now played. Each test's `Case.reads` is set from this play (s59-t45).

```
basin_closed7 K28BJ44OCN [K28BJ44OCN]: placement active; trail 1 of 1 trails end in a goal; burst finished (8 sparkles); reads as: finished; declared finished: one trail, ending in the route's goal
basin_closed7_control 5PV3FNLXPS [5PV3FNLXPS]: placement active; trail 1 of 1 trails end in a goal; burst finished (2 sparkles); reads as: finished; declared finished: one trail, ending in the route's goal
switch_left_closed2 KIQDVEVEX3 [KIQDVEVEX3]: placement active; trail 1 of 1 trails end in a goal; burst finished (32 sparkles); reads as: finished; declared finished: one trail, ending in the route's goal
switch_left_closed2_control M4DALZOPY8 [M4DALZOPY8]: placement active; trail 1 of 1 trails end in a goal; burst finished (33 sparkles); reads as: finished; declared finished: one trail, ending in the route's goal
basin_closed4 2QMB978F6H [2QMB978F6H]: placement active; trail 1 of 1 trails end in a goal; burst finished (30 sparkles); reads as: finished; declared finished: one trail, ending in the route's goal
basin_closed4_control HOTAD8ESTV [HOTAD8ESTV]: placement active; trail 1 of 1 trails end in a goal; burst finished (8 sparkles); reads as: finished; declared finished: one trail, ending in the route's goal
cross_closed2 GIV24FTLQL [GIV24FTLQL]: placement active; trail 1 of 1 trails end in a goal; burst finished (22 sparkles); reads as: finished; declared finished: one trail, ending in the route's goal
cross_closed2_control YKCF66F7Z2 [YKCF66F7Z2]: placement active; trail 1 of 1 trails end in a goal; burst finished (29 sparkles); reads as: finished; declared finished: one trail, ending in the route's goal
goal_rail_closed4 RV2467HHTB [RV2467HHTB]: placement active; trail 1 of 1 trails end in a goal; burst finished (33 sparkles); reads as: finished; declared finished: one trail, ending in the route's goal
goal_rail_closed4_control J2RLKWCSBC [J2RLKWCSBC]: placement active; trail 1 of 1 trails end in a goal; burst finished (33 sparkles); reads as: finished; declared finished: one trail, ending in the route's goal
switch_right_open5 PIKFZA3HCV [PIKFZA3HCV]: placement inactive; trail no trail beside any launch pad; burst unjudged (0 sparkles); reads as: refused: a pale play button, the app refuses the layout; declared refused: a pale play button, the app refuses the layout
switch_right_open5_control 7O7ATLT3EZ [7O7ATLT3EZ]: placement active; trail 1 of 1 trails end in a goal; burst finished (26 sparkles); reads as: finished; declared finished: the trail ends in the GOAL_BASIN
threeway_open5 PB58NQFKR8 [PB58NQFKR8]: placement inactive; trail no trail beside any launch pad; burst unjudged (0 sparkles); reads as: refused: a pale play button, the app refuses the layout; declared refused: a pale play button, the app refuses the layout
threeway_open5_control 6URVD2OP24 [6URVD2OP24]: placement active; trail 1 of 1 trails end in a goal; burst finished (25 sparkles); reads as: finished; declared finished: the trail ends in the GOAL_BASIN
cross_open2 IVT28AQ8HT [IVT28AQ8HT]: placement inactive; trail no trail beside any launch pad; burst unjudged (0 sparkles); reads as: refused: a pale play button, the app refuses the layout; declared refused: a pale play button, the app refuses the layout
cross_open2_control 6IJBDX49OZ [6IJBDX49OZ]: placement active; trail 1 of 1 trails end in a goal; burst finished (28 sparkles); reads as: finished; declared finished: the trail ends in the GOAL_BASIN
```

## Next in line

- The BERNOULLI straight rail: 6 of your-set tracks, 156 in all. The bernoulli board's script can add it as a third test.
- A SPIRAL on the plate with no catch under it: 6 and 55. Its ways in and out are not known yet, so it needs a ring board first.
- A DROP 6 above its catch: 5 and 26. Its SPIRAL twin is measured, so this board is cheap.

## How to run it

Check the night first:

```
uv run python -m scripts.night --plan scripts/night_plans/s60-unknowns.json --until 06:30 --dry-run
```

It prints four rounds, about 18 minutes in all, and no uploads. Then run the command it prints.

The night runs each board's judge. To read a board again in the morning:

```
uv run python -m scripts.plan_unknowns --judge step-down
```

Each round plays each code once. One play can miss by chance, so a second night can repeat the plan before a rule is written down.

The follow-up plan, with the dry run first:

```
uv run python -m scripts.night --plan scripts/night_plans/s59-followup.json --until 23:59 --dry-run
```

It prints three rounds: step-closed (6 plays, about 8 minutes), step-open (2 plays, about 4) and the left BERNOULLI replay (4 plays, about 6). About 18 minutes in all, and no uploads. Read them after with `--judge step-closed`, `--judge step-open` and `--judge bernoulli`.

The step rule's reach (s59-t42), with the dry run first:

```
uv run python -m scripts.night --plan scripts/night_plans/s59-generalize.json --until 23:59 --dry-run
```

It prints two rounds: generalize-closed (10 plays, about 12 minutes) and generalize-open (6 plays, about 8). About 20 minutes in all, and no uploads. Read them after with `--judge generalize-closed` and `--judge generalize-open`.

The last eight shapes (s59-t44), with the dry run first:

```
uv run python -m scripts.night --plan scripts/night_plans/s59-remaining-steps.json --until 23:59 --dry-run
```

It prints two rounds: remaining-closed (10 plays, about 12 minutes) and remaining-open (6 plays, about 8). About 20 minutes in all, and no uploads. Read them after with `--judge remaining-closed` and `--judge remaining-open`.
