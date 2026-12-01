"""Rail landings board: valid to the board set, every test apart and readable (s55-t15).

Path: traxgen/tests/test_rail_landings.py
"""

from __future__ import annotations

import scripts.rail_landings as rl
from scripts.rail_board import BOARD_SET
from traxgen.heights import tile_heights
from traxgen.parser import parse_course
from traxgen.ring_board import hex_distance
from traxgen.serializer import serialize_course
from traxgen.trail import trail_layout
from traxgen.types import TileKind
from traxgen.validator import Severity, validate


def test_every_spec_is_placed_once_and_apart() -> None:
    boards = rl.build_boards()
    placed = [s.name for _, p, _ in boards for s, _ in p]
    assert sorted(placed) == sorted(s.name for s in rl.SPECS)
    for _, tests, _ in boards:
        cells = [rl.cells_of(s, p) for s, p in tests]
        for i, a in enumerate(cells):
            for b in cells[i + 1:]:
                assert min(hex_distance(x, y) for x in a for y in b) >= rl.GAP


def test_each_board_round_trips_validates_and_is_readable() -> None:
    for _, tests, course in rl.build_boards():
        data = serialize_course(course)
        back = parse_course(data)
        assert serialize_course(back) == data
        assert [v for v in validate(back, BOARD_SET) if v.severity is Severity.ERROR] == []
        assert len(trail_layout(back).pads) == len(tests)
        assert len(back.rail_construction_data) == len(tests)


def test_out_of_curve_raises_pad_and_curve_together() -> None:
    [(_, tests, course)] = [b for b in rl.build_boards() if any(
        s.name == "out_of_curve" for s, _ in b[1])]
    spec, pad = next((s, p) for s, p in tests if s.name == "out_of_curve")
    heights = {c: h for k, c, h in tile_heights(course)}
    assert heights[(pad.y, pad.x)] == 4 == heights[(pad.y, pad.x + 1)]
    kinds = {k for k, _, _, _ in spec.tiles}
    assert kinds == {TileKind.STARTER, TileKind.CURVE, TileKind.GOAL_BASIN}
