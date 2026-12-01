"""Five courses that stress the trail reader: a miss, a long route, two pads on a board (s54-t6).

    uv run python -m scripts.probe_trail_cases             # build and write, no upload
    uv run python -m scripts.probe_trail_cases --upload    # also upload each case

The trail reader (`traxgen.trail`, D117) decides a finish by where each trail
ends. Every case is on the standard square, every tile buildable and clear of
the toolbar, so the reader accepts it:

- `miss`: the route `generate --search` hands out first at three pieces, with
  only its GOAL_RAIL turned so the checker calls it INVALID (`MISS_TURN`).
- `long`: the first course `generate_routes` hands out at five pieces.
- `two_far`: two VALID one-pad routes, pads at least FAR_PADS apart.
- `two_near`: two VALID one-pad routes, pads exactly NEAR_PADS apart, leaving
  in directions at least two sides apart.
- `one_misses`: `two_far` with its first route's goal turned as in `miss`.

Added in s55-t2, after the trail reader learned which way a goal rail catches:

- `miss_turn2` .. `miss_turn5`: `miss` with the goal turned 2 to 5 steps instead.
- `near_one_misses`: `two_near` with its first route's goal turned as in `miss`.
- `base`: `miss`'s route as the search hands it out, goal untouched.

    uv run python -m scripts.probe_trail_cases --judge     # judge each case's newest saved run

`--upload` keeps the code of any case whose bytes match the manifest already on
disk, so re-running it uploads only new or changed cases. `--judge` reads
`screenshots/finish_frames/<code>/`, newest run folder, and prints each case's
declared outcome beside the trail's verdict and the burst's.

Two routes on one board never touch: no cell of one is beside a cell of the
other. The checker refuses a course with two launch pads (UNMEASURED), so each
route's own verdict is its course run alone.

Colby's starter set holds one STARTER and one GOAL_RAIL, so the two-pad cases
are held to `TWO_PAD_SET`, the same set with a second of each. These boards are
for the app, never the table.

Output: screenshots/trail_cases/<case>.course and cases.json.

Path: traxgen/scripts/probe_trail_cases.py
"""

from __future__ import annotations

import argparse
import hashlib
import json
from collections.abc import Callable, Sequence
from dataclasses import dataclass, replace
from functools import cache
from pathlib import Path
from types import MappingProxyType

from traxgen.android import DEFAULT_SCREENSHOT_DIR
from traxgen.domain import Course
from traxgen.graph import goal_rotation_for, placed_tiles
from traxgen.hex import HexVector
from traxgen.inventory import PRO_VERTICAL_STARTER_SET, Inventory
from traxgen.layout import WorldTile, build_course, world_placements
from traxgen.plates import STANDARD_SQUARE
from traxgen.ring_board import hex_distance
from traxgen.route_search import Route, generate_routes, order_key, search
from traxgen.serializer import serialize_course
from traxgen.track_graph import TrackStatus, check_course
from traxgen.types import TileKind
from traxgen.validator import Severity, validate

OUT_DIR = Path(DEFAULT_SCREENSHOT_DIR) / "trail_cases"
PLATES = tuple(HexVector(y=y, x=x) for y, x in STANDARD_SQUARE)

# `miss`'s route is `generate --search`'s default; `long`'s is five pieces.
SHORT_MIDDLE = 3
LONG_MIDDLE = 5
FAR_PADS = 4
NEAR_PADS = 2

# The goal is turned one step past the rotation that catches the marble. On
# PROBOOK12 (s41-t5), whose goal rail catches at rotation 1, rotations 0 and 2
# sent the trail past the rail onto the plate (`I4BA3N5V6Y`, `8I8EVU4NCU`),
# while rotation 4, three steps round, stopped the marble at the rail's near
# end (`W8IEN7MG92`), close enough to read as in the goal. The checker cannot
# tell these apart: any rotation but the catching one has no way in.
MISS_TURN = 1

TWO_PAD_SET: Inventory = replace(
    PRO_VERTICAL_STARTER_SET,
    name=f"{PRO_VERTICAL_STARTER_SET.name} + 1 STARTER + 1 GOAL_RAIL",
    tiles=MappingProxyType(
        {
            **PRO_VERTICAL_STARTER_SET.tiles,
            TileKind.STARTER: PRO_VERTICAL_STARTER_SET.tile_count(TileKind.STARTER) + 1,
            TileKind.GOAL_RAIL: PRO_VERTICAL_STARTER_SET.tile_count(TileKind.GOAL_RAIL) + 1,
        }
    ),
)

Tiles = tuple[WorldTile, ...]


@dataclass(frozen=True)
class Case:
    """One course, and the routes it is made of (each pad to its goal)."""

    name: str
    routes: tuple[Tiles, ...]
    course: Course

    @property
    def inventory(self) -> Inventory:
        return PRO_VERTICAL_STARTER_SET if len(self.routes) == 1 else TWO_PAD_SET

    @property
    def pads(self) -> list[HexVector]:
        return [c for route in self.routes for k, c, _ in route if k is TileKind.STARTER]

    @property
    def goals(self) -> list[HexVector]:
        return [c for route in self.routes for k, c, _ in route if k is TileKind.GOAL_RAIL]


def course_from(tiles: Sequence[WorldTile], title: str) -> Course:
    return build_course(
        plate_world_positions=PLATES, tiles=world_placements(PLATES, tiles), title=title
    )


def solo_status(route: Tiles) -> TrackStatus:
    """The checker's verdict on `route` alone on the standard square."""
    return check_course(course_from(route, "traxgen-trail-solo")).status


def has_error(course: Course, inventory: Inventory) -> bool:
    return any(v.severity is Severity.ERROR for v in validate(course, inventory))


def turned_goal(route: Tiles, turn: int = MISS_TURN) -> Tiles:
    """`route` with its GOAL_RAIL turned `turn` steps past the rotation that catches."""
    *rest, (kind, cell, _rotation) = route
    pad_side = next(d for d in range(6) if rest[-1][1].neighbor(d) == cell)
    return (*rest, (kind, cell, (goal_rotation_for(pad_side) + turn) % 6))


def leaving_side(route: Tiles) -> int:
    """The side the marble leaves its launch pad by."""
    pad, first = route[0][1], route[1][1]
    return next(d for d in range(6) if pad.neighbor(d) == first)


def apart(a: Tiles, b: Tiles) -> bool:
    """No cell of `a` is on or beside a cell of `b`."""
    return all(hex_distance(p, q) >= 2 for _, p, _ in a for _, q, _ in b)


def side_gap(a: int, b: int) -> int:
    return min((a - b) % 6, (b - a) % 6)


# The kinds the route search held when these cases were built (s54-t6). The
# search has learned more since (s55-t8); searching with these alone rebuilds
# every case byte for byte, so the uploaded codes still name these courses.
CASE_KINDS = frozenset({TileKind.STARTER, TileKind.CURVE, TileKind.CROSS, TileKind.GOAL_RAIL})
SEARCH_SET: Inventory = replace(
    PRO_VERTICAL_STARTER_SET,
    tiles=MappingProxyType(
        {k: n for k, n in PRO_VERTICAL_STARTER_SET.tiles.items() if k in CASE_KINDS}
    ),
)


@cache
def short_routes() -> tuple[Route, ...]:
    """Every VALID route up to SHORT_MIDDLE pieces, by `order_key` -- `generate_routes`' order."""
    found = search(SEARCH_SET, plate_offsets=STANDARD_SQUARE, max_middle=SHORT_MIDDLE)
    return tuple(sorted(found, key=order_key))


@cache
def long_course() -> Course:
    (course,) = generate_routes(
        SEARCH_SET, plate_offsets=STANDARD_SQUARE, max_middle=LONG_MIDDLE
    )
    return course


def first_pair(
    routes: Sequence[Route], fits: Callable[[Tiles, Tiles], bool]
) -> tuple[Tiles, Tiles]:
    """The first (earlier, later) pair in `routes` order, both with a middle piece, that `fits`
    and together pass `validate` against TWO_PAD_SET."""
    pool = [r.tiles for r in routes if r.middle]
    for i, a in enumerate(pool):
        for b in pool[i + 1 :]:
            if not (fits(a, b) and apart(a, b)):
                continue
            if not has_error(course_from(a + b, "pair"), TWO_PAD_SET):
                return a, b
    raise LookupError("no pair of routes fits")


def far(a: Tiles, b: Tiles) -> bool:
    return hex_distance(a[0][1], b[0][1]) >= FAR_PADS


def near(a: Tiles, b: Tiles) -> bool:
    return (
        hex_distance(a[0][1], b[0][1]) == NEAR_PADS
        and side_gap(leaving_side(a), leaving_side(b)) >= 2
    )


def build_cases() -> list[Case]:
    """The cases, in order: s54-t6's five, then s55-t2's."""
    routes = short_routes()
    first = routes[0].tiles
    long_tiles = tuple(
        (t.kind, t.world_pos, t.hex_rotation) for t in placed_tiles(long_course())
    )
    far_a, far_b = first_pair(routes, far)
    near_a, near_b = first_pair(routes, near)
    cases = [
        ("miss", (turned_goal(first),)),
        ("long", (long_tiles,)),
        ("two_far", (far_a, far_b)),
        ("two_near", (near_a, near_b)),
        ("one_misses", (turned_goal(far_a), far_b)),
        *((f"miss_turn{t}", (turned_goal(first, t),)) for t in range(2, 6)),
        ("near_one_misses", (turned_goal(near_a), near_b)),
        ("base", (first,)),
    ]
    out = []
    for name, parts in cases:
        course = (
            long_course()
            if name == "long"
            else course_from([t for p in parts for t in p], f"traxgen-trail-{name}")
        )
        out.append(Case(name, parts, course))
    return out


def _cell(c: HexVector) -> list[int]:
    return [c.y, c.x]


def manifest_row(case: Case, data: bytes) -> dict[str, object]:
    return {
        "name": case.name,
        "file": f"{case.name}.course",
        "sha256": hashlib.sha256(data).hexdigest(),
        "bytes": len(data),
        "inventory": case.inventory.name,
        "tiles": [[k.name, _cell(c), r] for route in case.routes for k, c, r in route],
        "pads": [_cell(c) for c in case.pads],
        "goals": [_cell(c) for c in case.goals],
        "routes": [
            {
                "pad": _cell(route[0][1]),
                "goal": _cell(route[-1][1]),
                "solo_checker": solo_status(route).name,
            }
            for route in case.routes
        ],
        "checker": check_course(case.course).status.name,
    }


# What each case should read, declared before its live run (s54-t6, s55-t2).
# "never finished": not finished or unread both agree; only finished is a mismatch.
DECLARED: dict[str, str] = {
    "miss": "never finished",
    "long": "finished",
    "two_far": "finished",
    "two_near": "any",
    "one_misses": "never finished",
    **{f"miss_turn{t}": "never finished" for t in range(2, 6)},
    "near_one_misses": "never finished",
    "base": "finished",
}


def agrees(declared: str, finished: bool | None) -> bool | None:
    """Whether a trail verdict matches what was declared; None when the trail read nothing
    a declaration could be checked against (finished declared, trail unread)."""
    if declared == "any":
        return True
    if declared == "never finished":
        return finished is not True
    return None if finished is None else finished is (declared == "finished")


def newest_run(folder: Path) -> Path | None:
    """The run folder `probe_finish_frames` wrote last for one code: run_<n> with the
    highest n, else the code's own folder; None when it holds no frames."""
    runs = sorted(
        (p for p in folder.glob("run_*") if (p / "frames.json").exists()),
        key=lambda p: int(p.name.split("_")[1]),
    )
    if runs:
        return runs[-1]
    return folder if (folder / "frames.json").exists() else None


def judge(rows: list[dict[str, object]], frames_root: Path) -> list[str]:
    """One line per case: declared, trail verdict, burst, match."""
    from traxgen.android import judge_finish
    from traxgen.parser import parse_course
    from traxgen.trail import decide_finish, judge_trail, trail_layout

    out = []
    for row in rows:
        name, code = str(row["name"]), row.get("code")
        data = (OUT_DIR / str(row["file"])).read_bytes()
        if hashlib.sha256(data).hexdigest() != row["sha256"]:
            out.append(f"{name}: course file does not match the manifest's sha256")
            continue
        run = newest_run(frames_root / str(code)) if code else None
        if run is None:
            out.append(f"{name} {code}: no saved run")
            continue
        meta = json.loads((run / "frames.json").read_text())
        n = int(meta["frames"])
        if n == 0:
            out.append(f"{name} {code}: run {run.name} saved no frames after play")
            continue
        before = (run / "before.png").read_bytes()
        shots = [(run / f"after_{i:02d}.png").read_bytes() for i in range(n)]
        trail = judge_trail(before, shots[-1], trail_layout(parse_course(data)))
        burst = judge_finish(before, shots)
        status, source = decide_finish(trail, burst)
        declared = DECLARED.get(name, "any")
        match = agrees(declared, trail.finished)
        ends = ", ".join(
            f"{e.pad} {'no trail' if e.end is None else f'{e.distance_px}px h{e.heading}'}"
            for e in trail.ends
        )
        word = {True: "yes", False: "NO", None: "unchecked"}[match]
        out.append(
            f"{name} {code} [{run.name}]: declared {declared}; trail {trail.finished} "
            f"({trail.reason}); burst {burst.status.value} {burst.peak_sparkles} sparkles; "
            f"verdict {status.value} ({source}); ends {ends}; match {word}"
        )
    return out


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--upload", action="store_true", help="upload new or changed cases")
    parser.add_argument("--judge", action="store_true", help="judge each case's newest run")
    args = parser.parse_args(argv)

    manifest = OUT_DIR / "cases.json"
    if args.judge:
        rows_on_disk = json.loads(manifest.read_text())
        for line in judge(rows_on_disk, Path(DEFAULT_SCREENSHOT_DIR) / "finish_frames"):
            print(line)
        return 0

    known = {
        r["sha256"]: r["code"]
        for r in (json.loads(manifest.read_text()) if manifest.exists() else [])
        if r.get("code")
    }
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    rows = []
    for case in build_cases():
        data = serialize_course(case.course)
        row = manifest_row(case, data)
        if row["sha256"] in known:
            row["code"] = known[row["sha256"]]
        elif args.upload:
            from traxgen.uploader import upload_course_with_retry

            row["code"], _attempts = upload_course_with_retry(data)
        (OUT_DIR / str(row["file"])).write_bytes(data)
        rows.append(row)
        solo = "/".join(r["solo_checker"] for r in row["routes"])  # type: ignore[index]
        print(
            f"{case.name}: pads {row['pads']} goals {row['goals']} solo {solo} "
            f"combined {row['checker']} sha256 {str(row['sha256'])[:12]} {row.get('code', '')}"
        )
    manifest.write_text(json.dumps(rows, indent=2) + "\n")
    print(f"manifest: {manifest}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
