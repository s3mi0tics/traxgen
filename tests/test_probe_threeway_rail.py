"""THREEWAY rail board: pinned bytes, and two declared readings per test that differ (s58-t17).

Path: traxgen/tests/test_probe_threeway_rail.py
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pytest

import scripts.probe_threeway_rail as tr
from scripts.rail_landings import Spec, build
from traxgen import track_graph
from traxgen.heights import tile_heights
from traxgen.hex import HexVector
from traxgen.inventory import PRO_VERTICAL_STARTER_SET
from traxgen.parser import parse_course
from traxgen.serializer import serialize_course
from traxgen.track_graph import TrackStatus, check_course
from traxgen.trail import trail_layout
from traxgen.types import TileKind

# The bytes the manifest's sha256 names (screenshots/threeway_rail/boards.json).
PINNED = {
    "threeway_rail1": "dd9bf706f5674dc1b84935379cd1b7a0761a1ec7461ae3dcc284ab88edd83522",
    "threeway_rail2": "486f881ed06757eabfa2b92d72779b8adf17334dab466fc60a6036e02a7dae90",
}
BOARDS = tr.build_boards()
PLACED = [(spec, pad) for _, placed, _ in BOARDS for spec, pad in placed]
PROBES = [(s, p) for s, p in PLACED if s.name != "control_beside"]


def test_each_board_rebuilds_to_its_pinned_sha256_and_round_trips() -> None:
    for name, _, course in BOARDS:
        data = serialize_course(course)
        assert hashlib.sha256(data).hexdigest() == PINNED[name]
        assert serialize_course(parse_course(data)) == data
    assert sorted(s.name for s, _ in PLACED) == sorted(s.name for s in tr.SPECS)


def test_boards_validate_and_each_test_alone_is_from_colbys_set() -> None:
    for _, placed, course in BOARDS:
        assert tr.errors(course, tr.BOARD_SET) == []  # RAIL_DROP_LIMIT included
        for spec, pad in placed:
            assert tr.errors(build([(spec, pad)], "alone"), PRO_VERTICAL_STARTER_SET) == []


def test_every_rail_meets_a_threeway_and_falls_2_over_2_cells() -> None:
    for spec, pad in PROBES:
        course = build([(spec, pad)], "alone")
        heights = {cell: h for _, cell, h in tile_heights(course)}
        kinds = {cell: k for k, cell, _ in tile_heights(course)}
        [(a, b, _direction)] = spec.rails
        ends = [pad + HexVector(y=o[0], x=o[1]) for o in (a, b)]
        assert TileKind.THREEWAY in {kinds[(e.y, e.x)] for e in ends}
        assert heights[(ends[0].y, ends[0].x)] - heights[(ends[1].y, ends[1].x)] == tr.RAISE
        assert max(abs(a[0] - b[0]), abs(a[1] - b[1]), abs(a[0] - b[0] + a[1] - b[1])) == 2


def test_readings_differ_at_the_tests_own_goal_basin() -> None:
    for _, placed, course in BOARDS:
        basins = {cell for k, cell, _ in tile_heights(course) if k is TileKind.GOAL_BASIN}
        for spec, pad in placed:
            r = tr.readings(spec, pad)
            goal = tuple(r["differs_at"])
            assert goal == tuple(r["goal"]) and goal in basins
            assert str(r["goal"]) in r["holds"] and r["holds"] != r["fails"]
            assert tuple(r["pad"]) == (pad.y, pad.x) and goal != tuple(r["threeway"])


def test_before_s58_t42_every_probe_met_the_corpus_refusal_and_now_reads_valid(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """s58-t42 put THREEWAY in RAIL_PIECES; without it, the corpus' refusal comes back."""
    for spec, pad in PLACED:
        course = build([(spec, pad)], "alone")
        assert check_course(course).status is TrackStatus.VALID
        with monkeypatch.context() as m:
            m.setattr(track_graph, "RAIL_PIECES", track_graph.RAIL_PIECES - {TileKind.THREEWAY})
            verdict = check_course(course)
        if spec.name == "control_beside":
            assert verdict.status is TrackStatus.VALID, verdict
        else:
            assert verdict.status is TrackStatus.UNMEASURED
            assert verdict.reason == "a rail end at THREEWAY: no run has measured one"


@pytest.mark.parametrize("spec,pad", PROBES, ids=[s.name for s, _ in PROBES])
def test_rule_holds_reads_valid_and_rule_fails_reads_invalid(
    spec: Spec, pad: HexVector, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The holds reading is the checker's walk with a rail joining a THREEWAY; the fails
    reading is its walk with no rail drawn to one. The two must disagree."""
    course = build([(spec, pad)], "alone")
    holds = check_course(course)  # THREEWAY is in RAIL_PIECES since s58-t42
    with monkeypatch.context() as m:
        m.setattr(track_graph, "RAIL_REFUSED", track_graph.RAIL_REFUSED | {TileKind.THREEWAY})
        fails = check_course(course)
    assert holds.status is TrackStatus.VALID, holds
    assert fails.status is TrackStatus.INVALID, fails


def test_the_trail_reader_reads_every_pad_and_goal_on_each_board() -> None:
    for _, placed, course in BOARDS:
        layout = trail_layout(course)
        assert {c for _, c in layout.pads} == {(p.y, p.x) for _, p in placed}
        assert set(layout.goals) == {tuple(tr.readings(s, p)["goal"]) for s, p in placed}


def test_main_writes_both_readings_into_the_manifest(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(tr, "OUT_DIR", tmp_path)
    assert tr.main([]) == 0
    rows = json.loads((tmp_path / "boards.json").read_text())
    assert {r["name"]: r["sha256"] for r in rows} == PINNED
    for row in rows:
        assert hashlib.sha256((tmp_path / row["file"]).read_bytes()).hexdigest() == row["sha256"]
        for test in row["tests"]:
            assert {"holds", "fails", "differs_at", "declared", "checker"} <= test.keys()
            assert test["declared"] == ("finished" if test["name"] == "control_beside" else "any")
