# The next unknowns, for the s60 night

Written by s59-t16, 2026-12-17. Every count in the ranking is printed by `uv run python -m scripts.plan_unknowns`. s59-t18 added the paragraph on rails falling into a catch.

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
| 1 | A piece beside a lower piece | 65 | 64,805 | 8 | 8 | step-down |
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

This is the most common unknown in the search. Its most common shape is this one: a pad 2 up beside a basin, 13 of the 65.

Codes: step2 `UZZS7P4JUP`, step5 `G8N55XYU7J`, control `PKASEE5GTD`.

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

### catch-rail

This is the level board already measured, with a drop. A pad sits on the level. The drop sits at the level's corner, with a catch under it. Here the catch sends the marble along a flat rail, 2 cells, into the basin. Does a rail carry the marble out of a catch?

The control puts the basin right beside the catch, with no rail.

Codes: test `IWG9UZCJCF`, control `WJEF6IGLCO`.

What each outcome teaches:

- The trail out of the catch ends in the basin. A rail carries the marble out of a catch.
- The trail stops at the catch. It does not.

### bernoulli

A pad stands 6 up. A BERNOULLI left rail, 2 cells long, falls 6 into the basin. A second test uses the right rail. The control is a straight rail falling 5, its measured limit.

Saved courses drop these rails 6 more often than any other height. That is one more than a straight rail can take.

These rails turn. Their far end is not in a straight line from the pad. The board lays each one the way most saved rails of its kind lie: 158 of 170 left rails, 137 of 151 right rails.

The fall and the turn come from a one-off read of the saved courses during s59-t16, not from the planner's printout.

Codes: left `53BGHGUWAD`, right `R4TEGL8DMT`, control `KSI4JZPSIC`.

What each outcome teaches, for each rail on its own:

- The trail ends in the basin. That rail carries the marble down 6, laid this way.
- No trail, or one that stops short. It does not, laid this way.

## What gets no board, and why

Two marbles at one switch. Which marble gets there first is the game's timing. No board turns that into a rule. The s58-t48 branch checks every order instead. That branch was waiting for a generated course to need it. One now does: about 1 in 300 of the search's courses hit this, with rails and the level on. s59-t5 counted none with them off.

Towers. A piece on a tower, the tower's height and rails to it are three unknowns at once. No track is held back by towers alone.

Balconies, rails that end on balconies, and two tiles in one cell. Each needs a model of the pieces first, not one board.

A rail falling into a catch. s59-t16 read some saved rails as running down into a catch's way out. That read was not kept, but it probably gave two pieces of one kind in one cell the same height, even when one sat on a level above the other. Read piece by piece, 409 saved rail ends meet a catch. 328 fall away from it, 76 are flat, and 5 fall into it. All 5 are in tracks with towers. None uses only your piece types, and no search course has one. A board would also have to guess where the marble leaves the catch. So this waits for a tower model. `uv run python -m scripts.plan_unknowns --catch-rails` prints these counts.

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
