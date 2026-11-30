# Path: traxgen/traxgen/route_search.py
"""Grow courses outward from a launch pad and keep the ones the checker calls VALID (s52-t18).

vision.md's "Generation": the same graph the checker walks, searched outward
from the starter -- place a piece whose way in matches the open exit, back up
at dead ends. A route is a launch pad at rotation 0, some middle pieces, and a
GOAL_RAIL facing the last exit. Which middle pieces exist is `MIDDLE_TRACKS`:
the kinds `track_graph` has a measured fixed-track rule for. Every tile sits on
a buildable cell (D066) that the app does not draw under its toolbar, so a
render can see the whole route.

A route is kept only when `check_course` says VALID and `validate` finds no
ERROR against the inventory -- exactly `validate_strict`'s rule. The search
never places more of a kind than the inventory holds; that cut only removes
routes, so the routes it keeps come in the same walk order as without it.

`under_toolbar` is the standard square's screen map (D100), so on any other
board it answers for cells the app may draw elsewhere. The command offers the
search on the standard square only.
"""

from __future__ import annotations

from collections import Counter
from collections.abc import Iterator, Mapping, Sequence
from dataclasses import dataclass
from itertools import islice
from types import MappingProxyType

from traxgen.domain import Course
from traxgen.graph import STARTER_INTRINSIC_PORTS, goal_rotation_for
from traxgen.hex import HexVector
from traxgen.inventory import Inventory
from traxgen.layout import WorldTile, build_course, world_placements
from traxgen.ring_board import is_buildable, under_toolbar
from traxgen.track_graph import CROSS_TRACKS, CURVE_TRACKS, TrackStatus, check_course
from traxgen.types import TileKind
from traxgen.validator import Severity, validate

# The middle pieces the search may place, each with its fixed tracks in its own
# frame (side in -> side out). Walk order follows this mapping's order. A new
# passive piece joins the search by joining this registry.
MIDDLE_TRACKS: Mapping[TileKind, Mapping[int, int]] = MappingProxyType(
    {TileKind.CURVE: CURVE_TRACKS, TileKind.CROSS: CROSS_TRACKS}
)

# The launch pad's ports at rotation 0 (#15), in walk order.
_PORTS = tuple(sorted(STARTER_INTRINSIC_PORTS))


class NoRouteError(LookupError):
    """Fewer routes exist than were asked for."""

    def __init__(self, found: int, wanted: int) -> None:
        super().__init__(f"found {found} VALID route(s), wanted {wanted}")
        self.found = found
        self.wanted = wanted


@dataclass(frozen=True)
class Route:
    """World tiles in walk order: STARTER (rotation 0) first, GOAL_RAIL last."""

    tiles: tuple[WorldTile, ...]

    @property
    def middle(self) -> tuple[WorldTile, ...]:
        return self.tiles[1:-1]


def _plates(plate_offsets: Sequence[tuple[int, int]]) -> tuple[HexVector, ...]:
    return tuple(HexVector(y=y, x=x) for y, x in plate_offsets)


def _steps(tracks: Mapping[int, int], travel: int) -> Iterator[tuple[int, int]]:
    """(rotation, new travel) per way through a piece entered while travelling `travel`.

    The marble enters by world side `(travel + 3) % 6`, piece side that minus
    the rotation, and leaves by the track's other end turned back to world.
    One rotation per way out: rotations that send the marble the same way
    (the CROSS's two straight tracks) are one route to the checker.
    """
    seen: set[int] = set()
    for rotation in range(6):
        out = tracks.get((travel + 3 - rotation) % 6)
        if out is None:
            continue
        leave = (out + rotation) % 6
        if leave in seen:
            continue
        seen.add(leave)
        yield rotation, leave


def _candidates(
    inventory: Inventory, plates: tuple[HexVector, ...], max_middle: int
) -> Iterator[Route]:
    """Every route within the inventory, unchecked, in walk order.

    Pads sorted (y, x), ports (0, 2, 4), then at each cell the goal first and
    `MIDDLE_TRACKS` order, rotation 0..5.
    """
    if not (inventory.has_tile(TileKind.STARTER) and inventory.has_tile(TileKind.GOAL_RAIL)):
        return
    middle = {k: t for k, t in MIDDLE_TRACKS.items() if inventory.has_tile(k)}

    def usable(cell: HexVector) -> bool:
        return is_buildable(plates, cell) and not under_toolbar(cell)

    def walk(
        cell: HexVector,
        travel: int,
        tiles: tuple[WorldTile, ...],
        used: frozenset[HexVector],
        left: Counter[TileKind],
    ) -> Iterator[Route]:
        nxt = cell.neighbor(travel)
        if nxt in used or not usable(nxt):
            return
        yield Route((*tiles, (TileKind.GOAL_RAIL, nxt, goal_rotation_for(travel))))
        if len(tiles) - 1 >= max_middle:
            return
        for kind, tracks in middle.items():
            if left[kind] == 0:
                continue
            spent = left.copy()
            spent[kind] -= 1
            for rotation, leave in _steps(tracks, travel):
                yield from walk(nxt, leave, (*tiles, (kind, nxt, rotation)), used | {nxt}, spent)

    budget = Counter({k: inventory.tile_count(k) for k in middle})
    pads = sorted(
        {p + HexVector(y=y, x=x) for p in plates for y in range(-6, 1) for x in range(6)},
        key=lambda c: (c.y, c.x),
    )
    for pad in pads:
        if not usable(pad):
            continue
        for port in _PORTS:
            yield from walk(pad, port, ((TileKind.STARTER, pad, 0),), frozenset({pad}), budget)


def course_of(
    route: Route, *, plate_offsets: Sequence[tuple[int, int]], title: str = "traxgen-route"
) -> Course:
    """The course holding `route` on the board `plate_offsets` names."""
    plates = _plates(plate_offsets)
    return build_course(
        plate_world_positions=plates, tiles=world_placements(plates, route.tiles), title=title
    )


def _is_valid(route: Route, inventory: Inventory, plate_offsets: Sequence[tuple[int, int]]) -> bool:
    course = course_of(route, plate_offsets=plate_offsets)
    if check_course(course).status is not TrackStatus.VALID:
        return False
    return not any(v.severity is Severity.ERROR for v in validate(course, inventory))


def search(
    inventory: Inventory, *, plate_offsets: Sequence[tuple[int, int]], max_middle: int
) -> Iterator[Route]:
    """Every VALID route with up to `max_middle` pieces between pad and goal, in walk order."""
    for route in _candidates(inventory, _plates(plate_offsets), max_middle):
        if _is_valid(route, inventory, plate_offsets):
            yield route


def order_key(route: Route) -> tuple:
    """The most middle pieces first, then pad (y, x), then the tiles themselves."""
    pad = route.tiles[0][1]
    return (
        -len(route.middle),
        pad.y,
        pad.x,
        tuple((k.value, c.y, c.x, r) for k, c, r in route.tiles),
    )


def generate_routes(
    inventory: Inventory,
    *,
    plate_offsets: Sequence[tuple[int, int]],
    max_middle: int,
    count: int = 1,
) -> list[Course]:
    """The first `count` VALID routes by `order_key`, as courses; NoRouteError if fewer exist.

    Almost every candidate is VALID, so they are sorted unchecked and checked
    in that order until `count` pass -- listing and sorting is most of the cost:
    filtering a sorted list keeps its order. Each course is its own build, so
    each is held to the whole inventory.
    """
    candidates = sorted(_candidates(inventory, _plates(plate_offsets), max_middle), key=order_key)
    valid = (r for r in candidates if _is_valid(r, inventory, plate_offsets))
    routes = list(islice(valid, count))
    if len(routes) < count:
        raise NoRouteError(found=len(routes), wanted=count)
    return [course_of(r, plate_offsets=plate_offsets) for r in routes]
