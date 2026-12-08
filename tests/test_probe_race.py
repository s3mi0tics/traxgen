"""Race-mode candidate boards (s58-t9): rebuilt to their bytes, routes kept apart, each route VALID.

Path: traxgen/tests/test_probe_race.py
"""

from __future__ import annotations

import dataclasses
import hashlib
import json
from itertools import combinations
from pathlib import Path

import pytest

from scripts import probe_race as pr
from scripts.piece_timing import BASE, PIECE, RAIL_CELL, Fit
from traxgen.boards import STANDARD_SQUARE
from traxgen.hex import HexVector
from traxgen.layout import owning_plate
from traxgen.route_search import course_of
from traxgen.serializer import serialize_course
from traxgen.track_graph import TrackStatus

# The bytes each board was built to when s58-t9 ran; screenshots/race/race.json
# carries the same sums beside the share codes.
BOARD_SHA256 = {
    "race_a": "bf14bfc497570aa77e56d25fab28e8773fb46e75490bb9beae7dd128d06b4973",
    "race_b": "562474507bae4c2c57df6d5ac93e5f002131c2a564704f61a2073c00f54f7a4f",
    "race_rails": "d8a336069f565e56765ffbf1e2ae3f1fc2568eea94ec9957a26d09d5d8394c9c",
    "control": "54f9486e2fd2d821f295fd8dab6bccdfc88c41e41cbe5a663cdc4b5b51abd69a",
}


@pytest.fixture(scope="module")
def checks() -> dict[str, pr.BoardCheck]:
    return {b.name: pr.check_board(b) for b in pr.BOARDS}


def test_each_board_rebuilds_to_its_bytes(checks: dict[str, pr.BoardCheck]) -> None:
    for name, check in checks.items():
        data = serialize_course(check.course)
        assert hashlib.sha256(data).hexdigest() == BOARD_SHA256[name], name


def test_each_played_route_rebuilds_to_the_course_played_alone() -> None:
    played = [r for r in pr.ROUTES.values() if r.solo is not None]
    assert len(played) == len(pr.ROUTES) - 1  # all but UKSE_moved
    for r in played:
        assert r.solo is not None
        data = serialize_course(
            course_of(r.route, plate_offsets=STANDARD_SQUARE, title=r.solo.title)
        )
        assert hashlib.sha256(data).hexdigest() == r.solo.sha256, r.name


def test_no_cell_of_one_route_neighbours_another(checks: dict[str, pr.BoardCheck]) -> None:
    for check in checks.values():
        assert check.spacing >= pr.SPACING
        for a, b in combinations(check.board.routes, 2):
            cells_a, cells_b = pr.occupied(a.route), pr.occupied(b.route)
            assert not cells_a & cells_b
            doors = {c.neighbor(side) for c in cells_a for side in range(6)}
            assert not doors & cells_b, (check.board.name, a.name, b.name)


def test_each_route_is_valid_alone_and_in_place(checks: dict[str, pr.BoardCheck]) -> None:
    for check in checks.values():
        for rc in check.routes:
            assert rc.alone.status is TrackStatus.VALID
            assert rc.in_place.status is TrackStatus.VALID
            assert rc.walks_own_tiles
        assert check.ok


def test_the_checker_refuses_the_whole_board_for_its_three_pads(
    checks: dict[str, pr.BoardCheck],
) -> None:
    for check in checks.values():
        assert check.whole.status is TrackStatus.UNMEASURED
        assert check.whole.reason.startswith("3 starters")


def test_the_trail_reader_lays_out_three_pads_and_three_goals(
    checks: dict[str, pr.BoardCheck],
) -> None:
    for check in checks.values():
        assert len(check.pads) == 3
        assert sorted(check.goals) == sorted(
            (r.route.tiles[-1][1].y, r.route.tiles[-1][1].x) for r in check.board.routes
        )


def test_only_inventory_rules_fail_against_one_set(checks: dict[str, pr.BoardCheck]) -> None:
    for check in checks.values():
        assert check.other_errors == ()
        assert "INVENTORY_BUDGET_TILES" in check.inventory_errors  # three launch pads


def test_every_rail_end_names_the_plate_that_owns_its_cell(
    checks: dict[str, pr.BoardCheck],
) -> None:
    plates = tuple(HexVector(y=y, x=x) for y, x in STANDARD_SQUARE)
    for check in checks.values():
        layers = check.course.layer_construction_data
        by_id = {layer.layer_id: layer for layer in layers}
        assert not check.course.pillar_construction_data
        for rail in check.course.rail_construction_data:
            for end in (rail.exit_1_identifier, rail.exit_2_identifier):
                world = by_id[end.retainer_id].world_hex_position + end.cell_local_hex_pos
                found = owning_plate(plates, world)
                assert found is not None
                assert layers[found[0]].layer_id == end.retainer_id


def test_race_boards_hold_equal_pieces_and_rail_cells_and_the_control_does_not(
    checks: dict[str, pr.BoardCheck],
) -> None:
    for check in checks.values():
        shapes = [(rc.pieces, rc.rail_cells) for rc in check.routes]
        if check.board.kind is pr.BoardKind.RACE:
            assert len(set(shapes)) == 1, check.board.name
            kinds = {tuple(k for k, _, _ in r.route.middle) for r in check.board.routes}
            assert len(kinds) >= 2, check.board.name
        else:
            assert sorted(rc.rail_cells for rc in check.routes) == [0, 2, 4]


def test_predicted_times_follow_the_fit(checks: dict[str, pr.BoardCheck]) -> None:
    model = Fit(
        columns=(BASE, PIECE, RAIL_CELL),
        estimate={BASE: 6.0, PIECE: 0.1, RAIL_CELL: 0.25},
        stderr={}, aliases={}, runs=0, rms=None, dof=0,
    )
    for check in checks.values():
        times = [pr.predicted(rc, model) for rc in check.routes]
        expected = [6.0 + 0.1 * rc.pieces + 0.25 * rc.rail_cells for rc in check.routes]
        assert times == pytest.approx(expected)
        if check.board.kind is pr.BoardKind.RACE:
            assert pr.spread(times) == pytest.approx(0.0)
        else:
            assert pr.spread(times) == pytest.approx(1.0)


def test_a_rerun_keeps_the_codes_an_earlier_upload_got(tmp_path: Path) -> None:
    manifest = tmp_path / "race.json"
    assert pr.known_codes(manifest) == {}
    manifest.write_text(json.dumps({"rows": [
        {"name": "race_a", "sha256": "aa", "code": "ABCDEFGHIJ"},
        {"name": "race_b", "sha256": "bb"},
    ]}))
    assert pr.known_codes(manifest) == {"aa": "ABCDEFGHIJ"}


def test_merge_refuses_a_cell_held_twice() -> None:
    route = pr.ROUTES["OA59BR6E6Y"].route
    course = course_of(route, plate_offsets=STANDARD_SQUARE)
    with pytest.raises(ValueError, match="held twice"):
        pr.merge([course, course])


def test_a_board_whose_routes_sit_one_step_apart_fails_its_check() -> None:
    # 94L5IYR6WD's crosses run down column 2; 4STFJHJMMX's goal is at (0, 4), and
    # its switch at (1, 3) neighbours the cross at (1, 2).
    near = pr.RaceRoute("94L5IYR6WD", pr._route([
        (pr.T.STARTER, (2, 2), 0), (pr.T.CROSS, (1, 2), 0), (pr.T.CROSS, (0, 2), 0),
        (pr.T.CROSS, (-1, 2), 0), (pr.T.GOAL_RAIL, (-2, 2), 3)]))
    board = dataclasses.replace(
        pr.BOARDS[0], routes=(pr.ROUTES["4STFJHJMMX"], near, pr.ROUTES["QNDW55SXSO"])
    )
    check = pr.check_board(board)
    assert check.spacing == 1
    assert not check.ok
