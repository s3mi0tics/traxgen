# Path: traxgen/tests/test_tower_census.py
"""Stacker towers in the track checker: the census and the tower model (s58-t61).

One corpus course is vendored as bytes, since tests/fixtures/ is outside this task's
scope: 6ZFQ83RUN3 ("2 Tracks in One"), v3, app-saved, fetched from murmelbahn on
2026-08-19 (`~/Claude/Projects/traxgen-corpus/raw/`). Six pieces in it stand on
stacker towers, and it is built only from kinds in Colby's set.
"""

from __future__ import annotations

import base64
import dataclasses
import hashlib

import pytest

import scripts.probe_spiral_height as sh
import scripts.tower_census as tc
from traxgen.domain import Course, TileTowerTreeNodeData
from traxgen.graph import goal_rotation_for
from traxgen.heights import TOWERS, tile_heights
from traxgen.hex import HexVector
from traxgen.layout import TilePlacement, build_course
from traxgen.parser import parse_course
from traxgen.track_graph import SECOND_MARBLE, TrackStatus, check_course
from traxgen.types import TileKind

SIX_TOWERS = base64.b64decode(
    "0CrZw6pt/0i+q56dFKHboAMAAAA9YZZYewEAAA8yIFRyYWNrcyBpbiBPbmX/////AQAAAAAAAAAAAAAAAAIAAACD"
    "AAAAAAAAAM3MTL4AAAAAAAAAAAIAAAD+////AAAAAAIAAAAAAAAAAQAAACEAAAAAAAAAAQAAgP3///8AAAAAAwAA"
    "AAAAAAAEAAAAAwAAAAAAAAABAACAhAAAAAAAAADNzEy+AwAAAPr///8IAAAA/P///wAAAAAEAAAAAAAAAAIAAAAP"
    "AAAAAAAAAAEAAID/////AQAAAAUAAAABAAAALAAAAAcAAAAAAAAA7AMAAAAAAAAAAAAAAgAAAAAAAAAAAAAAAQAA"
    "gP7///8BAAAABgAAAAEAAAAsAAAADAAAAAAAAADoAwAAAAAAAAAAAAACAAAAAAAAAAAAAAABAACA/P///wEAAAAI"
    "AAAAAQAAACwAAAAGAAAABAAAAOoDAAAAAAAAAAAAAAIAAAAAAAAAAgAAAAEAAID+////AgAAAAoAAAAAAAAAAgAA"
    "AAgAAAAFAAAAAQAAgP7///8DAAAADgAAAAEAAAAsAAAAEgAAAAEAAADuAwAAAAAAAAAAAAACAAAAAAAAAAEAAAAB"
    "AACA/v///wQAAAASAAAAAQAAACsAAAANAAAAAAAAAOkDAAAAAAAAAAAAAAgAAAAAAAAAAQAAAAEAAID8////BAAA"
    "ABQAAAABAAAALAAAAAAAAAAFAAAA6wMAAAAAAAAAAAAAAgAAAAAAAAABAAAAAQAAgAUAAACDAAAA/v///wAAAAAE"
    "AAAAcT2KPu4DAAAAAAAAAAAAAAEAAABxPYo+AAAAAIQAAAD8////AAAAAAIAAABxPYo+6wMAAAAAAAAAAAAABQAA"
    "AHE9ij4AAAAA7AMAAAAAAAAAAAAAAAAAAHE9ij7qAwAAAAAAAAAAAAADAAAAcT2KPgAAAADoAwAAAAAAAAAAAAAC"
    "AAAAcT2KPukDAAAAAAAAAAAAAAUAAABxPYo+AAAAAIMAAAD9////AAAAAAQAAABxPYo+hAAAAP7///8CAAAAAQAA"
    "AHE9ij4AAAAAAAAAAAUAAAAAAAAA"
)
SHA256 = "33ab132ea7e59e123dd5cb75e0b5f873d7c73bda2b60cf6422f4a92bf8d328f0"


@pytest.fixture(scope="module")
def course():
    return parse_course(SIX_TOWERS)


def test_fixture_is_the_corpus_bytes() -> None:
    assert hashlib.sha256(SIX_TOWERS).hexdigest() == SHA256


def test_stacks_name_each_run_of_towers_and_what_stands_on_it(course) -> None:
    runs = list(tc.stacks(course))
    assert [len(s.towers) for s in runs] == [1] * 6
    assert sorted(s.towers[0].construction_data.kind.name for s in runs) == (
        ["STACKER_TOWER_CLOSED"] + ["STACKER_TOWER_OPENED"] * 5)
    assert sorted(s.top_kind.name for s in runs) == ["CROSS"] + ["CURVE"] * 5
    assert all(s.carries_a_tile and s.under == "BASE_LAYER_PIECE" for s in runs)
    # Each tower 14 small stackers, plus the stackers under it.
    assert sorted(s.raise_small for s in runs) == [14, 20, 21, 26, 27, 32]
    assert tc.colbys_kinds_only(course)


def test_the_model_keeps_every_piece_where_heights_puts_it(course) -> None:
    """Collapsing towers is heights.py's arithmetic written as a course: each piece on a
    tower stands where heights.py already said it did, and the towers are gone."""
    flat = tc.collapse_towers(course)
    before = sorted(t for t in tile_heights(course) if t[0] not in TOWERS)
    assert sorted(tile_heights(flat)) == before
    assert (TileKind.CROSS, (1, -2), 27) in before


def test_the_model_moves_rail_ends_from_towers_to_their_cells(course) -> None:
    towers = tc.tower_retainers(course)
    ends = [e for r in course.rail_construction_data
            for e in (r.exit_1_identifier, r.exit_2_identifier)]
    flat_ends = [e for r in tc.collapse_towers(course).rail_construction_data
                 for e in (r.exit_1_identifier, r.exit_2_identifier)]
    assert sum(e.retainer_id in towers for e in ends) == 6
    assert not any(e.retainer_id in towers for e in flat_ends)
    assert [e.exit_local_pos_y for e in flat_ends] == [e.exit_local_pos_y for e in ends]


def test_every_reason_is_found_not_only_the_first(course) -> None:
    assert tc.blockers(course) == {"towers", "a rail and a piece on one side"}
    # The checker stops at the stacked cell; with towers modelled, at the rail.
    assert "stacked cell" in check_course(tc.s58_t16(course)).reason
    assert "a rail and a piece beside it" in check_course(tc.modelled(course)).reason


def test_the_what_if_walk_gets_in_and_stops_on_an_unmeasured_step(course) -> None:
    """Until s59-t38 the walk stopped at heights 33 and 3: a launch pad 33 up beside a
    GOAL_BASIN at 3 whose side to it is closed. The step rule reads that as no connection,
    so the walk goes on to the next step, which no rule covers."""
    verdict = tc.what_if_walk(course)
    assert verdict.status is TrackStatus.UNMEASURED
    assert verdict.reason == "pieces side by side at heights 32 and 8: unmeasured"
    assert not tc.refused_before_walk(verdict)


def _swap_kind(course: Course, old: TileKind, new: TileKind) -> Course:
    """`course` with every `old` tile made a `new` one, in the same cell at the same height."""
    def swap(node: TileTowerTreeNodeData) -> TileTowerTreeNodeData:
        data = node.construction_data
        if data.kind is old:
            data = dataclasses.replace(data, kind=new)
        return dataclasses.replace(node, construction_data=data,
                                   children=tuple(swap(c) for c in node.children))

    return dataclasses.replace(course, layer_construction_data=tuple(
        dataclasses.replace(la, cell_construction_datas=tuple(
            dataclasses.replace(c, tree_node_data=swap(c.tree_node_data))
            for c in la.cell_construction_datas))
        for la in course.layer_construction_data))


@pytest.mark.parametrize("case", [c for c in sh.CASES if c.gap == 6], ids=lambda c: c.name)
def test_a_spiral_6_above_its_catch_is_no_reason_and_a_drop_6_still_is(case: sh.Case) -> None:
    """The census reads the checker's measured gaps: a SPIRAL may sit 6 or 7 above its
    CATCH (s58-t42, merged s59-t4), a DROP only 7. s58-t17's gap-6 boards, and each again
    with its SPIRAL swapped for a DROP."""
    _, spiral = sh.build_case(case)
    assert tc.blockers(spiral) == frozenset()
    assert not tc.refused_before_walk(check_course(tc.modelled(spiral)))
    drop = _swap_kind(spiral, TileKind.SPIRAL, TileKind.DROP)
    assert tc.blockers(drop) == {"a DROP 6 above its CATCH"}
    assert tc.refused_before_walk(check_course(tc.modelled(drop)))


def test_the_switch_guard_s_refusal_is_inside_the_walk() -> None:
    """Two of the pad's marbles into one SWITCH_LEFT, `test_switch_guard`'s
    `test_two_marbles_into_one_switch_are_unmeasured` board. Since s59-t5 the checker
    refuses at the switch's doorway, so the census, which finds no whole-course reason,
    agrees that the course reaches the walk."""
    p = HexVector(y=-3, x=2)

    def at(dy: int, dx: int) -> HexVector:
        return p + HexVector(y=dy, x=dx)

    tiles = (
        (TileKind.STARTER, p, 0),
        (TileKind.SWITCH_LEFT, at(0, 1), 5),
        (TileKind.CURVE, at(1, -1), 3),
        (TileKind.CROSS, at(1, 0), 2),
        (TileKind.CURVE, at(1, 1), 5),
        (TileKind.GOAL_RAIL, at(-1, 2), goal_rotation_for(1)),
    )
    course = build_course(plate_world_positions=(HexVector(y=0, x=0),),
                          tiles=tuple(TilePlacement(k, 0, cell, r) for k, cell, r in tiles))
    verdict = check_course(tc.modelled(course))
    assert verdict.status is TrackStatus.UNMEASURED
    assert verdict.reason.startswith(SECOND_MARBLE)
    assert not tc.refused_before_walk(verdict)
    assert tc.blockers(course) == frozenset()


def test_the_window_rules_out_a_height_that_puts_a_rail_past_its_limit() -> None:
    """A 2-cell rail (limit 5) from a piece 19 up to a piece on one tower: at its limit
    for a 14 tower, past it for 13, within it for 15. The reverse pins from above."""
    low = tc.RailEndHeight(0.0, 1)
    rails = [(2, tc.RailEndHeight(19.0, 0), low)]
    w = {x.tower: x for x in tc.tower_window(rails, (13, 14, 15))}
    assert (w[13].past, w[14].at_limit_tower_end_lower, w[15].past) == (1, 1, 0)
    rails = [(2, tc.RailEndHeight(9.0, 0), low)]
    w = {x.tower: x for x in tc.tower_window(rails, (13, 14, 15))}
    assert (w[13].past, w[14].at_limit_tower_end_higher, w[15].past) == (0, 1, 1)
    # Ends on equal numbers of towers say nothing about the height.
    assert tc.tower_window([(2, low, tc.RailEndHeight(9.0, 1))], (14,))[0] == tc.Window(14, 0, 0, 0)


def test_rules_in_order_counts_a_course_once_all_its_reasons_are_lifted() -> None:
    blocked = {"a": frozenset({"x"}), "b": frozenset({"x", "y"}),
               "c": frozenset({"y"}), "d": frozenset()}
    steps = tc.rules_in_order(blocked, first=("x",))
    assert [(s.label, s.courses_holding, s.new, s.total) for s in steps] == [
        ("x", 2, 1, 2), ("y", 2, 2, 4)]


@pytest.mark.integration
@pytest.mark.skipif(not tc.CORPUS.is_dir(), reason="corpus not on this machine")
def test_the_census_and_the_checker_agree_on_every_corpus_course() -> None:
    """On every app-saved course, the census finds no reason exactly when check_course,
    with towers modelled, gets into the walk."""
    corpus = tc.read_corpus(ladder=())
    app = [a for a in corpus.courses if a.code not in corpus.generated]
    assert len(app) == 674
    assert tc.check_agreement(app) == []
