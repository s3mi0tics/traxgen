# traxgen

Procedural generator for [GraviTrax](https://www.ravensburger.us/products/gravitrax) marble run courses.

> **Not affiliated with Ravensburger.** "GraviTrax" is a Ravensburger trademark.
> This project generates binary `.course` files compatible with the official GraviTrax app using the format reverse-engineered by [lfrancke/murmelbahn](https://github.com/lfrancke/murmelbahn).

## Status

**The user story runs end to end.** Name the pieces you want to build with;
traxgen searches for courses whose marble path its graph checker can follow
from launch pad to goal, uploads them, plays each one in the official app
through an Android emulator, reads where the marble's trail ends, and hands
out only the share codes whose marble finished:

```bash
uv run python -m scripts.deliver --count 3 --candidates 6 \
    --pieces STARTER=1,GOAL_BASIN=1,CURVE=6,SWITCH_LEFT=2 --rails --max-rails 2
```

What the generator and checker know, each measured live in the app rather
than assumed (`allostatik/knowledge/task_reports/`):

- **Flat pieces:** launch pad, curve, X-intersection, both switches (one
  marble), the THREEWAY junction, goal rail and goal basin.
- **Height:** tiles on stackers, and STRAIGHT rails that carry a marble down
  or flat within 5, 7 or 8 small stackers for their three lengths. Past
  that the app does not draw the rail; a rail into a goal rail is not drawn
  either.
- **The finish:** read from the marble's trail on screen, which knows which
  way a goal rail catches and finds launch pads on towers; the app's finish
  burst is a second opinion.

Not yet: the spiral, drop, catch, funnel and cannon; rails between raised
levels other than a launch pad or curve; more than the standard four-plate
square. Phase 1 (one command, one valid course) closed on 2026-09-07. Current
state lives in [`allostatik/plan.md`](allostatik/plan.md);
[`docs/PLAN.md`](docs/PLAN.md) is the archived pre-August roadmap, including
race mode and perpetual mode (Phase 3).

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

# Play a share code in the Android emulator (AVD `traxgen_m6c`, cold boot,
# app to its main menu, render, play, read the finish, shut down).
uv run python -m scripts.render_course <CODE> --fresh --detect-finish --course search-1.course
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
└── docs/
    ├── PLAN.md           # roadmap + design decisions
    └── refs/             # reference material (rail specs, set contents, etc.)
```

## License

[Apache-2.0](LICENSE)

## Acknowledgements

- [lfrancke/murmelbahn](https://github.com/lfrancke/murmelbahn) (Apache-2.0) for reverse-engineering the course binary format.
- [GraviSheet](https://docs.google.com/spreadsheets/d/1T-hLIBz05q4QMlt7xQ63Y1SrnG_3HYWchF_nLXvYkJg/template/preview) by Chris Fuchser for comprehensive set inventories.
- [Red Blob Games](https://www.redblobgames.com/grids/hexagons/) for the canonical hex coordinate reference.
