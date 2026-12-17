"""A CURVE on a pillar's top cell and its control; the s59 night plan that plays them (s59-t8).

Path: traxgen/tests/test_probe_pillar_curve.py
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import replace
from pathlib import Path

from PIL import Image

import scripts.probe_pillar_curve as pc
from scripts.height_pieces import LEVEL_ID, LEVEL_TILE_SMALL
from scripts.night import DEFAULT_ROTATION, DeliverRound, ProbeRound, load_plan
from traxgen.domain import Course
from traxgen.graph import placed_tiles
from traxgen.heights import tile_heights
from traxgen.parser import parse_course
from traxgen.serializer import serialize_course
from traxgen.track_graph import TrackStatus, check_course
from traxgen.trail import layout_and_hidden
from traxgen.types import TileKind

BUILT = {case.name: (case, pc.build_case(case)) for case in pc.CASES}
PLAN = Path(pc.__file__).resolve().parent / "night_plans" / "s59.json"
# The boards s58 played (s58-t17's uploads, s58-t29's live run), replayed for call 7.
THREEWAY_BOARDS = ("RODC9VKI8M", "VNDQ7FUKNG")
SPIRAL_GAP6 = ("8O8UQ8QA4R", "984PBD5KZV")


def with_kind(course: Course, old: TileKind, new: TileKind) -> Course:
    """`course` with every `old` tile on its layers made a `new` one."""
    layers = []
    for layer in course.layer_construction_data:
        cells = []
        for cell in layer.cell_construction_datas:
            node = cell.tree_node_data
            if node.construction_data.kind is old:
                data = replace(node.construction_data, kind=new)
                cell = replace(cell, tree_node_data=replace(node, construction_data=data))
            cells.append(cell)
        layers.append(replace(layer, cell_construction_datas=tuple(cells)))
    return replace(course, layer_construction_data=tuple(layers))


def test_each_course_rebuilds_to_its_pinned_sha256_and_round_trips() -> None:
    for case, course in BUILT.values():
        data = serialize_course(course)
        assert hashlib.sha256(data).hexdigest() == case.sha256
        assert serialize_course(parse_course(data)) == data
        assert case.code is not None


def test_the_curve_stands_on_a_pillar_top_only_in_the_test_course() -> None:
    assert [t.kind for t in pc.on_pillar_tops(BUILT["pillar_curve"][1])] == [TileKind.CURVE]
    assert pc.on_pillar_tops(BUILT["level_curve"][1]) == []


def test_the_courses_share_their_level_and_pillars_and_differ_in_the_route_only() -> None:
    a, b = BUILT["pillar_curve"][1], BUILT["level_curve"][1]
    assert a.pillar_construction_data == b.pillar_construction_data
    assert a.layer_construction_data[-1].world_hex_position == \
        b.layer_construction_data[-1].world_hex_position
    for course in (a, b):
        tiles = list(placed_tiles(course))
        assert sorted(t.kind for t in tiles) == sorted(
            [TileKind.STARTER, TileKind.CURVE, TileKind.GOAL_BASIN])
        assert {t.layer_id for t in tiles} == {LEVEL_ID}
        assert {h for _, _, h in tile_heights(course)} == {LEVEL_TILE_SMALL}


def test_with_curve_tops_allowed_both_read_valid_and_only_the_pillar_top_is_refused() -> None:
    for _, course in BUILT.values():
        assert pc.check_with_curve_tops(course).status is TrackStatus.VALID
        assert pc.errors(course) == []
    assert check_course(BUILT["level_curve"][1]).status is TrackStatus.VALID
    # Today's checker refuses the pillar top and nothing else; a checker that allows
    # it (s59-t4's switch, on by default) would read VALID.
    today = check_course(BUILT["pillar_curve"][1])
    assert today.status is TrackStatus.VALID or "pillar" in today.reason


def test_allowing_curve_tops_still_refuses_a_drop_piece_on_one() -> None:
    dropped = with_kind(BUILT["pillar_curve"][1], TileKind.CURVE, TileKind.DROP)
    verdict = pc.check_with_curve_tops(dropped)
    assert verdict.status is TrackStatus.UNMEASURED
    assert "DROP on the level cell above a pillar" in verdict.reason


def test_the_trail_reader_reads_each_course_with_its_goal_in_view() -> None:
    for _, course in BUILT.values():
        layout, hidden = layout_and_hidden(course)
        assert len(layout.pads) == 1 and len(layout.goals) == 1
        assert hidden == ()


def test_judge_reads_each_codes_newest_run(tmp_path: Path) -> None:
    lines = pc.judge(tmp_path)
    assert [line.split(":")[0] for line in lines] == [
        f"{c.name} {c.code}" for c in pc.CASES]
    assert all("no run" in line for line in lines)
    blank = Image.new("RGB", (2400, 1080), (90, 120, 90))
    for case in pc.CASES:
        run = tmp_path / str(case.code) / "run_2"
        run.mkdir(parents=True)
        blank.save(run / "before.png")
        blank.save(run / "after_00.png")
        (run / "frames.json").write_text(json.dumps({"frames": 1, "placement": "active"}))
    for line in pc.judge(tmp_path):
        assert "[run_2]: placement active; trail no trail beside any launch pad" in line
        assert line.endswith("reads as: unread; declared finished")


def test_the_s59_plan_plays_the_probes_first_then_the_default_rotation() -> None:
    rounds = load_plan(PLAN, repeat=True, seed=0).rounds
    probes = [r for r in rounds if isinstance(r, ProbeRound)]
    assert list(rounds[:len(probes)]) == probes
    assert tuple(rounds[len(probes):]) == DEFAULT_ROTATION
    assert all(isinstance(r, DeliverRound) for r in rounds[len(probes):])
    by_judge = {r.judge: r for r in probes}
    assert by_judge["scripts.probe_pillar_curve --judge"].probe == tuple(
        c.code for c in pc.CASES)
    assert by_judge["scripts.probe_threeway_rail --judge"].probe == THREEWAY_BOARDS
    assert by_judge["scripts.probe_spiral_height --judge"].probe == SPIRAL_GAP6
    assert all(r.runs == 1 and r.declared for r in probes)
