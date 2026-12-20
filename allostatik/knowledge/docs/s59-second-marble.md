# The 750 courses where two marbles reach one switch

Written by s59-t59, 2026-12-20. The commands that print the counts are at the end. Each claim carries a label: *measured* (a command or a played run says so), *inferred* (reasoned from measured facts), or *guess*.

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

## The commands

- The counts: `uv run python -m scripts.probe_second_marble --census --save ROWS.json`. It walks all 4,654,469 courses. That took 12 minutes on 2026-12-20, as one niced process beside a night. `--census --rows ROWS.json` prints them again in a second.
- The state search's tallies: unpack the tag with `git archive archive/s59-t17 traxgen | tar -x -C DIR`, then add `--predict DIR` to the census command.
- The boards and their pinned predictions: `uv run python -m scripts.probe_second_marble`, and `--predict DIR` to compare the pins with a fresh answer.
- The plan: `uv run python -m scripts.night --plan scripts/night_plans/s59-second-marble.json --until HH:MM --dry-run`.
