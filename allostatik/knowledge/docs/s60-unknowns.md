# The next unknowns, for the s60 night

Written by s59-t16, 2026-12-17. Every count in the ranking is printed by `uv run python -m scripts.plan_unknowns`. s59-t18 added the paragraph on rails falling into a catch. s59-t32 added the day night's results (2026-12-18) and the follow-up boards. s59-t42 added the boards that test how far the step rule reaches. s59-t44 added boards for the last 8 shapes.

## What the day night found

The four boards played on 2026-12-18, in `screenshots/night/20261218-120339`. Each control finished.

- **step-down.** Both tests were refused. The play button stayed pale: the app would not play the layout. No marble moved.
- **rail-over.** The rail carried the marble over the curve into the basin.
- **catch-rail.** A flat rail carried the marble out of the catch into the basin.
- **bernoulli.** The right rail carried the marble down 6. The left rail gave two answers. The trail ended outside the basin, but the burst said finished, by its glow, on 5 sparkles. That one plays again.

One thing the step-down board got wrong. This page said its shape was the search's commonest: a pad 2 up beside a basin, 13 of the 65. That count did not say which side of the basin faces the pad. Counted again with the side, those 13 turn the basin's closed side to the pad. The board turned the basin's open side to it. Only 3 of the 65 do that. So the refusal is real, but it covers 3 courses, not 13. The follow-up boards below test the closed sides.

None of this is a rule yet. Each answer becomes a rule in its own task, after you say yes.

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

### step-open

One test. The pad stands 2 up. A curve sits on the plate beside it, its open side 2 to the pad. The curve leads on to the basin. 2 of the 65 have this exact shape, and 8 have an open curve side of any kind.

The control is the same course with the pad on the plate.

Codes: test `UNFJB7TCKU`, control `8SQ8YRC5V6`.

What each outcome teaches:

- A pale play button. The app refuses a lower open side on a curve too, as it did beside the basin. Then the rule is likely "a raised pad beside a lower open side is refused", whatever the piece.
- A white button and a trail ending in the basin. The marble steps down 2 into a curve. Then the refusal is about some pieces, not all.
- A white button and a trail ending outside the basin. The marble loads and misses.

### The left BERNOULLI again

The follow-up plan plays `53BGHGUWAD` and its control `KSI4JZPSIC` twice more. The judge prints every run of each code, the 2026-12-18 run first.

- Both new trails end in the basin. The left rail carries the marble down 6, and the first trail read was wrong.
- Both end outside it. The left rail falls short, laid this way.
- One of each. The reading is not settled. Look at the frames by eye before writing a rule.

## What gets no board, and why

Two marbles at one switch. Which marble gets there first is the game's timing. No board turns that into a rule. The s58-t48 branch checks every order instead. That branch was waiting for a generated course to need it. One now does: about 1 in 300 of the search's courses hit this, with rails and the level on. s59-t5 counted none with them off.

Towers. A piece on a tower, the tower's height and rails to it are three unknowns at once. No track is held back by towers alone.

Balconies, rails that end on balconies, and two tiles in one cell. Each needs a model of the pieces first, not one board.

A rail falling into a catch. s59-t16 read some saved rails as running down into a catch's way out. That read was not kept, but it probably gave two pieces of one kind in one cell the same height, even when one sat on a level above the other. Read piece by piece, 409 saved rail ends meet a catch. 328 fall away from it, 76 are flat, and 5 fall into it. All 5 are in tracks with towers. None uses only your piece types, and no search course has one. A board would also have to guess where the marble leaves the catch. So this waits for a tower model. `uv run python -m scripts.plan_unknowns --catch-rails` prints these counts.

## How far the step rule reaches (s59-t42)

### The rule, and the question

The six step boards above all played on 2026-12-18. From them, s59-t38 built a rule on its own branch. It waits for your yes. In plain words: a launch pad stands higher than the piece beside one of its sides, with no rail between them. Look at that piece's side facing the pad.

- The side is a wall. The pad sends no marble there. The two pieces are not joined.
- The side is an opening. The app refuses the layout: the play button stays pale.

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
