# Path: traxgen/traxgen/route_search.py
"""Grow courses outward from a launch pad and keep the ones the checker calls VALID (s52-t18).

vision.md's "Generation": the same graph the checker walks, searched outward
from the starter -- place a piece whose way in matches the open exit, back up
at dead ends. A route is a launch pad at rotation 0, some middle pieces, and a
goal the last exit runs into: a GOAL_RAIL facing it, or a GOAL_BASIN turned so
one of its ways in faces it (s55-t8). Which middle pieces exist is
`MIDDLE_TRACKS`: the kinds `track_graph` has a measured track rule for, the
switches included, each read with its lever where it starts. Where two of a
route's pad's marbles reach one switch, the checker passes it only if every order
they can arrive in ends with every marble in a goal (D104; s59-t5, s59-t17).
Every tile sits on
a buildable cell (D066) that the app does not draw under its toolbar, so a
render can see the whole route.

A route is kept only when `check_course` says VALID and `validate` finds no
ERROR against the inventory -- exactly `validate_strict`'s rule. The search
never places more of a kind than the inventory holds; that cut only removes
routes, so the routes it keeps come in the same walk order as without it.

With `rails=True` a route may take a STRAIGHT rail out of its launch pad or
out of any CURVE along it, up to `max_rails` rails (s55-t14, t17), landing on
a piece in `RAIL_LANDINGS`. Each piece stands at the sum of the drops still
ahead of it, so the goal is at ground. Length and drop come only from
`RAIL_DROPS`, pairs a rail board played (s55-t11); the cells under a rail stay
empty. Off by default, so a search without it is the search it always was.

`under_toolbar` is the standard square's screen map (D100), so on any other
board it answers for cells the app may draw elsewhere. The command offers the
search on the standard square only.
"""

from __future__ import annotations

import dataclasses
import random
from collections import Counter
from collections.abc import Callable, Iterator, Mapping, Sequence
from dataclasses import dataclass
from functools import partial
from itertools import islice
from types import MappingProxyType

from traxgen.domain import (
    CellConstructionData,
    Course,
    LayerConstructionData,
    PillarConstructionData,
    RailConstructionData,
    RailConstructionExitIdentifier,
    TileTowerConstructionData,
    TileTowerTreeNodeData,
)
from traxgen.graph import STARTER_INTRINSIC_PORTS, goal_rotation_for
from traxgen.heights import LEVEL_RAISE, SMALL_HEIGHT
from traxgen.hex import HexVector
from traxgen.inventory import Inventory
from traxgen.layout import WorldTile, build_course, owning_plate, world_placements
from traxgen.ring_board import is_buildable, under_toolbar
from traxgen.track_graph import (
    CANNON_IN,
    CANNON_OUT,
    CROSS_TRACKS,
    CURVE_TRACKS,
    DROP_ENTRANCES,
    GOAL_BASIN_ENTRANCES,
    LEVEL_DROP_GAP,
    RAIL_PORT_Y,
    SWITCH_LEFT_TRACKS,
    SWITCH_RIGHT_TRACKS,
    THREEWAY_TRACKS,
    TrackStatus,
    check_course,
)
from traxgen.types import LayerKind, RailKind, TileKind
from traxgen.validator import Severity, validate

# The middle pieces the search may place, each with its tracks in its own frame
# (side in -> side out, None where the piece holds the marble). Walk order
# follows this mapping's order. A new passive piece joins the search by joining
# this registry. A switch's tracks are its lever's starting position, which is
# all one marble sees (D103, D104).
MIDDLE_TRACKS: Mapping[TileKind, Mapping[int, int | None]] = MappingProxyType(
    {
        TileKind.CURVE: CURVE_TRACKS,
        TileKind.CROSS: CROSS_TRACKS,
        TileKind.SWITCH_LEFT: SWITCH_LEFT_TRACKS,
        TileKind.SWITCH_RIGHT: SWITCH_RIGHT_TRACKS,
        TileKind.THREEWAY: THREEWAY_TRACKS,
        # In by side 2, out by 5 (D114); one-way.
        TileKind.CANNON: MappingProxyType({CANNON_IN: CANNON_OUT}),
    }
)

GOALS = (TileKind.GOAL_RAIL, TileKind.GOAL_BASIN)

# A launch-pad rail's length (hex distance) and the drops it may have, in small
# stackers: pairs a rail board played to a finish (s55-t11), the limits included.
RAIL_DROPS: Mapping[int, tuple[int, ...]] = MappingProxyType(
    {2: (0, 2, 5), 3: (0, 4, 7), 4: (0, 5, 8)}
)
# The pieces a rail has been played into (s55-t10, t11, t15). The app draws no
# rail to a GOAL_RAIL (s55-t15), so the search never lands one there.
RAIL_LANDINGS = frozenset({
    TileKind.GOAL_BASIN, TileKind.CURVE, TileKind.CROSS, TileKind.SWITCH_LEFT,
    TileKind.SWITCH_RIGHT,
})
# The pieces a rail has been played out of (s55-t10, t11, t15, t26).
RAIL_SOURCES = frozenset({TileKind.STARTER, TileKind.CURVE, TileKind.CANNON})
# A cannon's rail out, by length: the drops it was played with (s55-t26). A
# negative drop is a climb: the cannon lifts the marble 6 over 3 cells.
CANNON_RAILS: Mapping[int, tuple[int, ...]] = MappingProxyType({2: (0,), 3: (-6,)})
DEFAULT_MAX_RAILS = 1

# A transparent level (s55-t26, t29): a LARGE_LAYER whose tiles stand LEVEL_DROP_GAP
# small stackers up (its layer_height LEVEL_RAISE less, s55-t61), on three pillars
# at its level-local corners, the corpus' commonest triple. Its id
# follows the format's count from 1000 for non-base retainers (#5).
LEVEL_ID = 1000
LEVEL_PILLARS = ((-2, 2), (0, -2), (2, 0))
LEVEL_CELLS = tuple(
    (y, x) for y in range(-2, 3) for x in range(-2, 3) if abs(y + x) <= 2
)
# The drop pieces a level route may use, in walk order.
LEVEL_DROPS = (TileKind.DROP, TileKind.SPIRAL, TileKind.THREE_ENTRANCE_FUNNEL)
CATCH_EXIT = 2
# How far a rail falls onto a drop piece on a level: both played to a finish,
# while a rail rising 1 bounced back (s55-t28; read before s55-t61 as falls 1 and 2
# and flat, when a level tile was thought to stand at its layer_height).
LEVEL_RAIL_FALLS = (0, 1)
# The level's layer_height in small stackers: what the tiles on it stand at, less
# the raise every level gives its tiles (s55-t61). 6, the level s55-t26 played.
LEVEL_SMALL = LEVEL_DROP_GAP - LEVEL_RAISE

# The order kinds sort in, within a route's tiles. The kinds the search held
# before s55-t8 keep their old relative order (by TileKind value: CURVE, CROSS,
# GOAL_RAIL), and the newer ones sort after them, so a set the old search could
# fully serve hands out the same courses first.
KIND_RANK: Mapping[TileKind, int] = MappingProxyType({
    TileKind.STARTER: 0,
    TileKind.CURVE: 1,
    TileKind.CROSS: 2,
    TileKind.GOAL_RAIL: 3,
    TileKind.SWITCH_LEFT: 4,
    TileKind.SWITCH_RIGHT: 5,
    TileKind.GOAL_BASIN: 6,
    TileKind.THREEWAY: 7,
    TileKind.DROP: 8,
    TileKind.SPIRAL: 9,
    TileKind.THREE_ENTRANCE_FUNNEL: 10,
    TileKind.CATCH: 11,
    TileKind.CANNON: 12,
})


def basin_rotation(travel: int) -> int:
    """A GOAL_BASIN rotation that catches a marble travelling `travel`.

    It enters by world side (travel + 3) % 6 and is caught when that side,
    turned into the basin's frame, is one of its ways in (0, 2, 4): any rotation
    of the same parity. The lowest is taken; the others are the same route.
    """
    entered = (travel + 3) % 6
    return min(r for r in range(6) if (entered - r) % 6 in GOAL_BASIN_ENTRANCES)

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
    """World tiles in walk order: STARTER (rotation 0) first, a goal last."""

    tiles: tuple[WorldTile, ...]
    # (index, direction, drop) per STRAIGHT rail: it leaves tile `index` in
    # `direction` and lands on tile `index + 1`, `drop` small stackers lower.
    rails: tuple[tuple[int, int, int], ...] = ()
    # The level's centre when the route starts on one: then the launch pad and the
    # drop piece (the first two tiles) stand on it, and the CATCH below the drop.
    level: HexVector | None = None
    # Which of the first tiles stand on the level: the launch pad and the drop piece,
    # or the drop piece alone when a rail runs onto it from off the level (s55-t37).
    level_tiles: tuple[int, ...] = (0, 1)

    @property
    def middle(self) -> tuple[WorldTile, ...]:
        return self.tiles[1:-1]

    @property
    def heights(self) -> tuple[int, ...]:
        """Each tile's height: the drops of the rails still ahead of it, plus the level's
        for the two tiles on it, shifted so the lowest stands on the ground (a cannon's
        climb makes a drop negative, s55-t33)."""
        raw = [
            sum(drop for index, _, drop in self.rails if index >= i)
            + (LEVEL_DROP_GAP if self.level is not None and i < 2 else 0)
            for i in range(len(self.tiles))
        ]
        floor = min(raw) if self.level is None else 0
        return tuple(h - floor for h in raw)

    @property
    def rail(self) -> tuple[HexVector, HexVector, int, int] | None:
        """The launch pad's rail as (pad, first piece's cell, direction, drop), if it has one."""
        for index, direction, drop in self.rails:
            if index == 0:
                return (self.tiles[0][1], self.tiles[1][1], direction, drop)
        return None


def _plates(plate_offsets: Sequence[tuple[int, int]]) -> tuple[HexVector, ...]:
    return tuple(HexVector(y=y, x=x) for y, x in plate_offsets)


def _steps(tracks: Mapping[int, int | None], travel: int) -> Iterator[tuple[int, int]]:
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


def goal_rotation(goal: TileKind, travel: int) -> int:
    """The rotation of `goal` that catches a marble travelling `travel`."""
    return goal_rotation_for(travel) if goal is TileKind.GOAL_RAIL else basin_rotation(travel)


def usable_cell(plates: Sequence[HexVector], cell: HexVector) -> bool:
    """A cell a tile may stand on: buildable (D066) and clear of the toolbar (D100)."""
    return is_buildable(plates, cell) and not under_toolbar(cell)


def rail_moves(
    plates: Sequence[HexVector],
    cell: HexVector,
    travel: int,
    kind: TileKind,
    used: frozenset[HexVector],
) -> list[tuple[int, HexVector, frozenset[HexVector]]]:
    """Each STRAIGHT rail out of the `kind` piece on `cell` heading `travel`, by length then
    drop: (drop, the last cell under it, the cells under it). The piece it lands on goes one
    cell past the last. A cannon's rails are `CANNON_RAILS`, any other piece's `RAIL_DROPS`."""
    out = []
    for length, drops in (CANNON_RAILS if kind is TileKind.CANNON else RAIL_DROPS).items():
        under = [cell]
        for _ in range(length - 1):
            under.append(under[-1].neighbor(travel))
        if any(c in used or not usable_cell(plates, c) for c in under[1:]):
            continue
        out += [(drop, under[-1], frozenset(under[1:])) for drop in drops]
    return out


def _candidates(
    inventory: Inventory,
    plates: tuple[HexVector, ...],
    max_middle: int,
    rails: bool = False,
    max_rails: int = DEFAULT_MAX_RAILS,
    min_rails: int = 0,
    levels: bool = False,
) -> Iterator[Route]:
    """Every route within the inventory, unchecked, in walk order; with `min_rails`, only
    routes with at least that many rails (dropped before any check, which is the cost).

    Pads sorted (y, x), ports (0, 2, 4), then at each cell the goal first and
    `MIDDLE_TRACKS` order, rotation 0..5. With `rails`, after the flat ways on
    from a launch pad or a CURVE come its rails: length, then drop.
    """
    for _, routes in _starts(inventory, plates, max_middle, rails, max_rails, min_rails, levels):
        yield from routes()


# A start: the launch pad (or a level's centre) every route in it leaves from,
# and a thunk walking those routes in `_candidates`' order.
_Start = tuple[tuple[str, HexVector], Callable[[], Iterator[Route]]]


def _starts(
    inventory: Inventory,
    plates: tuple[HexVector, ...],
    max_middle: int,
    rails: bool,
    max_rails: int,
    min_rails: int,
    levels: bool,
) -> list[_Start]:
    """`_candidates` cut by where routes leave from: one start per usable launch pad (its
    flat ports, then its rails), then one per level centre, in walk order. Listing the
    starts walks nothing, so a caller can pick a few and walk only those (s55-t41)."""
    goals = [k for k in GOALS if inventory.has_tile(k)]
    if not (inventory.has_tile(TileKind.STARTER) and goals):
        return []
    middle = {k: t for k, t in MIDDLE_TRACKS.items() if inventory.has_tile(k)}
    rail_limit = max_rails if rails else 0

    def usable(cell: HexVector) -> bool:
        return usable_cell(plates, cell)

    def walk(
        cell: HexVector,
        travel: int,
        tiles: tuple[WorldTile, ...],
        used: frozenset[HexVector],
        left: Counter[TileKind],
        taken: tuple[tuple[int, int, int], ...] = (),
        only: frozenset[TileKind] | None = None,
        level: HexVector | None = None,
        on_level: tuple[int, ...] = (0, 1),
    ) -> Iterator[Route]:
        nxt = cell.neighbor(travel)
        if nxt in used or not usable(nxt):
            return
        for goal in goals:
            if only is not None and goal not in only:
                continue
            rotation = goal_rotation(goal, travel)
            if len(taken) >= min_rails:
                yield Route((*tiles, (goal, nxt, rotation)), taken, level, on_level)
        if len(tiles) - 1 >= max_middle:
            return
        for kind, tracks in middle.items():
            if left[kind] == 0 or (only is not None and kind not in only):
                continue
            spent = left.copy()
            spent[kind] -= 1
            for rotation, leave in _steps(tracks, travel):
                here = (*tiles, (kind, nxt, rotation))
                yield from walk(
                    nxt, leave, here, used | {nxt}, spent, taken, None, level, on_level
                )
                if kind in RAIL_SOURCES and level is None:
                    yield from rail_out(nxt, leave, here, used | {nxt}, spent, taken)

    def rail_out(
        start: HexVector,
        travel: int,
        tiles: tuple[WorldTile, ...],
        used: frozenset[HexVector],
        left: Counter[TileKind],
        taken: tuple[tuple[int, int, int], ...],
    ) -> Iterator[Route]:
        if len(taken) >= rail_limit:
            return
        for drop, last, under in rail_moves(plates, start, travel, tiles[-1][0], used):
            yield from walk(
                last, travel, tiles, used | under, left,
                (*taken, (len(tiles) - 1, travel, drop)), RAIL_LANDINGS,
            )

    def level_routes(centre: HexVector) -> Iterator[Route]:
        """A launch pad one cell out from a level's centre, a drop piece beside it at the
        level's edge, the CATCH below that, then the ground walk out of the CATCH's side 2,
        the layout s55-t26 played (`drop_side2_adjacent`)."""
        footprint = {centre + HexVector(y=y, x=x) for y, x in LEVEL_CELLS}
        pillars = [centre + HexVector(y=y, x=x) for y, x in LEVEL_PILLARS]
        if not all(usable(c) for c in pillars) or not all(usable(c) for c in footprint):
            return
        for port in _PORTS:
            pad = centre.neighbor(port)
            spot = pad.neighbor(port)
            entered = (port + 3) % 6
            for kind in LEVEL_DROPS:
                if not inventory.has_tile(kind):
                    continue
                rotation = min(
                    r for r in range(6) if (entered - r) % 6 in DROP_ENTRANCES[kind]
                )
                for out in range(6):
                    tiles = (
                        (TileKind.STARTER, pad, 0),
                        (kind, spot, rotation),
                        (TileKind.CATCH, spot, (out - CATCH_EXIT) % 6),
                    )
                    yield from walk(
                        spot, out, tiles, frozenset(footprint | set(pillars)), budget,
                        (), None, centre,
                    )
        if rails:
            yield from rail_fed_level(centre, footprint, pillars)

    def rail_fed_level(
        centre: HexVector, footprint: set[HexVector], pillars: list[HexVector]
    ) -> Iterator[Route]:
        """A launch pad off the level, LEVEL_DROP_GAP + fall up, its short rail falling onto a
        drop piece at the level's edge (s55-t28: falls 0 and 1 finished, rising 1 bounced)."""
        blocked = footprint | set(pillars)
        corners = {centre + HexVector(y=y, x=x) for y, x in LEVEL_PILLARS}
        for spot in sorted(footprint - corners, key=lambda c: (c.y, c.x)):
            for away in range(6):
                between = spot.neighbor(away)
                pad = between.neighbor(away)
                if between in blocked or pad in blocked or not usable(between) or not usable(pad):
                    continue
                port = (away + 3) % 6  # the pad's port faces back toward the spot
                if port not in _PORTS:
                    continue
                entered = away  # the marble arrives at the spot from the `away` side
                for kind in LEVEL_DROPS:
                    if not inventory.has_tile(kind):
                        continue
                    turns = [r for r in range(6) if (entered - r) % 6 in DROP_ENTRANCES[kind]]
                    if not turns:
                        continue
                    for fall in LEVEL_RAIL_FALLS:
                        for out in range(6):
                            tiles = (
                                (TileKind.STARTER, pad, 0),
                                (kind, spot, min(turns)),
                                (TileKind.CATCH, spot, (out - CATCH_EXIT) % 6),
                            )
                            yield from walk(
                                spot, out, tiles, frozenset(blocked | {between, pad}), budget,
                                ((0, port, fall),), None, centre, (1,),
                            )

    budget = Counter({k: inventory.tile_count(k) for k in middle})
    pads = sorted(
        {p + HexVector(y=y, x=x) for p in plates for y in range(-6, 1) for x in range(6)},
        key=lambda c: (c.y, c.x),
    )
    def from_pad(pad: HexVector) -> Iterator[Route]:
        launch = ((TileKind.STARTER, pad, 0),)
        for port in _PORTS:
            yield from walk(pad, port, launch, frozenset({pad}), budget)
        if not rails:
            return
        for port in _PORTS:
            yield from rail_out(pad, port, launch, frozenset({pad}), budget, ())

    starts: list[_Start] = [
        (("pad", pad), partial(from_pad, pad)) for pad in pads if usable(pad)
    ]
    if levels and inventory.has_tile(TileKind.CATCH):
        starts += [(("level", centre), partial(level_routes, centre)) for centre in pads]
    return starts


def course_of(
    route: Route, *, plate_offsets: Sequence[tuple[int, int]], title: str = "traxgen-route"
) -> Course:
    """The course holding `route` on the board `plate_offsets` names."""
    plates = _plates(plate_offsets)
    if route.level is not None:
        return _with_level(route, plates, title)
    course = build_course(
        plate_world_positions=plates, tiles=world_placements(plates, route.tiles), title=title
    )
    if not route.rails:
        return course
    for (_, cell, _), height in zip(route.tiles, route.heights, strict=True):
        course = _raised(course, plates, cell, height)
    return dataclasses.replace(
        course,
        rail_construction_data=tuple(
            RailConstructionData(
                _rail_end(course, plates, route.tiles[index][1], direction),
                _rail_end(course, plates, route.tiles[index + 1][1], (direction + 3) % 6),
                RailKind.STRAIGHT,
            )
            for index, direction, _ in route.rails
        ),
    )


def _with_level(route: Route, plates: Sequence[HexVector], title: str) -> Course:
    """The course for a route starting on a level: its first two tiles on the level, the
    rest on the baseplates, and the level on three pillars."""
    assert route.level is not None
    centre = route.level
    up = set(route.level_tiles)
    base_tiles = [t for i, t in enumerate(route.tiles) if i not in up]
    course = build_course(
        plate_world_positions=plates, tiles=world_placements(plates, base_tiles), title=title,
    )
    for i, (_, cell, _) in enumerate(route.tiles):
        if i not in up and route.heights[i]:
            course = _raised(course, plates, cell, route.heights[i])
    on_level = tuple(
        CellConstructionData(
            HexVector(y=cell.y - centre.y, x=cell.x - centre.x),
            TileTowerTreeNodeData(0, TileTowerConstructionData(
                kind=kind, height_in_small_stacker=0, hex_rotation=rotation,
            )),
        )
        for i, (kind, cell, rotation) in enumerate(route.tiles) if i in up
    )
    layers = list(course.layer_construction_data)
    layers.append(LayerConstructionData(
        LEVEL_ID, LayerKind.LARGE_LAYER, LEVEL_SMALL * SMALL_HEIGHT, centre, on_level,
    ))
    pillars = []
    for y, x in LEVEL_PILLARS:
        found = owning_plate(plates, centre + HexVector(y=y, x=x))
        assert found is not None
        index, local = found
        pillars.append(PillarConstructionData(
            layers[index].layer_id, local, LEVEL_ID, HexVector(y=y, x=x),
        ))
    def end(index: int, world_dir: int) -> RailConstructionExitIdentifier:
        cell = route.tiles[index][1]
        if index in up:
            local = HexVector(y=cell.y - centre.y, x=cell.x - centre.x)
            return RailConstructionExitIdentifier(LEVEL_ID, local, (2 - world_dir) % 6, RAIL_PORT_Y)
        return _rail_end(course, plates, cell, world_dir)

    rails = tuple(
        RailConstructionData(end(i, d), end(i + 1, (d + 3) % 6), RailKind.STRAIGHT)
        for i, d, _ in route.rails
    )
    return dataclasses.replace(
        course, layer_construction_data=tuple(layers), pillar_construction_data=tuple(pillars),
        rail_construction_data=rails,
    )


def _rail_end(
    course: Course, plates: Sequence[HexVector], cell: HexVector, world_dir: int
) -> RailConstructionExitIdentifier:
    """A rail end on `cell`'s side facing `world_dir`: the plate's layer, the plate-local cell,
    the format's edge for that side ((2 - s) % 6, s52-t9), at a ground port's height."""
    found = owning_plate(plates, cell)
    assert found is not None
    index, local = found
    return RailConstructionExitIdentifier(
        retainer_id=course.layer_construction_data[index].layer_id,
        cell_local_hex_pos=local,
        side_hex_rot=(2 - world_dir) % 6,
        exit_local_pos_y=RAIL_PORT_Y,
    )


def _raised(course: Course, plates: Sequence[HexVector], cell: HexVector, height: int) -> Course:
    """`course` with the tile on `cell` standing `height` small stackers up."""
    if height == 0:
        return course
    found = owning_plate(plates, cell)
    assert found is not None
    index, local = found
    layer = course.layer_construction_data[index]
    cells = []
    for c in layer.cell_construction_datas:
        if c.local_hex_position == local:
            node = c.tree_node_data
            data = dataclasses.replace(node.construction_data, height_in_small_stacker=height)
            node = dataclasses.replace(node, construction_data=data)
            c = dataclasses.replace(c, tree_node_data=node)
        cells.append(c)
    layers = list(course.layer_construction_data)
    layers[index] = dataclasses.replace(layer, cell_construction_datas=tuple(cells))
    return dataclasses.replace(course, layer_construction_data=tuple(layers))


def _is_valid(route: Route, inventory: Inventory, plate_offsets: Sequence[tuple[int, int]]) -> bool:
    course = course_of(route, plate_offsets=plate_offsets)
    if check_course(course).status is not TrackStatus.VALID:
        return False
    return not any(v.severity is Severity.ERROR for v in validate(course, inventory))


def search(
    inventory: Inventory,
    *,
    plate_offsets: Sequence[tuple[int, int]],
    max_middle: int,
    rails: bool = False,
    max_rails: int = DEFAULT_MAX_RAILS,
    min_rails: int = 0,
    levels: bool = False,
) -> Iterator[Route]:
    """Every VALID route with up to `max_middle` pieces between pad and goal, in walk order."""
    for route in _candidates(
        inventory, _plates(plate_offsets), max_middle, rails, max_rails, min_rails, levels
    ):
        if _is_valid(route, inventory, plate_offsets):
            yield route


def order_key(route: Route) -> tuple:
    """The most middle pieces first, fewer rails first, then pad (y, x), then the tiles
    (kinds by `KIND_RANK`), then the rails."""
    pad = route.tiles[0][1]
    return (
        -len(route.middle),
        len(route.rails),
        route.level is not None,
        pad.y,
        pad.x,
        tuple((KIND_RANK[k], c.y, c.x, r) for k, c, r in route.tiles),
        route.rails,
    )


def generate_routes(
    inventory: Inventory,
    *,
    plate_offsets: Sequence[tuple[int, int]],
    max_middle: int,
    count: int = 1,
    rails: bool = False,
    max_rails: int = DEFAULT_MAX_RAILS,
    levels: bool = False,
) -> list[Course]:
    """The first `count` VALID routes by `order_key`, as courses; NoRouteError if fewer exist.

    Almost every candidate is VALID, so they are sorted unchecked and checked
    in that order until `count` pass -- listing and sorting is most of the cost:
    filtering a sorted list keeps its order. Each course is its own build, so
    each is held to the whole inventory.
    """
    candidates = sorted(
        _candidates(inventory, _plates(plate_offsets), max_middle, rails, max_rails, 0, levels),
        key=order_key,
    )
    valid = (r for r in candidates if _is_valid(r, inventory, plate_offsets))
    routes = list(islice(valid, count))
    if len(routes) < count:
        raise NoRouteError(found=len(routes), wanted=count)
    return [course_of(r, plate_offsets=plate_offsets) for r in routes]


def sample_routes(
    inventory: Inventory,
    *,
    plate_offsets: Sequence[tuple[int, int]],
    max_middle: int,
    n: int,
    rails: bool = False,
    max_rails: int = DEFAULT_MAX_RAILS,
    min_rails: int = 0,
    levels: bool = False,
    accept: Callable[[Route], bool] = lambda _r: True,
    check: Callable[[Route], bool] = lambda _r: True,
    seed: int | None = None,
) -> list[Route]:
    """Up to `n` VALID routes that `accept` and `check` pass, each from a different start
    (launch pad or level), spread evenly over the starts, the middle kinds and the rail
    counts, and as long as each start allows.

    Walks only the starts it visits, never the whole candidate list (s55-t41). Pick
    `i` comes from start `i * len(starts) // n`, or the first later start not yet
    taken that has a pick. A start's pick is its first route by `kind_spread_key`
    that `accept` passes, the checker and validator call VALID, and `check` passes:
    the most middle pieces first, then the route holding the kind the picks so far
    use least (s55-t55: by `order_key` alone, every depth-3 pick was curves), then
    the rail count the picks so far use least (s59-t2: a rail adds no middle piece
    and no kind, so a `rails` sample picked only flat routes), then `order_key`. So a
    pick is the deepest its start reaches. `accept` sees every route of a visited
    start, so it should be cheap; `check` sees only the routes considered as picks. A
    first pass takes only starts reaching `max_middle`; if that leaves fewer than `n`,
    a second takes shallower ones. Fewer than `n` when fewer starts have a pick.

    Deterministic for a given `seed`. Without one the picks are those above. With one
    (s59-t2: a night's rounds with the same flags drew the same courses), the picks
    are shifted along the starts by a seeded amount, and a start's last ties are broken
    in a seeded shuffle of `order_key`'s order, so two seeds draw different routes.
    """
    starts = _starts(
        inventory, _plates(plate_offsets), max_middle, rails, max_rails, min_rails, levels
    )
    # Per visited start: its accepted routes in `order_key` order, each with its middle
    # kinds, and the rank that breaks its last ties (`order_key`'s, or seeded).
    pools: dict[int, list[tuple[Route, frozenset[TileKind]]]] = {}
    ties: dict[int, list[int]] = {}
    passed: dict[Route, bool] = {}
    used: Counter[TileKind] = Counter()
    rails_used: Counter[int] = Counter()
    shift = random.Random(seed).randrange(len(starts)) if seed is not None and starts else 0

    def good(route: Route) -> bool:
        if route not in passed:
            passed[route] = _is_valid(route, inventory, plate_offsets) and check(route)
        return passed[route]

    def pick(i: int) -> Route | None:
        if i not in pools:
            pools[i] = [
                (r, frozenset(k for k, _, _ in r.middle))
                for r in sorted((r for r in starts[i][1]() if accept(r)), key=order_key)
            ]
            ties[i] = list(range(len(pools[i])))
            if seed is not None:
                random.Random(f"{seed}:{i}").shuffle(ties[i])
        ranked = sorted(
            range(len(pools[i])),
            key=lambda j: (-len(pools[i][j][0].middle), kind_spread_key(used, pools[i][j][1]),
                           rails_used[len(pools[i][j][0].rails)], ties[i][j]),
        )
        return next((pools[i][j][0] for j in ranked if good(pools[i][j][0])), None)

    picks: dict[int, Route] = {}
    for full_depth in (True, False):
        for k in range(n):
            if len(picks) >= n:
                break
            first = k * len(starts) // n + shift
            for j in range(first, first + len(starts)):
                i = j % len(starts)
                if i in picks:
                    continue
                route = pick(i)
                if route is not None and (not full_depth or len(route.middle) == max_middle):
                    picks[i] = route
                    used.update({kind for kind, _, _ in route.middle})
                    rails_used[len(route.rails)] += 1
                    break
    return list(picks.values())


def kind_spread_key(used: Mapping[TileKind, int], kinds: frozenset[TileKind]) -> tuple:
    """How novel a route's middle kinds are against the picks so far, lowest first: its
    least-used kind's use (`KIND_RANK` at a tie), then its kinds' uses together. A
    route with no middle piece ranks last."""
    rarest = min(((used.get(k, 0), KIND_RANK[k]) for k in kinds), default=(len(KIND_RANK), 0))
    return (rarest, sum(used.get(k, 0) for k in kinds))
