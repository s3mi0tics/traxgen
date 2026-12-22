# traxgen

Procedural generator for [GraviTrax](https://www.ravensburger.us/products/gravitrax) marble run courses.

> **Not affiliated with Ravensburger.** "GraviTrax" is a Ravensburger trademark.
> This project generates binary `.course` files compatible with the official GraviTrax app using the format reverse-engineered by [lfrancke/murmelbahn](https://github.com/lfrancke/murmelbahn).

## Status

traxgen runs its user story end to end. You name the pieces you want to build
with, and it hands back share codes for courses that use only those pieces.
You type a code into the official GraviTrax app, and the course loads there
for you to build on your table.

Decision ids such as D134 are listed in
[`allostatik/decisions-and-observations-index.md`](allostatik/decisions-and-observations-index.md),
which points at each row of `allostatik/decisions.md`. Task ids such as
s58-t19 name reports in
[`allostatik/knowledge/task_reports/`](allostatik/knowledge/task_reports/).

### `deliver` hands out labelled share codes

`scripts.deliver` runs one round. It searches for courses that the graph
checker (`traxgen.track_graph.check_course`) can follow from the launch pad to
a goal. It uploads each course and plays it in the app on an Android emulator.
Then it reads where the marble's trail ends on screen and gives the course one
of these labels (D134):

- **Verified.** The trail is seen to end in the goal, and the graph checker
  passes the course. The camera and the rules must agree (s59-t53).
- **Unverified valid.** The graph checker passes the course, and the app's
  play button is active. The camera cannot see the ending. Either the goal is
  drawn under another piece, or the trail reader cannot follow the trail.
- **Rejected.** Any other course that played, including a marble seen to
  miss, a finish seen on a course the graph checker does not pass, and a run
  that had not ended by its last frame. A pale play button is rejected too:
  the app refuses the layout.
- **Not played.** The course never loaded, no frame came after play, or play
  never started although the play button was not pale. Nothing was seen to
  fail, so the course is not judged (s59-t26, s59-t34).

The play button checks only that every piece is placed legally. It does not
show that the marble finishes, so traxgen never counts it as a finish.

`deliver` hands out verified codes first, then unverified-valid codes, marked
as such. It never hands out a rejected course or one that was not played. An
unverified-valid code rests on the graph checker's rules alone. A wrong rule
could let a miss through under that label.

Each emulator boot starts with a grader check. A control course must render to
a known image, and a planted miss must be rejected. If either check fails,
`deliver` hands out nothing. Loading a course by share link now waits for the
app's load dialog and for the course to hold still, where it used to sleep a
fixed time. With that change, the control loaded on the first try and
rendered byte-identical to its reference (s58-t28).

### `night` runs rounds with nobody watching

`scripts.night` runs `deliver` rounds back to back until a set time. It stops
early on any of the stop rules in D132, and on battery power (s59-t50):

- the 750-upload cap for a night
- three dead boots in a row that a swap wait does not clear (below)
- a failed grader check
- a planted check that does not run in two boots, with no played round between (below)
- a round that misses its declared outcome twice in a row
- battery power before a boot (exit 8, below)

A dead boot is an emulator boot that could not play its courses. After three
in a row, the night waits on the Mac's swap (s59-t1). It reads swap at once
and then every 5 minutes, for up to an hour. Swap at 10 GB or less resumes the
night. Swap still over 10 GB, or unreadable, at the hour stops it. If three
more dead boots come before any round plays, the night stops with no second
wait, because the first wait did not cure them (s59-t11). A plan that ends on
three dead boots stops too, with no wait. Swap is read and recorded before
every boot, but it no longer stops one.

The night reads the Mac's power source (`pmset -g batt`) before every boot, a
resumed night's first boot included. On battery power it stops before the
boot, with exit 8. On 2026-12-18 a night ran the battery down to 1% and the
Mac hibernated for 82 minutes, which `caffeinate -di` does not prevent
(s59-t50). A reading that cannot be made stops nothing. The night records it
as `unreadable` and prints a line saying that battery power cannot stop that
boot (s59-t61).

Each dead boot records its cause, read from the boot's first failed attempt by
`scripts.boot_cause` (s59-t33). The causes are the census in
`allostatik/knowledge/docs/s59-dead-boot-causes.md`, such as the app closing
itself after a relaunch or the phone not answering adb, plus `unknown`. One
case is not a dead boot: the control played and passed, a planted check did not
run because of something about that one course, and a candidate played after
it. The check either would not load (a refused screen, a loading screen, a
course that never settled), or it loaded and play never started or never ended.
That round hands nothing out and is recorded as `check not loaded`. It does not
count toward the three dead boots, and it does not reset them either: only a
round that played does (s59-t37). Two such rounds with no played round between
stop the night, naming the code and the screen, even with dead boots between
them.

It rewrites `screenshots/night/<stamp>/night.json` after every round.
`scripts.night_report` turns that record into a one-screen morning summary.

### The first night handed out 20 verified codes

Two live rounds on 2026-12-07 handed out 20 codes, all verified (s58-t1,
s58-t19). A check by eye found all 20 marbles in their goal (s58-t23). In 3 of
the 20, the goal sits under a level. There the app draws the hidden marble as
a see-through ball, and the ball was seen to stop where the goal rail lies.

After those rounds, `scripts.night_coverage` printed `coverage: MET`
(s58-t19). So the handed-out courses held all 95 placements that the search
can make within its default limits. A placement is one fact about one piece
kind in a course: its rotation, whether a rail meets it, or whether it stands
raised. The night runner then stopped itself before its next boot, on the
5 GB swap stop it had then (s58-t19).

### What the graph checker knows

Each item below was measured live in the app before traxgen relied on it.

- **Flat pieces.** The checker knows the launch pad, the curve, the
  X-intersection, both switches (for one marble per switch), the three-way
  junction, the goal rail and the goal basin.
- **Height.** Pieces stand on stackers. A straight rail carries a marble down
  or flat within 5, 7 or 8 small stackers, for its three lengths. Past that
  limit the app draws no rail. The cannon sends the marble up a rail.
- **Levels.** On a transparent level, a drop, a spiral or a funnel drops the
  marble into a catch below.
- **The finish.** The trail reader knows which way a goal rail catches, and it
  finds launch pads on towers. The app's finish burst is recorded beside each
  label and never decides it.

### Not yet

traxgen does not yet handle these:

- the set's Bernoulli rails
- a switch that two marbles can reach (the checker answers `UNMEASURED`)
- a search on boards other than the standard square of four plates
- race mode and perpetual mode, which are Phase 3

Perpetual mode is parked (D133). One generated loop did cycle in the app for
70 s (s55-t57).

Phase 1 (one command that writes one course the app loads) closed on
2026-09-07. Current state lives in [`allostatik/plan.md`](allostatik/plan.md).
[`docs/PLAN.md`](docs/PLAN.md) is the archived pre-August roadmap.

## Quick start

Requires Python 3.12+ and [uv](https://github.com/astral-sh/uv).

```bash
git clone https://github.com/s3mi0tics/traxgen.git
cd traxgen
uv sync

# Phase 1's course: one launch pad beside one goal (single plate).
uv run python -m traxgen generate --set vertical-starter --out minimal.course

# Courses the graph checker can follow, on the four-plate square: from a
# palette of pieces, with raised launch pads and rails.
uv run python -m traxgen generate --set vertical-starter --board standard-square \
    --search --count 3 --max-pieces 2 --pieces STARTER=1,GOAL_RAIL=1,CURVE=4,CROSS=1 \
    --rails --out search.course

# Upload a .course binary and print the assigned share code.
uv run python -m scripts.upload_course search-1.course

# The commands below play courses. They need the Android emulator (AVD
# `traxgen_m6c`) with GraviTrax app 2.8 installed.

# Play a share code (cold boot, app to its main menu, render, play, read the
# finish, shut down).
uv run python -m scripts.render_course <CODE> --fresh --detect-finish --course search-1.course

# One round: a palette in, labelled share codes out. The codes print last,
# verified first. An unverified-valid code is followed by "unverified valid".
uv run python -m scripts.deliver --count 3 --candidates 6 \
    --pieces STARTER=1,GOAL_BASIN=1,CURVE=6,SWITCH_LEFT=2 --rails --max-rails 2

# A night of rounds until HH:MM. Add --dry-run first to print the schedule.
# A plan is a JSON list of rounds (format in scripts/night.py). Without
# --plan, a built-in rotation runs. caffeinate keeps the display awake,
# because a locked screen slows the emulator.
caffeinate -di uv run python -m scripts.night --plan FILE --repeat --until HH:MM

# The morning summary: rounds, codes by label, coverage, uploads, stop reason.
uv run python -m scripts.night_report screenshots/night/<stamp>
```

## Development

```bash
uv sync                           # install deps + dev deps
uv run pytest                     # run tests (skips network tests by default)
uv run pytest -m network          # run only tests that hit external APIs
uv run pytest -m ""               # run everything
uv run ruff check .               # lint
uv run mypy traxgen               # type-check
```

## Project layout

```
traxgen/
├── traxgen/              # main package
├── tests/                # pytest suite
├── scripts/              # one-off utilities (fixture fetchers, probes, etc.)
├── allostatik/           # current plan, decisions, task reports
└── docs/
    ├── PLAN.md           # archived pre-August roadmap
    └── refs/             # reference material (rail specs, set contents, etc.)
```

## License

[Apache-2.0](LICENSE)

## Acknowledgements

- [lfrancke/murmelbahn](https://github.com/lfrancke/murmelbahn) (Apache-2.0) for reverse-engineering the course binary format.
- [GraviSheet](https://docs.google.com/spreadsheets/d/1T-hLIBz05q4QMlt7xQ63Y1SrnG_3HYWchF_nLXvYkJg/template/preview) by Chris Fuchser for comprehensive set inventories.
- [Red Blob Games](https://www.redblobgames.com/grids/hexagons/) for the canonical hex coordinate reference.
