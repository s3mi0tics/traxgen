# Path: traxgen/tests/test_probe_switch_side2.py
"""The #31 boards (s58-t13): two marbles reach a switch by side 2, in a known order, and each
test's two declared readings differ in a named cell."""

from __future__ import annotations

import hashlib
import json

import pytest

from scripts.probe_switch_side2 import (
    BOARDS,
    MANIFEST,
    OUT_DIR,
    PLATES,
    RUN,
    SPACING,
    STEM,
    board_row,
    build_board,
    exit_cells,
)
from scripts.rail_board import BOARD_SET
from traxgen.graph import STARTER_INTRINSIC_PORTS
from traxgen.layout import owning_plate
from traxgen.parser import parse_course
from traxgen.ring_board import hex_distance, is_buildable, under_toolbar
from traxgen.track_graph import CROSS_TRACKS, THREEWAY_TRACKS
from traxgen.types import TileKind
from traxgen.validator import validate

# The bytes the uploaded codes stand for. A change here is a new board and needs a new upload.
SHA256 = {
    "left": "8161b7581af005e57a170c75f4b32607f51674e1d2c6f0bd68c4880feb967332",
    "right": "2f3171771aecfd8c641138bc8e8e04226ebfe731eabeba4ec9fcd4182f841ba0",
}
PASSIVE = {TileKind.CROSS: CROSS_TRACKS, TileKind.THREEWAY: THREEWAY_TRACKS}


@pytest.fixture(scope="module")
def boards():
    return {name: build_board(name) for name in BOARDS}


def walk(placed, pad):
    """Follow a pad's marble through the measured tables (D099, D124) to the switch: the world
    side it enters the switch by, and how many cells it crosses on the way."""
    at = {cell: (kind, rot) for kind, cell, rot in placed}
    _, rot = at[pad]
    (heading,) = [
        (p + rot) % 6 for p in STARTER_INTRINSIC_PORTS if pad.neighbor((p + rot) % 6) in at
    ]
    cell, hops = pad, 0
    while True:
        cell, hops = cell.neighbor(heading), hops + 1
        kind, rot = at[cell]
        entered = (heading + 3) % 6
        if kind not in PASSIVE:
            return kind, entered, hops
        heading = (PASSIVE[kind][(entered - rot) % 6] + rot) % 6


def test_the_boards_rebuild_to_the_uploaded_bytes(boards):
    for name, (data, _) in boards.items():
        assert hashlib.sha256(data).hexdigest() == SHA256[name], name


def test_every_marble_enters_its_switch_by_side_2_and_the_near_one_first(boards):
    for _, tests in boards.values():
        for test, switch, placed in tests:
            assert placed[0] == (test.kind, switch, 0)
            pads = [c for k, c, _ in placed if k is TileKind.STARTER]
            routes = sorted((walk(placed, pad) for pad in pads), key=lambda r: r[2])
            assert all(kind is test.kind and side == STEM for kind, side, _ in routes), test.name
            hops = [h for *_, h in routes]
            assert hops == ([2, 2 + RUN] if test.near else [2 + RUN]), test.name


def test_a_pair_answers_in_its_watch_cell_and_a_control_does_not(boards):
    for _, tests in boards.values():
        pairs = {t.kind: t for t, _, _ in tests if t.near}
        for test, switch, _ in tests:
            flip, no_flip = test.exits(True), test.exits(False)
            assert flip[0] == no_flip[0] == pairs[test.kind].first_exit
            if not test.near:
                assert flip == no_flip  # the control checks the far route, it does not answer
                continue
            (only_if_flip,) = set(flip) - set(no_flip)
            watch = switch.neighbor(only_if_flip)
            assert watch not in {c for _, c, _ in tests[0][2]} | {c for _, c, _ in tests[1][2]}
            row = next(r for r in board_row("x", b"", tests)["tests"] if r["name"] == test.name)
            assert row["watch_cell"] == [watch.y, watch.x]
            assert f"a trail into ({watch.y}, {watch.x})" in row["if_flip"]
            assert f"no trail into ({watch.y}, {watch.x})" in row["if_no_flip"]


def test_tests_are_buildable_visible_and_apart(boards):
    for _, tests in boards.values():
        groups = []
        for _, switch, placed in tests:
            cells = [c for _, c, _ in placed]
            assert all(is_buildable(PLATES, c) and not under_toolbar(c) for c in cells)
            exits = exit_cells(switch)
            assert all(owning_plate(PLATES, c) is not None and not under_toolbar(c) for c in exits)
            assert not set(exits) & set(cells)
            groups.append(cells + exits)
        a, b = groups
        assert min(hex_distance(x, y) for x in a for y in b) >= SPACING


def test_the_validator_objects_only_to_a_goal_less_app_only_board(boards):
    for data, _ in boards.values():
        rules = {v.rule.name for v in validate(parse_course(data), BOARD_SET)
                 if v.severity.name == "ERROR"}
        assert rules == {"INVENTORY_BUDGET_TILES", "MISSING_STARTER_OR_GOAL"}


def test_the_manifest_on_disk_names_the_rebuilt_bytes(boards):
    if not MANIFEST.exists():
        pytest.skip("no manifest on disk: run scripts.probe_switch_side2")
    record = json.loads(MANIFEST.read_text())
    assert [b["board"] for b in record["boards"]] == list(BOARDS)
    for row in record["boards"]:
        data = (OUT_DIR / row["file"]).read_bytes()
        assert hashlib.sha256(data).hexdigest() == row["sha256"] == SHA256[row["board"]]
        for t in row["tests"]:
            assert t["if_flip"] != t["if_no_flip"] or "far_only" in t["name"]
