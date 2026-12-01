"""Rail boards: every test placed apart, valid to the board set, readable (s55-t11).

Path: traxgen/tests/test_rail_board.py
"""

from __future__ import annotations

import pytest

import scripts.rail_board as rb
from traxgen.graph import STARTER_INTRINSIC_PORTS
from traxgen.parser import parse_course
from traxgen.ring_board import hex_distance
from traxgen.serializer import serialize_course
from traxgen.track_graph import GOAL_BASIN_ENTRANCES
from traxgen.trail import tile_heights, trail_layout
from traxgen.types import TileKind
from traxgen.validator import Rule, Severity, validate


@pytest.fixture(scope="module")
def boards():
    return rb.build_boards()


def test_every_planned_test_is_on_exactly_one_board(boards) -> None:
    placed = [(t.length, t.drop, t.direction) for _, tests, _ in boards for t, _ in tests]
    planned = [t for _, tests in rb.PLAN for t in tests]
    assert sorted(placed) == sorted(planned)


def test_tests_on_one_board_are_at_least_gap_apart(boards) -> None:
    for _, tests, _ in boards:
        lines = [rb.line(p, t.direction, t.length) for t, p in tests]
        for i, a in enumerate(lines):
            for b in lines[i + 1:]:
                assert min(hex_distance(x, y) for x in a for y in b) >= rb.GAP


@pytest.mark.parametrize("index", range(5))
def test_each_board_round_trips_and_errs_only_on_rails_past_their_limit(
    boards, index: int
) -> None:
    """Over-limit rails are the negatives board's point: RAIL_DROP_LIMIT flags exactly
    those (s55-t18), and plus_one's warn; nothing else errs."""
    _, tests, course = boards[index]
    data = serialize_course(course)
    back = parse_course(data)
    assert serialize_course(back) == data
    found = validate(back, rb.BOARD_SET)
    errors = [v for v in found if v.severity is Severity.ERROR]
    over = [t for t, _ in tests if t.drop - rb_limit(t.length) >= 2]
    assert [v.rule for v in errors] == [Rule.RAIL_DROP_LIMIT] * len(over)
    warned = [v for v in found if v.rule is Rule.RAIL_DROP_LIMIT and v.severity is Severity.WARNING]
    assert len(warned) == sum(1 for t, _ in tests if t.drop - rb_limit(t.length) == 1)


def rb_limit(length: int) -> int:
    return {2: 5, 3: 7, 4: 8}[length]


def test_each_pad_faces_its_rail_and_each_basin_takes_it(boards) -> None:
    for _, tests, course in boards:
        rot = {(t.world_pos.y, t.world_pos.x): t.hex_rotation for t in _placed(course)}
        for test, pad in tests:
            goal = rb.line(pad, test.direction, test.length)[-1]
            s = rot[(pad.y, pad.x)]
            assert test.direction in {(r + s) % 6 for r in STARTER_INTRINSIC_PORTS}
            entered = (test.direction + 3) % 6
            assert (entered - rot[(goal.y, goal.x)]) % 6 in GOAL_BASIN_ENTRANCES


def test_the_higher_end_carries_the_drop(boards) -> None:
    for _, tests, course in boards:
        heights = {cell: h for _, cell, h in tile_heights(course)}
        for test, pad in tests:
            goal = rb.line(pad, test.direction, test.length)[-1]
            assert heights[(pad.y, pad.x)] - heights[(goal.y, goal.x)] == test.drop
        assert len(course.rail_construction_data) == len(tests)


def test_every_board_is_readable_by_trail(boards) -> None:
    for _, tests, course in boards:
        assert len(trail_layout(course).pads) == len(tests)


def test_the_negatives_are_declared_as_planned() -> None:
    by = {(t.length, t.drop): rb.declared(t) for t in (
        rb.Test("negatives1", 2, 7, 0), rb.Test("negatives1", 2, -2, 0))}
    assert by == {(2, 7): "any", (2, -2): "not finished"}
    assert rb.declared(rb.Test("lengths1", 4, 8, 0)) == "finished"


def _placed(course):
    from traxgen.graph import placed_tiles

    return [t for t in placed_tiles(course) if t.kind in (TileKind.STARTER, TileKind.GOAL_BASIN)]
