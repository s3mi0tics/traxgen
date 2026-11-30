# Path: traxgen/traxgen/route_search.py
"""Grow a route outward from a launch pad, kept only if the checker and validator agree (s54).

Moved here from `scripts/search_routes.py` (s52-t18), which found 25,825
VALID routes up to three pieces with zero knowledge of the inventory. This
module adds the inventory as a real input -- the walk only grows a middle
piece the caller's `Inventory` holds, and never more of one kind than it
holds (vision.md's "Generation": the same graph, searched outward from the
starter, permutations pruned rather than listed). `scripts/search_routes.py`
is now a thin caller; `traxgen.__main__`'s `generate --search` is the other.

Which middle pieces exist is one registry, `MIDDLE_TRACKS`, grown rather than
branched on (`principle-model-the-domain`): add a piece here once its
`track_graph` rule is measured, and both callers pick it up for free.

Path: traxgen/traxgen/route_search.py
"""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from typing import TYPE_CHECKING

from traxgen.graph import goal_rotation_for
from traxgen.hex import HexVector
from traxgen.layout import WorldTile, build_course, world_placements
from traxgen.ring_board import is_buildable, under_toolbar
from traxgen.track_graph import CROSS_TRACKS, CURVE_TRACKS, TrackStatus, check_course
from traxgen.types import TileKind
from traxgen.validator import Severity, validate

if TYPE_CHECKING:
    from collections.abc import Iterator, Mapping, Sequence

    from traxgen.domain import Course
    from traxgen.inventory import Inventory

# Each measured middle piece's own two-sided track table (`track_graph.py`),
# in the order the walk tries them. Growing this is how a new piece joins the
# search -- no branch anywhere else in this module names a `TileKind`.
MIDDLE_TRACKS: Mapping[TileKind, Mapping[int, int]] = {
    TileKind.CURVE: CURVE_TRACKS,
    TileKind.CROSS: CROSS_TRACKS,
}

STARTER_PORTS = (0, 2, 4)  # at rotation 0 (#15)


@dataclass(frozen=True)
class Route:
    """World tiles in walk order: STARTER first, GOAL_RAIL last."""

    tiles: tuple[WorldTile, ...]

    @property
    def middle(self) -> tuple[WorldTile, ...]:
        return self.tiles[1:-1]

    def kinds(self) -> tuple[str, ...]:
        return tuple(k.name for k, _, _ in self.middle)


class NoRouteError(LookupError):
    """Raised by `generate_routes` when fewer than `wanted` routes exist."""

    def __init__(self, found: int, wanted: int) -> None:
        self.found = found
        self.wanted = wanted
        super().__init__(f"found {found} route(s), wanted {wanted}")


def _usable(plates: Sequence[HexVector], cell: HexVector) -> bool:
    return is_buildable(plates, cell) and not under_toolbar(cell)


def _steps(kind: TileKind, travel: int) -> Iterator[tuple[int, int]]:
    """(rotation, new travel) per rotation of `kind` that takes in a marble travelling `travel`.

    The marble enters by world side `(travel + 3) % 6`, piece side that minus
    the rotation; it leaves by the track's other end, turned back to world. A
    piece whose two tracks are both straight (the cross) can present the same
    world exit at more than one rotation; the `seen` guard collapses those to
    one, as the pre-move script did.
    """
    tracks = MIDDLE_TRACKS[kind]
    seen: set[int] = set()
    for rotation in range(6):
        side = (travel + 3 - rotation) % 6
        out = tracks.get(side)
        if out is None:
            continue
        leave = (out + rotation) % 6
        if kind is TileKind.CROSS and leave in seen:
            continue
        seen.add(leave)
        yield rotation, leave


def _all_routes(
    inventory: Inventory,
    plate_offsets: Sequence[tuple[int, int]],
    max_middle: int,
) -> Iterator[Route]:
    """Every route the inventory's budget allows, in walk order, unchecked.

    Pads in `(y, x)` order, each port (0, 2, 4), then `MIDDLE_TRACKS`'
    registration order, then rotation 0..5 -- the s52 script's own walk order,
    pinned by test. Nothing is yielded if the inventory lacks a STARTER or a
    GOAL_RAIL. A middle kind enters the walk only if the inventory holds it;
    a branch that would place more of a kind than the inventory holds is cut
    before it is grown. Cutting only removes routes, so the order among the
    routes that remain is unchanged.
    """
    if not inventory.has_tile(TileKind.STARTER) or not inventory.has_tile(TileKind.GOAL_RAIL):
        return
    plates = tuple(HexVector(y=y, x=x) for y, x in plate_offsets)
    middle_kinds = [kind for kind in MIDDLE_TRACKS if inventory.has_tile(kind)]
    budget: Counter[TileKind] = Counter({kind: inventory.tile_count(kind) for kind in middle_kinds})

    def walk(
        cell: HexVector, travel: int, tiles: list[WorldTile], used: set[HexVector]
    ) -> Iterator[Route]:
        nxt = cell.neighbor(travel)
        if nxt in used or not _usable(plates, nxt):
            return
        yield Route((*tiles, (TileKind.GOAL_RAIL, nxt, goal_rotation_for(travel))))
        if len(tiles) - 1 >= max_middle:
            return
        for kind in middle_kinds:
            if budget[kind] <= 0:
                continue
            for rotation, leave in _steps(kind, travel):
                budget[kind] -= 1
                yield from walk(nxt, leave, [*tiles, (kind, nxt, rotation)], used | {nxt})
                budget[kind] += 1

    pads = sorted(
        {p + HexVector(y=y, x=x) for p in plates for y in range(-6, 1) for x in range(6)},
        key=lambda c: (c.y, c.x),
    )
    for pad in pads:
        if not _usable(plates, pad):
            continue
        for port in STARTER_PORTS:
            yield from walk(pad, port, [(TileKind.STARTER, pad, 0)], {pad})


def _is_valid(route: Route, plate_offsets: Sequence[tuple[int, int]], inventory: Inventory) -> bool:
    """`check_course` says VALID and `validate` finds no ERROR -- `validate_strict`'s own rule."""
    course = course_of(route, plate_offsets=plate_offsets)
    if check_course(course).status is not TrackStatus.VALID:
        return False
    return not any(v.severity is Severity.ERROR for v in validate(course, inventory))


def search(
    inventory: Inventory,
    *,
    plate_offsets: Sequence[tuple[int, int]],
    max_middle: int,
) -> Iterator[Route]:
    """Every route the checker and the validator both accept, grown from the inventory."""
    for route in _all_routes(inventory, plate_offsets, max_middle):
        if _is_valid(route, plate_offsets, inventory):
            yield route


def course_of(
    route: Route,
    *,
    plate_offsets: Sequence[tuple[int, int]],
    title: str = "traxgen-route",
) -> Course:
    plates = tuple(HexVector(y=y, x=x) for y, x in plate_offsets)
    return build_course(
        plate_world_positions=plates,
        tiles=world_placements(plates, route.tiles),
        title=title,
    )


def order_key(route: Route) -> tuple:
    """Most pieces first, ties broken by the route's own tiles, stably and deterministically."""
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
    """The first `count` routes by `order_key`, each built as its own fresh course.

    Enumerates every budgeted candidate unchecked (the cost is in the walk,
    not the check -- 0.5s at depth 2, 2.1s at 3, 8.3s at 4, s52-t18), sorts by
    `order_key`, then checks lazily in that order and stops at `count`:
    filtering a sorted list keeps its order, and about 97% of candidates are
    VALID, so the first few checks usually suffice. Raises `NoRouteError` if
    fewer than `count` routes exist.
    """
    candidates = sorted(_all_routes(inventory, plate_offsets, max_middle), key=order_key)
    courses: list[Course] = []
    for route in candidates:
        if _is_valid(route, plate_offsets, inventory):
            courses.append(course_of(route, plate_offsets=plate_offsets))
            if len(courses) >= count:
                return courses
    raise NoRouteError(found=len(courses), wanted=count)
