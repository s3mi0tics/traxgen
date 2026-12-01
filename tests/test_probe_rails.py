"""The four rail cases: built as designed, valid to the set, readable by trail (s55-t10).

Path: traxgen/tests/test_probe_rails.py
"""

from __future__ import annotations

import pytest

import scripts.probe_rails as probe
from traxgen.inventory import PRO_VERTICAL_STARTER_SET
from traxgen.parser import parse_course
from traxgen.serializer import serialize_course
from traxgen.trail import tile_heights, trail_layout
from traxgen.types import TileKind
from traxgen.validator import Severity, validate


@pytest.fixture(scope="module")
def cases() -> dict[str, probe.Case]:
    return {c.name: c for c in probe.build_cases()}


def test_the_four_cases(cases: dict[str, probe.Case]) -> None:
    assert list(cases) == ["A", "B", "C", "D"]
    assert set(probe.DECLARED) == set(cases)


@pytest.mark.parametrize("name", ["A", "B", "C", "D"])
def test_each_case_round_trips_and_passes_validate(cases: dict[str, probe.Case], name: str) -> None:
    data = serialize_course(cases[name].course)
    back = parse_course(data)
    assert serialize_course(back) == data
    errors = [v for v in validate(back, PRO_VERTICAL_STARTER_SET) if v.severity is Severity.ERROR]
    assert errors == []


@pytest.mark.parametrize(
    ("name", "height", "span"), [("A", 2, 2), ("B", 0, 2), ("C", 4, 3), ("D", 2, 2)]
)
def test_the_pad_stands_at_its_height_and_the_rail_spans_its_length(
    cases: dict[str, probe.Case], name: str, height: int, span: int
) -> None:
    course = parse_course(serialize_course(cases[name].course))
    heights = {k: h for k, _, h in tile_heights(course)}
    assert heights[TileKind.STARTER] == height
    assert all(h == 0 for k, _, h in tile_heights(course) if k is not TileKind.STARTER)
    [rail] = course.rail_construction_data
    a, b = rail.exit_1_identifier, rail.exit_2_identifier
    pad = cases[name].tiles[0][1]
    target = cases[name].tiles[1][1]
    assert (target.x - pad.x, target.y - pad.y) == (span, 0)
    assert a.side_hex_rot == probe.edge(0) and b.side_hex_rot == probe.edge(3)
    assert a.exit_local_pos_y == pytest.approx(probe.PORT_Y)
    assert b.exit_local_pos_y == pytest.approx(probe.PORT_Y)


def test_every_case_is_readable_by_trail(cases: dict[str, probe.Case]) -> None:
    for case in cases.values():
        layout = trail_layout(case.course)
        assert [c for _, c in layout.pads] == [(case.tiles[0][1].y, case.tiles[0][1].x)]
        assert dict(layout.heights).get(layout.pads[0][1], 0) == case.height


def test_the_rail_ends_name_their_cells_plates() -> None:
    course = probe.build_cases()[0].course
    ids = {layer.layer_id for layer in course.layer_construction_data}
    [rail] = course.rail_construction_data
    assert {rail.exit_1_identifier.retainer_id, rail.exit_2_identifier.retainer_id} <= ids
