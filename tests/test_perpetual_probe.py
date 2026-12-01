"""Cycle-finder invariants: net height 0, the set's counts, every edge a measured rule (s55-t50).

Path: traxgen/tests/test_perpetual_probe.py

The search is held to one cannon placement so the suite stays fast; that cannon is the
one the probe's best fed loop uses, so the fed-loop tests run on the real candidate.
"""

from __future__ import annotations

import dataclasses
from collections import Counter
from types import MappingProxyType

import pytest

import scripts.perpetual_probe as pp
from traxgen.hex import HexVector
from traxgen.inventory import PRO_VERTICAL_STARTER_SET, RailLength
from traxgen.parser import parse_course
from traxgen.route_search import RAIL_DROPS
from traxgen.serializer import serialize_course
from traxgen.track_graph import RAIL_MAX_DROP, TrackStatus, TrackVerdict, check_course
from traxgen.types import TileKind
from traxgen.validator import Severity, validate

CANNON = (HexVector(y=-5, x=3), 5)


@pytest.fixture(scope="module")
def loops() -> list[pp.Loop]:
    return sorted(pp.find_loops(max_pieces=6, cannons=[CANNON]), key=pp.loop_key)


@pytest.fixture(scope="module")
def fed(loops: list[pp.Loop]) -> list[tuple[pp.Loop, pp.Piece, object]]:
    return pp.best_fed(loops, 2)


def test_loops_exist_for_the_cannon(loops: list[pp.Loop]) -> None:
    assert loops
    assert min(len(lp.pieces) for lp in loops) == 5


def test_every_loop_has_net_height_zero_and_its_heights_follow_its_edges(
    loops: list[pp.Loop],
) -> None:
    for loop in loops:
        assert loop.net_rise == 0
        n = len(loop.pieces)
        for i, edge in enumerate(loop.edges):
            here, there = loop.pieces[i], loop.pieces[(i + 1) % n]
            assert there.height - here.height == edge.rise
            assert here.height >= 0


def test_every_edge_is_a_measured_rule(loops: list[pp.Loop]) -> None:
    played = {length: set(drops) for length, drops in RAIL_DROPS.items()}
    for loop in loops:
        cannon = loop.pieces[0]
        assert cannon.kind is TileKind.CANNON
        assert loop.edges[0] == pp.Edge(pp.CLIMB, (5 + cannon.rotation) % 6, 3, 6)
        last = loop.edges[-1]
        # Back into the cannon by its side 2, beside it at its own height.
        assert last.how == pp.STEP and (last.direction + 3) % 6 == (2 + cannon.rotation) % 6
        assert loop.pieces[-1].cell.neighbor(last.direction) == cannon.cell
        for i, edge in enumerate(loop.edges[1:], start=1):
            source, landing = loop.pieces[i], loop.pieces[(i + 1) % len(loop.pieces)]
            match edge.how:
                case pp.RAIL:
                    assert source.kind in pp.RAIL_SOURCES
                    assert landing.kind in pp.RAIL_LANDINGS
                    assert -edge.rise in played[edge.length]
                    assert 0 < -edge.rise <= RAIL_MAX_DROP[edge.length]
                case pp.CATCH:
                    assert landing.kind is TileKind.CATCH and edge.rise == -6
                case pp.STEP:
                    assert edge.rise == 0 and edge.length == 1
                    assert source.cell.neighbor(edge.direction) == landing.cell
                case _:
                    pytest.fail(f"unexpected edge {edge}")


def test_no_two_pieces_or_rail_cells_share_a_cell(loops: list[pp.Loop]) -> None:
    for loop in loops:
        cells = [p.cell for p in loop.pieces]
        for i, edge in enumerate(loop.edges):
            if edge.how in (pp.RAIL, pp.CLIMB):
                cells += pp._line(loop.pieces[i].cell, edge.direction, edge.length)[:-1]
        assert len(cells) == len(set(cells))


def test_every_loop_fits_the_set(loops: list[pp.Loop]) -> None:
    inv = PRO_VERTICAL_STARTER_SET
    buckets = {2: RailLength.SHORT, 3: RailLength.MEDIUM, 4: RailLength.LONG}
    for loop in loops:
        kinds = Counter(p.kind for p in loop.pieces)
        assert all(n <= inv.tile_count(k) for k, n in kinds.items())
        for length, n in loop.rails.items():
            assert n <= inv.straight_rail_limits[buckets[length]]
    for loop in loops[:: max(1, len(loops) // 20)]:
        assert pp.inventory_errors(pp.loop_course(loop)) == []


def test_no_cannon_or_no_medium_rail_means_no_loop() -> None:
    inv = PRO_VERTICAL_STARTER_SET
    no_cannon = dataclasses.replace(
        inv, tiles=MappingProxyType({k: v for k, v in inv.tiles.items() if k != TileKind.CANNON})
    )
    assert list(pp.find_loops(inventory=no_cannon, cannons=[CANNON])) == []
    no_medium = dataclasses.replace(
        inv, straight_rail_limits=MappingProxyType({**inv.straight_rail_limits,
                                                    RailLength.MEDIUM: 0}),
    )
    assert list(pp.find_loops(inventory=no_medium, cannons=[CANNON])) == []


def test_a_loop_without_a_merge_cannot_be_fed(loops: list[pp.Loop]) -> None:
    shortest = loops[0]
    assert not any(p.kind in pp.MERGES for p in shortest.pieces)
    assert pp.attach_starter(shortest) is None


def test_a_fed_loop_is_a_checker_loop_on_measured_edges_and_fits_the_set(fed: list) -> None:
    assert fed
    for _loop, pad, course in fed:
        assert pad.kind is TileKind.STARTER
        verdict = check_course(course)
        assert verdict.status is TrackStatus.INVALID
        assert verdict.reason.startswith("loop:")
        assert pp.inventory_errors(course) == []
        data = serialize_course(course)
        assert serialize_course(parse_course(data)) == data


def test_the_spare_goal_keeps_the_loop_and_clears_every_error(fed: list) -> None:
    loop, pad, _ = fed[0]
    spare = pp.spare_goal(loop, pad)
    assert spare is not None
    goal, course = spare
    assert goal.kind is TileKind.GOAL_BASIN
    assert pp.is_checker_loop(check_course(course))
    assert [v for v in validate(course, PRO_VERTICAL_STARTER_SET)
            if v.severity is Severity.ERROR] == []


def test_a_climb_past_the_measured_one_is_unmeasured_not_a_loop(fed: list) -> None:
    """Mutation check: lift the climb's landing piece by 1, so the cannon climbs 7 over 3."""
    loop, pad, _ = fed[0]
    landing = loop.pieces[1]
    assert loop.edges[1].how == pp.RAIL  # it falls 1 further, within its limit
    lifted = dataclasses.replace(
        loop,
        pieces=(loop.pieces[0], dataclasses.replace(landing, height=landing.height + 1),
                *loop.pieces[2:]),
    )
    verdict = check_course(pp.loop_course(lifted, (pad,)))
    assert verdict.status is TrackStatus.UNMEASURED
    assert "climbing 7 over 3" in verdict.reason


def test_is_checker_loop_reads_only_the_loop_reason() -> None:
    assert pp.is_checker_loop(TrackVerdict(TrackStatus.INVALID, "loop: back again"))
    assert not pp.is_checker_loop(TrackVerdict(TrackStatus.INVALID, "dead end: x"))
    assert not pp.is_checker_loop(TrackVerdict(TrackStatus.VALID, "loop: no"))
