"""The route search's public API: `search`, `course_of`, `order_key`, `generate_routes` (s54).

Path: traxgen/tests/test_route_search.py
"""

from __future__ import annotations

import hashlib
import re
from dataclasses import replace
from pathlib import Path

import pytest

from traxgen.inventory import PRO_VERTICAL_STARTER_SET, Inventory
from traxgen.plates import STANDARD_SQUARE
from traxgen.route_search import NoRouteError, Route, course_of, generate_routes, order_key, search
from traxgen.serializer import serialize_course
from traxgen.track_graph import TrackStatus, check_course
from traxgen.types import TileKind
from traxgen.validator import Severity, validate

REPO_ROOT = Path(__file__).resolve().parent.parent

# A sha256 over every route's tiles, taken once from the pre-move
# `scripts/search_routes.search(max_middle=2)` (s52-t18) before this module
# existed -- pins that the migrated walk finds the same 6,441 routes in the
# same order.
PRE_MOVE_DEPTH_2_SHA256 = "bde4ca61086d1f86fab0a248b874b30aaf2244db0882f84df6ac06bded39684d"
PRE_MOVE_DEPTH_2_COUNT = 6441


def _routes_fingerprint(routes: list[Route]) -> str:
    payload = repr(
        [tuple((k.name, c.y, c.x, r) for k, c, r in route.tiles) for route in routes]
    ).encode()
    return hashlib.sha256(payload).hexdigest()


@pytest.fixture(scope="module")
def routes_depth_2() -> list[Route]:
    return list(search(PRO_VERTICAL_STARTER_SET, plate_offsets=STANDARD_SQUARE, max_middle=2))


def test_finds_the_pre_move_routes_in_the_pre_move_order(routes_depth_2: list[Route]) -> None:
    assert len(routes_depth_2) == PRE_MOVE_DEPTH_2_COUNT
    assert _routes_fingerprint(routes_depth_2) == PRE_MOVE_DEPTH_2_SHA256


def test_every_route_is_valid_by_the_checker_and_the_validator(routes_depth_2: list[Route]) -> None:
    assert routes_depth_2
    for route in routes_depth_2[:: max(1, len(routes_depth_2) // 200)]:
        course = course_of(route, plate_offsets=STANDARD_SQUARE)
        assert check_course(course).status is TrackStatus.VALID
        found = validate(course, PRO_VERTICAL_STARTER_SET)
        assert not [v for v in found if v.severity is Severity.ERROR]


def test_a_route_never_reuses_a_cell(routes_depth_2: list[Route]) -> None:
    for route in routes_depth_2:
        cells = [c for _, c, _ in route.tiles]
        assert len(cells) == len(set(cells))


def test_generate_routes_orders_most_pieces_first_and_the_first_is_full() -> None:
    courses = generate_routes(
        PRO_VERTICAL_STARTER_SET, plate_offsets=STANDARD_SQUARE, max_middle=3, count=5
    )
    assert len(courses) == 5
    pieces = [len(c.layer_construction_data[0].cell_construction_datas) for c in courses]
    assert pieces == sorted(pieces, reverse=True)
    # Starter + goal + 3 middle pieces, all on one plate at this depth.
    assert pieces[0] == 2 + 3


def test_generate_routes_raises_no_route_error_when_count_exceeds_what_exists() -> None:
    with pytest.raises(NoRouteError) as exc:
        generate_routes(
            PRO_VERTICAL_STARTER_SET, plate_offsets=STANDARD_SQUARE, max_middle=0, count=10_000
        )
    assert exc.value.wanted == 10_000
    assert exc.value.found < 10_000


def test_generate_routes_is_deterministic_and_each_course_is_its_own_build() -> None:
    first = generate_routes(
        PRO_VERTICAL_STARTER_SET, plate_offsets=STANDARD_SQUARE, max_middle=2, count=3
    )
    second = generate_routes(
        PRO_VERTICAL_STARTER_SET, plate_offsets=STANDARD_SQUARE, max_middle=2, count=3
    )
    bytes_first = [serialize_course(c) for c in first]
    bytes_second = [serialize_course(c) for c in second]
    assert bytes_first == bytes_second
    assert len(set(bytes_first)) == 3


def _one_cross_no_curve() -> Inventory:
    tiles = dict(PRO_VERTICAL_STARTER_SET.tiles)
    tiles[TileKind.CROSS] = 1
    tiles[TileKind.CURVE] = 0
    return replace(PRO_VERTICAL_STARTER_SET, tiles=tiles)


def test_search_and_generate_routes_both_respect_a_tight_budget() -> None:
    inventory = _one_cross_no_curve()
    searched = list(search(inventory, plate_offsets=STANDARD_SQUARE, max_middle=3))
    assert searched
    for route in searched:
        kinds = route.kinds()
        assert kinds.count("CURVE") == 0
        assert kinds.count("CROSS") <= 1

    generated = generate_routes(
        inventory, plate_offsets=STANDARD_SQUARE, max_middle=3, count=5
    )
    for course in generated:
        middle = [
            cell.tree_node_data.construction_data.kind
            for cell in course.layer_construction_data[0].cell_construction_datas
            if cell.tree_node_data.construction_data.kind
            not in (TileKind.STARTER, TileKind.GOAL_RAIL)
        ]
        assert middle.count(TileKind.CURVE) == 0
        assert middle.count(TileKind.CROSS) <= 1


def _no_goal_rail() -> Inventory:
    tiles = {k: v for k, v in PRO_VERTICAL_STARTER_SET.tiles.items() if k != TileKind.GOAL_RAIL}
    return replace(PRO_VERTICAL_STARTER_SET, tiles=tiles)


def test_without_a_goal_rail_search_yields_nothing_and_generate_routes_raises() -> None:
    inventory = _no_goal_rail()
    assert list(search(inventory, plate_offsets=STANDARD_SQUARE, max_middle=2)) == []
    with pytest.raises(NoRouteError) as exc:
        generate_routes(inventory, plate_offsets=STANDARD_SQUARE, max_middle=2, count=1)
    assert exc.value.found == 0
    assert exc.value.wanted == 1


def _no_starter() -> Inventory:
    tiles = {k: v for k, v in PRO_VERTICAL_STARTER_SET.tiles.items() if k != TileKind.STARTER}
    return replace(PRO_VERTICAL_STARTER_SET, tiles=tiles)


def test_without_a_starter_search_yields_nothing_and_generate_routes_raises() -> None:
    inventory = _no_starter()
    assert list(search(inventory, plate_offsets=STANDARD_SQUARE, max_middle=2)) == []
    with pytest.raises(NoRouteError):
        generate_routes(inventory, plate_offsets=STANDARD_SQUARE, max_middle=2, count=1)


def test_order_key_sorts_most_pieces_first() -> None:
    routes = list(search(PRO_VERTICAL_STARTER_SET, plate_offsets=STANDARD_SQUARE, max_middle=2))
    ordered = sorted(routes, key=order_key)
    lengths = [len(r.middle) for r in ordered]
    assert lengths == sorted(lengths, reverse=True)


IMPORT_SCRIPTS = re.compile(r"^\s*(from scripts|import scripts)\b", re.MULTILINE)


def test_no_module_under_traxgen_imports_scripts() -> None:
    offenders = [
        str(path.relative_to(REPO_ROOT))
        for path in (REPO_ROOT / "traxgen").rglob("*.py")
        if IMPORT_SCRIPTS.search(path.read_text())
    ]
    assert offenders == []
