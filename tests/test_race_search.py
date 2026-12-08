"""Race search (s58-t44): pinned boards rebuilt to their bytes, kept apart, timed by the trail fit.

Path: traxgen/tests/test_race_search.py
"""

from __future__ import annotations

import hashlib
import json
import math
import random
from collections import Counter
from itertools import combinations, pairwise
from pathlib import Path

import pytest

from scripts import probe_race as pr
from scripts import race_result
from scripts import race_search as rs
from scripts.piece_timing import BASE, RAIL, RAIL_CELL, RAIL_DROP, Collected, Observation, Timer
from traxgen.hex import HexVector
from traxgen.route_search import CANNON_RAILS, RAIL_DROPS, RAIL_LANDINGS, RAIL_SOURCES, Route
from traxgen.track_graph import TrackStatus
from traxgen.types import TileKind

# The bytes each pinned board was built to when s58-t44 ran.
BOARD_SHA256 = {
    "long_1": "86e1d153c576790cc9a5bf0a3cd185879cdadc1d908062a76dc8425d362b81df",
    "long_2": "d752bde06cdadda0e8587f5cf9e25a69ea5538d379b4185d3e2211df44355a44",
    "long_3": "6601a84cafcefd97603c8163e78f74e12003016d2d77656efee95156e268d207",
    "long_control": "1cd49f9c21c5b2d0103e36e0321e63403aecf70f5cd6d3e0bdd5211b8b95ebcb",
}

# The trail fit's estimates on 2026-12-08, when the boards were found (49 runs).
TONIGHT = {
    BASE: 0.589, "CANNON": -0.281, "CROSS": 0.218, "CURVE": 0.135, "SWITCH_LEFT": 0.276,
    "SWITCH_RIGHT": 0.314, "THREEWAY": 0.055, RAIL: -0.032, RAIL_CELL: 0.302,
    RAIL_DROP: -0.205, "GOAL_BASIN": 0.134,
}
KINDS = ("CANNON", "CROSS", "CURVE", "SWITCH_LEFT", "SWITCH_RIGHT", "THREEWAY")


def runs_like_tonight(n: int = 60, noise: float = 0.01) -> list[Observation]:
    """Made-up runs whose durations follow TONIGHT exactly, up to +-`noise`, one per course."""
    rng = random.Random(7)
    out = []
    for i in range(n):
        terms: Counter[str] = Counter({BASE: 1})
        for k in KINDS:
            terms[k] = rng.randint(0, 3)
        if rng.random() < 0.6:
            terms[RAIL] = rng.randint(1, 2)
            terms[RAIL_CELL] = terms[RAIL] * rng.randint(2, 4)
            terms[RAIL_DROP] = rng.choice((0, 2, 4, 5))
        terms[rng.choice(("GOAL_RAIL", "GOAL_BASIN"))] = 1
        clean = {k: float(v) for k, v in terms.items() if v}
        duration = sum(TONIGHT.get(k, 0.0) * v for k, v in clean.items())
        out.append(Observation(f"run{i}", f"C{i:09d}", duration + noise * (-1) ** i, clean))
    return out


@pytest.fixture(scope="module")
def model() -> rs.Model:
    return rs.model_of(runs_like_tonight())


@pytest.fixture(scope="module")
def checks() -> dict[str, pr.BoardCheck]:
    return {b.name: pr.check_board(b) for b in rs.BOARDS}


# --- the pinned boards -----------------------------------------------------------

def test_each_board_rebuilds_to_its_bytes(checks: dict[str, pr.BoardCheck]) -> None:
    assert set(checks) == set(BOARD_SHA256)
    for name, check in checks.items():
        data = pr.serialize_course(check.course)
        assert hashlib.sha256(data).hexdigest() == BOARD_SHA256[name], name


def test_no_cell_of_one_route_comes_within_two_steps_of_another(
    checks: dict[str, pr.BoardCheck],
) -> None:
    for check in checks.values():
        assert check.spacing >= pr.SPACING
        for a, b in combinations(check.board.routes, 2):
            cells_a, cells_b = pr.occupied(a.route), pr.occupied(b.route)
            doors = {c.neighbor(side) for c in cells_a for side in range(6)}
            assert not (cells_a | doors) & cells_b, (check.board.name, a.name, b.name)
            assert pr.spacing(a.route, b.route) >= pr.SPACING


def test_each_route_is_valid_alone_and_in_place_and_walks_only_its_tiles(
    checks: dict[str, pr.BoardCheck],
) -> None:
    for check in checks.values():
        assert check.ok, check.board.name
        for rc in check.routes:
            assert rc.alone.status is TrackStatus.VALID
            assert rc.in_place.status is TrackStatus.VALID
            assert rc.walks_own_tiles
        assert check.other_errors == ()
        assert len(check.pads) == 3 and len(check.goals) == 3


def test_each_route_has_one_marble_one_way_and_a_goal_the_trail_sees() -> None:
    for board in rs.BOARDS:
        for r in board.routes:
            assert rs.route_problem(r.route) is None, r.name


def test_the_search_counts_a_route_as_the_board_walk_does(
    checks: dict[str, pr.BoardCheck],
) -> None:
    for check in checks.values():
        for rr, rc in zip(check.board.routes, check.routes, strict=True):
            assert rs.terms_of(rr.route) == dict(rc.terms), rr.name


def test_race_routes_are_long_and_matched_and_the_control_is_a_staircase(
    model: rs.Model, checks: dict[str, pr.BoardCheck],
) -> None:
    for check in checks.values():
        times = []
        for rc in check.routes:
            p = rs.predict(model, rc.terms)
            assert isinstance(p, rs.Prediction)
            times.append(p.seconds)
        assert rs.timing_problems(check.board.kind, times) == [], check.board.name
        if check.board.kind is pr.BoardKind.RACE:
            assert min(times) >= rs.MIN_FINISH_S
            assert max(times) - min(times) < rs.RACE_SPREAD_S
        else:
            t = sorted(times)
            assert all(b - a >= rs.CONTROL_STEP_S for a, b in pairwise(t))
    kinds = [b.kind for b in rs.BOARDS]
    assert kinds.count(pr.BoardKind.RACE) >= 3 and kinds.count(pr.BoardKind.CONTROL) == 1


def test_no_launch_pad_starts_routes_on_two_race_boards() -> None:
    pads = [r.route.tiles[0][1] for b in rs.BOARDS if b.kind is pr.BoardKind.RACE
            for r in b.routes]
    assert len(pads) == len(set(pads))


# --- predictions -----------------------------------------------------------------

def test_the_model_is_fitted_on_the_trail_clock(monkeypatch: pytest.MonkeyPatch,
                                                tmp_path: Path) -> None:
    asked = []

    def fake(screens: Path, timer: Timer = Timer.STOP_SQUARE) -> Collected:
        asked.append(timer)
        return Collected(runs_like_tonight())

    monkeypatch.setattr(rs, "collect", fake)
    rs.trail_model(tmp_path)
    assert asked == [Timer.TRAIL]


def test_a_prediction_is_the_fit_with_its_errors(model: rs.Model) -> None:
    terms = {BASE: 1.0, "CURVE": 4.0, "SWITCH_LEFT": 1.0, RAIL: 2.0, RAIL_CELL: 7.0,
             "GOAL_BASIN": 1.0}
    p = rs.predict(model, terms)
    assert isinstance(p, rs.Prediction)
    assert p.seconds == pytest.approx(model.fit.predict(terms))
    assert p.seconds == pytest.approx(sum(TONIGHT[k] * v for k, v in terms.items()), abs=0.02)
    assert p.error == pytest.approx(math.hypot(model.sigma, p.model_error))
    farther = rs.predict(model, {**terms, RAIL_CELL: 14.0})
    assert isinstance(farther, rs.Prediction)
    assert farther.model_error > p.model_error  # a route farther from the runs is less certain


def test_a_piece_the_trail_never_timed_or_timed_on_few_courses_gets_no_time(
    model: rs.Model,
) -> None:
    assert rs.predict(model, {BASE: 1.0, "THREE_ENTRANCE_FUNNEL": 1.0, "GOAL_RAIL": 1.0}) == (
        "no trail time for THREE_ENTRANCE_FUNNEL")
    runs = runs_like_tonight()
    runs[0] = Observation("x", "X", 1.0, {**runs[0].terms, "SPIRAL": 1.0})
    runs[1] = Observation("y", "Y", 1.5, {**runs[1].terms, "SPIRAL": 1.0})
    thin = rs.model_of(runs)
    assert "SPIRAL" in thin.thin
    assert rs.predict(thin, {BASE: 1.0, "SPIRAL": 1.0, "GOAL_RAIL": 1.0}) == (
        "too few courses for SPIRAL")
    assert any(line.startswith("THREE_ENTRANCE_FUNNEL") for line in rs.no_trail_time(model))


def test_the_spread_error_cancels_what_two_routes_share(model: rs.Model) -> None:
    a = {BASE: 1.0, "CURVE": 3.0, RAIL_CELL: 4.0, RAIL: 1.0, "GOAL_RAIL": 1.0}
    b = {BASE: 1.0, "CURVE": 5.0, RAIL_CELL: 4.0, RAIL: 1.0, "GOAL_RAIL": 1.0}
    assert rs.spread_error(model, a, a) == 0.0
    only = model.sigma * math.sqrt(rs._leverage(model, {"CURVE": 2.0}))
    assert rs.spread_error(model, b, a) == pytest.approx(only)
    p = rs.predict(model, a)
    assert isinstance(p, rs.Prediction)
    assert rs.spread_error(model, a, {}) == pytest.approx(p.model_error)


def test_timing_problems_name_what_is_wrong() -> None:
    race, control = pr.BoardKind.RACE, pr.BoardKind.CONTROL
    assert rs.timing_problems(race, [3.1, 3.2, 3.3]) == []
    assert rs.timing_problems(race, [2.9, 3.0, 3.1]) == ["a route predicted under 3.0 s"]
    assert rs.timing_problems(race, [3.0, 3.1, 3.35]) == ["spread 0.35 >= 0.3"]
    assert rs.timing_problems(race, [3.0, None, 3.1]) == ["a route has no trail time"]
    assert rs.timing_problems(control, [2.1, 2.9, 3.7]) == []
    assert rs.timing_problems(control, [1.9, 2.9, 3.7]) == ["earliest under 2.0 s"]
    assert rs.timing_problems(control, [2.1, 2.5, 3.7]) == ["steps under 0.75 s"]


# --- the search ------------------------------------------------------------------

def test_a_walk_keeps_routes_in_its_window_and_moves_as_the_route_search_does() -> None:
    pad = HexVector(y=2, x=4)

    def time_of(route: Route) -> float:
        return len(route.tiles) + 0.5 * sum(
            pr.hex_distance(route.tiles[i][1], route.tiles[i + 1][1]) for i, _, _ in route.rails)

    routes = list(rs.walks(pad, random.Random(1), time_of, low=6.0, high=8.0, nodes=2000,
                           keep=50))
    assert routes
    for route in routes:
        assert 6.0 <= time_of(route) <= 8.0
        assert route.tiles[0] == (TileKind.STARTER, pad, 0)
        assert route.tiles[-1][0] in (TileKind.GOAL_RAIL, TileKind.GOAL_BASIN)
        cells = [c for _, c, _ in route.tiles]
        assert len(cells) == len(set(cells))
        assert len(route.rails) <= rs.MAX_RAILS
        for index, _, drop in route.rails:
            source, landing = route.tiles[index], route.tiles[index + 1]
            assert source[0] in RAIL_SOURCES and landing[0] in RAIL_LANDINGS
            length = pr.hex_distance(source[1], landing[1])
            table = CANNON_RAILS if source[0] is TileKind.CANNON else RAIL_DROPS
            assert drop in table[length]


def test_the_search_returns_only_routes_that_can_race(model: rs.Model) -> None:
    pads = [HexVector(y=-6, x=4), HexVector(y=4, x=-3)]
    found = rs.candidates(model, 3, pads=pads, walks_per_pad=2)
    assert found
    for c in found:
        assert rs.MIN_FINISH_S <= c.prediction.seconds <= rs.MAX_FINISH_S
        assert rs.route_problem(c.route) is None
        assert c.cells == pr.occupied(c.route)
        assert c.route.tiles[0][1] in pads


def _made_up(pad: tuple[int, int], seconds: float, kinds: str, error: float = 0.5
             ) -> rs.Candidate:
    """A candidate whose cells are its pad and the cell beside it, with a given time."""
    cell = HexVector(*pad)
    route = Route(((TileKind.STARTER, cell, 0), *((TileKind[k], cell.neighbor(0), 0)
                                                  for k in kinds.split()),
                   (TileKind.GOAL_RAIL, cell.neighbor(3), 0)))
    cells = frozenset({cell, cell.neighbor(0), cell.neighbor(3)})
    return rs.Candidate(route, {}, rs.Prediction(seconds, error, error), cells, rs.halo(cells),
                        (seconds,))


def test_boards_hold_apart_routes_matched_in_time_and_a_staircase_control() -> None:
    pool = [
        _made_up((0, 0), 3.10, "CURVE"), _made_up((0, 8), 3.15, "CROSS"),
        _made_up((8, 0), 3.20, "THREEWAY"), _made_up((0, 2), 3.12, "CANNON"),  # too near (0, 0)
        _made_up((8, 8), 3.60, "CURVE"), _made_up((-8, 8), 3.62, "CROSS"),
        _made_up((16, 0), 3.65, "CURVE CURVE"),
    ]
    slow = [_made_up((0, 0), 2.1, "SWITCH_LEFT"), _made_up((0, 8), 2.9, "SWITCH_RIGHT"),
            _made_up((8, 0), 3.7, "CURVE CROSS")]
    boards = rs.pick_boards(pool, slow, races=3)
    kinds = [k for k, _ in boards]
    assert kinds == [pr.BoardKind.RACE, pr.BoardKind.RACE, pr.BoardKind.CONTROL]
    for kind, trio in boards:
        assert all(pr.spacing(a.route, b.route) >= pr.SPACING for a, b in combinations(trio, 2))
        t = sorted(c.prediction.seconds for c in trio)
        if kind is pr.BoardKind.RACE:
            assert t[-1] - t[0] < rs.RACE_SPREAD_S
        else:
            assert all(b - a >= rs.CONTROL_STEP_S for a, b in pairwise(t))
    raced = [c.route.tiles[0][1] for k, trio in boards if k is pr.BoardKind.RACE for c in trio]
    assert len(raced) == len(set(raced))


def test_two_routes_two_steps_apart_never_share_a_board() -> None:
    # (0, 0)'s cells reach (0, 1), and (0, 4)'s reach (0, 3): one empty cell between them.
    near = [_made_up((0, 0), 3.10, "CURVE"), _made_up((0, 4), 3.11, "CROSS"),
            _made_up((8, 0), 3.12, "THREEWAY")]
    assert pr.spacing(near[0].route, near[1].route) == 2
    assert rs.pick_boards(near, [], races=1) == []
    far = [near[0], _made_up((0, 5), 3.11, "CROSS"), near[2]]
    assert [k for k, _ in rs.pick_boards(far, [], races=1)] == [pr.BoardKind.RACE]


# --- the command -----------------------------------------------------------------

def test_the_manifest_lists_each_routes_time_and_race_result_can_lay_it_out(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, model: rs.Model,
    capsys: pytest.CaptureFixture[str],
) -> None:
    monkeypatch.setattr(rs, "trail_model", lambda _screens: model)
    uploads: list[bytes] = []

    def upload(data: bytes) -> tuple[str, int]:
        uploads.append(data)
        return f"CODE{len(uploads):06d}", 1

    monkeypatch.setattr("traxgen.uploader.upload_course_with_retry", upload)
    assert rs.main(["--screens", str(tmp_path)]) == 0
    assert uploads == []
    manifest = tmp_path / rs.OUT / "race_search.json"
    doc = json.loads(manifest.read_text())
    assert doc["model"]["source"].startswith("scripts/piece_timing.py's trail fit")
    assert [r["name"] for r in doc["rows"]] == [b.name for b in rs.BOARDS]
    for r in doc["rows"]:
        data = (manifest.parent / r["file"]).read_bytes()
        assert hashlib.sha256(data).hexdigest() == r["sha256"] == BOARD_SHA256[r["name"]]
        for route in r["routes"]:
            assert route["predicted_s"] is not None and route["error_s"] >= route["model_error_s"]
        assert r["spread_model_error_s"] is not None
        lanes = race_result.board_lanes(r, data)
        assert [lane.name for lane in lanes] == [x["name"] for x in r["routes"]]
    assert "no codes yet" in capsys.readouterr().out

    assert rs.main(["--screens", str(tmp_path), "--upload"]) == 0
    assert len(uploads) == len(rs.BOARDS) <= rs.MAX_UPLOADS
    assert rs.main(["--screens", str(tmp_path), "--upload"]) == 0  # keeps its codes
    assert len(uploads) == len(rs.BOARDS)
    out = capsys.readouterr().out
    codes = " ".join(f"CODE{i:06d}" for i in range(1, len(rs.BOARDS) + 1))
    assert f"uv run python -m scripts.probe_finish_frames --link --runs 3 {codes}" in out
