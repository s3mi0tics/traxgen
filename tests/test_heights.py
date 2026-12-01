"""Tile heights from the course tree (s55-t4, moved s55-t12).

Path: traxgen/tests/test_heights.py
"""

from __future__ import annotations

from pathlib import Path

import scripts.probe_rails as probe_rails
from traxgen.heights import (
    LEVEL_RAISE,
    TOWER_SMALL,
    TOWERS,
    layer_base,
    node_heights,
    tile_base,
    tile_heights,
)
from traxgen.parser import parse_course
from traxgen.plates import BASEPLATE_LAYER_KINDS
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


_KITCHEN_SINK = Path(__file__).parent / "fixtures" / "GDZJZA3J3T.course"


def test_tile_heights_is_node_heights_by_world_cell() -> None:
    """One arithmetic, two views (s55-t56): same tiles, same order, same heights."""
    course = parse_course(_KITCHEN_SINK.read_bytes())
    nodes = list(node_heights(course))
    assert [(n.kind, n.world_cell, n.height) for n in nodes] == list(tile_heights(course))
    assert len(nodes) > 0


def test_node_heights_keeps_the_layer_each_tile_stands_on() -> None:
    """The fixture has levels: a tile on one sits at least the level's surface, by its layer id."""
    course = parse_course(_KITCHEN_SINK.read_bytes())
    layers = {layer.layer_id: layer for layer in course.layer_construction_data}
    nodes = list(node_heights(course))
    on_levels = [n for n in nodes if n.layer.layer_kind not in BASEPLATE_LAYER_KINDS]
    assert on_levels
    for n in nodes:
        assert layers[n.layer.layer_id] is n.layer
        assert n.cell in n.layer.cell_construction_datas
        assert n.height >= tile_base(n.layer)
    assert {layer_base(n.layer) for n in on_levels} - {0}


def test_a_tile_on_a_level_stands_one_above_its_rounded_layer_height() -> None:
    """s55-t39 (corpus) and s55-t52 (live): round(layer_height / 0.36) + 1 on LARGE and SMALL
    levels; a baseplate tile stands at 0, and a pillar still spans to the level's surface."""
    assert LEVEL_RAISE == 1
    course = parse_course(_KITCHEN_SINK.read_bytes())
    layers = course.layer_construction_data
    kinds = {layer.layer_kind for layer in layers if layer.layer_kind not in BASEPLATE_LAYER_KINDS}
    assert kinds
    for layer in layers:
        if layer.layer_kind in BASEPLATE_LAYER_KINDS:
            assert tile_base(layer) == layer_base(layer) == 0
        else:
            assert layer_base(layer) == round(layer.layer_height / 0.36)
            assert tile_base(layer) == layer_base(layer) + 1
    for n in node_heights(course):
        if not n.node.construction_data.height_in_small_stacker and n.node is n.cell.tree_node_data:
            assert n.height == tile_base(n.layer)


def test_a_towers_child_stands_fourteen_above_the_tower() -> None:
    course = parse_course(_KITCHEN_SINK.read_bytes())
    by_node = {id(n.node): n.height for n in node_heights(course)}
    towers = [n for n in node_heights(course) if n.kind in TOWERS and n.node.children]
    assert towers
    for t in towers:
        for child in t.node.children:
            expected = t.height + TOWER_SMALL + child.construction_data.height_in_small_stacker
            assert by_node[id(child)] == expected


def test_the_validator_keeps_no_copy_of_the_height_arithmetic() -> None:
    from traxgen import validator

    assert not hasattr(validator, "_node_heights")
    assert validator.node_heights is node_heights
