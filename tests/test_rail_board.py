"""Rail boards: every test placed apart, valid to the board set, readable (s55-t11).

Path: traxgen/tests/test_rail_board.py
"""

from __future__ import annotations

import hashlib
import json
import math
from pathlib import Path

import pytest
from PIL import Image, ImageDraw

import scripts.rail_board as rb
from traxgen.graph import STARTER_INTRINSIC_PORTS
from traxgen.parser import parse_course
from traxgen.ring_board import hex_distance
from traxgen.serializer import serialize_course
from traxgen.track_graph import GOAL_BASIN_ENTRANCES
from traxgen.trail import IN_GOAL_PX, screen_point, tile_heights, trail_layout
from traxgen.types import TileKind
from traxgen.validator import Rule, Severity, validate

Point = tuple[float, float]


def write_run_past_basin(run: Path, pad: Point, ring: Point, drawn: Point) -> None:
    """Save a one-frame run whose only trail leaves `pad` and stops 32 px past a basin drawn
    at `drawn`, on the side away from its cell's ring-map point `ring`, as 53BGHGUWAD's
    does (s59-t39): in the basin, and out of reach of the ring-map point."""
    step = 32 / math.dist(drawn, ring)
    stop = (drawn[0] + step * (drawn[0] - ring[0]), drawn[1] + step * (drawn[1] - ring[1]))
    assert math.dist(stop, ring) > IN_GOAL_PX + 3  # guards the fixture
    lead = 8 / math.dist(stop, pad)  # starts 8 px from the pad, so no other pad claims it
    start = (pad[0] + lead * (stop[0] - pad[0]), pad[1] + lead * (stop[1] - pad[1]))
    before = Image.new("RGB", (2400, 1080), (40, 140, 190))
    last = before.copy()
    ImageDraw.Draw(last).line([start, stop], fill=(230, 40, 140), width=5)
    run.mkdir(parents=True)
    before.save(run / "before.png")
    last.save(run / "after_00.png")
    (run / "frames.json").write_text(json.dumps({"frames": 1}))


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
    """Over-limit rails are the negatives and plus_one boards' point: RAIL_DROP_LIMIT
    flags exactly those (s55-t18, t20); nothing else errs."""
    _, tests, course = boards[index]
    data = serialize_course(course)
    back = parse_course(data)
    assert serialize_course(back) == data
    found = validate(back, rb.BOARD_SET)
    errors = [v for v in found if v.severity is Severity.ERROR]
    over = [t for t, _ in tests if t.drop > rb_limit(t.length)]
    assert [v.rule for v in errors] == [Rule.RAIL_DROP_LIMIT] * len(over)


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


def test_the_judge_reads_a_basin_where_it_is_drawn(boards, tmp_path, monkeypatch) -> None:
    """A trail stopped at its basin's far rim finishes there (s59-t46); from the basin
    cell's ring-map point, where the judge read it before, it is out of reach."""
    name, placed, course = boards[0]
    test, pad = placed[0]
    goal = rb.line(pad, test.direction, test.length)[-1]
    p, g = (pad.y, pad.x), (goal.y, goal.x)
    data = serialize_course(course)
    layout = trail_layout(parse_course(data))
    high = dict(layout.heights)
    write_run_past_basin(tmp_path / "frames" / "CODE", screen_point(p, high.get(p, 0)),
                         screen_point(g, high.get(g, 0)), layout.goal_point(g))
    (tmp_path / "board.course").write_bytes(data)
    monkeypatch.setattr(rb, "OUT_DIR", tmp_path)
    row = {"name": name, "file": "board.course", "sha256": hashlib.sha256(data).hexdigest(),
           "code": "CODE",
           "tests": [{"name": test.name, "pad": list(p), "goal": list(g), "declared": "finished"}]}
    [_, line] = rb.judge([row], tmp_path / "frames")
    assert line.startswith(f"  {test.name}: finished (") and line.endswith("match yes"), line


def test_the_negatives_are_declared_as_planned() -> None:
    by = {(t.length, t.drop): rb.declared(t) for t in (
        rb.Test("negatives1", 2, 7, 0), rb.Test("negatives1", 2, -2, 0))}
    assert by == {(2, 7): "any", (2, -2): "not finished"}
    assert rb.declared(rb.Test("lengths1", 4, 8, 0)) == "finished"


def _placed(course):
    from traxgen.graph import placed_tiles

    return [t for t in placed_tiles(course) if t.kind in (TileKind.STARTER, TileKind.GOAL_BASIN)]
