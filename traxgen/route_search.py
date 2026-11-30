"""Grow courses outward from a launch pad, keeping those the checker calls VALID (s52-t18, s54).

vision.md's "Generation": the same graph the checker walks, searched outward
from the starter -- place a piece whose way in matches the open exit, back up
at dead ends. The pieces are the passive tracks `track_graph` has measured and
the inventory holds (`MIDDLE_TRACKS`), and a GOAL_RAIL to end. The launch pad
sits at rotation 0 on a usable cell: buildable (D066) and off the app's
toolbar, so a render can see every tile.

Two ways in. `search` yields routes in the walk's own order, which the s52
script produced and `tests/test_route_search.py` pins. `generate_routes`
hands the command its courses: every budgeted candidate, sorted by
`order_key` (the most pieces first), checked lazily in that order and stopped
at `count`. Filtering a sorted list keeps its order, so the courses it returns
are the first `count` VALID ones in that order whatever the walk did. Each
candidate is kept only if `check_course` says VALID and `validate` finds no
ERROR -- `validate_strict`'s rule, applied before any file is written.

Path: traxgen/traxgen/route_search.py
"""

from __future__ import annotations

from collections import Counter
from collections.abc import Iterator, Mapping, Sequence
from dataclasses import dataclass
from types import MappingProxyType

from traxgen.domain import Course
from traxgen.graph import goal_rotation_for
from traxgen.hex import HexVector
from traxgen.inventory import Inventory
from traxgen.layout import WorldTile, build_course, world_placements
from traxgen.ring_board import is_buildable, under_toolbar
from traxgen.track_graph import CROSS_TRACKS, CURVE_TRACKS, TrackStatus, check_course
from traxgen.types import TileKind
from traxgen.validator import Severity, validate

STARTER_PORTS: tuple[int, ...] = (0, 2, 4)  # at rotation 0 (#15)

# The pieces a route may put between pad and goal, each with its measured
# tracks (piece side in -> piece side out). A new passive piece is one entry
# here, once `track_graph` has its rule. Order matters: the walk tries kinds
# in this order, and the pinned route order depends on it.
MIDDLE_TRACKS: Mapping[TileKind, Mapping[int, int]] = MappingProxyType(
    {TileKind.CURVE: CURVE_TRACKS, TileKind.CROSS: CROSS_TRACKS}
)


@dataclass(frozen=True)
class Route:
    """World tiles in walk order: STARTER (rotation 0) first, GOAL_RAIL last."""

    tiles: tuple[WorldTile, ...]

    @property
    def middle(self) -> tuple[WorldTile, ...]:
        return self.tiles[1:-1]


class NoRouteError(LookupError):
    """Fewer VALID routes exist than were asked for."""

    def __init__(self, *, found: int, wanted: int) -> None:
        self.found = found
        self.wanted = wanted
        super().__init__(f"found {found} VALID route(s), wanted {wanted}")


def _plates(plate_offsets: Sequence[tuple[int, int]]) -> tuple[HexVector, ...]:
    return tuple(HexVector(y=y, x=x) for y, x in plate_offsets)


def _usable(plates: Sequence[HexVector], cell: HexVector) -> bool:
    return is_buildable(plates, cell) and not under_toolbar(cell)


def _steps(kind: TileKind, travel: int) -> Iterator[tuple[int, int]]:
    """(rotation, new travel) per rotation of `kind` that takes in a marble travelling `travel`.

    The marble enters by world side `(travel + 3) % 6`, piece side that minus
    the rotation; it leaves by the track's other end, turned back to world.
    Two rotations that leave the same way are one way through (a CROSS's two
    tracks are both straight), so only the first is kept.
    """
    seen: set[int] = set()
    for rotation in range(6):
        side = (travel + 3 - rotation) % 6
        out = MIDDLE_TRACKS[kind].get(side)
        if out is None:
            continue
        leave = (out + rotation) % 6
        if leave in seen:
            continue
        seen.add(leave)
        yield rotation, leave


def _candidates(
    inventory: Inventory, plates: Sequence[HexVector], max_middle: int
) -> Iterator[Route]:
    """Every route the board and the inventory allow, unchecked, in walk order."""
    if not (inventory.has_tile(TileKind.STARTER) and inventory.has_tile(TileKind.GOAL_RAIL)):
        return
    kinds = [k for k in MIDDLE_TRACKS if inventory.has_tile(k)]
    budget = Counter({k: inventory.tile_count(k) for k in kinds})

    def walk(
        cell: HexVector,
        travel: int,
        tiles: list[WorldTile],
        used: set[HexVector],
        left: Counter[TileKind],
    ) -> Iterator[Route]:
        nxt = cell.neighbor(travel)
        if nxt in used or not _usable(plates, nxt):
            return
        yield Route((*tiles, (TileKind.GOAL_RAIL, nxt, goal_rotation_for(travel))))
        if len(tiles) - 1 >= max_middle:
            return
        for kind in kinds:
            if left[kind] == 0:
                continue
            for rotation, leave in _steps(kind, travel):
                yield from walk(
                    nxt,
                    leave,
                    [*tiles, (kind, nxt, rotation)],
                    used | {nxt},
                    left - Counter({kind: 1}),
                )

    pads = sorted(
        {p + HexVector(y=y, x=x) for p in plates for y in range(-6, 1) for x in range(6)},
        key=lambda c: (c.y, c.x),
    )
    for pad in pads:
        if not _usable(plates, pad):
            continue
        for port in STARTER_PORTS:
            yield from walk(pad, port, [(TileKind.STARTER, pad, 0)], {pad}, budget)


def _passes(course: Course, inventory: Inventory) -> bool:
    """`check_course` VALID and no ERROR from `validate` -- `validate_strict`'s rule."""
    if check_course(course).status is not TrackStatus.VALID:
        return False
    return not any(v.severity is Severity.ERROR for v in validate(course, inventory))


def course_of(
    route: Route, *, plate_offsets: Sequence[tuple[int, int]], title: str = "traxgen-route"
) -> Course:
    plates = _plates(plate_offsets)
    return build_course(
        plate_world_positions=plates, tiles=world_placements(plates, route.tiles), title=title
    )


def order_key(route: Route) -> tuple:
    """The most pieces first, then pad cell, then the tiles: a total order on routes."""
    pad = route.tiles[0][1]
    return (
        -len(route.middle),
        pad.y,
        pad.x,
        tuple((k.value, c.y, c.x, r) for k, c, r in route.tiles),
    )


def search(
    inventory: Inventory, *, plate_offsets: Sequence[tuple[int, int]], max_middle: int
) -> Iterator[Route]:
    """Every VALID route with up to `max_middle` pieces between pad and goal, in walk order.

    Pads sorted (y, x), ports 0, 2, 4, then `MIDDLE_TRACKS` order, then
    rotation 0..5. A kind is used no more times than `inventory` holds; the
    cut only removes routes, so the order of what remains is the walk's.
    """
    plates = _plates(plate_offsets)
    for route in _candidates(inventory, plates, max_middle):
        if _passes(course_of(route, plate_offsets=plate_offsets), inventory):
            yield route


def generate_routes(
    inventory: Inventory,
    *,
    plate_offsets: Sequence[tuple[int, int]],
    max_middle: int,
    count: int = 1,
) -> list[Course]:
    """The first `count` VALID courses in `order_key` order; a fresh inventory for each.

    Raises `NoRouteError` when fewer exist.
    """
    plates = _plates(plate_offsets)
    found: list[Course] = []
    for route in sorted(_candidates(inventory, plates, max_middle), key=order_key):
        course = course_of(route, plate_offsets=plate_offsets)
        if _passes(course, inventory):
            found.append(course)
            if len(found) == count:
                return found
    raise NoRouteError(found=len(found), wanted=count)
