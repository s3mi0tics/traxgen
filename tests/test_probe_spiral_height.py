"""SPIRAL height courses: pinned bytes, one changed term, two readings that differ (s58-t17).

Path: traxgen/tests/test_probe_spiral_height.py
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pytest

import scripts.probe_spiral_height as sh
from traxgen import track_graph
from traxgen.domain import Course
from traxgen.graph import placed_tiles
from traxgen.heights import tile_heights
from traxgen.parser import parse_course
from traxgen.serializer import serialize_course
from traxgen.track_graph import TrackStatus, check_course
from traxgen.trail import layout_and_hidden
from traxgen.types import TileKind

# The bytes the manifest's sha256 names (screenshots/spiral_height/cases.json).
PINNED = {
    "gap7_level6": "0818f8191b2b3a1e30dd6767ba79f76192563196c61752c29cd1bd9a9b70add3",
    "gap6_level6": "fe2d4b68c1269258e749bd945d176915f294fe63cb414e52cc4f763eecff0de5",
    "gap7_level7": "2126be0d5c3a6e837f1705e5be45b09c5a4d2c883cb4b8ac528e58056f4ee8ad",
    "gap6_level7": "5d2e8de58abc6d595d2d8ff9d19d428c41d5d46484ffaa48b6181033c6aa446c",
}
BUILT = {case.name: (case, *sh.build_case(case)) for case in sh.CASES}


def _heights(course: Course) -> dict[TileKind, int]:
    return {k: h for k, _, h in tile_heights(course)}  # one tile of each kind per course


def test_each_course_rebuilds_to_its_pinned_sha256_and_round_trips() -> None:
    assert set(BUILT) == set(PINNED)
    for name, (_, _, course) in BUILT.items():
        data = serialize_course(course)
        assert hashlib.sha256(data).hexdigest() == PINNED[name]
        assert serialize_course(parse_course(data)) == data


def test_the_spiral_stands_its_gap_above_the_catch_and_the_basin_at_the_catch() -> None:
    for case, _, course in BUILT.values():
        h = _heights(course)
        assert h[TileKind.SPIRAL] - h[TileKind.CATCH] == case.gap
        assert h[TileKind.GOAL_BASIN] == h[TileKind.CATCH] == case.catch_small
        assert h[TileKind.STARTER] == h[TileKind.SPIRAL] == case.level_small + 1


@pytest.mark.parametrize("test,control", [("gap6_level6", "gap7_level6"),
                                          ("gap6_level7", "gap7_level7")])
def test_each_gap6_course_differs_from_its_control_only_in_the_catch_height(
    test: str, control: str
) -> None:
    def tiles(name: str) -> set[tuple[TileKind, tuple[int, int], int]]:
        return {(k, c, h) for k, c, h in tile_heights(BUILT[name][2])}

    # The CATCH and its basin stand one higher; every other tile, the level and the
    # pillars are the control's.
    assert tiles(test) ^ tiles(control) == {
        (k, c, h + d) for k, c, h in tiles(control) if k in (TileKind.CATCH, TileKind.GOAL_BASIN)
        for d in (0, 1)
    }
    a, b = BUILT[test][2], BUILT[control][2]
    assert ({(t.kind, t.world_pos, t.hex_rotation) for t in placed_tiles(a)}
            == {(t.kind, t.world_pos, t.hex_rotation) for t in placed_tiles(b)})
    assert ([la.layer_height for la in a.layer_construction_data]
            == [la.layer_height for la in b.layer_construction_data])
    assert a.pillar_construction_data == b.pillar_construction_data


def test_readings_differ_at_the_goal_basin_and_fail_at_the_spiral() -> None:
    for case, centre, course in BUILT.values():
        r = sh.readings(case, centre)
        cells = {t.kind: (t.world_pos.y, t.world_pos.x) for t in placed_tiles(course)}
        assert tuple(r["differs_at"]) == tuple(r["goal"]) == cells[TileKind.GOAL_BASIN]
        assert tuple(r["spiral"]) == cells[TileKind.SPIRAL] == cells[TileKind.CATCH]
        assert tuple(r["pad"]) == cells[TileKind.STARTER]
        assert r["differs_at"] != r["spiral"]
        assert str(r["goal"]) in r["holds"] and str(r["spiral"]) in r["fails"]


def test_no_level_tile_stands_on_a_pillar_top_and_the_course_is_from_colbys_set() -> None:
    for _, _, course in BUILT.values():
        tops = {(p.upper_layer_id, p.upper_cell_local_position)
                for p in course.pillar_construction_data}
        assert len(tops) == 3
        assert not tops & {(t.layer_id, t.local_pos) for t in placed_tiles(course)}
        assert sh.errors(course) == []


def test_the_goal_is_in_clear_view_of_the_trail_reader() -> None:
    for _, _, course in BUILT.values():
        layout, hidden = layout_and_hidden(course)
        assert hidden == ()
        assert len(layout.pads) == 1 and len(layout.goals) == 1


def test_before_s58_t42_gap6_met_the_corpus_refusal_and_now_reads_valid(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """s58-t42 let a SPIRAL sit 6 above its CATCH; at 7 only, the corpus' refusal comes back."""
    old = {**track_graph.LEVEL_DROP_GAPS, TileKind.SPIRAL: frozenset({7})}
    for case, _, course in BUILT.values():
        assert check_course(course).status is TrackStatus.VALID
        with monkeypatch.context() as m:
            m.setattr(track_graph, "LEVEL_DROP_GAPS", old)
            verdict = check_course(course)
        if case.gap == 7:
            assert verdict.status is TrackStatus.VALID, verdict
            continue
        assert verdict.status is TrackStatus.UNMEASURED
        assert verdict.reason == "a SPIRAL 6 above its CATCH: only 7 measured"


def test_main_writes_both_readings_into_the_manifest(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(sh, "OUT_DIR", tmp_path)
    assert sh.main([]) == 0
    rows = json.loads((tmp_path / "cases.json").read_text())
    assert {r["name"]: r["sha256"] for r in rows} == PINNED
    for row in rows:
        assert hashlib.sha256((tmp_path / row["file"]).read_bytes()).hexdigest() == row["sha256"]
        assert {"holds", "fails", "differs_at", "declared", "checker", "gap"} <= row.keys()
        assert row["declared"] == ("finished" if row["gap"] == 7 else "any")
