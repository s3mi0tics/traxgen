# Path: traxgen/tests/test_piece_timing.py
"""Per-piece run timing (s57-t13): the fit on synthetic runs, the route walk on built courses.

Synthetic runs are made up with known piece times; the fit has to give those
times back. That is the test of the arithmetic: if it can't recover numbers we
planted, its numbers on real runs mean nothing.
"""

from __future__ import annotations

import json
import math
import random
from pathlib import Path

import pytest

from scripts.analyze_run_times import SCREENS
from scripts.piece_timing import (
    BASE,
    PIECE,
    RAIL,
    RAIL_CELL,
    Observation,
    coarse,
    collect,
    columns_for,
    fit,
    leave_one_out,
    main,
    route_terms,
    walk_routes,
)
from traxgen.hex import HexVector
from traxgen.plates import STANDARD_SQUARE
from traxgen.route_search import Route, course_of
from traxgen.types import TileKind

T = TileKind
TRUE = {BASE: 4.5, "CURVE": 0.3, "CROSS": 0.5, "SPIRAL": 1.4, RAIL_CELL: 0.4}


def _obs(i: int, terms: dict[str, float], noise: float = 0.0) -> Observation:
    duration = TRUE[BASE] + sum(TRUE[k] * v for k, v in terms.items()) + noise
    return Observation(f"run{i}", f"C{i:09d}", duration, {BASE: 1.0, **terms})


ROUTES: list[dict[str, float]] = [
    {"CURVE": 3}, {"CROSS": 3}, {"CURVE": 1, "CROSS": 2}, {"SPIRAL": 1, "CURVE": 1},
    {"SPIRAL": 1, "CROSS": 1}, {"CURVE": 2, RAIL_CELL: 2}, {"CROSS": 1, RAIL_CELL: 4},
    {"CURVE": 3, RAIL_CELL: 4}, {"SPIRAL": 1, RAIL_CELL: 2}, {"CURVE": 1, RAIL_CELL: 2},
    {"CROSS": 2, RAIL_CELL: 3},
]


def test_exact_runs_give_back_the_planted_times() -> None:
    obs = [_obs(i, t) for i, t in enumerate(ROUTES)]
    f = fit(obs, columns_for(obs))
    for k, v in TRUE.items():
        assert f.estimate[k] == pytest.approx(v, abs=1e-9)
    assert f.rms == pytest.approx(0.0, abs=1e-9)
    assert set(f.aliases) == {RAIL, "rail drop (stacker)", "rail climb (stacker)"}
    assert all(combo == {} for combo in f.aliases.values())  # no synthetic run has them


def test_noisy_runs_land_within_a_few_standard_errors() -> None:
    """Measured durations wobble by about a quarter second; the +- has to cover that."""
    rng = random.Random(57)
    obs = [_obs(i, t, rng.gauss(0, 0.25)) for i, t in enumerate(ROUTES * 6)]
    f = fit(obs, columns_for(obs))
    for k, v in TRUE.items():
        assert abs(f.estimate[k] - v) < 3.5 * f.stderr[k], k
    assert 0.15 < f.rms < 0.35


def test_standard_error_matches_the_textbook_line_fit() -> None:
    """For y = a + b x the slope's standard error is sigma / sqrt(sum (x - mean)^2)."""
    xs, ys = [0, 1, 2, 3, 4], [1.0, 2.1, 2.9, 4.2, 4.8]
    obs = [Observation(str(i), str(i), y, {BASE: 1.0, "x": x})
           for i, (x, y) in enumerate(zip(xs, ys, strict=True))]
    f = fit(obs, [BASE, "x"])
    mx, my = sum(xs) / 5, sum(ys) / 5
    sxx = sum((x - mx) ** 2 for x in xs)
    b = sum((x - mx) * (y - my) for x, y in zip(xs, ys, strict=True)) / sxx
    a = my - b * mx
    sigma = math.sqrt(sum((y - a - b * x) ** 2 for x, y in zip(xs, ys, strict=True)) / 3)
    assert f.estimate["x"] == pytest.approx(b)
    assert f.estimate[BASE] == pytest.approx(a)
    assert f.stderr["x"] == pytest.approx(sigma / math.sqrt(sxx))


def test_a_term_always_paired_with_others_is_reported_not_split() -> None:
    """Every CATCH sits under a DROP or SPIRAL, so its time can't be told from theirs."""
    rows = [{"DROP": 1, "CATCH": 1}, {"SPIRAL": 1, "CATCH": 1}, {"CURVE": 2},
            {"DROP": 1, "CATCH": 1, "CURVE": 1}, {"SPIRAL": 1, "CATCH": 1, "CURVE": 1}]
    obs = [Observation(str(i), str(i), 5.0 + i, {BASE: 1.0, **r}) for i, r in enumerate(rows)]
    cols = columns_for(obs)
    assert cols.index("CATCH") > max(cols.index("DROP"), cols.index("SPIRAL"))
    f = fit(obs, cols)
    assert "CATCH" not in f.estimate
    assert f.aliases["CATCH"] == pytest.approx({"DROP": 1.0, "SPIRAL": 1.0})


def test_a_term_no_run_has_is_an_empty_combination() -> None:
    obs = [_obs(i, t) for i, t in enumerate(ROUTES)]
    f = fit(obs, [*columns_for(obs), "rail drop (stacker)"])
    assert f.aliases["rail drop (stacker)"] == {}


def test_the_commonest_goal_folds_into_the_base() -> None:
    obs = [Observation("a", "a", 5.0, {BASE: 1, "CURVE": 1, "GOAL_RAIL": 1}),
           Observation("b", "b", 5.5, {BASE: 1, "CURVE": 2, "GOAL_RAIL": 1}),
           Observation("c", "c", 6.0, {BASE: 1, "CURVE": 1, "GOAL_BASIN": 1})]
    cols = columns_for(obs)
    assert cols[-2:] == ["GOAL_BASIN", "GOAL_RAIL"]
    f = fit(obs, cols)
    assert f.aliases["GOAL_RAIL"] == pytest.approx({BASE: 1.0, "GOAL_BASIN": -1.0})


def test_prediction_refuses_a_combination_the_fit_never_saw() -> None:
    obs = [Observation(str(i), str(i), 5.0, {BASE: 1.0, "DROP": 1, "CATCH": 1}) for i in range(3)]
    f = fit(obs, [BASE, "DROP", "CATCH"])
    assert f.predict({BASE: 1.0, "DROP": 1, "CATCH": 1}) == pytest.approx(5.0)
    assert f.predict({BASE: 1.0, "CATCH": 1}) is None


def test_leave_one_out_on_exact_runs_has_no_error_and_flags_a_lone_kind() -> None:
    obs = [_obs(i, t) for i, t in enumerate(ROUTES)]
    obs.append(Observation("lone", "LONE", 9.0, {BASE: 1.0, "CANNON": 1}))
    loo = leave_one_out(obs, columns_for(obs))
    for e in loo[:-1]:
        assert e.predicted == pytest.approx(e.actual, abs=1e-9)
    assert loo[-1].predicted is None  # no other run has a CANNON


def test_coarse_counts_pieces_and_keeps_rail_cells() -> None:
    o = Observation("r", "R", 6.0, {BASE: 1, "CURVE": 2, "CATCH": 1, "GOAL_RAIL": 1,
                                    RAIL: 1, RAIL_CELL: 4})
    assert coarse(o).terms == {BASE: 1.0, PIECE: 3, RAIL_CELL: 4}


# --- routes on built courses ----------------------------------------------------

G9OI = Route(  # deliver's G9OI4V4LTT: three curves and a rail
    tiles=((T.STARTER, HexVector(-6, 4), 0), (T.CURVE, HexVector(-6, 5), 0),
           (T.CURVE, HexVector(-5, 4), 1), (T.CURVE, HexVector(-5, 2), 2),
           (T.GOAL_RAIL, HexVector(-4, 2), 0)),
    rails=((2, 3, 0),),
)


def test_walk_follows_the_route_and_counts_its_rail() -> None:
    course = course_of(G9OI, plate_offsets=STANDARD_SQUARE)
    routes = walk_routes(course)
    assert not isinstance(routes, str)
    assert [[t.kind for t in r.tiles] for r in routes] == [[k for k, _, _ in G9OI.tiles]]
    assert route_terms(course, routes[0]) == {
        BASE: 1.0, "CURVE": 3.0, "GOAL_RAIL": 1.0, RAIL: 1.0, RAIL_CELL: 2.0}


def test_a_pad_with_two_joined_sides_is_two_marbles() -> None:
    """One launch pad, a goal on two of its sides: the app sends two marbles (D106)."""
    both = Route(tiles=((T.STARTER, HexVector(-6, 4), 0), (T.GOAL_BASIN, HexVector(-6, 5), 1),
                        (T.GOAL_BASIN, HexVector(-5, 3), 1)))
    routes = walk_routes(course_of(both, plate_offsets=STANDARD_SQUARE))
    assert not isinstance(routes, str)
    assert len(routes) == 2


def test_a_course_the_checker_does_not_pass_has_no_routes() -> None:
    dead = Route(tiles=((T.STARTER, HexVector(-6, 4), 0), (T.CURVE, HexVector(-6, 5), 0)))
    out = walk_routes(course_of(dead, plate_offsets=STANDARD_SQUARE))
    assert isinstance(out, str) and out.startswith("checker: invalid")


# --- the data on disk ------------------------------------------------------------

def _stop_run(folder: Path, tap: float, end: float, finish: str = "finished") -> None:
    times = [tap + 0.5 + 0.5 * i for i in range(14)]
    stop = [t <= end for t in times]
    folder.mkdir(parents=True)
    (folder / "frames.json").write_text(json.dumps({
        "stop_square": stop, "median_interval": 0.5, "frame_times": times,
        "tap_time": tap, "finish": finish}))


def test_collect_fits_tapped_runs_and_counts_the_rest(tmp_path: Path) -> None:
    from traxgen.serializer import serialize_course

    data = serialize_course(course_of(G9OI, plate_offsets=STANDARD_SQUARE))
    stamp = tmp_path / "deliver" / "s1"
    stamp.mkdir(parents=True)
    (stamp / "c1.course").write_bytes(data)
    (stamp / "deliver.json").write_text(json.dumps({"rows": [
        {"code": "AAAAAAAAAA", "file": "c1.course", "verdict": "finished"},
        {"code": "BBBBBBBBBB", "file": "c1.course", "verdict": "not_finished"},
    ]}))
    _stop_run(stamp / "AAAAAAAAAA", tap=0.2, end=5.0, finish="not_finished")  # trail wins
    _stop_run(stamp / "BBBBBBBBBB", tap=0.2, end=5.0)
    old = stamp / "CCCCCCCCCC"
    old.mkdir()
    (old / "frames.json").write_text(json.dumps({"stop_square": [True, False],
                                                 "median_interval": 0.5}))
    got = collect(tmp_path)
    assert [o.code for o in got.observations] == ["AAAAAAAAAA"]
    o = got.observations[0]
    assert o.duration == pytest.approx((4.7 + 5.2) / 2 - 0.2)  # bracket middle, from the tap
    assert o.terms["CURVE"] == 3
    assert got.left_out["did not finish (not_finished)"] == 1
    assert sum(v for k, v in got.left_out.items() if k.startswith("no tap_time")) == 1


@pytest.mark.skipif(not (SCREENS / "deliver").is_dir(), reason="no saved runs in this checkout")
def test_main_runs_on_the_saved_runs(capsys: pytest.CaptureFixture[str]) -> None:
    assert main([]) == 0
    out = capsys.readouterr().out
    assert "leave-one-out" in out and "rail cell" in out
