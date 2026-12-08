# Path: traxgen/tests/test_probe_small_level.py
"""The #46 board (s58-t13): a small and a large level side by side, twin rails onto each, and
readings that tell where a small level's tiles stand."""

from __future__ import annotations

import hashlib
import json

import pytest

from scripts.height_pieces import GENEROUS
from scripts.probe_small_level import (
    LAYER_SMALL,
    LEVELS,
    MANIFEST,
    PAD_HEIGHTS,
    RAIL,
    RAISES,
    build_board,
    manifest,
)
from traxgen.heights import LEVEL_RAISE, layer_base, tile_heights
from traxgen.parser import parse_course
from traxgen.ring_board import hex_distance
from traxgen.serializer import serialize_course
from traxgen.trail import layout_and_hidden
from traxgen.types import LayerKind, TileKind
from traxgen.validator import validate

# The bytes the uploaded code stands for. A change here is a new board and needs a new upload.
SHA256 = "2a8edc1133b9ec76c57ef9dc10fc414777668dff3cd7522c8c4960eba1014056"
LEVEL_KINDS = (LayerKind.LARGE_LAYER, LayerKind.SMALL_LAYER)


@pytest.fixture(scope="module")
def board():
    course, placed = build_board()
    data = serialize_course(course)
    return parse_course(data), data, placed


def test_the_board_rebuilds_to_the_uploaded_bytes(board):
    course, data, _ = board
    assert hashlib.sha256(data).hexdigest() == SHA256
    assert serialize_course(course) == data


def test_one_large_and_one_small_level_at_the_same_layer_height(board):
    course, _, _ = board
    levels = {layer.layer_kind: layer for layer in course.layer_construction_data
              if layer.layer_kind in LEVEL_KINDS}
    assert set(levels) == {LayerKind.LARGE_LAYER, LayerKind.SMALL_LAYER}
    assert {layer_base(level) for level in levels.values()} == {LAYER_SMALL}


def test_twins_differ_only_in_their_level(board):
    _, _, placed = board
    by_level = {level.name: [p for p in placed if p.test.level is level] for level in LEVELS}
    for large, small in zip(by_level["large"], by_level["small"], strict=True):
        assert large.test.pad_height == small.test.pad_height
        assert large.test.spot == small.test.spot  # the same edge of each level
        assert large.travel == small.travel
        assert large.pad - large.basin == small.pad - small.basin
        assert hex_distance(large.pad, large.basin) == hex_distance(small.pad, small.basin) == RAIL
    assert sorted(p.test.pad_height for p in placed) == sorted(PAD_HEIGHTS * 2)


def test_todays_reading_stands_every_basin_at_the_layer_plus_one(board):
    course, _, placed = board
    heights = {(kind, cell): h for kind, cell, h in tile_heights(course)}
    for p in placed:
        assert heights[(TileKind.GOAL_BASIN, (p.basin.y, p.basin.x))] == LAYER_SMALL + LEVEL_RAISE
        assert heights[(TileKind.STARTER, (p.pad.y, p.pad.x))] == p.test.pad_height


def test_the_small_rails_tell_every_raise_apart_and_the_large_ones_read_d128(board):
    _, _, placed = board
    small = [p.test for p in placed if p.test.level.kind is LayerKind.SMALL_LAYER]
    large = [p.test for p in placed if p.test.level.kind is LayerKind.LARGE_LAYER]
    readings = {r: tuple(t.drawn(r) for t in small) for r in RAISES}
    assert len(set(readings.values())) == len(RAISES)  # each raise draws a different set
    assert tuple(t.drawn(LEVEL_RAISE) for t in large) == readings[LEVEL_RAISE] == (True, False)


def test_the_manifest_names_the_cell_each_answer_differs_in(board):
    _, data, placed = board
    rows = {r["name"]: r for r in manifest(data, placed)["tests"]}
    for r in (0, 2):
        differ = [row for name, row in rows.items() if name.startswith("small")
                  and row[f"if_raise_{r}"] != row[f"if_raise_{LEVEL_RAISE}"]]
        assert differ, r
        for row in differ:
            y, x = row["watch_cell"]
            assert f"({y}, {x})" in row[f"if_raise_{r}"]
            assert ("rail drawn" in row[f"if_raise_{r}"]) != ("rail drawn" in row["if_raise_1"])


def test_no_tile_on_a_pillar_top_and_every_rail_end_names_its_tile(board):
    course, _, _ = board
    layers = {layer.layer_id: layer for layer in course.layer_construction_data}
    for level in (layer for layer in layers.values() if layer.layer_kind in LEVEL_KINDS):
        tops = {p.upper_cell_local_position for p in course.pillar_construction_data
                if p.upper_layer_id == level.layer_id}
        assert len(tops) == 3
        assert not tops & {c.local_hex_position for c in level.cell_construction_datas}
    for rail in course.rail_construction_data:
        kinds = []
        for end in (rail.exit_1_identifier, rail.exit_2_identifier):
            (cell,) = [c for c in layers[end.retainer_id].cell_construction_datas
                       if c.local_hex_position == end.cell_local_hex_pos]
            kinds.append(cell.tree_node_data.construction_data.kind)
        assert kinds == [TileKind.STARTER, TileKind.GOAL_BASIN]


def test_the_validator_flags_only_the_two_one_past_rails_and_the_second_level(board):
    course, _, _ = board
    errors = [v for v in validate(course, GENEROUS) if v.severity.name == "ERROR"]
    drops = [v for v in errors if v.rule.name == "RAIL_DROP_LIMIT"]
    assert len(drops) == 2 and all("13.0 and 7.0" in v.message for v in drops)
    rest = [v for v in errors if v.rule.name != "RAIL_DROP_LIMIT"]
    assert [v.rule.name for v in rest] == ["INVENTORY_BUDGET_TILES"]
    assert "Transparent level" in rest[0].message


def test_the_trail_reader_takes_the_board_with_no_goal_hidden(board):
    course, _, _ = board
    _, hidden = layout_and_hidden(course)
    assert hidden == ()


def test_the_manifest_on_disk_names_the_rebuilt_bytes(board):
    if not MANIFEST.exists():
        pytest.skip("no manifest on disk: run scripts.probe_small_level")
    record = json.loads(MANIFEST.read_text())
    assert record["sha256"] == SHA256
    data = (MANIFEST.parent / "board.course").read_bytes()
    assert hashlib.sha256(data).hexdigest() == SHA256
