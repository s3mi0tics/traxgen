"""The trail reader's five hard cases: a miss, a long route, two pads far apart and near (s54-t6).

Path: traxgen/tests/test_probe_trail_cases.py
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pytest

import scripts.probe_trail_cases as probe
from scripts.probe_trail_cases import (
    PLATES,
    TWO_PAD_SET,
    Case,
    build_cases,
    leaving_side,
    solo_status,
)
from traxgen.domain import Course
from traxgen.graph import placed_tiles
from traxgen.inventory import PRO_VERTICAL_STARTER_SET, Inventory
from traxgen.plates import STANDARD_SQUARE
from traxgen.ring_board import hex_distance, is_buildable, under_toolbar
from traxgen.route_search import generate_routes
from traxgen.serializer import serialize_course
from traxgen.track_graph import TrackStatus, check_course
from traxgen.trail import trail_layout
from traxgen.types import TileKind
from traxgen.validator import Rule, Severity, Violation, validate

NAMES = [
    "miss", "long", "two_far", "two_near", "one_misses",
    "miss_turn2", "miss_turn3", "miss_turn4", "miss_turn5", "near_one_misses", "base",
]


@pytest.fixture(scope="module")
def cases() -> dict[str, Case]:
    return {c.name: c for c in build_cases()}


def errors(case: Case, inventory: Inventory | None = None) -> list[Violation]:
    return [
        v
        for v in validate(case.course, inventory or case.inventory)
        if v.severity is Severity.ERROR
    ]


def tile_set(course: Course) -> set[tuple[TileKind, tuple[int, int], int]]:
    return {(t.kind, (t.world_pos.y, t.world_pos.x), t.hex_rotation) for t in placed_tiles(course)}


def test_the_cases_in_order(cases: dict[str, Case]) -> None:
    assert list(cases) == NAMES


@pytest.mark.parametrize("name", NAMES)
def test_every_case_is_buildable_valid_to_validate_and_readable(
    cases: dict[str, Case], name: str
) -> None:
    case = cases[name]
    assert errors(case) == []
    assert all(
        is_buildable(PLATES, c) and not under_toolbar(c) for r in case.routes for _, c, _ in r
    )
    layout = trail_layout(case.course)
    assert [cell for _, cell in layout.pads] == [(c.y, c.x) for c in case.pads]
    assert list(layout.goals) == [(c.y, c.x) for c in case.goals]


def test_the_two_pad_boards_exceed_the_starter_set_only_by_a_pad_and_a_goal(
    cases: dict[str, Case],
) -> None:
    for name in ("two_far", "two_near", "one_misses", "near_one_misses"):
        case = cases[name]
        assert case.inventory is TWO_PAD_SET
        found = errors(case, PRO_VERTICAL_STARTER_SET)
        assert {v.rule for v in found} == {Rule.INVENTORY_BUDGET_TILES}
        assert sorted(v.message.split(":")[0] for v in found) == [
            "Tile budget exceeded for GOAL_RAIL",
            "Tile budget exceeded for STARTER",
        ]


def test_miss_is_the_first_searched_course_with_only_its_goal_turned(
    cases: dict[str, Case],
) -> None:
    (handed_out,) = generate_routes(
        PRO_VERTICAL_STARTER_SET, plate_offsets=STANDARD_SQUARE, max_middle=3
    )
    assert hashlib.sha256(serialize_course(handed_out)).hexdigest().startswith("48d867ff4505")
    before, after = tile_set(handed_out), tile_set(cases["miss"].course)
    changed_before, changed_after = before - after, after - before
    assert len(changed_before) == len(changed_after) == 1
    (kind, cell, old), (kind2, cell2, new) = *changed_before, *changed_after
    assert kind is kind2 is TileKind.GOAL_RAIL and cell == cell2 and old != new
    verdict = check_course(cases["miss"].course)
    assert verdict.status is TrackStatus.INVALID
    assert "GOAL_RAIL has no way in" in verdict.reason


def test_long_has_five_middle_pieces_and_is_valid(cases: dict[str, Case]) -> None:
    (route,) = cases["long"].routes
    assert route[0][0] is TileKind.STARTER and route[-1][0] is TileKind.GOAL_RAIL
    assert len(route) - 2 == 5
    assert check_course(cases["long"].course).status is TrackStatus.VALID


@pytest.mark.parametrize("name", ["two_far", "one_misses"])
def test_far_pads_are_four_apart_and_the_routes_never_touch(
    cases: dict[str, Case], name: str
) -> None:
    a, b = cases[name].routes
    assert hex_distance(a[0][1], b[0][1]) >= 4
    assert not {c for _, c, _ in a} & {c for _, c, _ in b}
    assert all(hex_distance(p, q) >= 2 for _, p, _ in a for _, q, _ in b)


def test_near_pads_are_two_apart_and_leave_apart(cases: dict[str, Case]) -> None:
    a, b = cases["two_near"].routes
    assert hex_distance(a[0][1], b[0][1]) == 2
    assert all(hex_distance(p, q) >= 2 for _, p, _ in a for _, q, _ in b)
    gap = (leaving_side(a) - leaving_side(b)) % 6
    assert min(gap, 6 - gap) >= 2


@pytest.mark.parametrize("name", ["two_far", "two_near"])
def test_each_route_of_a_two_pad_board_is_valid_alone(cases: dict[str, Case], name: str) -> None:
    assert [solo_status(r) for r in cases[name].routes] == [TrackStatus.VALID] * 2
    assert check_course(cases[name].course).status is TrackStatus.UNMEASURED


def test_one_misses_has_exactly_one_route_invalid_alone(cases: dict[str, Case]) -> None:
    statuses = [solo_status(r) for r in cases["one_misses"].routes]
    assert sorted(s.name for s in statuses) == ["INVALID", "VALID"]
    turned = cases["one_misses"].routes[statuses.index(TrackStatus.INVALID)]
    assert turned == cases["miss"].routes[0]


def test_building_twice_gives_identical_bytes(cases: dict[str, Case]) -> None:
    again = {c.name: serialize_course(c.course) for c in build_cases()}
    assert again == {n: serialize_course(c.course) for n, c in cases.items()}


def test_main_writes_the_files_and_a_manifest_that_hashes_them(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setattr(probe, "OUT_DIR", tmp_path)
    assert probe.main([]) == 0
    rows = json.loads((tmp_path / "cases.json").read_text())
    assert [r["name"] for r in rows] == NAMES
    assert sorted(p.name for p in tmp_path.glob("*.course")) == sorted(f"{n}.course" for n in NAMES)
    for row in rows:
        data = (tmp_path / row["file"]).read_bytes()
        assert row["sha256"] == hashlib.sha256(data).hexdigest()
        assert row["bytes"] == len(data)
        assert "code" not in row
    by_name = {r["name"]: r for r in rows}
    assert [r["solo_checker"] for r in by_name["one_misses"]["routes"]] == ["INVALID", "VALID"]
    assert by_name["two_far"]["checker"] == "UNMEASURED"
    assert len(capsys.readouterr().out.splitlines()) == len(NAMES) + 1


# --- s55-t2: every wrong rotation, a near-pad miss, and the judge ----------------


def test_the_turned_cases_turn_only_the_goal_and_every_wrong_rotation_once(
    cases: dict[str, Case],
) -> None:
    (base,) = cases["base"].routes
    turned = ["miss", "miss_turn2", "miss_turn3", "miss_turn4", "miss_turn5"]
    rotations = set()
    for name in turned:
        (route,) = cases[name].routes
        assert route[:-1] == base[:-1]
        assert route[-1][:2] == base[-1][:2]
        rotations.add(route[-1][2])
        assert check_course(cases[name].course).status is TrackStatus.INVALID
    assert rotations == set(range(6)) - {base[-1][2]}
    assert check_course(cases["base"].course).status is TrackStatus.VALID


def test_near_one_misses_is_two_near_with_its_first_goal_turned(cases: dict[str, Case]) -> None:
    a, b = cases["near_one_misses"].routes
    near_a, near_b = cases["two_near"].routes
    assert b == near_b and a[:-1] == near_a[:-1] and a[-1][2] != near_a[-1][2]
    assert [solo_status(r) for r in (a, b)] == [TrackStatus.INVALID, TrackStatus.VALID]


def test_every_case_declares_an_outcome() -> None:
    assert set(probe.DECLARED) == set(NAMES)


@pytest.mark.parametrize(
    ("declared", "finished", "want"),
    [
        ("never finished", True, False),
        ("never finished", False, True),
        ("never finished", None, True),
        ("finished", True, True),
        ("finished", False, False),
        ("finished", None, None),
        ("any", True, True),
    ],
)
def test_agrees(declared: str, finished: bool | None, want: bool | None) -> None:
    assert probe.agrees(declared, finished) is want


def test_newest_run_takes_the_highest_run_number_not_the_last_by_name(tmp_path: Path) -> None:
    for name in ("run_2", "run_10", "run_9"):
        (tmp_path / name).mkdir()
        (tmp_path / name / "frames.json").write_text("{}")
    (tmp_path / "frames.json").write_text("{}")
    assert probe.newest_run(tmp_path) == tmp_path / "run_10"


def test_newest_run_falls_back_to_the_code_folder_then_none(tmp_path: Path) -> None:
    assert probe.newest_run(tmp_path) is None
    (tmp_path / "frames.json").write_text("{}")
    assert probe.newest_run(tmp_path) == tmp_path


def test_upload_keeps_the_code_of_a_case_whose_bytes_are_unchanged(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(probe, "OUT_DIR", tmp_path)
    assert probe.main([]) == 0
    rows = json.loads((tmp_path / "cases.json").read_text())
    rows[0]["code"] = "KEEPCODE01"
    (tmp_path / "cases.json").write_text(json.dumps(rows))
    assert probe.main([]) == 0
    again = json.loads((tmp_path / "cases.json").read_text())
    assert again[0]["code"] == "KEEPCODE01"
    assert all("code" not in r for r in again[1:])


def test_the_cases_are_searched_with_the_s54_kinds_only() -> None:
    """s55-t9: the search learned switches and the goal basin; the cases must not."""
    assert set(probe.SEARCH_SET.tiles) == probe.CASE_KINDS
    assert {
        TileKind.STARTER, TileKind.CURVE, TileKind.CROSS, TileKind.GOAL_RAIL
    } == probe.CASE_KINDS
