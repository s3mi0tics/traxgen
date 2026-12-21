"""The search courses where two of the pad's marbles reach one switch: what they are, the
boards that play them, and a judge that reads where each marble ends (s59-t59).

    uv run python -m scripts.probe_second_marble                    # build and check the boards
    uv run python -m scripts.probe_second_marble --census --save ROWS.json   # count, ~20 min
    uv run python -m scripts.probe_second_marble --census --rows ROWS.json   # count again, 1 s
    uv run python -m scripts.probe_second_marble --predict DIR      # ask the archived search
    uv run python -m scripts.probe_second_marble --choose --rows ROWS.json --predict DIR
    uv run python -m scripts.probe_second_marble --upload           # upload boards with no code
    uv run python -m scripts.probe_second_marble --judge held       # read a round's played runs

`track_graph.check_course` reads a course UNMEASURED where two of the launch pad's marbles
reach one switch: which arrives first decides its lever (s48-t4, D104). `--census` walks
every search course at deliver's widest depth (3 middle pieces, one rail, levels, the
standard square), checks each one that holds a switch, and groups the refused ones by
shape: the side of the switch each marble comes in by, how far each travels, the switch
and the goal. On 2026-12-19 that was 750 of 4,654,469, all one layout in two halves.

The pad stands beside the switch. One marble steps straight into it (1 cell). The other
is the route's: a CURVE, a flat rail over 2 cells, a CURVE, then the switch (4 cells).

- *held* (372): the near marble comes in by the branch the lever closes, the far one by
  the open branch, and the goal is behind the stem.
- *backward* (378): the near marble comes in by the open branch and leaves by the stem,
  back up the route. The far marble comes in by the stem; its goal is behind the other
  branch.

The predictions are not this checker's. They are the state search's, `traxgen/switch_state.py`
at the tag `archive/s59-t17` (s58-t48, s59-t17), which walks both marbles through every
order they can reach the lever in. It is not on main, so `--predict DIR` runs it in a
process of its own, with DIR (that tag's `traxgen/` unpacked: `git archive archive/s59-t17
traxgen | tar -x -C DIR`) first on its path; main's package is never touched. Each board
pins what it said, and `--predict` compares the pins with a fresh answer.

`--judge` reads a played run by trail colour. The app draws each marble's trail in its own
colour (red, blue, green; `OGIVHBFRK7`, `8WL7RXS9H4`), so a pad's two marbles are told apart
where their trails share a track. A marble is in the goal when an end of its trail is
(`trail.IN_GOAL_PX`). A launch pad's top hides the first cell of a trail, so a marble held in
the switch beside the pad draws almost none: it reads as outside, no trail seen. Which
marble reached the switch first is in the frames, not in this reading.

Manifest: screenshots/ring_board/second_marble.json (the codes `--upload` got).

Path: traxgen/scripts/probe_second_marble.py
"""

from __future__ import annotations

import argparse
import colorsys
import hashlib
import itertools
import json
import math
import subprocess
import sys
from collections import Counter, deque
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from PIL import Image, ImageFilter

from scripts.plan_unknowns import FRAMES_ROOT, PALE, REFUSED, errors, runs_of
from scripts.ring_board import OUT_DIR
from traxgen.android import placement_of
from traxgen.boards import STANDARD_SQUARE
from traxgen.domain import Course
from traxgen.graph import PlacedTile, course_plate_positions, placed_tiles
from traxgen.hex import HexVector
from traxgen.inventory import PRO_VERTICAL_STARTER_SET
from traxgen.ring_board import hex_distance
from traxgen.route_search import Route, _candidates, _plates, course_of
from traxgen.serializer import serialize_course
from traxgen.track_graph import (
    PIECE_RULES,
    SECOND_MARBLE,
    SWITCH_KINDS,
    SWITCH_LEFT_TRACKS,
    SWITCH_RIGHT_TRACKS,
    Board,
    TrackStatus,
    check_course,
)
from traxgen.trail import (
    GAP_PX,
    IN_GOAL_PX,
    STRETCH_PX,
    TrailUnreadableError,
    layout_and_hidden,
    screen_point,
    trail_mask,
)
from traxgen.types import TileKind

Cell = tuple[int, int]
Pixel = tuple[int, int]
Point = tuple[float, float]
Row = dict[str, Any]  # a route, or a walk of them, as JSON holds it

MANIFEST = OUT_DIR / "second_marble.json"
ARCHIVE = "archive/s59-t17"

# ---------------------------------------------------------------- what the courses are

# A switch's side 2 is where its branches 0 and 4 meet (`track_graph`, s48-t3).
STEM_SIDE = 2
OPEN, CLOSED, STEM, SHUT = "open branch", "closed branch", "stem", "no way in"
HELD, BACKWARD, OTHER = "held", "backward", "other"


@dataclass(frozen=True)
class Reach:
    """How one of the pad's marbles gets to a switch: the pad's side it leaves by, the cells
    it travels (a rail counts its length), what it passes, and the side it comes in by."""

    port: int
    cells: int
    via: tuple[str, ...]
    switch: Cell
    side: str


@dataclass(frozen=True, order=True)
class Shape:
    """What tells one such course from another: the side the nearer and the farther marble
    come in by, the switch, the goal, how far each travels, and the pad's two sides."""

    near: str
    far: str
    switch: str
    goal: str
    cells: tuple[int, int]
    far_via: tuple[str, ...]
    ports: tuple[int, int]

    @property
    def half(self) -> str:
        if (self.near, self.far) == (CLOSED, OPEN):
            return HELD
        return BACKWARD if (self.near, self.far) == (OPEN, STEM) else OTHER

    @property
    def name(self) -> str:
        return (f"{self.half}_{self.switch.removeprefix('SWITCH_').lower()}_"
                f"{self.goal.removeprefix('GOAL_').lower()}_{self.ports[0]}{self.ports[1]}")


def _cell(v: HexVector) -> Cell:
    return (v.y, v.x)


def side_name(switch: PlacedTile, entered: int) -> str:
    """The switch's side a marble entering by world side `entered` comes in by, as the lever
    stands when the course starts (D103)."""
    tracks = SWITCH_LEFT_TRACKS if switch.kind is TileKind.SWITCH_LEFT else SWITCH_RIGHT_TRACKS
    own = (entered - switch.hex_rotation) % 6
    if own not in tracks:
        return SHUT
    if own == STEM_SIDE:
        return STEM
    return CLOSED if tracks[own] is None else OPEN


def reaches(route: Route, course: Course) -> tuple[Reach, ...]:
    """Each of the pad's marbles that gets to a switch, walked alone with the piece rules.

    Flat routes only (no level, every piece at one height): the search's second-marble
    courses are all flat, and a route that is not reads as no reach, which `--census`
    counts apart rather than guessing.
    """
    if route.level is not None or len(set(route.heights)) != 1:
        return ()
    by_cell = {_cell(t.world_pos): t for t in placed_tiles(course)}
    board = Board(frozenset(course_plate_positions(course)))
    rails: dict[tuple[Cell, int], tuple[Cell, int, int]] = {}
    for index, direction, _drop in route.rails:
        a, b = route.tiles[index][1], route.tiles[index + 1][1]
        length = hex_distance(a, b)
        rails[(_cell(a), direction)] = (_cell(b), (direction + 3) % 6, length)
        rails[(_cell(b), (direction + 3) % 6)] = (_cell(a), direction, length)
    pad = by_cell[_cell(route.tiles[0][1])]
    out = []
    for port in sorted(PIECE_RULES[pad.kind](pad, None, board).exits):
        tile, side, cells, via = pad, port, 0, []
        for _ in range(2 * len(route.tiles)):
            here = _cell(tile.world_pos)
            far, entered, length = rails.get(
                (here, side), (_cell(tile.world_pos.neighbor(side)), (side + 3) % 6, 1)
            )
            behind = by_cell.get(far)
            if behind is None:
                break
            cells += length
            if length > 1:
                via.append(f"rail {length}")
            if behind.kind in SWITCH_KINDS:
                out.append(Reach(port, cells, tuple(via), far, side_name(behind, entered)))
                break
            through = PIECE_RULES[behind.kind](behind, entered, board)
            if not through.accepts or through.caught or len(through.exits) != 1:
                break
            via.append(behind.kind.name)
            tile, (side,) = behind, through.exits
    return tuple(out)


def shape_of(route: Route, course: Course) -> Shape | None:
    """The route's shape, where exactly two of the pad's marbles reach one switch."""
    found = reaches(route, course)
    for switch in sorted({r.switch for r in found}):
        pair = sorted((r for r in found if r.switch == switch), key=lambda r: (r.cells, r.port))
        if len(pair) == 2:
            near, far = pair
            kind = next(k for k, c, _ in route.tiles if _cell(c) == switch)
            return Shape(near.side, far.side, kind.name, route.tiles[-1][0].name,
                         (near.cells, far.cells), far.via, (near.port, far.port))
    return None


def route_row(ordinal: int, route: Route, reason: str) -> Row:
    return {
        "ordinal": ordinal,
        "tiles": [[k.name, c.y, c.x, r] for k, c, r in route.tiles],
        "rails": [list(r) for r in route.rails],
        "level": None if route.level is None else [route.level.y, route.level.x],
        "level_tiles": list(route.level_tiles),
        "reason": reason,
    }


def route_of(row: Mapping[str, Any]) -> Route:
    level = row.get("level")
    return Route(
        tiles=tuple((TileKind[k], HexVector(y=y, x=x), r) for k, y, x, r in row["tiles"]),
        rails=tuple((i, d, drop) for i, d, drop in row["rails"]),
        level=None if level is None else HexVector(y=level[0], x=level[1]),
        level_tiles=tuple(row.get("level_tiles", (0, 1))),
    )


def build(route: Route) -> Course:
    return course_of(route, plate_offsets=STANDARD_SQUARE)


def walk_search() -> Row:
    """Every search course at deliver's widest depth (`plan_unknowns.deliver_candidates`),
    each one holding a switch checked, and every UNMEASURED one kept. A course with no
    switch cannot be refused for a second marble at one, so it is counted and not checked."""
    rows: list[Row] = []
    status: Counter[str] = Counter()
    total = 0
    for route in _candidates(PRO_VERTICAL_STARTER_SET, _plates(STANDARD_SQUARE), 3, True, 1, 0,
                             True):
        total += 1
        if not any(kind in SWITCH_KINDS for kind, _, _ in route.tiles):
            status["no switch, unchecked"] += 1
            continue
        verdict = check_course(build(route))
        status[verdict.status.name] += 1
        if verdict.status is TrackStatus.UNMEASURED:
            rows.append(route_row(total, route, verdict.reason))
    return {"total": total, "status": dict(status), "unmeasured": rows}


def census(walk: Mapping[str, Any], root: Path | None = None) -> list[str]:
    """The walk's counts: the refused courses by shape; with `root`, also what the archived
    state search there says of each half."""
    rows = walk["unmeasured"]
    second = [r for r in rows if str(r["reason"]).startswith(SECOND_MARBLE)]
    shapes: Counter[Shape | None] = Counter()
    each = []
    for row in second:
        route = route_of(row)
        each.append(shape_of(route, build(route)))
        shapes[each[-1]] += 1
    read = {s: n for s, n in shapes.items() if s is not None}
    out = [
        f"{walk['total']:,} search courses; statuses {walk['status']}",
        f"of the courses holding a switch, {len(rows)} UNMEASURED, {len(second)} of them "
        f"for a second marble at a switch; "
        f"{sum(read.values())} read as two marbles at one switch, in {len(read)} shapes"
        + (f"; {shapes[None]} NOT READ by this script's walk" if shapes[None] else ""),
    ]
    for label, key in (
        ("by half", lambda s: s.half),
        ("by the sides the near and the far marble come in by", lambda s: f"{s.near} / {s.far}"),
        ("by cells to the switch (near, far)", lambda s: s.cells),
        ("by what the far marble passes", lambda s: ", ".join(s.far_via)),
        ("by half, switch and goal", lambda s: f"{s.half}, {s.switch}, {s.goal}"),
        ("by half and the pad's sides (near, far)", lambda s: f"{s.half}, {s.ports}"),
    ):
        tally: Counter[object] = Counter()
        for shape, n in read.items():
            tally[key(shape)] += n
        out.append(f"{label}:")
        out += [f"  {n:4d}  {k}" for k, n in sorted(tally.items(), key=lambda kv: str(kv[0]))]
    if root is not None:
        said_of: Counter[str] = Counter()
        for shape, answer in zip(each, state_search(second, root), strict=True):
            if shape is None:
                said_of[f"not read: {answer.verdict}"] += 1
                continue
            said_of[f"{shape.half}: {in_words(answer, shape.ports)}"] += 1
        out.append(f"the state search under {root}, by half:")
        out += [f"  {n:4d}  {k}" for k, n in sorted(said_of.items())]
    return out


# ---------------------------------------------------------------- the state search's answer

GOAL, HOLD, LOST, UNKNOWN = "goal", "held", "lost", "unmeasured"


@dataclass(frozen=True)
class End:
    """Where the state search leaves one marble: in the goal, held by the lever, lost at a
    dead end, or at a step it calls unmeasured; and the cell."""

    port: int
    where: str
    cell: Cell | None


@dataclass(frozen=True)
class Order:
    """One order the marbles can reach the lever in: the pad's side of the marble that is
    first (None where the search's passes do not name one), and every marble's end."""

    first: int | None
    ends: tuple[End, ...]


@dataclass(frozen=True)
class Prediction:
    """The state search's verdict for a course, and its orders."""

    verdict: str
    orders: tuple[Order, ...]


# Run by `state_search` in a process whose path starts with the archived package, so it
# imports that `traxgen`, never main's. It uses the archived module's public names only.
_CHILD = """
import json, sys
sys.path.insert(0, sys.argv[1])
import traxgen
assert traxgen.__file__.startswith(sys.argv[1]), traxgen.__file__
from traxgen import switch_state
from traxgen.boards import STANDARD_SQUARE
from traxgen.hex import HexVector
from traxgen.route_search import Route, course_of
from traxgen.track_graph import TrackVerdict
from traxgen.types import TileKind

def end(v):
    return {"status": v.status.name, "reason": v.reason,
            "cell": None if v.at is None else [v.at.cell.y, v.at.cell.x]}

out = []
for row in json.load(sys.stdin):
    route = Route(tiles=tuple((TileKind[k], HexVector(y=y, x=x), r) for k, y, x, r in row["tiles"]),
                  rails=tuple(tuple(r) for r in row["rails"]))
    found = switch_state.search(course_of(route, plate_offsets=STANDARD_SQUARE))
    if isinstance(found, TrackVerdict):
        out.append({"verdict": end(found), "outcomes": []})
        continue
    out.append({"verdict": end(switch_state.verdict_of(found)), "outcomes": [
        [{"port": run.port, "end": end(run.end),
          "passes": [[list(p.switch), p.lever.name, p.left] for p in run.passes]}
         for run in outcome]
        for outcome in sorted(found, key=repr)]})
json.dump(out, sys.stdout)
"""


def _order(outcome: Sequence[Mapping[str, Any]], built: Mapping[Cell, str]) -> Order:
    """One of the search's outcomes as an Order. The first marble is the one whose first pass
    met the lever as the switch was built: every pass flips it, and a held marble stops it."""
    firsts = []
    ends = []
    for run in outcome:
        passes, end, port = run["passes"], run["end"], int(run["port"])
        if passes and passes[0][1] == built[tuple(passes[0][0])]:
            firsts.append(port)
        held = bool(passes) and passes[-1][2] is None
        where = {"VALID": GOAL, "UNMEASURED": UNKNOWN}.get(end["status"], HOLD if held else LOST)
        ends.append(End(port, where, None if end["cell"] is None else tuple(end["cell"])))
    return Order(firsts[0] if len(firsts) == 1 else None, tuple(sorted(ends, key=lambda e: e.port)))


def state_search(rows: Sequence[Mapping[str, Any]], root: Path) -> list[Prediction]:
    """What the archived state search under `root` says of each row's course."""
    root = root.resolve()
    if not (root / "traxgen" / "switch_state.py").is_file():
        raise SystemExit(f"{root} holds no traxgen/switch_state.py: unpack {ARCHIVE} there")
    done = subprocess.run(
        [sys.executable, "-c", _CHILD, str(root)],
        input=json.dumps([{"tiles": r["tiles"], "rails": r["rails"]} for r in rows]),
        capture_output=True, text=True, check=False,
    )
    if done.returncode:
        raise SystemExit(f"the archived state search failed:\n{done.stderr}")
    out = []
    for row, answer in zip(rows, json.loads(done.stdout), strict=True):
        built = {(y, x): kind for kind, y, x, _ in row["tiles"]}
        orders = sorted(
            (_order(o, built) for o in answer["outcomes"]),
            key=lambda o: (o.first is None, o.first or 0, repr(o.ends)),
        )
        out.append(Prediction(answer["verdict"]["status"], tuple(orders)))
    return out


def in_words(predicted: Prediction, ports: tuple[int, int]) -> str:
    """A prediction in words: its verdict, then per order, near marble first before far, each
    marble's end. `ports` are the pad's sides of the near and the far marble."""
    who = dict(zip(ports, ("near", "far"), strict=True))
    parts = []
    for order in sorted(predicted.orders, key=lambda o: who.get(o.first, "z"), reverse=True):
        ends = ", ".join(f"{who[e.port]} {e.where}"
                         for e in sorted(order.ends, key=lambda e: who[e.port], reverse=True))
        first = "order unnamed" if order.first is None else f"{who[order.first]} first"
        parts.append(f"{first}: {ends}")
    return f"{predicted.verdict}; " + " | ".join(parts)


# ---------------------------------------------------------------- the boards


@dataclass(frozen=True)
class Probe:
    """One course to play: its shape, its route, what it builds to, its share code, and what
    the state search said of it before any play."""

    name: str
    tiles: tuple[tuple[str, int, int, int], ...]
    rails: tuple[tuple[int, int, int], ...]
    ports: tuple[int, int]  # the pad's sides of the near and the far marble
    sha256: str
    code: str | None
    predicted: Prediction

    @property
    def round(self) -> str:
        return self.name.split("_")[0]

    @property
    def route(self) -> Route:
        return route_of({"tiles": self.tiles, "rails": self.rails})


def sha256_of(course: Course) -> str:
    return hashlib.sha256(serialize_course(course)).hexdigest()


def readable(course: Course) -> bool:
    """Whether the trail reader can read the course with every goal in view."""
    try:
        return not layout_and_hidden(course)[1]
    except TrailUnreadableError:
        return False


def select(candidates: Iterable[tuple[int, Shape]]) -> list[tuple[int, Shape]]:
    """One course per shape, the first in the search's walk order (its lowest ordinal), in
    shape order. The pick depends on the set of candidates, never on the order given."""
    first: dict[Shape, int] = {}
    for ordinal, shape in candidates:
        first[shape] = min(ordinal, first.get(shape, ordinal))
    return [(first[shape], shape) for shape in sorted(first)]


def choose(walk: Mapping[str, Any], root: Path) -> list[Probe]:
    """The boards, chosen afresh: per shape the first course whose goal the reader sees."""
    rows: dict[int, Row] = {int(r["ordinal"]): r for r in walk["unmeasured"]}
    candidates = []
    for ordinal, row in rows.items():
        route = route_of(row)
        course = build(route)
        shape = shape_of(route, course)
        if shape is not None and readable(course) and not errors(course):
            candidates.append((ordinal, shape))
    picked = select(candidates)
    answers = state_search([rows[o] for o, _ in picked], root)
    uploaded = _manifest()
    out = []
    for (ordinal, shape), predicted in zip(picked, answers, strict=True):
        row = rows[ordinal]
        sha = sha256_of(build(route_of(row)))
        known = uploaded.get(shape.name, {})
        out.append(Probe(
            shape.name, tuple(tuple(t) for t in row["tiles"]),
            tuple(tuple(r) for r in row["rails"]), shape.ports,
            sha, known.get("code") if known.get("sha256") == sha else None, predicted,
        ))
    return out


def source(probes: Sequence[Probe]) -> str:
    """`PROBES` as Python source, to paste below after `--choose`."""
    lines = ["PROBES: tuple[Probe, ...] = ("]
    for p in probes:
        tiles = [repr(tile).replace("'", '"') for tile in p.tiles]
        lines += [
            "    Probe(",
            f'        "{p.name}",',
            f"        ({', '.join(tiles[:3])},",
            f"         {', '.join(tiles[3:])}),",
            f"        {p.rails!r}, {p.ports!r},",
            f'        "{p.sha256}",',
            f"        {p.code!r},".replace("'", '"'),
            f'        Prediction("{p.predicted.verdict}", (',
        ]
        for o in p.predicted.orders:
            ends = ", ".join(f'End({e.port}, "{e.where}", {e.cell!r})' for e in o.ends)
            lines.append(f"            Order({o.first}, ({ends})),")
        lines += ["        )),", "    ),"]
    return "\n".join([*lines, ")"])


# Chosen by `--choose` (s59-t59) from the 750, one per shape, and uploaded 2026-12-20. The
# predictions are the state search's at `archive/s59-t17`, pinned before any play.
PROBES: tuple[Probe, ...] = (
    Probe(
        "held_left_basin_20",
        (("STARTER", -4, 3, 0), ("CURVE", -4, 4, 5), ("CURVE", -6, 4, 1),
         ("SWITCH_LEFT", -5, 3, 1), ("GOAL_BASIN", -5, 2, 0)),
        ((1, 2, 0),), (2, 0),
        "6baf514b98c461861a6118371194e8a447a09ee3049cf50d16fc92b63a8033e2",
        "7A24BZEBQ7",
        Prediction("UNMEASURED", (
            Order(0, (End(0, "goal", (-5, 2)), End(2, "goal", (-5, 2)))),
            Order(2, (End(0, "unmeasured", (-5, 3)), End(2, "held", (-5, 3)))),
        )),
    ),
    Probe(
        "held_left_rail_20",
        (("STARTER", -4, 3, 0), ("CURVE", -4, 4, 5), ("CURVE", -6, 4, 1),
         ("SWITCH_LEFT", -5, 3, 1), ("GOAL_RAIL", -5, 2, 4)),
        ((1, 2, 0),), (2, 0),
        "1676381102b29216fb087b0c59f1a5c485ced7f88c6d4acee2a98a297b41aa0e",
        "B8I9T37PE5",
        Prediction("UNMEASURED", (
            Order(0, (End(0, "goal", (-5, 2)), End(2, "goal", (-5, 2)))),
            Order(2, (End(0, "unmeasured", (-5, 3)), End(2, "held", (-5, 3)))),
        )),
    ),
    Probe(
        "held_right_basin_02",
        (("STARTER", -4, 2, 0), ("CURVE", -5, 2, 2), ("CURVE", -5, 4, 0),
         ("SWITCH_RIGHT", -4, 3, 3), ("GOAL_BASIN", -3, 3, 0)),
        ((1, 0, 0),), (0, 2),
        "4dd4131fe8587f2d025cd8d745fb27bab7d6f683a1861d7526cbc36ed66d53fb",
        "PKXDWBR8O7",
        Prediction("UNMEASURED", (
            Order(0, (End(0, "held", (-4, 3)), End(2, "unmeasured", (-4, 3)))),
            Order(2, (End(0, "goal", (-3, 3)), End(2, "goal", (-3, 3)))),
        )),
    ),
    Probe(
        "held_right_basin_40",
        (("STARTER", -6, 4, 0), ("CURVE", -6, 5, 0), ("CURVE", -4, 3, 4),
         ("SWITCH_RIGHT", -5, 3, 1), ("GOAL_BASIN", -5, 2, 0)),
        ((1, 4, 0),), (4, 0),
        "03fa5efbdcc95ae8f6f4b4d948e5170b53c73f93611cfd55024a689eac5c54b2",
        "XDCRT4KEWP",
        Prediction("UNMEASURED", (
            Order(0, (End(0, "goal", (-5, 2)), End(4, "goal", (-5, 2)))),
            Order(4, (End(0, "unmeasured", (-5, 3)), End(4, "held", (-5, 3)))),
        )),
    ),
    Probe(
        "held_right_rail_02",
        (("STARTER", -4, 2, 0), ("CURVE", -5, 2, 2), ("CURVE", -5, 4, 0),
         ("SWITCH_RIGHT", -4, 3, 3), ("GOAL_RAIL", -3, 3, 0)),
        ((1, 0, 0),), (0, 2),
        "f9a48a64450f7f4b5ef0f4a5ccacf53867f194ed2628808aa71d44146940686f",
        "P3V3PFB7OJ",
        Prediction("UNMEASURED", (
            Order(0, (End(0, "held", (-4, 3)), End(2, "unmeasured", (-4, 3)))),
            Order(2, (End(0, "goal", (-3, 3)), End(2, "goal", (-3, 3)))),
        )),
    ),
    Probe(
        "held_right_rail_40",
        (("STARTER", -6, 4, 0), ("CURVE", -6, 5, 0), ("CURVE", -4, 3, 4),
         ("SWITCH_RIGHT", -5, 3, 1), ("GOAL_RAIL", -5, 2, 4)),
        ((1, 4, 0),), (4, 0),
        "fa6456e01bd6943ad08fe5a1dd6be8b86bb6a2314755fcfc311609472e4fdd6e",
        "4YJ6LLHE4Z",
        Prediction("UNMEASURED", (
            Order(0, (End(0, "goal", (-5, 2)), End(4, "goal", (-5, 2)))),
            Order(4, (End(0, "unmeasured", (-5, 3)), End(4, "held", (-5, 3)))),
        )),
    ),
    Probe(
        "backward_left_basin_04",
        (("STARTER", -5, 2, 0), ("CURVE", -4, 1, 3), ("CURVE", -4, 3, 5),
         ("SWITCH_LEFT", -5, 3, 3), ("GOAL_BASIN", -6, 4, 0)),
        ((1, 0, 0),), (0, 4),
        "5cf0a26b55cd18b0dec8071b5fbbaa44e6d1b24bb3d0c0a6528a1d7377c2a299",
        "P8RU6YGOZK",
        Prediction("INVALID", (
            Order(0, (End(0, "lost", (-5, 2)), End(4, "lost", (-5, 2)))),
            Order(4, (End(0, "held", (-5, 3)), End(4, "goal", (-6, 4)))),
        )),
    ),
    Probe(
        "backward_left_basin_42",
        (("STARTER", -5, 4, 0), ("CURVE", -6, 4, 1), ("CURVE", -4, 2, 3),
         ("SWITCH_LEFT", -4, 3, 1), ("GOAL_BASIN", -3, 3, 0)),
        ((1, 4, 0),), (4, 2),
        "f479e577b2c2cac6cc228be1e1af9e5fc490c2734563a6d164b614a5e6158f3f",
        "K6LRC5IOFO",
        Prediction("INVALID", (
            Order(2, (End(2, "goal", (-3, 3)), End(4, "held", (-4, 3)))),
            Order(4, (End(2, "lost", (-5, 4)), End(4, "lost", (-5, 4)))),
        )),
    ),
    Probe(
        "backward_left_rail_04",
        (("STARTER", -5, 2, 0), ("CURVE", -4, 1, 3), ("CURVE", -4, 3, 5),
         ("SWITCH_LEFT", -5, 3, 3), ("GOAL_RAIL", -6, 4, 2)),
        ((1, 0, 0),), (0, 4),
        "139520e9ac5fefc28c730be36acd113f938b87b01ebbf741add722feae0cb1f1",
        "6HNDD93L5X",
        Prediction("INVALID", (
            Order(0, (End(0, "lost", (-5, 2)), End(4, "lost", (-5, 2)))),
            Order(4, (End(0, "held", (-5, 3)), End(4, "goal", (-6, 4)))),
        )),
    ),
    Probe(
        "backward_left_rail_42",
        (("STARTER", -5, 4, 0), ("CURVE", -6, 4, 1), ("CURVE", -4, 2, 3),
         ("SWITCH_LEFT", -4, 3, 1), ("GOAL_RAIL", -3, 3, 0)),
        ((1, 4, 0),), (4, 2),
        "4cfeacc3d4048c2c4dcfcf7806c9e004559aab2e13ebe5eacf8935fcfa03cc40",
        "VGB4GX2NIP",
        Prediction("INVALID", (
            Order(2, (End(2, "goal", (-3, 3)), End(4, "held", (-4, 3)))),
            Order(4, (End(2, "lost", (-5, 4)), End(4, "lost", (-5, 4)))),
        )),
    ),
    Probe(
        "backward_right_basin_24",
        (("STARTER", -4, 3, 0), ("CURVE", -3, 2, 4), ("CURVE", -5, 2, 2),
         ("SWITCH_RIGHT", -5, 3, 1), ("GOAL_BASIN", -6, 4, 0)),
        ((1, 2, 0),), (2, 4),
        "6474e4659bf2af65705aa33a5e2b9d039166c47f5c857ef4a051d3cb886494af",
        "7NADZ88KK2",
        Prediction("INVALID", (
            Order(2, (End(2, "lost", (-4, 3)), End(4, "lost", (-4, 3)))),
            Order(4, (End(2, "held", (-5, 3)), End(4, "goal", (-6, 4)))),
        )),
    ),
    Probe(
        "backward_right_rail_24",
        (("STARTER", -4, 3, 0), ("CURVE", -3, 2, 4), ("CURVE", -5, 2, 2),
         ("SWITCH_RIGHT", -5, 3, 1), ("GOAL_RAIL", -6, 4, 2)),
        ((1, 2, 0),), (2, 4),
        "8aad7b10a3dc6a230760bf9531d15b830d0ecbfd28aff8bbbcff0d54fcb87875",
        "ZNXHXQ78JY",
        Prediction("INVALID", (
            Order(2, (End(2, "lost", (-4, 3)), End(4, "lost", (-4, 3)))),
            Order(4, (End(2, "held", (-5, 3)), End(4, "goal", (-6, 4)))),
        )),
    ),
)

DECLARED: Mapping[str, str] = {
    HELD: (
        "The near marble steps from the pad into the switch by the branch its lever closes; "
        "the far marble comes round by a CURVE, a flat 2-cell rail and a CURVE to the open "
        "branch; the goal is behind the stem. The state search (archive/s59-t17) says the "
        "orders disagree. Near marble first: it is held in the switch, and what the far "
        "marble then does is unmeasured. Far marble first: both end in the goal. Inferred, "
        "not measured here: the near marble is first (1 cell against 4; s48-t4's 8WL7RXS9H4 "
        "had the same distances). So each board is declared: the near marble outside the "
        "goal, the far marble any. Both marbles in the goal on a board says either the far "
        "marble won the lever or a held marble is let go when another passes: the frames "
        "say which, and letting go is a rule the search does not have. The far marble "
        "outside the goal says a held marble blocks the switch. Two runs of one board that "
        "end differently say the order is not fixed, and no rule can decide that shape"
    ),
    BACKWARD: (
        "The near marble steps from the pad into the switch by its open branch and leaves "
        "by the stem, back up the route toward the far marble, which comes down it (a "
        "CURVE, a flat 2-cell rail, a CURVE) to the stem; the goal is behind the other "
        "branch. The state search (archive/s59-t17) says INVALID: every order loses a "
        "marble. Near marble first: both end outside the goal, back at the pad. Far marble "
        "first: the far marble ends in the goal and the near one is held in the switch. So "
        "each board is declared: not both marbles in the goal, and with the near marble "
        "first (inferred: 1 cell against 4) neither. Both marbles in the goal on a board "
        "says the search's INVALID is wrong for this shape: the two marbles meet head-on on "
        "one track, which the search does not model (it has no way to lose or turn a marble "
        "on a track, as on 8D9CU5AEY3). Two runs of one board that end differently say the "
        "order is not fixed"
    ),
}


def round_probes(name: str) -> list[Probe]:
    return [p for p in PROBES if p.round == name]


def problems(p: Probe) -> list[str]:
    """Why the board is not ready to play: empty when it builds to its pin, uses Colby's set,
    is one of the refused courses, has its shape, and the reader sees its goal."""
    course = build(p.route)
    out = errors(course)
    if sha256_of(course) != p.sha256:
        out.append("no longer builds to its pinned sha256")
    verdict = check_course(course)
    if verdict.status is not TrackStatus.UNMEASURED or not verdict.reason.startswith(
        SECOND_MARBLE
    ):
        out.append(f"reads {verdict.status.name} ({verdict.reason}), not a second marble")
    shape = shape_of(p.route, course)
    if shape is None or (shape.name, shape.ports) != (p.name, p.ports):
        out.append(f"its shape reads {shape}")
    if not readable(course):
        out.append("the trail reader cannot see its goal")
    return out


def said(p: Probe) -> str:
    """The pinned prediction in words."""
    return in_words(p.predicted, p.ports)


def _manifest() -> dict[str, dict[str, str]]:
    """What `--upload` has recorded: per board its code, its sha256 and its prediction."""
    return json.loads(MANIFEST.read_text()) if MANIFEST.exists() else {}


def boards_report(upload: bool = False) -> list[str]:
    """One line per board; with `upload`, a ready board with no code is uploaded first, and
    its code kept in the manifest at once, so a second run uploads nothing twice."""
    known = _manifest()
    out = []
    for p in PROBES:
        wrong = problems(p)
        code = p.code or known.get(p.name, {}).get("code")
        if upload and code is None and not wrong:
            from traxgen.uploader import upload_course_with_retry

            code, _attempts = upload_course_with_retry(serialize_course(build(p.route)))
            known[p.name] = {"code": code, "sha256": p.sha256, "predicted": said(p)}
            MANIFEST.parent.mkdir(parents=True, exist_ok=True)
            MANIFEST.write_text(json.dumps(known, indent=2) + "\n")
        pinned = "" if p.code or code is None else " (not pinned in PROBES yet)"
        out.append(f"{p.name}: sha256 {p.sha256[:12]}; state search {said(p)}; "
                   f"{'; '.join(wrong) or 'ready'}; code {code}{pinned}")
    return out


# ---------------------------------------------------------------- the judge

# The app's trail colours, as hues (0 to 1). Of the saturated pixels that changed on
# OGIVHBFRK7, 8WL7RXS9H4 and ZJR47DUFFX (25,706), all but 137 are within 20 degrees of one;
# most of the rest are a switch's lime lever, which also moves, 50 to 60 degrees off.
HUES: Mapping[str, float] = {"red": 0.0, "green": 1 / 3, "blue": 2 / 3}
HUE_WINDOW = 20 / 360
MIN_SATURATION = 0.5
MIN_MARBLE_PX = 40  # fewer pixels of one colour are not a trail (`trail.MIN_PIECE_PX`)
# Two marbles on one track draw their colours in turn along it. Pixels of another marble's
# trail this close to one's own are a gap in its own trail, not a different track. On
# 8WL7RXS9H4 both marbles of each pair read past the switch from 4 px up (not at 2); 12 is
# the gap a trail broken behind a piece already crosses (`trail.GAP_PX`).
BRAID_PX = 12
# A trail starts in the first piece beside the pad, the pad's top hiding the stretch before:
# on OGIVHBFRK7 its six trails start 15 to 39 px from their first piece's point. The two
# first pieces of a board here are 119 to 185 px apart, so the nearer one within this is
# the trail's.
START_PX = 0.75 * STRETCH_PX
ANY = "any"
INSIDE, OUTSIDE, UNTOLD = "goal", "outside", "cannot tell"
AGREE, DISAGREE = "agree", "disagree"


@dataclass(frozen=True)
class Marble:
    """One marble as its trail shows it: its colour, its trail's size and two ends, whether
    an end is in a goal, and the pad's sides whose first piece an end lies in."""

    colour: str
    pixels: int
    ends: tuple[Pixel, Pixel]
    in_goal: bool
    ports: frozenset[int]


def colour_of(rgb: tuple[int, int, int]) -> str | None:
    hue, saturation, _value = colorsys.rgb_to_hsv(rgb[0] / 255, rgb[1] / 255, rgb[2] / 255)
    if saturation < MIN_SATURATION:
        return None
    for name, at in HUES.items():
        if min(abs(hue - at), 1 - abs(hue - at)) <= HUE_WINDOW:
            return name
    return None


def colour_trails(before: Image.Image, last: Image.Image) -> dict[str, set[Pixel]]:
    """The pixels that changed into each trail colour, for colours with a trail's worth."""
    mask = trail_mask(before, last)
    box = mask.getbbox()
    if box is None:
        return {}
    x0, y0 = box[0], box[1]
    changed, shown = mask.crop(box), last.convert("RGB").crop(box)
    width = changed.width
    pixels = shown.load()
    out: dict[str, set[Pixel]] = {name: set() for name in HUES}
    for i, on in enumerate(changed.tobytes()):
        if on:
            name = colour_of(pixels[i % width, i // width])
            if name is not None:
                out[name].add((i % width + x0, i // width + y0))
    return {name: own for name, own in out.items() if len(own) >= MIN_MARBLE_PX}


def _grown(pixels: Iterable[Pixel], by: int, box: tuple[int, int, int, int]) -> set[Pixel]:
    """Every pixel of `box` within `by` of one of `pixels`, across or down."""
    x0, y0, x1, y1 = box
    image = Image.new("L", (x1 - x0, y1 - y0), 0)
    for x, y in pixels:
        image.putpixel((x - x0, y - y0), 255)
    width = image.width
    wide = image.filter(ImageFilter.MaxFilter(2 * by + 1)).tobytes()
    return {(i % width + x0, i // width + y0) for i, on in enumerate(wide) if on}


def trail_ends(own: set[Pixel], every: set[Pixel]) -> tuple[Pixel, Pixel]:
    """The two ends of one marble's trail: its pixels farthest apart along it. The way along
    crosses the gaps other marbles' colours leave in it (BRAID_PX) and where it broke behind
    a piece (GAP_PX), and follows no other marble's track further than that."""
    xs, ys = [x for x, _ in every], [y for _, y in every]
    pad = BRAID_PX + GAP_PX
    box = (min(xs) - pad, min(ys) - pad, max(xs) + pad + 1, max(ys) + pad + 1)
    way = _grown(own, BRAID_PX, box) & _grown(every, GAP_PX // 2, box)

    def steps_from(start: Pixel) -> dict[Pixel, int]:
        steps = {start: 0}
        queue = deque([start])
        while queue:
            x, y = queue.popleft()
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    n = (x + dx, y + dy)
                    if n in way and n not in steps:
                        steps[n] = steps[(x, y)] + 1
                        queue.append(n)
        return steps

    # The trail is the largest joined piece of the colour; a stray patch is not an end.
    left, piece = set(own), set()
    while left:
        reached = steps_from(min(left)).keys() & left
        left -= reached
        if len(reached) > len(piece):
            piece = reached

    def farthest(start: Pixel) -> Pixel:
        steps = steps_from(start)
        return max(piece, key=lambda q: (steps[q], q))

    a = farthest(min(piece))
    return a, farthest(a)


def marbles_seen(
    before: Image.Image, last: Image.Image, firsts: Mapping[int, Point], goals: Sequence[Point]
) -> tuple[Marble, ...]:
    """Each marble the last frame shows a trail of. `firsts` is, per side of the pad that
    sends a marble, the screen point of the first piece on that side; `goals` the goals'."""
    trails = colour_trails(before, last)
    every = set().union(*trails.values()) if trails else set()
    out = []
    for colour, own in sorted(trails.items()):
        ends = trail_ends(own, every)
        home = [any(math.dist(e, g) <= IN_GOAL_PX for g in goals) for e in ends]
        # The trail starts at its end that is not in a goal; at either, where neither is.
        starts = [e for e, in_goal in zip(ends, home, strict=True) if not in_goal] or ends
        ports = set()
        for start in starts if firsts else ():
            gap, port = min((math.dist(start, at), p) for p, at in firsts.items())
            if gap <= START_PX:
                ports.add(port)
        out.append(Marble(colour, len(own), ends, any(home), frozenset(ports)))
    return tuple(out)


def worlds(marbles: Sequence[Marble], ports: Sequence[int]) -> list[dict[int, str]]:
    """Every way the seen marbles can be the ports' marbles, as each port's end. A marble goes
    to a port its trail starts at, or to any port when its trail starts at none; a port with
    no marble drew no trail, so its marble is outside the goal. Empty when the marbles do not
    fit the ports at all."""
    out = []
    for taken in itertools.permutations(ports, len(marbles)):
        if all(not m.ports or port in m.ports for m, port in zip(marbles, taken, strict=True)):
            world = dict.fromkeys(ports, OUTSIDE)
            for m, port in zip(marbles, taken, strict=True):
                world[port] = INSIDE if m.in_goal else OUTSIDE
            if world not in out:
                out.append(world)
    return out


def port_ends(found: Sequence[Mapping[int, str]], ports: Sequence[int]) -> dict[int, str]:
    """Each port's end where every world agrees on it, else cannot tell."""
    return {
        port: found[0][port] if found and all(w[port] == found[0][port] for w in found) else UNTOLD
        for port in ports
    }


def _fits(order: Order, world: Mapping[int, str]) -> bool:
    wanted = {GOAL: INSIDE, HOLD: OUTSIDE, LOST: OUTSIDE, UNKNOWN: ANY}
    return all(wanted[e.where] in (ANY, world[e.port]) for e in order.ends)


def compare(predicted: Prediction, found: Sequence[Mapping[int, str]]) -> tuple[str, list[Order]]:
    """Whether the run ended as an order of the state search ends, and which orders.

    Agree: the same orders fit however the marbles are told apart. Disagree: none fits any
    way. Cannot tell: the marbles could not be told apart well enough, or none were read.
    """
    if not found:
        return UNTOLD, []
    fitting = [[o for o in predicted.orders if _fits(o, world)] for world in found]
    if not any(fitting):
        return DISAGREE, []
    if all(f == fitting[0] for f in fitting):
        return AGREE, fitting[0]
    return UNTOLD, []


@dataclass(frozen=True)
class Seen:
    """One run, read: each port's end, the marbles behind them, and the comparison."""

    ends: Mapping[int, str]
    marbles: tuple[Marble, ...]
    reads: str
    orders: tuple[Order, ...]


def read_run(p: Probe, before: Image.Image, last: Image.Image) -> Seen:
    course = build(p.route)
    layout, hidden = layout_and_hidden(course)
    if hidden:
        raise TrailUnreadableError(f"goal {hidden[0]} is hidden")
    high = dict(layout.heights)
    pad = p.route.tiles[0][1]
    firsts = {
        port: screen_point(first := _cell(pad.neighbor(port)), high.get(first, 0))
        for port in p.ports
    }
    marbles = marbles_seen(before, last, firsts, [layout.goal_point(g) for g in layout.goals])
    # No trail at all is a run that shows nothing, not two marbles seen outside the goal.
    found = worlds(marbles, p.ports) if marbles else []
    reads, orders = compare(p.predicted, found)
    return Seen(port_ends(found, p.ports), marbles, reads, tuple(orders))


def _piece_at(p: Probe, pixel: Pixel) -> str:
    """The route's piece nearest `pixel`, or that it is off the pieces."""
    near = min(p.tiles, key=lambda t: math.dist(pixel, screen_point((t[1], t[2]))))
    if math.dist(pixel, screen_point((near[1], near[2]))) > STRETCH_PX:
        return "off the pieces"
    return f"{near[0]} ({near[1]}, {near[2]})"


def run_line(p: Probe, run: Path) -> tuple[str, Mapping[int, str] | None]:
    """One run's line, and its ports' ends where it was read."""
    meta = json.loads((run / "frames.json").read_text())
    placement = placement_of(meta)
    head = f"{p.name} {p.code} [{run.name}]"
    frames = int(meta.get("frames") or 0)
    if placement == PALE:
        return f"{head}: {REFUSED}; no marble ran; reads: {UNTOLD}", None
    if "error" in meta or not frames:
        return f"{head}: no run ({meta.get('error', 'no frames')})", None
    try:
        seen = read_run(p, Image.open(run / "before.png"),
                        Image.open(run / f"after_{frames - 1:02d}.png"))
    except TrailUnreadableError as e:
        return f"{head}: placement {placement}; trail unread ({e}); reads: {UNTOLD}", None
    who = dict(zip(p.ports, ("near", "far"), strict=True))
    ends = "; ".join(f"{who[port]} marble (pad side {port}): {seen.ends[port]}"
                     for port in p.ports)
    trails = "; ".join(
        f"{m.colour} trail {m.pixels} px, {_piece_at(p, m.ends[0])} to {_piece_at(p, m.ends[1])}"
        + (", in the goal" if m.in_goal else "")
        for m in seen.marbles
    ) or "no trail seen"
    which = " and ".join(
        "an order it does not name" if o.first is None else f"the {who[o.first]} marble first"
        for o in seen.orders
    )
    reads = f"{seen.reads}, ends as with {which}" if seen.reads == AGREE else seen.reads
    return (f"{head}: placement {placement}; {ends}; trails: {trails}; "
            f"state search {said(p)}; reads: {reads}", seen.ends)


def judge(name: str, frames_root: Path = FRAMES_ROOT) -> list[str]:
    """One line per run of each board of round `name`, oldest first; then, per board with two
    read runs, whether they ended alike."""
    out = [f"{name}: {DECLARED[name]}"]
    for p in round_probes(name):
        if sha256_of(build(p.route)) != p.sha256:
            out.append(f"{p.name}: the course no longer builds to its pinned sha256")
            continue
        runs = runs_of(frames_root / p.code) if p.code else []
        if not runs:
            out.append(f"{p.name} {p.code}: no run (no frames)")
        read = []
        for run in runs:
            line, ends = run_line(p, run)
            out.append(line)
            if ends is not None and UNTOLD not in ends.values():
                read.append(ends)
        if len(read) > 1:
            alike = all(ends == read[0] for ends in read)
            out.append(f"{p.name} {p.code}: its {len(read)} read runs ended "
                       f"{'alike' if alike else 'DIFFERENTLY: the order is not fixed'}")
    return out


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--census", action="store_true", help="count the refused courses")
    parser.add_argument("--rows", type=Path, help="a walk saved by --save, read, not re-walked")
    parser.add_argument("--save", type=Path, help="where --census saves its walk")
    parser.add_argument("--predict", type=Path, metavar="DIR",
                        help=f"the folder {ARCHIVE}'s traxgen/ was unpacked into")
    parser.add_argument("--choose", action="store_true",
                        help="choose the boards afresh and print PROBES (needs --predict)")
    parser.add_argument("--upload", action="store_true", help="upload boards with no code yet")
    parser.add_argument("--judge", metavar="ROUND", choices=sorted(DECLARED))
    args = parser.parse_args(argv)
    if args.judge:
        print("\n".join(judge(args.judge)))
        return 0
    if args.census or args.choose:
        walk = json.loads(args.rows.read_text()) if args.rows else walk_search()
        if args.save:
            args.save.write_text(json.dumps(walk, indent=1) + "\n")
        if args.choose:
            if args.predict is None:
                parser.error("--choose needs --predict DIR")
            print(source(choose(walk, args.predict)))
        else:
            print("\n".join(census(walk, args.predict)))
        return 0
    if args.predict:
        answers = state_search([{"tiles": p.tiles, "rails": p.rails} for p in PROBES],
                               args.predict)
        fresh = dict(zip(PROBES, answers, strict=True))
        for p, answer in fresh.items():
            same = "as pinned" if answer == p.predicted else f"NOT AS PINNED: {answer}"
            print(f"{p.name}: {same}")
        return 0 if all(answer == p.predicted for p, answer in fresh.items()) else 1
    print("\n".join(boards_report(args.upload)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
