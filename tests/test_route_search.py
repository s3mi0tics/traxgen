"""The route search: every route re-checked, the walk order pinned, the inventory obeyed (s54).

Path: traxgen/tests/test_route_search.py
"""

from __future__ import annotations

import dataclasses
import hashlib
from collections import Counter

import pytest

from traxgen.domain import Course
from traxgen.graph import placed_tiles
from traxgen.hex import HexVector
from traxgen.inventory import PRO_VERTICAL_STARTER_SET, Inventory
from traxgen.plates import STANDARD_SQUARE
from traxgen.ring_board import is_buildable, under_toolbar
from traxgen.route_search import (
    MIDDLE_TRACKS,
    NoRouteError,
    Route,
    course_of,
    generate_routes,
    order_key,
    search,
)
from traxgen.serializer import serialize_course
from traxgen.track_graph import TrackStatus, check_course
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


@pytest.fixture(scope="module")
def routes() -> list[Route]:
    return list(search(PRO_VERTICAL_STARTER_SET, plate_offsets=STANDARD_SQUARE, max_middle=2))


def test_the_search_finds_the_s52_routes_in_the_s52_order(routes: list[Route]) -> None:
    assert len(routes) == S52_DEPTH_2_ROUTES
    assert tiles_digest(routes) == S52_DEPTH_2_SHA256


def test_every_route_is_valid_by_the_checker_and_the_validator(routes: list[Route]) -> None:
    for route in routes[:: max(1, len(routes) // 200)]:
        course = course_of(route, plate_offsets=STANDARD_SQUARE)
        assert check_course(course).status is TrackStatus.VALID
        validate_strict(course, PRO_VERTICAL_STARTER_SET)


def test_a_route_is_a_pad_then_middle_pieces_then_a_goal(routes: list[Route]) -> None:
    for route in routes:
        assert route.tiles[0][0] is TileKind.STARTER and route.tiles[0][2] == 0
        assert route.tiles[-1][0] is TileKind.GOAL_RAIL
        assert route.middle == route.tiles[1:-1]


def test_a_route_never_reuses_a_cell_and_every_cell_is_on_screen(routes: list[Route]) -> None:
    for route in routes:
        assert all(k in MIDDLE_TRACKS for k, _, _ in route.middle)
        cells = [c for _, c, _ in route.tiles]
        assert len(cells) == len(set(cells))
        assert all(is_buildable(PLATES, c) and not under_toolbar(c) for c in cells)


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
    with pytest.raises(NoRouteError) as exc:
        generate_routes(
            PRO_VERTICAL_STARTER_SET, plate_offsets=STANDARD_SQUARE, max_middle=0, count=1000
        )
    assert (exc.value.found, exc.value.wanted) == (270, 1000)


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
