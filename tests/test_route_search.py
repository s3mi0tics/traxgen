"""The route search: every route re-checked, the walk order pinned, the inventory obeyed (s54).

Path: traxgen/tests/test_route_search.py
"""

from __future__ import annotations

import dataclasses
import hashlib
import time
from collections import Counter
from itertools import islice

import pytest

from traxgen.boards import STANDARD_SQUARE
from traxgen.domain import Course
from traxgen.graph import placed_tiles
from traxgen.heights import tile_heights
from traxgen.hex import HexVector
from traxgen.inventory import PRO_VERTICAL_STARTER_SET, Inventory
from traxgen.ring_board import is_buildable, under_toolbar
from traxgen.route_search import (
    GOALS,
    KIND_RANK,
    LEVEL_CELLS,
    LEVEL_ID,
    LEVEL_PILLARS,
    MIDDLE_TRACKS,
    RAIL_DROPS,
    RAIL_LANDINGS,
    RAIL_SOURCES,
    NoRouteError,
    Route,
    _candidates,
    _steps,
    basin_rotation,
    course_of,
    generate_routes,
    goal_rotation,
    kind_spread_key,
    order_key,
    rail_moves,
    sample_routes,
    search,
    usable_cell,
)
from traxgen.serializer import serialize_course
from traxgen.track_graph import (
    DROP_ENTRANCES,
    GOAL_BASIN_ENTRANCES,
    LEVEL_DROP_GAP,
    TrackStatus,
    check_course,
)
from traxgen.types import TileKind
from traxgen.validator import validate_strict

PLATES = tuple(HexVector(y=y, x=x) for y, x in STANDARD_SQUARE)

# sha256 over the depth-2 routes' tiles, taken once from the s52 script
# (scripts/search_routes.py at 0e92692) before the search moved into the library.
S52_DEPTH_2_ROUTES = 6441
S52_DEPTH_2_SHA256 = "15b6d3f060a4d211b958a49495230a9ce18462136432b7673f2c1ef03dcd478a"


def tiles_digest(routes: list[Route]) -> str:
    rows = [[(k.name, c.y, c.x, r) for k, c, r in route.tiles] for route in routes]
    return hashlib.sha256(repr(rows).encode()).hexdigest()


def with_tiles(tiles: dict[TileKind, int]) -> Inventory:
    return dataclasses.replace(PRO_VERTICAL_STARTER_SET, tiles=tiles)


def middle_count(course: Course) -> int:
    return len(list(placed_tiles(course))) - 2


# The kinds the s52 search held: with only these, it must still find the s52
# routes in the s52 order (s55-t8 added switches and the goal basin).
S52_KINDS = with_tiles({
    TileKind.STARTER: 1, TileKind.CURVE: 28, TileKind.CROSS: 4, TileKind.GOAL_RAIL: 1,
})


@pytest.fixture(scope="module")
def routes(depth_2_routes: tuple[Route, ...]) -> tuple[Route, ...]:
    """conftest.py builds it once per test process (s57-t16)."""
    return depth_2_routes


def test_the_search_finds_the_s52_routes_in_the_s52_order() -> None:
    s52 = list(search(S52_KINDS, plate_offsets=STANDARD_SQUARE, max_middle=2))
    assert len(s52) == S52_DEPTH_2_ROUTES
    assert tiles_digest(s52) == S52_DEPTH_2_SHA256


def test_every_route_is_valid_by_the_checker_and_the_validator(routes: list[Route]) -> None:
    for route in routes[:: max(1, len(routes) // 200)]:
        course = course_of(route, plate_offsets=STANDARD_SQUARE)
        assert check_course(course).status is TrackStatus.VALID
        validate_strict(course, PRO_VERTICAL_STARTER_SET)


def test_a_route_is_a_pad_then_middle_pieces_then_a_goal(routes: list[Route]) -> None:
    for route in routes:
        assert route.tiles[0][0] is TileKind.STARTER and route.tiles[0][2] == 0
        assert route.tiles[-1][0] in GOALS
        assert route.middle == route.tiles[1:-1]


def test_a_route_never_reuses_a_cell_and_every_cell_is_on_screen(routes: list[Route]) -> None:
    used: set[HexVector] = set()
    for route in routes:
        assert all(k in MIDDLE_TRACKS for k, _, _ in route.middle)
        cells = [c for _, c, _ in route.tiles]
        assert len(cells) == len(set(cells))
        used.update(cells)
    # Every cell any route uses, each asked once (s57-t16: asked per route, 16 s).
    assert all(is_buildable(PLATES, c) and not under_toolbar(c) for c in used)


def test_a_cross_is_ridden_straight_and_offered_once_per_way(routes: list[Route]) -> None:
    """The cross's two tracks send a marble the same way, so one rotation stands for both."""
    shapes: Counter[tuple[tuple[TileKind, HexVector], ...]] = Counter()
    for route in routes:
        cells = [c for _, c, _ in route.tiles]
        for i, (kind, cell, _) in enumerate(route.tiles):
            if kind is TileKind.CROSS:
                assert cell - cells[i - 1] == cells[i + 1] - cell
        shapes[tuple((k, c) for k, c, _ in route.tiles)] += 1
    assert max(shapes.values()) == 1


def test_generate_routes_is_the_sorted_search_checked_lazily(routes: list[Route]) -> None:
    """Sorting the unchecked candidates and checking in order equals checking, then sorting."""
    courses = generate_routes(
        PRO_VERTICAL_STARTER_SET, plate_offsets=STANDARD_SQUARE, max_middle=2, count=5
    )
    expected = sorted(routes, key=order_key)[:5]
    assert [serialize_course(c) for c in courses] == [
        serialize_course(course_of(r, plate_offsets=STANDARD_SQUARE)) for r in expected
    ]


def test_generate_routes_hands_out_the_most_pieces_first() -> None:
    courses = generate_routes(
        PRO_VERTICAL_STARTER_SET, plate_offsets=STANDARD_SQUARE, max_middle=2, count=5
    )
    counts = [middle_count(c) for c in courses]
    assert counts[0] == 2
    assert counts == sorted(counts, reverse=True)


def test_asking_for_more_routes_than_exist_raises() -> None:
    """270 launch pad -> goal rail routes, and as many ending in the goal basin (s55-t8)."""
    with pytest.raises(NoRouteError) as exc:
        generate_routes(
            PRO_VERTICAL_STARTER_SET, plate_offsets=STANDARD_SQUARE, max_middle=0, count=1000
        )
    assert (exc.value.found, exc.value.wanted) == (540, 1000)


# --- switches and the goal basin (s55-t8) ---------------------------------------


def test_the_full_set_reaches_every_piece_the_checker_knows(routes: list[Route]) -> None:
    kinds = Counter(k for r in routes for k, _, _ in r.tiles)
    for kind in (TileKind.SWITCH_LEFT, TileKind.SWITCH_RIGHT, TileKind.GOAL_BASIN):
        assert kinds[kind] > 0


def test_every_switch_and_basin_route_is_valid(routes: list[Route]) -> None:
    new = [r for r in routes if {k for k, _, _ in r.tiles} & {
        TileKind.SWITCH_LEFT, TileKind.SWITCH_RIGHT, TileKind.GOAL_BASIN}]
    for route in new[:: max(1, len(new) // 300)]:
        course = course_of(route, plate_offsets=STANDARD_SQUARE)
        assert check_course(course).status is TrackStatus.VALID
        validate_strict(course, PRO_VERTICAL_STARTER_SET)


def test_a_switch_is_never_entered_by_the_side_that_holds() -> None:
    """In its own frame SWITCH_LEFT holds by 4, SWITCH_RIGHT by 0 (D103)."""
    for kind, holds in ((TileKind.SWITCH_LEFT, 4), (TileKind.SWITCH_RIGHT, 0)):
        tracks = MIDDLE_TRACKS[kind]
        for travel in range(6):
            for rotation, _ in _steps(tracks, travel):
                assert (travel + 3 - rotation) % 6 != holds


@pytest.mark.parametrize("travel", range(6))
def test_a_basin_faces_a_way_in_to_the_marble(travel: int) -> None:
    rotation = basin_rotation(travel)
    assert ((travel + 3) % 6 - rotation) % 6 in GOAL_BASIN_ENTRANCES


def test_a_basin_only_palette_ends_every_route_in_the_basin() -> None:
    basin = with_tiles({TileKind.STARTER: 1, TileKind.CURVE: 2, TileKind.GOAL_BASIN: 1})
    found = list(search(basin, plate_offsets=STANDARD_SQUARE, max_middle=1))
    assert found and all(r.tiles[-1][0] is TileKind.GOAL_BASIN for r in found)


def test_the_old_kinds_sort_before_the_new_ones_at_a_tie() -> None:
    assert [KIND_RANK[k] for k in (TileKind.CURVE, TileKind.CROSS, TileKind.GOAL_RAIL)] == sorted(
        KIND_RANK[k] for k in (TileKind.CURVE, TileKind.CROSS, TileKind.GOAL_RAIL)
    )
    old = max(KIND_RANK[k] for k in (TileKind.CURVE, TileKind.CROSS, TileKind.GOAL_RAIL))
    assert all(KIND_RANK[k] > old for k in (
        TileKind.SWITCH_LEFT, TileKind.SWITCH_RIGHT, TileKind.GOAL_BASIN))


def test_the_search_never_places_more_of_a_kind_than_the_inventory_holds() -> None:
    """One CROSS and no CURVE: at most one CROSS per route, and never a CURVE."""
    one_cross = with_tiles({TileKind.STARTER: 1, TileKind.CROSS: 1, TileKind.GOAL_RAIL: 1})
    found = list(search(one_cross, plate_offsets=STANDARD_SQUARE, max_middle=3))
    assert any(TileKind.CROSS in [k for k, _, _ in r.middle] for r in found)
    for route in found:
        kinds = Counter(k for k, _, _ in route.middle)
        assert kinds[TileKind.CROSS] <= 1 and kinds[TileKind.CURVE] == 0
    courses = generate_routes(one_cross, plate_offsets=STANDARD_SQUARE, max_middle=3, count=5)
    assert middle_count(courses[0]) == 1
    for course in courses:
        kinds = Counter(t.kind for t in placed_tiles(course))
        assert kinds[TileKind.CROSS] <= 1 and kinds[TileKind.CURVE] == 0


def test_no_goal_in_the_inventory_means_no_route() -> None:
    no_goal = with_tiles({TileKind.STARTER: 1, TileKind.CURVE: 4, TileKind.CROSS: 4})
    assert list(search(no_goal, plate_offsets=STANDARD_SQUARE, max_middle=2)) == []
    with pytest.raises(NoRouteError) as exc:
        generate_routes(no_goal, plate_offsets=STANDARD_SQUARE, max_middle=2)
    assert exc.value.found == 0


# --- a raised launch pad down a rail (s55-t14) -----------------------------------


@pytest.fixture(scope="module")
def rail_routes(depth_1_rail_routes: tuple[Route, ...]) -> list[Route]:
    return [r for r in depth_1_rail_routes if r.rail is not None]


def test_without_rails_no_route_has_a_rail(routes: list[Route]) -> None:
    assert all(r.rail is None for r in routes)


def test_rail_routes_use_only_measured_lengths_drops_and_landings(
    rail_routes: list[Route],
) -> None:
    assert rail_routes
    for route in rail_routes:
        pad, first, direction, drop = route.rail
        length = max(abs(pad.y - first.y), abs(pad.x - first.x),
                     abs(pad.y - first.y + pad.x - first.x))
        assert drop in RAIL_DROPS[length]
        assert route.tiles[1][1] == first and route.tiles[1][0] in RAIL_LANDINGS
        cell = pad
        for _ in range(length - 1):
            cell = cell.neighbor(direction)
            assert cell not in {c for _, c, _ in route.tiles}


def test_every_rail_route_is_valid_and_within_the_set(rail_routes: list[Route]) -> None:
    for route in rail_routes[:: max(1, len(rail_routes) // 200)]:
        course = course_of(route, plate_offsets=STANDARD_SQUARE)
        assert check_course(course).status is TrackStatus.VALID
        validate_strict(course, PRO_VERTICAL_STARTER_SET)
        assert len(course.rail_construction_data) == 1
        heights = {c: h for k, c, h in tile_heights(course)}
        pad = route.tiles[0][1]
        assert heights[(pad.y, pad.x)] == route.rail[3]


def test_a_rail_route_sorts_after_a_flat_one_of_the_same_length(
    rail_routes: list[Route], depth_1_routes: tuple[Route, ...]
) -> None:
    flat = next(r for r in depth_1_routes if len(r.middle) == 1)
    railed = next(r for r in rail_routes if len(r.middle) == 1)
    assert order_key(flat) < order_key(railed)


def test_rails_leave_the_default_first_courses_alone() -> None:
    plain = generate_routes(PRO_VERTICAL_STARTER_SET, plate_offsets=STANDARD_SQUARE,
                            max_middle=2, count=3)
    railed = generate_routes(PRO_VERTICAL_STARTER_SET, plate_offsets=STANDARD_SQUARE,
                             max_middle=2, count=3, rails=True)
    assert [serialize_course(c) for c in plain] == [serialize_course(c) for c in railed]


# --- rails along a route (s55-t17) ------------------------------------------------


@pytest.fixture(scope="module")
def two_rail_routes() -> list[Route]:
    found = search(PRO_VERTICAL_STARTER_SET, plate_offsets=STANDARD_SQUARE, max_middle=1,
                   rails=True, max_rails=2, min_rails=2)
    return list(islice(found, 400))


def test_two_rail_routes_exist_and_are_valid(two_rail_routes: list[Route]) -> None:
    assert two_rail_routes
    for route in two_rail_routes[::20]:
        assert len(route.rails) == 2
        course = course_of(route, plate_offsets=STANDARD_SQUARE)
        assert check_course(course).status is TrackStatus.VALID
        validate_strict(course, PRO_VERTICAL_STARTER_SET)
        assert len(course.rail_construction_data) == 2


def test_rails_leave_only_measured_sources_and_land_on_measured_pieces(
    two_rail_routes: list[Route],
) -> None:
    for route in two_rail_routes:
        for index, _, _ in route.rails:
            assert route.tiles[index][0] in RAIL_SOURCES
            assert route.tiles[index + 1][0] in RAIL_LANDINGS


def test_each_piece_stands_at_the_drops_still_ahead(two_rail_routes: list[Route]) -> None:
    for route in two_rail_routes[::40]:
        course = course_of(route, plate_offsets=STANDARD_SQUARE)
        found = {c: h for _, c, h in tile_heights(course)}
        for (_, cell, _), height in zip(route.tiles, route.heights, strict=True):
            assert found[(cell.y, cell.x)] == height
        assert route.heights[-1] == 0
        assert route.heights[0] == sum(d for _, _, d in route.rails)


def test_min_rails_drops_routes_before_they_are_checked() -> None:
    few = list(islice(_candidates(PRO_VERTICAL_STARTER_SET, PLATES, 1, True, 2, 2), 500))
    assert few and all(len(r.rails) == 2 for r in few)


def test_the_search_places_the_threeway(routes: list[Route]) -> None:
    """s55-t22: measured in s55-t21, so the search grows routes through it."""
    with_threeway = [r for r in routes if any(k is TileKind.THREEWAY for k, _, _ in r.middle)]
    assert with_threeway
    for route in with_threeway[:: max(1, len(with_threeway) // 50)]:
        course = course_of(route, plate_offsets=STANDARD_SQUARE)
        assert check_course(course).status is TrackStatus.VALID



# --- a level: launch pad, drop piece, catch below (s55-t32) ------------------------


@pytest.fixture(scope="module")
def level_routes() -> list[Route]:
    found = _candidates(PRO_VERTICAL_STARTER_SET, PLATES, 1, False, 1, 0, True)
    return list(islice((r for r in found if r.level is not None), 600))


def test_level_routes_are_valid_and_within_the_set(level_routes: list[Route]) -> None:
    assert level_routes
    for route in level_routes[::30]:
        course = course_of(route, plate_offsets=STANDARD_SQUARE)
        assert check_course(course).status is TrackStatus.VALID
        validate_strict(course, PRO_VERTICAL_STARTER_SET)
        assert len(course.pillar_construction_data) == 3


def test_a_level_route_has_its_pad_and_drop_up_and_its_catch_below(
    level_routes: list[Route],
) -> None:
    for route in level_routes[::60]:
        course = course_of(route, plate_offsets=STANDARD_SQUARE)
        found = {(k, c): h for k, c, h in tile_heights(course)}
        (_, pad, _), (drop, spot, _), (catch, cell, _) = route.tiles[:3]
        assert drop in DROP_ENTRANCES and catch is TileKind.CATCH and spot == cell
        assert found[(TileKind.STARTER, (pad.y, pad.x))] == LEVEL_DROP_GAP
        assert found[(drop, (spot.y, spot.x))] == LEVEL_DROP_GAP
        assert route.heights[:3] == (LEVEL_DROP_GAP, LEVEL_DROP_GAP, 0)
        assert found[(TileKind.CATCH, (cell.y, cell.x))] == 0
        level = {route.level + HexVector(y=y, x=x) for y, x in LEVEL_CELLS}
        assert not {c for _, c, _ in route.tiles[3:]} & level


def test_without_levels_no_route_has_a_level(routes: list[Route]) -> None:
    assert all(r.level is None for r in routes)



# --- the cannon: a route that climbs (s55-t33) -------------------------------------


@pytest.fixture(scope="module")
def climbing(depth_1_rail_routes: tuple[Route, ...]) -> list[Route]:
    return [r for r in depth_1_rail_routes if any(d < 0 for _, _, d in r.rails)]


def test_climbing_routes_exist_and_are_valid(climbing: list[Route]) -> None:
    assert climbing
    for route in climbing[:: max(1, len(climbing) // 40)]:
        course = course_of(route, plate_offsets=STANDARD_SQUARE)
        assert check_course(course).status is TrackStatus.VALID
        validate_strict(course, PRO_VERTICAL_STARTER_SET)


def test_only_a_cannon_climbs_and_only_as_measured(climbing: list[Route]) -> None:
    for route in climbing:
        for index, _direction, drop in route.rails:
            if drop < 0:
                assert route.tiles[index][0] is TileKind.CANNON
                pad, far = route.tiles[index][1], route.tiles[index + 1][1]
                length = max(abs(pad.y - far.y), abs(pad.x - far.x),
                             abs(pad.y - far.y + pad.x - far.x))
                assert (length, drop) == (3, -6)


def test_a_climbing_route_stands_on_the_ground(climbing: list[Route]) -> None:
    for route in climbing[:: max(1, len(climbing) // 40)]:
        assert min(route.heights) == 0
        course = course_of(route, plate_offsets=STANDARD_SQUARE)
        found = {c: h for _, c, h in tile_heights(course)}
        for (_, cell, _), height in zip(route.tiles, route.heights, strict=True):
            assert found[(cell.y, cell.x)] == height


# --- a rail falling onto a level (s55-t37, from s55-t28) ---------------------------


@pytest.fixture(scope="module")
def rail_fed_levels() -> list[Route]:
    found = _candidates(PRO_VERTICAL_STARTER_SET, PLATES, 1, True, 1, 0, True)
    return list(islice((r for r in found if r.level is not None and r.level_tiles == (1,)), 400))


def test_rail_fed_level_routes_fall_onto_the_level_and_are_valid(
    rail_fed_levels: list[Route],
) -> None:
    assert rail_fed_levels
    for route in rail_fed_levels[::40]:
        [(index, _direction, fall)] = route.rails
        assert index == 0 and fall in (0, 1)
        assert route.heights[0] == LEVEL_DROP_GAP + fall and route.heights[1] == LEVEL_DROP_GAP
        found = {(k, c): h for k, c, h in tile_heights(course_of(route,
                                                                   plate_offsets=STANDARD_SQUARE))}
        pad, spot = route.tiles[0][1], route.tiles[1][1]
        # The pads stand where s55-t37 played them, 7 and 8 up (s55-t61).
        assert found[(TileKind.STARTER, (pad.y, pad.x))] in (7, 8)
        assert found[(route.tiles[1][0], (spot.y, spot.x))] == LEVEL_DROP_GAP
        course = course_of(route, plate_offsets=STANDARD_SQUARE)
        assert check_course(course).status is TrackStatus.VALID
        validate_strict(course, PRO_VERTICAL_STARTER_SET)
        level = {route.level + HexVector(y=y, x=x) for y, x in LEVEL_CELLS}
        assert route.tiles[0][1] not in level and route.tiles[1][1] in level


def test_a_rising_rail_onto_the_level_is_never_offered(rail_fed_levels: list[Route]) -> None:
    """s55-t28's bounce was a rail rising 1 onto the level (s55-t61); falls 0 and 1 finished."""
    assert {route.rails[0][2] for route in rail_fed_levels} == {0, 1}


def test_a_rail_onto_the_level_names_the_level_and_avoids_its_pillars(
    rail_fed_levels: list[Route],
) -> None:
    """s55-t37's first live run loaded empty boards: the drop sat on a pillar's corner
    cell and the rail's level end named the baseplate."""
    for route in rail_fed_levels[::40]:
        course = course_of(route, plate_offsets=STANDARD_SQUARE)
        [rail] = course.rail_construction_data
        assert rail.exit_2_identifier.retainer_id == LEVEL_ID
        corners = {route.level + HexVector(y=y, x=x) for y, x in LEVEL_PILLARS}
        assert route.tiles[1][1] not in corners
        [level] = [layer for layer in course.layer_construction_data
                   if layer.layer_id == LEVEL_ID]
        assert [c.tree_node_data.construction_data.kind for c in level.cell_construction_datas] \
            == [route.tiles[1][0]]


# --- sample_routes (s55-t41): picks spread over launch pads, walking only the pads it visits.


@pytest.fixture(scope="module")
def two_rail_sample() -> tuple[list[Route], float]:
    # CPU time, not wall time: a bound that only holds on an idle Mac is a flake, and
    # under parallel workers or another agent's load the wall clock is mostly waiting (s57-t16).
    start = time.process_time()
    picks = sample_routes(
        PRO_VERTICAL_STARTER_SET, plate_offsets=STANDARD_SQUARE, max_middle=2, n=8,
        rails=True, max_rails=2, min_rails=1,
    )
    return picks, time.process_time() - start


def test_sample_routes_picks_n_strictly_valid_routes(
    two_rail_sample: tuple[list[Route], float],
) -> None:
    picks, _ = two_rail_sample
    assert len(picks) == 8
    for route in picks:
        course = course_of(route, plate_offsets=STANDARD_SQUARE)
        assert check_course(course).status is TrackStatus.VALID
        validate_strict(course, PRO_VERTICAL_STARTER_SET)
        assert len(route.rails) >= 1
        assert len(route.middle) == 2


def test_sample_routes_spreads_over_launch_pads(
    two_rail_sample: tuple[list[Route], float],
) -> None:
    picks, _ = two_rail_sample
    assert len({r.tiles[0][1] for r in picks}) >= 6


def test_sample_routes_never_lists_every_candidate(
    two_rail_sample: tuple[list[Route], float],
) -> None:
    # Listing every two-rail candidate took ~100 s (s55-t36); the sample took ~10 s.
    _, seconds = two_rail_sample
    assert seconds < 60


def test_sample_routes_is_deterministic_and_draws_from_the_candidates() -> None:
    def sample() -> list[Route]:
        return sample_routes(
            PRO_VERTICAL_STARTER_SET, plate_offsets=STANDARD_SQUARE, max_middle=1, n=5
        )

    first = sample()
    assert first == sample()
    assert len(first) == 5
    assert set(first) <= set(_candidates(PRO_VERTICAL_STARTER_SET, PLATES, 1))


def test_sample_routes_takes_only_what_accept_passes() -> None:
    picks = sample_routes(
        PRO_VERTICAL_STARTER_SET, plate_offsets=STANDARD_SQUARE, max_middle=1, n=4,
        accept=lambda r: any(k is TileKind.CROSS for k, _, _ in r.tiles),
    )
    assert len(picks) == 4
    assert all(any(k is TileKind.CROSS for k, _, _ in r.tiles) for r in picks)


def test_sample_routes_returns_fewer_when_few_starts_have_a_pick() -> None:
    assert sample_routes(
        PRO_VERTICAL_STARTER_SET, plate_offsets=STANDARD_SQUARE, max_middle=1, n=4,
        accept=lambda r: False,
    ) == []


# --- sample_routes spreads over middle kinds too (s55-t55) ---------------------------


def test_sample_routes_spreads_over_middle_kinds(
    two_rail_sample: tuple[list[Route], float],
) -> None:
    picks, _ = two_rail_sample
    assert len({k for r in picks for k, _, _ in r.middle}) >= 4


def test_sample_routes_first_pick_is_the_first_starts_order_key_first(
    depth_1_routes: tuple[Route, ...],
) -> None:
    """With nothing picked yet, the first pick is the first start's first VALID route by
    `order_key` among its deepest -- the kind spread changes only later picks."""
    [first] = sample_routes(
        PRO_VERTICAL_STARTER_SET, plate_offsets=STANDARD_SQUARE, max_middle=1, n=1
    )
    pad = first.tiles[0][1]
    own = sorted(
        (r for r in depth_1_routes if r.tiles[0][1] == pad and len(r.middle) == 1),
        key=order_key,
    )
    assert first == own[0]


def test_kind_spread_key_prefers_the_least_used_kind() -> None:
    used = Counter({TileKind.CURVE: 3, TileKind.CROSS: 1})
    curves = frozenset({TileKind.CURVE})
    cross = frozenset({TileKind.CROSS})
    switch = frozenset({TileKind.SWITCH_LEFT, TileKind.CURVE})
    ranked = sorted([curves, cross, switch], key=lambda ks: kind_spread_key(used, ks))
    assert ranked == [switch, cross, curves]
    assert kind_spread_key(used, frozenset()) > kind_spread_key(used, curves)


def test_sample_routes_asks_check_only_of_routes_it_considers() -> None:
    asked: list[Route] = []

    def check(route: Route) -> bool:
        asked.append(route)
        return len(asked) % 2 == 0  # refuse every other route asked about

    picks = sample_routes(
        PRO_VERTICAL_STARTER_SET, plate_offsets=STANDARD_SQUARE, max_middle=2, n=4,
        check=check,
    )
    refused = set(asked[0::2])
    assert len(picks) == 4
    assert set(picks) <= set(asked) and not refused & set(picks)
    assert len(asked) == len(set(asked)) < 20  # never asked twice, never of every route


# --- a rails sample holds rails, and a seed draws other picks (s59-t2) -----------------


def test_sample_routes_with_rails_picks_routes_down_rails_and_flat_ones() -> None:
    """s58's rails round placed no rail: a rail adds no middle piece and no kind, and
    `order_key` puts fewer rails first, so every start picked a flat route (s59-t2)."""
    picks = sample_routes(
        PRO_VERTICAL_STARTER_SET, plate_offsets=STANDARD_SQUARE, max_middle=1, n=6,
        rails=True, max_rails=2,
    )
    assert len(picks) == 6
    assert any(r.rails for r in picks)
    assert any(not r.rails for r in picks)  # `rails` allows them; it does not require them


def test_a_seed_draws_other_picks_and_the_same_seed_the_same_ones() -> None:
    """A night's rounds with the same flags drew the same ten courses (s58-t67): a seed
    varies the picks, and the same seed repeats them, so a resumed night draws its own."""
    def sample(seed: int | None) -> list[Route]:
        return sample_routes(
            PRO_VERTICAL_STARTER_SET, plate_offsets=STANDARD_SQUARE, max_middle=1, n=5,
            seed=seed,
        )

    unseeded, one, two = sample(None), sample(1), sample(2)
    assert one == sample(1)
    assert len(set(one) & set(two)) <= 1
    assert unseeded == sample_routes(
        PRO_VERTICAL_STARTER_SET, plate_offsets=STANDARD_SQUARE, max_middle=1, n=5
    )
    for picks in (one, two):
        assert len(picks) == 5
        assert len({r.tiles[0][1] for r in picks}) == 5
        assert all(len(r.middle) == 1 for r in picks)
        assert set(picks) <= set(_candidates(PRO_VERTICAL_STARTER_SET, PLATES, 1))


def test_the_shared_moves_agree_with_the_rules_they_were_lifted_from() -> None:
    """`race_search` takes these moves from here, so each is pinned against the rule it states."""
    plates = tuple(HexVector(y=y, x=x) for y, x in STANDARD_SQUARE)
    cell = HexVector(y=0, x=0)
    assert usable_cell(plates, cell) == (is_buildable(plates, cell) and not under_toolbar(cell))
    assert goal_rotation(TileKind.GOAL_BASIN, 2) == basin_rotation(2)
    # Rails come by length, then drop, and a cannon's by its own table.
    moves = rail_moves(plates, HexVector(y=-3, x=0), 0, TileKind.CURVE, frozenset())
    assert [d for d, _, _ in moves] == [d for ds in RAIL_DROPS.values() for d in ds][: len(moves)]
    assert all(last in under and len(under) + 1 in RAIL_DROPS for _, last, under in moves)
    assert not rail_moves(plates, HexVector(y=-3, x=0), 0, TileKind.CURVE,
                          frozenset({HexVector(y=-3, x=0).neighbor(0)}))
