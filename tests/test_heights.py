"""Tile heights from the course tree (s55-t4, moved s55-t12).

Path: traxgen/tests/test_heights.py
"""

from __future__ import annotations

import scripts.probe_rails as probe_rails
from traxgen.heights import TOWER_SMALL, tile_heights
from traxgen.types import TileKind


def test_a_raised_pad_stands_at_its_stackers_and_the_rest_at_ground() -> None:
    for case in probe_rails.build_cases():
        found = {(k, c): h for k, c, h in tile_heights(case.course)}
        pad = case.tiles[0][1]
        assert found[(TileKind.STARTER, (pad.y, pad.x))] == case.height
        assert {h for (k, _), h in found.items() if k is not TileKind.STARTER} == {0}


def test_a_tower_is_fourteen_small_stackers() -> None:
    assert TOWER_SMALL == 14


def test_the_trail_reader_uses_the_same_heights() -> None:
    from traxgen import heights, trail

    assert trail.tile_heights is heights.tile_heights
