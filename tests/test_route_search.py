"""The route search as a library: walk order, inventory budget, the generator's order (s54).

The order pin at the bottom is the one that makes the move safe. The s52 script
produced 6,441 routes at depth 2 in one walk order, and a sha256 over their
tiles was taken from that script before anything moved. The library has to
reproduce the same bytes, so a reordered loop or a dropped rotation fails here
rather than in a render.

Path: traxgen/tests/test_route_search.py
"""

from __future__ import annotations

import dataclasses
import hashlib
import re
from itertools import pairwise
from pathlib import Path

import pytest

from traxgen import route_search
from traxgen.domain import Course
from traxgen.graph import placed_tiles
from traxgen.inventory import PRO_VERTICAL_STARTER_SET, Inventory
from traxgen.plates import STANDARD_SQUARE
from traxgen.route_search import (
    MIDDLE_TRACKS,
    NoRouteError,
    Route,
    course_of,
    generate_routes,
    order_key,
    search,
)
from traxgen.track_graph import TrackStatus, check_course
from traxgen.types import TileKind
from traxgen.validator import validate_strict

TRAXGEN_DIR = Path(__file__).resolve().parent.parent / "traxgen"

# Taken once from `scripts.search_routes.search(max_middle=2)` before the move:
# every route's tiles as (kind value, y, x, rotation), repr'd and hashed in order.
S52_DEPTH_2_COUNT = 6441
S52_DEPTH_2_SHA256 = "0af9a062b2ffb0545340306c9454b833c0a92140ca405e22e884afddcdc4956a"


def with_tiles(tiles: dict[TileKind, int]) -> Inventory:
    return dataclasses.replace(PRO_VERTICAL_STARTER_SET, tiles=tiles)


def route_digest(routes: list[Route]) -> str:
    h = hashlib.sha256()
    for r in routes:
        h.update(repr(tuple((k.value, c.y, c.x, rot) for k, c, rot in r.tiles)).encode())
    return h.hexdigest()


def middle_count(course: Course) -> int:
    return len(list(placed_tiles(course))) - 2


@pytest.fixture(scope="module")
def depth_2() -> list[Route]:
    return list(search(PRO_VERTICAL_STARTER_SET, plate_offsets=STANDARD_SQUARE, max_middle=2))


def test_the_library_finds_the_s52_routes_in_the_s52_order(depth_2: list[Route]) -> None:
    assert len(depth_2) == S52_DEPTH_2_COUNT
    assert route_digest(depth_2) == S52_DEPTH_2_SHA256


def test_every_route_passes_the_checker_and_the_validator(depth_2: list[Route]) -> None:
    for route in depth_2[:: max(1, len(depth_2) // 200)]:
        course = course_of(route, plate_offsets=STANDARD_SQUARE)
        assert check_course(course).status is TrackStatus.VALID
        validate_strict(course, PRO_VERTICAL_STARTER_SET)


def test_a_route_is_starter_first_goal_last_and_never_reuses_a_cell(depth_2: list[Route]) -> None:
    for route in depth_2[:: max(1, len(depth_2) // 200)]:
        assert route.tiles[0][0] is TileKind.STARTER and route.tiles[0][2] == 0
        assert route.tiles[-1][0] is TileKind.GOAL_RAIL
        assert all(k in MIDDLE_TRACKS for k, _, _ in route.middle)
        cells = [c for _, c, _ in route.tiles]
        assert len(cells) == len(set(cells))


def test_generate_routes_hands_out_the_most_pieces_first() -> None:
    courses = generate_routes(
        PRO_VERTICAL_STARTER_SET, plate_offsets=STANDARD_SQUARE, max_middle=2, count=5
    )
    assert len(courses) == 5
    counts = [middle_count(c) for c in courses]
    assert counts[0] == 2
    assert all(a >= b for a, b in pairwise(counts))
    for course in courses:
        assert check_course(course).status is TrackStatus.VALID
        validate_strict(course, PRO_VERTICAL_STARTER_SET)


def test_generate_routes_follows_order_key_over_the_valid_routes(depth_2: list[Route]) -> None:
    """Filtering a sorted list keeps its order: the first N by key, among the VALID ones."""
    expected = [
        course_of(r, plate_offsets=STANDARD_SQUARE) for r in sorted(depth_2, key=order_key)[:4]
    ]
    got = generate_routes(
        PRO_VERTICAL_STARTER_SET, plate_offsets=STANDARD_SQUARE, max_middle=2, count=4
    )
    assert got == expected


def test_order_key_is_most_pieces_then_pad_then_tiles() -> None:
    pad = route_search.HexVector(y=-6, x=4)
    short = Route(((TileKind.STARTER, pad, 0), (TileKind.GOAL_RAIL, pad.neighbor(0), 1)))
    long = Route(
        (
            (TileKind.STARTER, pad, 0),
            (TileKind.CROSS, pad.neighbor(0), 1),
            (TileKind.GOAL_RAIL, pad.neighbor(0).neighbor(0), 1),
        )
    )
    assert order_key(long) < order_key(short)
    assert order_key(short) == (0, -6, 4, ((1, -6, 4, 0), (TileKind.GOAL_RAIL.value, -6, 5, 1)))


def test_asking_for_more_courses_than_exist_raises_no_route_error() -> None:
    with pytest.raises(NoRouteError) as exc:
        generate_routes(
            PRO_VERTICAL_STARTER_SET, plate_offsets=STANDARD_SQUARE, max_middle=0, count=100_000
        )
    assert exc.value.wanted == 100_000
    assert 0 < exc.value.found < 100_000


def test_the_inventory_caps_each_middle_kind() -> None:
    """One CROSS and no CURVE: every route uses at most one CROSS and never a CURVE."""
    inventory = with_tiles({TileKind.STARTER: 1, TileKind.CROSS: 1, TileKind.GOAL_RAIL: 1})
    routes = list(search(inventory, plate_offsets=STANDARD_SQUARE, max_middle=3))
    assert routes
    for route in routes:
        kinds = [k for k, _, _ in route.middle]
        assert kinds.count(TileKind.CROSS) <= 1
        assert TileKind.CURVE not in kinds
    for course in generate_routes(inventory, plate_offsets=STANDARD_SQUARE, max_middle=3, count=5):
        kinds = [t.kind for t in placed_tiles(course)]
        assert kinds.count(TileKind.CROSS) <= 1
        assert TileKind.CURVE not in kinds


def test_an_inventory_without_a_goal_rail_yields_nothing() -> None:
    inventory = with_tiles({TileKind.STARTER: 1, TileKind.CURVE: 4, TileKind.CROSS: 4})
    assert list(search(inventory, plate_offsets=STANDARD_SQUARE, max_middle=1)) == []
    with pytest.raises(NoRouteError) as exc:
        generate_routes(inventory, plate_offsets=STANDARD_SQUARE, max_middle=1)
    assert (exc.value.found, exc.value.wanted) == (0, 1)


def test_no_library_module_imports_from_scripts() -> None:
    pattern = re.compile(r"^\s*(from\s+scripts\b|import\s+scripts\b)", re.MULTILINE)
    offenders = [
        p.relative_to(TRAXGEN_DIR)
        for p in TRAXGEN_DIR.rglob("*.py")
        if pattern.search(p.read_text())
    ]
    assert offenders == []
