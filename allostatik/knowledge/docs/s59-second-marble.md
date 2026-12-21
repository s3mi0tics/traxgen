# The 750 courses where two marbles reach one switch

Written by s59-t59, 2026-12-20. The commands that print the counts are at the end. Each claim carries a label: *measured* (a command or a played run says so), *inferred* (reasoned from measured facts), or *guess*.

Added by s59-t65, 2026-12-20: the boards were played that day. The results are in *What the boards showed*, near the end. The sections before it are as s59-t59 wrote them, before any play.

## A correction first

On 2026-12-19 you were told that the step-down rule "decides all 15" sampled second-marble courses. That is true of the sample. It is not true of the whole search.

- The sample checks every 997th course: 4,668 of 4,654,469. (measured)
- The full count leaves 750 courses that the checker still cannot judge. That is 1 in 6,206. (measured)
- The sample holds none of the 750. The saved walk keeps each course's position, and none of the 750 positions is a multiple of 997. (measured) A sample that thin expects less than one of them.
- The 15 in the sample were a different thing: a raised pad beside a lower piece. The step rule decides those. (s59-t17's report and the 12-19 statement; not re-run here)

So a second marble at a switch is still an unknown. It is a small one.

## What the 750 are

All 750 are one layout. (measured) It has five pieces on the ground, one flat rail, and no level. In route order:

1. the launch pad,
2. a curve,
3. the flat rail, across 2 cells,
4. a second curve,
5. a switch,
6. the goal, a rail in 375 courses and a basin in 375.

The route bends round until the switch stands beside the launch pad. So the pad feeds the switch twice. It sends two marbles at once (D106):

- The **near marble** steps straight from the pad into the switch. That is 1 cell.
- The **far marble** takes the route: curve, rail, curve, switch. That is 4 cells.

The same two distances hold in every one of the 750. (measured) All 750 use only pieces from your set, and the trail reader can see the goal in every one. (measured)

The layout comes in two halves. The halves differ in which side of the switch each marble enters.

**The held half, 372 courses.** The near marble enters by the branch that the lever closes. A lone marble that enters there stops in the switch. (measured, s48-t4's two controls on `ZJR47DUFFX`) The far marble enters by the open branch. The goal is behind the stem, the side where the two branches meet.

**The backward half, 378 courses.** The near marble enters by the open branch and leaves by the stem. (measured for a lone marble, s48-t3) Here the stem points back up the route. So the near marble runs up the track that the far marble is running down. The far marble enters by the stem, and its goal is behind the other branch. The two marbles meet head-on on one track. (inferred from the layout; no run has shown it)

Inside each half the courses differ only in three ways: the switch kind (left or right), the goal (rail or basin), and which two sides of the pad are used. That makes 12 shapes. (measured)

| Half | Switch | Goal | Courses |
|---|---|---|---|
| held | left | basin | 65 |
| held | left | rail | 65 |
| held | right | basin | 121 |
| held | right | rail | 121 |
| backward | left | basin | 125 |
| backward | left | rail | 125 |
| backward | right | basin | 64 |
| backward | right | rail | 64 |

## What the state search says

The state search is `traxgen/switch_state.py` at the tag `archive/s59-t17`. It is not on main. It walks both marbles and remembers the lever. It has no clock. It tries both orders the marbles can reach the lever in, and it gives a verdict only when both orders end the same way.

It was run from the tag's own package, unchanged, in a process of its own. Main's checker was not touched. (measured: the test asserts that the archived module never loads into main's process) The tag merged onto today's main, in a scratch folder, gives the same answer on all 750. (measured)

| Half | Courses | State search | Near marble first | Far marble first |
|---|---|---|---|---|
| backward | 378 | INVALID, every order loses a marble | both marbles lost, back at the pad | far marble in the goal, near marble held in the switch |
| held | 372 | undecided, the orders disagree | near marble held in the switch; the far marble's end is unmeasured | both marbles in the goal |

So the state search decides 378 of the 750, all INVALID. It decides none VALID. It leaves 372 open. (measured)

## Which marble is first

The state search does not say. s48-t4 measured it once, on `8WL7RXS9H4`: a near pad 1 cell from the switch and a far pad 4 cells from it. The near marble arrived first, in both pairs on that board. (measured, one run)

All 750 courses have those same distances, 1 cell and 4. (measured) The far marble's 4 cells are two curves and a rail here, where s48-t4 used three straight pieces. That should not make it faster. (inferred) So the near marble is first in every one of the 750. (inferred)

No course among the 750 has near-equal distances. (measured) So there is no group where the order is a coin toss by distance. The order could still vary from run to run in the app, which is why each board plays twice.

One board the state search already gets wrong is `8D9CU5AEY3`: the app lost marbles on six flat pieces in a row, and the search has no way to lose a marble on a track. The backward half has the same kind of gap. Two marbles meeting head-on is physics that the search does not model.

## The boards

Twelve boards, one per shape. Each is the first course of its shape in the search's walk order whose goal the trail reader can see. They were uploaded on 2026-12-20. Nothing has been played.

| Round | Board | Code |
|---|---|---|
| held | held_left_basin_20 | `7A24BZEBQ7` |
| held | held_left_rail_20 | `B8I9T37PE5` |
| held | held_right_basin_02 | `PKXDWBR8O7` |
| held | held_right_basin_40 | `XDCRT4KEWP` |
| held | held_right_rail_02 | `P3V3PFB7OJ` |
| held | held_right_rail_40 | `4YJ6LLHE4Z` |
| backward | backward_left_basin_04 | `P8RU6YGOZK` |
| backward | backward_left_basin_42 | `K6LRC5IOFO` |
| backward | backward_left_rail_04 | `6HNDD93L5X` |
| backward | backward_left_rail_42 | `VGB4GX2NIP` |
| backward | backward_right_basin_24 | `7NADZ88KK2` |
| backward | backward_right_rail_24 | `ZNXHXQ78JY` |

The last two digits of a name are the pad's sides: the near marble's, then the far marble's.

The plan is `scripts/night_plans/s59-second-marble.json`. It has two rounds, `held` and `backward`. Each round plays its six boards twice, 12 plays, about 14 minutes by the dry run. The declared outcome of each round is in the plan, written before any play.

## What each outcome would mean

**Held round.** Declared: the near marble ends outside the goal. The far marble's end is the thing being measured.

- *Near marble outside, far marble in the goal.* The near marble is first and is held. A held marble does not block the switch. Then a held course loses a marble, and the 372 would read INVALID once a task builds that rule.
- *Neither marble in the goal.* A held marble blocks the switch. The 372 would read INVALID, by a different rule.
- *Both marbles in the goal.* Either the far marble won the lever, or a held marble is let go when another marble passes. The frames show which marble reached the switch first. Letting go is a rule the state search does not have. Either way the 372 would play, and the rule that explains it needs its own task.
- *Near marble in the goal, far marble outside.* No order of the state search ends this way. Its model is wrong for this shape.

**Backward round.** Declared: not both marbles in the goal. With the near marble first, neither.

- *Neither marble in the goal.* As the state search says with the near marble first. Its INVALID holds for the 378.
- *Far marble in the goal, near marble outside.* As the state search says with the far marble first. Its INVALID still holds, but the order is not the one inferred above.
- *Both marbles in the goal.* The state search's INVALID is wrong for this shape. The head-on meeting ends some way that it does not model.

**In either round,** two runs of one board that end differently say the order is not fixed. Then no rule can decide that shape, and it stays refused.

If every board plays as the state search says, the search holds on generated courses, and merging it is worth your second look. Its gain would be small: 378 courses move from UNMEASURED to INVALID, and none becomes VALID.

## What the judge reads, and what it cannot

`uv run python -m scripts.probe_second_marble --judge held` (or `backward`) prints one line per run. Each line gives the near and the far marble's end as goal, outside, or cannot tell. Then it gives the state search's two orders and one word: agree, disagree, or cannot tell.

- The app draws the two marbles of one pad in two colours, from red, blue and green. (measured on `OGIVHBFRK7`: three pads, two marbles each, every marble read at its own side of its pad and in its goal) The judge tells the two marbles apart by colour, and reads which side of the pad each trail starts at.
- A launch pad's top hides the start of a trail. A marble held in the switch beside the pad draws almost no trail. (inferred from two measurements: trails on `OGIVHBFRK7` start 15 to 39 px from the centre of their first piece, not at the pad, and a held marble on `ZJR47DUFFX` stops short of the switch) So "near marble outside" can mean held in the switch, or never left the pad. The frames tell these apart. The judge does not.
- The judge does not read which marble was first. The frames do.
- The judge has not read a played run of these boards. It is tested on drawn frames and on three saved runs of other boards. Look at one board's frames by eye beside its judge line before you trust the rest.

## What the boards showed (played 2026-12-20)

Written by s59-t65, 2026-12-20. No rule is decided here. A rule is your call.

The night record is `screenshots/night/20261220-031251`. It ran the plan's two rounds, `held` and `backward`. Each round played its six boards twice. All 24 plays loaded. (measured, `night.json`: each round says "12 of 12 plays loaded")

Each run was read three ways.

- **The judge.** It wrote one line per run, in `round_01_judge.txt` for the held round and in `round_02_judge.txt` for the backward round.
- **By eye.** Each run's frames are in `screenshots/finish_frames/<code>/run_1` and `run_2`. All 24 runs were looked at, the ones the judge could read too.
- **A count.** For every frame, a scratch script counted the pixels of each trail colour within 45 px of the goal's point. 45 px is the trail reader's own in-goal distance, `trail.IN_GOAL_PX`. The colour test is the judge's own.

Every run's play button read active, and no run recorded an error. Each run's `frames.json` is the same as the night's own record of that run, so the frames on disk are the night's. (measured)

### In short

- **Held half.** On all 12 runs the far marble ended in the goal, and the near marble did not. (measured)
- **Backward half.** On all 12 runs neither marble ended in the goal. (measured)
- No run ended with both marbles in the goal. (measured)
- The two runs of a board ended the same way, on every board. (measured)
- The judge said "cannot tell" on 8 of the 24 runs. The frames and the count settle all 8. (measured)
- So all 12 boards lost a marble. If a layout plays the same wherever it sits on the board, all 750 courses lose a marble, and none is a finish. (inferred)

### The 12 boards

`H2` is line 2 of `round_01_judge.txt`. `B2` is line 2 of `round_02_judge.txt`. "Outside" means outside the goal. A frame name is a file in the run's folder. A frame with no run named beside it was looked at in both runs. The colour after a marble is the colour of its trail on that board.

The plan declared the same thing for every board of a round. Held: the near marble outside, and the far marble's end is the thing to measure. Backward: not both marbles in the goal, and neither if the near marble is first.

| Board | Code | Declared | Run 1, judge | Run 2, judge | By eye, both runs |
|---|---|---|---|---|---|
| held_left_basin_20 | `7A24BZEBQ7` | near outside, far to measure | near outside, far goal (H2) | near outside, far goal (H3) | Near (red) stopped at the lever, far (green) in the basin. `after_00.png`, `after_02.png`, `after_19.png` |
| held_left_rail_20 | `B8I9T37PE5` | near outside, far to measure | near outside, far goal (H5) | near outside, far goal (H6) | Near (red) stopped at the lever, far (green) at the end of the goal rail. `after_00.png`, `after_02.png`, `after_19.png` |
| held_right_basin_02 | `PKXDWBR8O7` | near outside, far to measure | cannot tell, both marbles (H8) | cannot tell, both marbles (H9) | Near (green) stopped at the lever, far (red) in the basin. `after_00.png` to `after_04.png`, `after_28.png` |
| held_right_basin_40 | `XDCRT4KEWP` | near outside, far to measure | near outside, far goal (H10) | near outside, far goal (H11) | Near (green) stopped at the lever, far (red) in the basin. `after_00.png`, `after_02.png`, and the last frame: `after_27.png` in run 1, `after_28.png` in run 2 |
| held_right_rail_02 | `P3V3PFB7OJ` | near outside, far to measure | cannot tell, both marbles (H13) | cannot tell, both marbles (H14) | Near (green) stopped at the lever, far (red) at the end of the goal rail. `after_00.png` to `after_04.png`, `after_28.png` |
| held_right_rail_40 | `4YJ6LLHE4Z` | near outside, far to measure | near outside, far goal (H15) | near outside, far goal (H16) | Near (green) stopped at the lever, far (red) at the end of the goal rail. `after_00.png`, `after_02.png`, and the last frame: `after_28.png` in run 1, `after_29.png` in run 2 |
| backward_left_basin_04 | `P8RU6YGOZK` | not both in the goal | both outside (B2) | both outside (B3) | Both outside. Near (red) and far (green) meet at the second curve. `after_00.png`, `after_03.png`, `after_07.png` |
| backward_left_basin_42 | `K6LRC5IOFO` | not both in the goal | both outside (B5) | cannot tell, both marbles (B6) | Both outside. Near (green) and far (red) meet on the flat rail. `after_00.png`, `after_02.png`, `after_26.png`, and `after_22.png` in run 1, `after_21.png` in run 2 |
| backward_left_rail_04 | `6HNDD93L5X` | not both in the goal | both outside (B7) | both outside (B8) | Both outside. Near (red) and far (green) meet at the second curve. Run 1: `after_00.png`, `after_03.png`, `after_07.png`. Run 2: `after_00.png`, `after_02.png`, `after_06.png` |
| backward_left_rail_42 | `VGB4GX2NIP` | not both in the goal | cannot tell, both marbles (B10) | cannot tell, both marbles (B11) | Both outside. Near (green) and far (red) meet on the flat rail. `after_00.png`, `after_02.png`, `after_05.png`, `after_09.png` |
| backward_right_basin_24 | `7NADZ88KK2` | not both in the goal | both outside (B12) | both outside (B13) | Both outside. Near (red) and far (green) meet on the flat rail. `after_00.png`, `after_18.png`, `after_23.png` |
| backward_right_rail_24 | `ZNXHXQ78JY` | not both in the goal | cannot tell, both marbles (B15) | both outside (B16) | Both outside. Near (red) and far (green) meet on the flat rail. `after_00.png`, `after_18.png`, `after_23.png` |

The second curve is the curve beside the switch, the last piece on the far marble's way to it.

### What the frames show, held half

All six held boards played the same way, in both runs. (measured, by eye, 12 runs)

1. In `after_00.png`, 0.48 to 0.56 s after the play tap, the near marble already stands against the lever, one step out of the pad. The far marble is still at the second curve. So the near marble reaches the lever first.
2. By `after_02.png`, 1.61 to 1.76 s after the tap, the far marble sits in the goal.
3. The near marble never gets through the switch. In the last frame its trail ends at the lever.

The count agrees. In the last frame of every held run, the far marble's colour has 329 to 767 pixels within 45 px of the goal's point. The near marble's colour has none. (measured)

The switch itself, enlarged, on `7A24BZEBQ7` run 1 (measured, by eye, one run):

- The lever stands as built in `after_00.png`.
- It is tilted in `after_01.png`, while the far marble passes it.
- The near marble then moves further into the switch (`after_02.png`) and comes back. It rocks between the pad and the lever. In some frames the lever is tilted and in others it is back.
- In `after_09.png`, 5.74 s after the tap, the app draws a red scatter over the near marble. From `after_10.png` the marble is gone.

The red scatter is a burst of red shards, in some frames with a red hexagon. The app draws it where it takes a marble out of the run. (inferred: each time, the marble under it is gone in the next frame)

The same removal shows in `after_18.png`, 10.89 s after the tap, of `PKXDWBR8O7` run 1 and of `XDCRT4KEWP` run 1. (measured, by eye, two runs) The other nine held runs were not searched for that frame.

So a held marble does not block the switch. And the far marble's pass does not let the held marble go, though the lever moves. (measured on these six boards)

The app's finish burst is the sparkle it draws when a marble lands in a goal. It fired on all 12 held runs and on none of the 12 backward runs. (measured, `finish` in each `frames.json`) The burst says that a marble landed. It does not say that both did. Read alone, the burst would call every held board a finish. (inferred)

### What the frames show, backward half

All six backward boards ended with no marble in the goal, in both runs. (measured, by eye, 12 runs)

1. In `after_00.png` the near marble has already passed the switch and left it by the stem. The far marble has not reached the switch. The two marbles touch, head-on.
2. They meet at the second curve on `P8RU6YGOZK` and `6HNDD93L5X`. They meet on the flat rail, near its second-curve end, on the other four boards.
3. Neither marble gets past the other. The app removes both with a red scatter.

What happens between the meeting and the removal differs from board to board. Each board's two runs match. (measured, by eye)

| Boards | What the marbles do after they meet | Frames |
|---|---|---|
| `P8RU6YGOZK`, `6HNDD93L5X` | Both stand still. The app removes both 2.13 to 2.33 s after the tap. | `after_03.png`; `after_02.png` in `6HNDD93L5X` run 2 |
| `VGB4GX2NIP` | The app removes the far marble at 1.62 and 1.67 s. The near marble stays at the rail's end. The app removes it at 3.30 and 3.34 s. | `after_02.png`, `after_05.png` |
| `K6LRC5IOFO` | The app removes the far marble at 1.61 and 1.70 s. The near marble then rolls back and forth along the flat rail. The app removes it at 12.70 and 12.46 s. | `after_02.png`; `after_22.png` in run 1, `after_21.png` in run 2 |
| `7NADZ88KK2`, `ZNXHXQ78JY` | The two marbles stay together and drift along the rail and back. The app removes both 10.38 to 10.74 s after the tap. | `after_18.png` |

`K6LRC5IOFO` and `VGB4GX2NIP` are one layout with two different goal pieces. The near marble lasted about 12.5 s on one and 3.3 s on the other. I cannot say why. It does not change the end.

The count agrees. In no frame of any backward run does a trail-coloured pixel come within 45 px of the goal's point. The nearest is 69 px. In the last frame of every backward run, the far marble's colour has no pixel within 31 px of the switch's point. 31 px is half a cell step, `trail.HANDOFF_PX`. (measured)

### Did the app do what the state search said?

**Held half: yes, as far as the search went.**

- The search gave no verdict for this half. It named two orders. (measured, the pins in `scripts/probe_second_marble.py`)
- Its near-first order says that the near marble is held and that the far marble's end is unmeasured. The app did that on all 12 runs, and it filled in the blank. The far marble reaches the goal. (measured)
- Its far-first order says that both marbles reach the goal. That happened on no run. (measured)
- Of the four outcomes listed above under *What each outcome would mean*, this is the first: near marble outside, far marble in the goal.

**Backward half: yes on the verdict, no on the way there.**

- The search says INVALID for all six boards, because every order loses a marble. No run put a marble in the goal. So its verdict held on all 12 runs. (measured)
- Its near-first order ends with both marbles lost at the pad's cell. (measured, the pins) The app does not send them back to the pad. They stop where they meet, at the second curve or on the flat rail, and the app removes them there. (measured, by eye)
- The far marble never reaches the switch. So in the app this half is not two marbles at one switch. It is two marbles meeting head-on on one track, which is what this note inferred above and no run had shown. (measured for the 12 runs)
- So the search is right about the end and wrong about the reason. It has no way to stop two marbles that meet. (inferred)

### Why the judge could not tell on 8 runs

Both causes are in the judge, not in the app. (measured, by running the judge's own steps one at a time on each run's last frame)

- **`PKXDWBR8O7` and `P3V3PFB7OJ`, 4 runs.** The run ends with the lever lying over the far marble's trail. That cuts the trail into two pieces. The judge follows only the larger piece, which runs from the pad to the switch. The smaller piece is the one in the goal. It has 812 to 906 px, and 536 to 767 of them are within 45 px of the goal's point.
- **`K6LRC5IOFO` run 2, `VGB4GX2NIP` both runs, `ZNXHXQ78JY` run 1, 4 runs.** Both trails end at the place where the marbles met. The judge names a marble by the first piece its trail starts in. Here both trails have an end within the judge's limit, 47 px, of the same first piece. So the judge gives both marbles to one side of the pad, and then it has no way to fit them. No piece of either trail has a pixel within 45 px of the goal's point.

### What this says about the 750

Each of the 12 shapes is one layout, moved about the board. Inside a shape the courses differ only in the cell the pad stands on. (measured, from the walk that s59-t59 saved, grouped by shape with a scratch script) Each board holds the one layout of its shape.

| Half | Switch | Goal | Pad sides, near then far | Courses | Board | Played end, both runs |
|---|---|---|---|---|---|---|
| held | left | basin | 2, 0 | 65 | `7A24BZEBQ7` | far in the goal, near lost |
| held | left | rail | 2, 0 | 65 | `B8I9T37PE5` | far in the goal, near lost |
| held | right | basin | 0, 2 | 59 | `PKXDWBR8O7` | far in the goal, near lost |
| held | right | basin | 4, 0 | 62 | `XDCRT4KEWP` | far in the goal, near lost |
| held | right | rail | 0, 2 | 59 | `P3V3PFB7OJ` | far in the goal, near lost |
| held | right | rail | 4, 0 | 62 | `4YJ6LLHE4Z` | far in the goal, near lost |
| backward | left | basin | 0, 4 | 63 | `P8RU6YGOZK` | both lost |
| backward | left | basin | 4, 2 | 62 | `K6LRC5IOFO` | both lost |
| backward | left | rail | 0, 4 | 63 | `6HNDD93L5X` | both lost |
| backward | left | rail | 4, 2 | 62 | `VGB4GX2NIP` | both lost |
| backward | right | basin | 2, 4 | 64 | `7NADZ88KK2` | both lost |
| backward | right | rail | 2, 4 | 64 | `ZNXHXQ78JY` | both lost |

The held rows sum to 372 and the backward rows to 378.

- **What was played.** 12 of the 750 courses, twice each. All 12 lose a marble. (measured)
- **What the boards cover.** Both switch hands, both goal kinds, and every pair of pad sides that occurs among the 750. No hand, goal kind or turn of the layout is without a board. (measured)
- **What the boards do not cover.** Where the layout sits. Each layout was played at one place, and the pad stands on 59 to 65 different cells across a shape. All 12 boards sit in one corner of the board. Their pads stand on five cells: (-4, 2), (-4, 3), (-5, 2), (-5, 4) and (-6, 4). (measured)
- **The step from 12 to 750.** If a layout plays the same wherever it sits, the 372 held courses each lose the near marble, and the 378 backward courses each lose both. (inferred) The pieces and the flat ground are the same everywhere on the board, and the end did not change across the three pad cells and three turns played in each half. No run here tests another part of the board.
- **Which way.** With that step, all 750 are misses and none is a finish. The checker calls a course valid only when every route ends in a goal (D096), so by that rule all 750 would be INVALID. (inferred) Without that step, the 738 courses that were not played stay unknown.
- **How sure two runs make it.** The two runs of a board match closely. The far trail's pixel count in the last frame of a held run differs by 1 to 62 px between runs, out of about 2,800. (measured) Twelve runs alike in a half still cannot rule out a rare other ending. An ending with a 22% chance per run would stay hidden through 12 runs one time in twenty. (inferred, taking the six boards of a half as alike and the runs as independent)

### A candidate rule, for you to decide

Nothing below is decided.

**What a rule would buy.** The search keeps a course only when the checker says VALID (`_is_valid` in `traxgen/route_search.py`). (measured) It drops UNMEASURED and INVALID courses alike. So a rule would move up to 750 courses from UNMEASURED to INVALID. It would add no course that can be handed out, and it would take none away. (inferred)

**Candidate for the held half.** A marble that steps from the pad into a switch by the branch the lever closes is lost, even when the pad's other marble passes that switch later. The course is INVALID.

- For it: 12 of 12 runs, on six boards that cover both hands, both goal kinds and all three pairs of pad sides. It fits s48-t4's lone-marble measurement, which this note cites above. The app itself removes the marble, in the three runs that were searched for it.
- Against it: each layout was played at one place, twice. Every board has the same distances, 1 cell against 4, on flat ground. The near marble did move further in once the lever tilted (`7A24BZEBQ7` run 1, `after_02.png`). A marble that arrives with more speed, or a far marble that arrives at another moment, could end another way. None of the 750 has other distances, so this limit matters only if the rule is written wider than this layout.
- It also needs the near marble to be first. That is measured on the 12 boards and inferred from the distances for the 738 courses that were not played.

**Candidate for the backward half.** Where a marble leaves a switch by its stem onto the track that the pad's other marble is coming down, both are lost. The course is INVALID.

- For it: 12 of 12 runs, on six boards that cover both hands, both goal kinds and all three pairs of pad sides. The archived state search gives the same verdict for all 378. (this note's table above, not run again here)
- Against it: the search reaches that verdict by a path the app does not take, so its agreement is about the end only. What the app does after the meeting differed from board to board. Each layout was played at one place, twice.

**The state search.** This note said above that if every board plays as the search says, merging it is worth your second look. The boards did end as its near-first orders end. Merged as it is, it would decide the 378 backward courses and leave the 372 held courses open. Its reason for the backward verdict is not what the app does, so its agreement on another layout would not be evidence by itself. (inferred)

**Leaving it.** The 750 stay refused. Nothing that is handed out changes either way. (inferred, from the same line of the search)

### Still unknown, and the cheapest way to find out

- **Does the same layout play the same elsewhere on the board?** Not measured. The cheapest test is one probe round: four boards, one per half and switch hand, each with its pad on a cell far from the one played here, two runs each. That is 4 uploads and 8 plays, about 7 minutes at this night's 54.5 s a play. (the size of the round is a guess)
- **Is there a rare other ending?** Twelve runs per half were alike. More runs of the same 12 boards need no upload. One more run of all 12 is 12 plays, about 11 minutes.
- **Would a held marble ever get through?** Only for layouts outside the 750: other distances, a raised pad, more speed. No board here tests it. It needs an answer only if a rule is to cover more than this layout.
- **Why does the near marble last 12.5 s on `K6LRC5IOFO` and 3.3 s on `VGB4GX2NIP`?** Unknown. The end is the same, so nothing needs this answered.
- **Can the judge read the 8 runs it could not tell?** The two causes are known. A fix is a code task, tested on these saved frames with no play. It was not in this task.

### Two things found on the way

Named, not fixed.

- **The standard trail reader passes four of these runs.** `traxgen.trail.read_run` is the reader behind the finish verdict on a played course. It reads all four runs of `PKXDWBR8O7` and `P3V3PFB7OJ` as finished, "1 of 1 trails end in a goal". One of the two marbles never reached the goal there. On the other eight held runs it says not finished, and on all 12 backward runs too. (measured, scratch script) It does not tell marbles apart by colour, and it read the two marbles' touching trails as one trail. (inferred) The checker refuses these courses, so none was a candidate to hand out. A finish that the reader sees is also put to the checker's rules since s59-t53. (the `read_run` docstring says so, and the code behind it was not re-read here) So it could matter only for a two-marble course that the checker passes and the app plays another way. There, a lost marble whose short trail touches the other trail could read as a finish. (inferred) I did not check whether this is already in the record.
- **The finish burst cannot count marbles.** It fired on all 12 held runs, where one marble of two was lost. (measured)

### How this was read

The claims above rest on the judge files, on each run's `frames.json`, and on the frame files named. The tools that cropped the frames and made the counts are scratch files, not committed, in `/private/tmp/claude-501/s/526551741206/scratchpad/t65/`. A restart of the Mac can clear that folder. The task's report lists what each tool did.

## The commands

- The counts: `uv run python -m scripts.probe_second_marble --census --save ROWS.json`. It walks all 4,654,469 courses. That took 12 minutes on 2026-12-20, as one niced process beside a night. `--census --rows ROWS.json` prints them again in a second.
- The state search's tallies: unpack the tag with `git archive archive/s59-t17 traxgen | tar -x -C DIR`, then add `--predict DIR` to the census command.
- The boards and their pinned predictions: `uv run python -m scripts.probe_second_marble`, and `--predict DIR` to compare the pins with a fresh answer.
- The plan: `uv run python -m scripts.night --plan scripts/night_plans/s59-second-marble.json --until HH:MM --dry-run`.
