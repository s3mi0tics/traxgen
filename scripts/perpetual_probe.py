# Path: traxgen/scripts/perpetual_probe.py
"""Search for closed loops through the cannon: Phase 3's perpetual groundwork (s55-t50).

    uv run python -m scripts.perpetual_probe                  # shortest loops, then a course
    uv run python -m scripts.perpetual_probe --max-pieces 7 --show 10
    uv run python -m scripts.perpetual_probe --write screenshots/perpetual/candidate.course

A loop starts at the CANNON (in by side 2, out by 5, D114), takes its side-5 rail up 6
small stackers over 3 cells (`CANNON_CLIMBS`, s55-t26, t30), then any route of measured
pieces and falling rails that comes back into the cannon's side 2 at the cannon's own
height. Net height change 0, the set's counts respected, every edge one the checker has
a measured rule for:

- **flat step**: a CURVE, CROSS or THREEWAY entered from the piece beside it at the same
  height (their track tables, s46-s55);
- **catch step**: a CATCH entered by its side 5 or 3 from a piece 6 higher beside it
  (s55-t26), leaving by its side 2;
- **falling rail**: a STRAIGHT rail out of a CURVE, landing on a CURVE or CROSS, length
  2/3/4 falling one of the drops a rail board played (`RAIL_DROPS`, s55-t11) -- the
  checker would accept any drop within 5/7/8; `--any-drop` searches that wider set;
- **into the cannon**: a flat step only, since a rail into a cannon is UNMEASURED.

Switches are left out: a passing marble flips the lever (D103), so a loop's second lap is
not its first, and the checker reads a second visit UNMEASURED. Levels, DROP, SPIRAL and
the funnel are left out too: the only measured way onto a level piece is a falling rail
(s55-t28), and a loop has no height to spare above the cannon's climb.

The checker is the referee. A found loop is built into a course with a launch pad that
feeds it through a merge (a CATCH's free side entrance, or a THREEWAY's), and
`check_course` must answer INVALID with "loop": every route it walked was measured, and
the marble comes back to a doorway it already crossed. Anything else rejects the loop.
"""

from __future__ import annotations

import argparse
import dataclasses
from collections import Counter
from collections.abc import Iterator, Mapping, Sequence
from dataclasses import dataclass
from functools import cache
from pathlib import Path
from types import MappingProxyType

from traxgen.domain import Course, RailConstructionData
from traxgen.hex import HexVector
from traxgen.inventory import PRO_VERTICAL_STARTER_SET, Inventory, RailLength
from traxgen.layout import build_course, world_placements
from traxgen.plates import STANDARD_SQUARE
from traxgen.ring_board import is_buildable, under_toolbar
from traxgen.route_search import RAIL_DROPS, _rail_end, _raised, _steps
from traxgen.serializer import serialize_course
from traxgen.track_graph import (
    CANNON_CLIMBS,
    CANNON_IN,
    CANNON_OUT,
    CATCH_EXIT,
    CATCH_SIDE_ENTRANCES,
    CATCH_STEP_GAP,
    CROSS_TRACKS,
    CURVE_TRACKS,
    RAIL_MAX_DROP,
    THREEWAY_TRACKS,
    TrackStatus,
    TrackVerdict,
    check_course,
)
from traxgen.types import RailKind, TileKind
from traxgen.validator import Rule, Severity, validate

# The flat pieces a loop may hold, with their tracks in their own frames.
FLAT_TRACKS: Mapping[TileKind, Mapping[int, int | None]] = MappingProxyType({
    TileKind.CURVE: CURVE_TRACKS,
    TileKind.CROSS: CROSS_TRACKS,
    TileKind.THREEWAY: THREEWAY_TRACKS,
})
# Where a falling rail may land, of the measured landings (s55-t10, t11, t15): goals end a
# lap and switches change between laps, so only these two.
RAIL_LANDINGS = (TileKind.CURVE, TileKind.CROSS)
# A rail out of a loop piece: the measured sources are STARTER, CURVE and CANNON.
RAIL_SOURCES = frozenset({TileKind.CURVE})
# The climb: (length, rise), the one measured pair (s55-t26, t30).
((CLIMB_LENGTH, CLIMB_RISE),) = tuple(CANNON_CLIMBS)
# A STRAIGHT rail's length bucket by its end-cell distance (the validator's buckets).
RAIL_BUCKET: Mapping[int, RailLength] = MappingProxyType({
    2: RailLength.SHORT, 3: RailLength.MEDIUM, 4: RailLength.LONG,
})
# What a loop must be fed through: a piece with two ways in to one way out.
MERGES = frozenset({TileKind.CATCH, TileKind.THREEWAY})
# Validator rules a loop breaks by design: it has no route to a goal.
LOOP_EXEMPT_RULES = frozenset({Rule.MISSING_STARTER_OR_GOAL, Rule.START_GOAL_CONNECTED})
LOOP_REASON = "loop:"

STEP, CATCH, RAIL, CLIMB = "step", "catch", "rail", "climb"


@dataclass(frozen=True, slots=True)
class Piece:
    """One loop piece: its kind, world cell, rotation and height in small stackers."""

    kind: TileKind
    cell: HexVector
    rotation: int
    height: int


@dataclass(frozen=True, slots=True)
class Edge:
    """How the marble crosses from one loop piece to the next.

    `how` is STEP (beside it, same height), CATCH (beside it, into a CATCH 6 lower),
    RAIL (a falling STRAIGHT rail) or CLIMB (the cannon's rail); `direction` is the world
    direction of travel; `length` the end-cell distance (1 for a step); `rise` the height
    change, negative going down.
    """

    how: str
    direction: int
    length: int
    rise: int


@dataclass(frozen=True, slots=True)
class Loop:
    """A closed cycle: `pieces[0]` is the cannon, `edges[i]` runs from piece i to i + 1,
    and the last edge runs back into the cannon."""

    pieces: tuple[Piece, ...]
    edges: tuple[Edge, ...]

    @property
    def net_rise(self) -> int:
        return sum(e.rise for e in self.edges)

    @property
    def rails(self) -> Counter[int]:
        """STRAIGHT rails by length, the climb included."""
        return Counter(e.length for e in self.edges if e.how in (RAIL, CLIMB))

    def describe(self) -> str:
        parts = []
        for piece, edge in zip(self.pieces, self.edges, strict=True):
            parts.append(f"{piece.kind.name}@({piece.cell.y},{piece.cell.x}) r{piece.rotation} "
                         f"h{piece.height}")
            if edge.how == STEP:
                parts.append("->")
            else:
                parts.append(f"-[{edge.how} {edge.length} {edge.rise:+d}]->")
        return " ".join(parts) + " CANNON"


@cache
def _usable_cells(plates: tuple[HexVector, ...]) -> frozenset[HexVector]:
    """The cells a loop piece may stand on: buildable (D066) and clear of the toolbar (D100)."""
    cells = {p + HexVector(y=y, x=x) for p in plates for y in range(-6, 1) for x in range(6)}
    return frozenset(c for c in cells if is_buildable(plates, c) and not under_toolbar(c))


def _usable(plates: tuple[HexVector, ...], cell: HexVector) -> bool:
    return cell in _usable_cells(plates)


def _line(start: HexVector, direction: int, length: int) -> list[HexVector]:
    """The cells from `start` (excluded) to `length` steps along `direction` (included)."""
    cells = [start]
    for _ in range(length):
        cells.append(cells[-1].neighbor(direction))
    return cells[1:]


def _ways_through(how: str, travel: int) -> Iterator[tuple[TileKind, int, int]]:
    """(kind, rotation, way out) per piece that takes a marble arriving `how`, travelling
    `travel`."""
    if how == CATCH:
        entered = (travel + 3) % 6
        for rotation in range(6):
            if (entered - rotation) % 6 in CATCH_SIDE_ENTRANCES:
                yield TileKind.CATCH, rotation, (CATCH_EXIT + rotation) % 6
        return
    kinds = RAIL_LANDINGS if how == RAIL else tuple(FLAT_TRACKS)
    for kind in kinds:
        for rotation, leave in _steps(FLAT_TRACKS[kind], travel):
            yield kind, rotation, leave


def find_loops(
    *,
    plate_offsets: Sequence[tuple[int, int]] = STANDARD_SQUARE,
    inventory: Inventory = PRO_VERTICAL_STARTER_SET,
    max_pieces: int = 6,
    drops: Mapping[int, Sequence[int]] | None = None,
    cannons: Sequence[tuple[HexVector, int]] | None = None,
) -> Iterator[Loop]:
    """Every loop through a ground-level cannon with at most `max_pieces` pieces, the cannon
    included, within `inventory`; cannons tried in (y, x, rotation) order.

    `drops` maps a falling rail's length to the drops it may take (default: the drops a
    rail board played, nonzero). A loop may hold a merge or not; `attach_starter` decides
    whether one can be fed.
    """
    plates = tuple(HexVector(y=y, x=x) for y, x in plate_offsets)
    if drops is None:
        drops = {length: tuple(d for d in ds if d > 0) for length, ds in RAIL_DROPS.items()}
    limits = dict(inventory.straight_rail_limits)
    if not inventory.has_tile(TileKind.CANNON):
        return
    if cannons is None:
        cells = sorted(_usable_cells(plates), key=lambda c: (c.y, c.x))
        cannons = [(c, r) for c in cells for r in range(6)]

    for cannon_cell, rotation in cannons:
        out = (CANNON_OUT + rotation) % 6
        feeder = cannon_cell.neighbor((CANNON_IN + rotation) % 6)
        if not _usable(plates, feeder):
            continue
        under = _line(cannon_cell, out, CLIMB_LENGTH)
        if not all(_usable(plates, c) for c in under):
            continue
        cannon = Piece(TileKind.CANNON, cannon_cell, rotation, 0)
        climb = Edge(CLIMB, out, CLIMB_LENGTH, CLIMB_RISE)
        rails_used: Counter[RailLength] = Counter({RAIL_BUCKET[CLIMB_LENGTH]: 1})
        if rails_used[RAIL_BUCKET[CLIMB_LENGTH]] > limits.get(RAIL_BUCKET[CLIMB_LENGTH], 0):
            continue
        tiles_used: Counter[TileKind] = Counter({TileKind.CANNON: 1})
        yield from _walk(
            plates, inventory, limits, drops, max_pieces, cannon, feeder, out,
            pieces=[cannon], edges=[climb], used={cannon_cell, *under},
            tiles_used=tiles_used, rails_used=rails_used,
            at=under[-1], travel=out, height=CLIMB_RISE, how=RAIL,
        )


def _walk(
    plates: tuple[HexVector, ...],
    inventory: Inventory,
    limits: Mapping[RailLength, int],
    drops: Mapping[int, Sequence[int]],
    max_pieces: int,
    cannon: Piece,
    feeder: HexVector,
    into_cannon: int,
    *,
    pieces: list[Piece],
    edges: list[Edge],
    used: set[HexVector],
    tiles_used: Counter[TileKind],
    rails_used: Counter[RailLength],
    at: HexVector,
    travel: int,
    height: int,
    how: str,
) -> Iterator[Loop]:
    """Place a piece at `at`, entered `how` while travelling `travel`, then every way on."""
    left = max_pieces - len(pieces) - 1  # pieces still placeable after this one
    if left < 0 or at.distance_to(feeder) > 4 * left:
        return
    if height > 0 and left == 0 and at != feeder:
        return
    for kind, rotation, leave in _ways_through(how, travel):
        if tiles_used[kind] >= inventory.tile_count(kind):
            continue
        piece = Piece(kind, at, rotation, height)
        pieces.append(piece)
        tiles_used[kind] += 1
        try:
            nxt = at.neighbor(leave)
            # Close: a flat step into the cannon's side 2.
            if at == feeder and leave == into_cannon and height == cannon.height:
                yield Loop(tuple(pieces), (*edges, Edge(STEP, leave, 1, 0)))
                continue
            if left == 0:
                continue
            if nxt not in used and _usable(plates, nxt):
                edges.append(Edge(STEP, leave, 1, 0))
                yield from _walk(
                    plates, inventory, limits, drops, max_pieces, cannon, feeder, into_cannon,
                    pieces=pieces, edges=edges, used=used | {nxt}, tiles_used=tiles_used,
                    rails_used=rails_used, at=nxt, travel=leave, height=height, how=STEP,
                )
                edges.pop()
                if height - CATCH_STEP_GAP >= 0:
                    edges.append(Edge(CATCH, leave, 1, -CATCH_STEP_GAP))
                    yield from _walk(
                        plates, inventory, limits, drops, max_pieces, cannon, feeder,
                        into_cannon, pieces=pieces, edges=edges, used=used | {nxt},
                        tiles_used=tiles_used, rails_used=rails_used, at=nxt, travel=leave,
                        height=height - CATCH_STEP_GAP, how=CATCH,
                    )
                    edges.pop()
            if kind not in RAIL_SOURCES or height == 0:
                continue
            for length, options in drops.items():
                bucket = RAIL_BUCKET[length]
                if rails_used[bucket] >= limits.get(bucket, 0):
                    continue
                line = _line(at, leave, length)
                if any(c in used or not _usable(plates, c) for c in line):
                    continue
                rails_used[bucket] += 1
                for drop in options:
                    if drop > height or drop > RAIL_MAX_DROP[length]:
                        continue
                    edges.append(Edge(RAIL, leave, length, -drop))
                    yield from _walk(
                        plates, inventory, limits, drops, max_pieces, cannon, feeder,
                        into_cannon, pieces=pieces, edges=edges, used=used | set(line),
                        tiles_used=tiles_used, rails_used=rails_used, at=line[-1],
                        travel=leave, height=height - drop, how=RAIL,
                    )
                    edges.pop()
                rails_used[bucket] -= 1
        finally:
            pieces.pop()
            tiles_used[kind] -= 1


def loop_course(
    loop: Loop,
    extra: Sequence[Piece] = (),
    *,
    plate_offsets: Sequence[tuple[int, int]] = STANDARD_SQUARE,
    title: str = "traxgen-perpetual",
) -> Course:
    """The course holding `loop`'s pieces and rails, plus `extra` pieces (a launch pad)."""
    plates = tuple(HexVector(y=y, x=x) for y, x in plate_offsets)
    every = (*loop.pieces, *extra)
    course = build_course(
        plate_world_positions=plates,
        tiles=world_placements(plates, [(p.kind, p.cell, p.rotation) for p in every]),
        title=title,
    )
    for p in every:
        course = _raised(course, plates, p.cell, p.height)
    n = len(loop.pieces)
    rails = tuple(
        RailConstructionData(
            _rail_end(course, plates, loop.pieces[i].cell, edge.direction),
            _rail_end(course, plates, loop.pieces[(i + 1) % n].cell, (edge.direction + 3) % 6),
            RailKind.STRAIGHT,
        )
        for i, edge in enumerate(loop.edges)
        if edge.how in (RAIL, CLIMB)
    )
    return dataclasses.replace(course, rail_construction_data=rails)


def inventory_errors(course: Course, inventory: Inventory = PRO_VERTICAL_STARTER_SET) -> list[str]:
    """The validator's ERRORs against `inventory`, less the goal rules a loop breaks by design."""
    return [
        f"{v.rule.name}: {v.message}"
        for v in validate(course, inventory)
        if v.severity is Severity.ERROR and v.rule not in LOOP_EXEMPT_RULES
    ]


def is_checker_loop(verdict: TrackVerdict) -> bool:
    """The checker walked only measured edges and came back to a doorway it had crossed."""
    return verdict.status is TrackStatus.INVALID and verdict.reason.startswith(LOOP_REASON)


def attach_starter(
    loop: Loop,
    *,
    plate_offsets: Sequence[tuple[int, int]] = STANDARD_SQUARE,
    inventory: Inventory = PRO_VERTICAL_STARTER_SET,
) -> tuple[Piece, Course] | None:
    """A launch pad beside one of the loop's merges that the checker walks into the loop,
    with the course; the lowest pad first, then cells in (y, x) order. None if no pad works.

    The pad's height is the merge's (a THREEWAY) or 6 above it (a CATCH's side entrance).
    """
    plates = tuple(HexVector(y=y, x=x) for y, x in plate_offsets)
    taken = {p.cell for p in loop.pieces}
    for i, edge in enumerate(loop.edges):
        if edge.how in (RAIL, CLIMB):
            start = loop.pieces[i].cell
            taken.update(_line(start, edge.direction, edge.length))
    options: list[tuple[int, int, int, int, Piece]] = []
    for merge in loop.pieces:
        if merge.kind not in MERGES:
            continue
        height = merge.height + (CATCH_STEP_GAP if merge.kind is TileKind.CATCH else 0)
        for side in range(6):
            cell = merge.cell.neighbor(side)
            if cell in taken or not _usable(plates, cell):
                continue
            for rotation in (0, 1):
                pad = Piece(TileKind.STARTER, cell, rotation, height)
                options.append((height, cell.y, cell.x, rotation, pad))
    for *_, pad in sorted(options, key=lambda o: o[:4]):
        course = loop_course(loop, (pad,), plate_offsets=plate_offsets)
        if is_checker_loop(check_course(course)) and not inventory_errors(course, inventory):
            return pad, course
    return None


def loop_key(loop: Loop) -> tuple:
    """Fewest pieces, then fewest rails, then the cannon's cell and rotation."""
    cannon = loop.pieces[0]
    return (len(loop.pieces), sum(loop.rails.values()), cannon.cell.y, cannon.cell.x,
            cannon.rotation)


def best_fed(loops: Sequence[Loop], count: int) -> list[tuple[Loop, Piece, Course]]:
    """Up to `count` loops a launch pad can feed, from the smallest size that has any, best
    first: a pad on the ground before a raised one (fewer unmeasured guesses), then
    `loop_key`."""
    fed: list[tuple[Loop, Piece, Course]] = []
    size = None
    for loop in loops:
        if size is not None and len(loop.pieces) > size and len(fed) >= count:
            break
        if not any(p.kind in MERGES for p in loop.pieces):
            continue
        attached = attach_starter(loop)
        if attached is not None:
            fed.append((loop, *attached))
            size = size or len(loop.pieces)
    fed.sort(key=lambda f: (f[1].height, loop_key(f[0])))
    return fed[:count]


def spare_goal(
    loop: Loop, pad: Piece, *, plate_offsets: Sequence[tuple[int, int]] = STANDARD_SQUARE
) -> tuple[Piece, Course] | None:
    """A GOAL_BASIN on a free cell touching nothing, so the play button has a goal to count
    (a single-pad course with none showed a pale button, s42-t4; #28), with the course;
    None if the checker's verdict would change."""
    plates = tuple(HexVector(y=y, x=x) for y, x in plate_offsets)
    busy = {p.cell for p in (*loop.pieces, pad)}
    for i, edge in enumerate(loop.edges):
        if edge.how in (RAIL, CLIMB):
            busy.update(_line(loop.pieces[i].cell, edge.direction, edge.length))
    for cell in sorted(_usable_cells(plates), key=lambda c: (c.y, c.x)):
        if cell in busy or any(n in busy for n in cell.neighbors()):
            continue
        goal = Piece(TileKind.GOAL_BASIN, cell, 0, 0)
        course = loop_course(loop, (pad, goal), plate_offsets=plate_offsets)
        if is_checker_loop(check_course(course)):
            return goal, course
    return None


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--max-pieces", type=int, default=6)
    parser.add_argument("--show", type=int, default=5, help="loops to print")
    parser.add_argument("--any-drop", action="store_true",
                        help="rails may fall any drop within 5/7/8, not only the played ones")
    parser.add_argument("--write", type=Path, help="write the best fed loop's course here")
    args = parser.parse_args(argv)

    drops = (
        {length: tuple(range(1, top + 1)) for length, top in RAIL_MAX_DROP.items()}
        if args.any_drop else None
    )
    loops = sorted(find_loops(max_pieces=args.max_pieces, drops=drops), key=loop_key)
    sizes = Counter(len(lp.pieces) for lp in loops)
    for size in sorted(sizes):
        print(f"{size} pieces: {sizes[size]} loop(s)")
    print(f"total: {len(loops)} loop(s) of up to {args.max_pieces} pieces, the cannon included")
    for loop in loops[: args.show]:
        print("  ", loop.describe())
    fed = best_fed(loops, args.show)
    print(f"fed by a launch pad, the checker answering 'loop': {len(fed)} shown, best first")
    for loop, pad, _course in fed:
        print("  ", loop.describe())
        print(f"     pad @({pad.cell.y},{pad.cell.x}) r{pad.rotation} h{pad.height}")
    if args.write and fed:
        args.write.parent.mkdir(parents=True, exist_ok=True)
        loop, pad, course = fed[0]
        spare = spare_goal(loop, pad)
        if spare is not None:
            goal, course = spare
            print(f"spare goal (reached by nothing) @({goal.cell.y},{goal.cell.x})")
        args.write.write_bytes(serialize_course(course))
        print(f"wrote {args.write}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
