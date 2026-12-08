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
import shutil
from pathlib import Path

import pytest

from scripts.analyze_run_times import SCREENS
from scripts.piece_timing import (
    BASE,
    PIECE,
    RAIL,
    RAIL_CELL,
    RAIL_CLIMB,
    RAIL_DROP,
    Candidate,
    Observation,
    Timer,
    _eigen,
    candidates,
    coarse,
    collect,
    columns_for,
    design,
    expected_errors,
    fit,
    leave_one_course_out,
    main,
    make_plan,
    replay_command,
    route_terms,
    walk_routes,
)
from traxgen.boards import STANDARD_SQUARE
from traxgen.hex import HexVector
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


def test_held_out_exact_runs_have_no_error_and_a_lone_kind_is_flagged() -> None:
    obs = [_obs(i, t) for i, t in enumerate(ROUTES)]
    obs.append(Observation("lone", "LONE", 9.0, {BASE: 1.0, "CANNON": 1}))
    held = leave_one_course_out(obs, columns_for(obs))
    for e in held[:-1]:
        assert e.predicted == pytest.approx(e.actual, abs=1e-9)
    assert held[-1].predicted is None  # no other course has a CANNON


def test_a_replayed_course_is_held_out_whole() -> None:
    """Three plays of the only CANNON course: none may be predicted from the other two,
    or the held-out error would be measured on training runs."""
    obs = [_obs(i, t) for i, t in enumerate(ROUTES)]
    obs += [Observation(f"play{k}", "CANNONONLY", 9.0 + 0.1 * k, {BASE: 1.0, "CANNON": 1})
            for k in range(3)]
    held = leave_one_course_out(obs, columns_for(obs))
    assert [e.predicted for e in held[-3:]] == [None, None, None]
    first = held[0]  # a course played once: its mean of others counts every other run
    others = [o.duration for o in obs[1:]]
    assert first.mean_of_others == pytest.approx(sum(others) / len(others))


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


# --- the trail's clock (s58-t26) --------------------------------------------------
#
# Five saved runs, picked by name, linked into a small screens folder so the trail
# reader (which reads every frame) runs on them alone.

SAVED = {
    "20261201-061625": ("OA59BR6E6Y", "5RQ7ODFG6K"),  # timed both ways
    "20261201-065004": ("CIK3YV3KM5",),  # the stop square's closing bracket stalled
    "20261207-224309": ("GMLEHTJNTT",),  # funnel, its goal drawn under the level
    "20261207-231939": ("S8Y8J8V68X",),  # its finish lies in a 0.91 s capture gap
}


@pytest.fixture(scope="module")
def saved(tmp_path_factory: pytest.TempPathFactory) -> Path:
    root = tmp_path_factory.mktemp("screens")
    for stamp, codes in SAVED.items():
        src, dst = SCREENS / "deliver" / stamp, root / "deliver" / stamp
        if not all((src / code / "frames.json").is_file() for code in codes):
            pytest.skip(f"saved runs of deliver/{stamp} not in this checkout")
        dst.mkdir(parents=True)
        for f in [*src.glob("*.json"), *src.glob("*.course")]:
            shutil.copy(f, dst / f.name)
        for code in codes:
            (dst / code).mkdir()
            for f in (src / code).iterdir():
                if f.is_file():
                    (dst / code / f.name).symlink_to(f)
    return root


def test_the_trail_times_a_run_where_its_marble_came_to_rest(saved: Path) -> None:
    """s58-t18's reader on each run's one route. OA59BR6E6Y and 5RQ7ODFG6K read the same
    times there, from race.json's lanes; the two runs the trail cannot time are counted."""
    got = collect(saved, Timer.TRAIL)
    times = {o.code: o.duration for o in got.observations}
    assert times == pytest.approx({"OA59BR6E6Y": 0.855, "5RQ7ODFG6K": 1.469, "CIK3YV3KM5": 1.434},
                                  abs=1e-3)
    assert got.left_out == {"trail: goal drawn under a level, finish out of sight": 1,
                            "trail: finish bracket stalled": 1}


def test_the_stop_square_ends_seconds_after_the_trail(saved: Path) -> None:
    got = collect(saved, Timer.STOP_SQUARE)
    times = {o.code: o.duration for o in got.observations}
    assert times["OA59BR6E6Y"] == pytest.approx(5.53, abs=0.01)
    assert times["5RQ7ODFG6K"] == pytest.approx(5.50, abs=0.01)
    assert "GMLEHTJNTT" in times and "CIK3YV3KM5" not in times
    assert got.left_out == {"closing bracket stalled": 1}


def test_main_prints_both_fits_on_saved_runs(saved: Path,
                                             capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["--screens", str(saved), "--runs"]) == 0
    out = capsys.readouterr().out
    assert "timed by the stop square: 4 runs" in out and "timed by the trail: 3 runs" in out
    assert "held out, one course at a time" in out
    assert "stop square on the trail's 2 runs" in out
    assert "on the 2 runs timed both ways" in out


# --- the replay plan (s58-t8) -----------------------------------------------------
#
# A *design* is the table of what each run's route holds, one row per run. The fit
# can give a piece kind its own time only if no column of that table is a mix of
# the others. These tests check the arithmetic that measures that, then pin which
# courses the plan picks on a small made-up record.

def test_eigen_gives_back_a_known_spectrum() -> None:
    a = [[2.0, 1.0, 0.0], [1.0, 2.0, 0.0], [0.0, 0.0, 5.0]]
    values, v = _eigen(a)
    assert sorted(values) == pytest.approx([1.0, 3.0, 5.0])
    for i in range(3):  # V diag(values) V^T rebuilds the matrix
        for j in range(3):
            assert sum(v[i][k] * values[k] * v[j][k] for k in range(3)) == pytest.approx(a[i][j])


def _o(code: str, **terms: float) -> Observation:
    return Observation(code, code, 0.0, {BASE: 1.0, **terms})


def test_design_reads_rank_and_conditioning() -> None:
    apart = [_o("a", CURVE=1), _o("b", CROSS=1)]
    d = design(apart, [BASE, "CURVE", "CROSS"])
    assert (d.rank, d.columns) == (2, 3)  # base = CURVE + CROSS in every row
    assert math.isinf(d.condition) and d.smallest == 0.0
    d = design(apart, ["CURVE", "CROSS"])
    assert (d.rank, d.smallest, d.condition) == (2, pytest.approx(1.0), pytest.approx(1.0))


def test_expected_errors_match_the_textbook_line_fit() -> None:
    """y = a + b x, each y known to 1: se(b) = 1/sqrt(Sxx), se(a) = sqrt(1/n + mean^2/Sxx)."""
    xs = [1, 2, 4, 5]
    obs = [_o(str(x), CURVE=x) for x in xs]
    mean = sum(xs) / 4
    sxx = sum((x - mean) ** 2 for x in xs)
    se = expected_errors(obs, [BASE, "CURVE"], noise=1.0)
    assert se["CURVE"] == pytest.approx(1 / math.sqrt(sxx))
    assert se[BASE] == pytest.approx(math.sqrt(1 / 4 + mean**2 / sxx))


def test_two_kinds_that_always_come_together_have_no_separate_error() -> None:
    together = [_o("a", DROP=1, CATCH=1), _o("b", DROP=1, CATCH=1, CURVE=1), _o("c", CURVE=2)]
    cols = [BASE, "CURVE", "DROP", "CATCH"]
    se = expected_errors(together, cols)
    assert se["DROP"] is None and se["CATCH"] is None and se["CURVE"] is not None
    se = expected_errors([*together, _o("d", CATCH=1, CURVE=1)], cols)
    assert se["DROP"] is not None and se["CATCH"] is not None


# What the fit holds today, in miniature: every route three pieces long, so the base
# and the per-piece times cannot be told apart; a CATCH only ever under a DROP; no
# funnel, no rail.
FITTED = [_o(f"F{i}", GOAL_RAIL=1, **t) for i, t in enumerate([
    {"CURVE": 3}, {"CROSS": 3}, {"CURVE": 2, "CROSS": 1}, {"CURVE": 1, "CROSS": 2},
    {"DROP": 1, "CATCH": 1, "CURVE": 1}, {"DROP": 1, "CATCH": 1, "CROSS": 1}])]


def _c(code: str, handed_out: bool = True, **terms: float) -> Candidate:
    return Candidate(code, {BASE: 1.0, "GOAL_RAIL": 1.0, **terms}, f"{code}.course", handed_out, 0)


POOL = [
    _c("SAME3", CURVE=3),             # a shape the fit already has
    _c("SHORT1", CURVE=1),            # one piece
    _c("LONG5", CURVE=5),             # five
    _c("FUNNEL", THREE_ENTRANCE_FUNNEL=1, CATCH=1),
    _c("CATCHUP", handed_out=False, CURVE=1, CATCH=1),  # a catch with no drop piece over it
    _c("RAILDROP", CURVE=2, **{RAIL: 1, RAIL_CELL: 2, RAIL_DROP: 3}),
    _c("RAILFLAT", CURVE=2, **{RAIL: 1, RAIL_CELL: 3}),
    _c("RAILLONG", CURVE=1, **{RAIL: 1, RAIL_CELL: 4}),
]


def test_the_plan_picks_courses_that_pull_the_kinds_apart() -> None:
    plan = make_plan(FITTED, POOL, count=7, plays=3)
    picked = [p.candidate.code for p in plan.picks]
    assert picked == ["RAILDROP", "FUNNEL", "RAILLONG", "CATCHUP", "LONG5", "RAILFLAT", "SHORT1"]
    assert "SAME3" not in picked  # a short and a long route beat a third 3-piece one
    designs = dict(plan.designs)
    assert designs["runs already fitted"].rank < len(plan.columns)
    assert designs["fitted + chosen x3"].rank == len(plan.columns)  # every kind on its own
    assert plan.aliases.keys() == {"GOAL_RAIL", RAIL_CLIMB}  # a goal ends every route; no climb
    now, after = dict(plan.errors)["now"], dict(plan.errors)["+ chosen x3"]
    for term in (BASE, "THREE_ENTRANCE_FUNNEL", "CATCH"):
        assert now[term] is None and after[term] is not None, term
    assert replay_command(plan) == ("uv run python -m scripts.probe_finish_frames --link --runs 3 "
                                    + " ".join(picked))


def _g9oi_bytes() -> bytes:
    from traxgen.serializer import serialize_course

    return serialize_course(course_of(G9OI, plate_offsets=STANDARD_SQUARE))


def _deliver_row(code: str, name: str, verdict: str) -> dict[str, object]:
    return {"code": code, "file": name, "verdict": verdict,
            "tiles": [[k.name, [cell.y, cell.x], r] for k, cell, r in G9OI.tiles],
            "rails": [{"from": i, "direction": d, "drop": h} for i, d, h in G9OI.rails]}


def test_candidates_are_courses_on_disk_known_to_finish(tmp_path: Path) -> None:
    """Never a code without its course file, or one a saved run saw miss."""
    stamp = tmp_path / "deliver" / "s1"
    stamp.mkdir(parents=True)
    (stamp / "c1.course").write_bytes(_g9oi_bytes())
    (stamp / "deliver.json").write_text(json.dumps({"delivered": ["AAAAAAAAAA"], "rows": [
        _deliver_row("AAAAAAAAAA", "c1.course", "finished"),     # handed out, finished
        _deliver_row("BBBBBBBBBB", "gone.course", "finished"),   # its course file is missing
        _deliver_row("CCCCCCCCCC", "c1.course", "not_finished"),  # a run missed
        _deliver_row("DDDDDDDDDD", "c1.course", "finished"),     # never played: no frames
    ]}))
    for code in ("AAAAAAAAAA", "BBBBBBBBBB", "CCCCCCCCCC"):
        _stop_run(stamp / code, tap=0.2, end=5.0)
    pool, left = candidates(tmp_path, [])
    assert [c.code for c in pool] == ["AAAAAAAAAA"]
    assert pool[0].handed_out and pool[0].terms["CURVE"] == 3
    assert left == {"a saved run did not finish": 1, "no saved run finished": 1}
    assert candidates(tmp_path, [], handed_out_only=True)[0] == pool


def test_a_replayed_run_reaches_the_fit(tmp_path: Path) -> None:
    """The replay writes finish_frames/<code>/run_<k>/frames.json with the tap clock; the
    fit times it and finds its course through the manifest that made it, judged by burst."""
    boards = tmp_path / "boards"
    boards.mkdir()
    (boards / "b.course").write_bytes(_g9oi_bytes())
    (boards / "boards.json").write_text(json.dumps([{"code": "RRRRRRRRRR", "file": "b.course"}]))
    _stop_run(tmp_path / "finish_frames" / "RRRRRRRRRR" / "run_1", tap=0.3, end=4.0)
    got = collect(tmp_path)
    assert [(o.code, o.terms["CURVE"]) for o in got.observations] == [("RRRRRRRRRR", 3.0)]


def test_plan_serves_the_trail_fit_on_saved_runs(saved: Path,
                                                 capsys: pytest.CaptureFixture[str]) -> None:
    """The funnel course finished, but its goal is out of the trail's sight: never a pick."""
    assert main(["--screens", str(saved), "--plan"]) == 0
    out = capsys.readouterr().out
    assert "scripts.probe_finish_frames --link --runs 3 " in out
    assert "fitted + chosen x3" in out
    assert "1 trail: goal drawn under a level" in out
    assert "GMLEHTJNTT" not in out


# --- manifests that keep courses under boards, pairs or one object (s58-t57) ------

def test_course_index_reads_boards_pairs_and_single_object_manifests(tmp_path: Path) -> None:
    import hashlib

    from scripts.piece_timing import course_index

    def put(sub: str, name: str, body: bytes) -> str:
        (tmp_path / sub).mkdir(exist_ok=True)
        (tmp_path / sub / name).write_bytes(body)
        return hashlib.sha256(body).hexdigest()

    (tmp_path / "b").mkdir()
    sha = put("b", "one.course", b"one")
    (tmp_path / "b" / "boards.json").write_text(json.dumps({"boards": [
        {"code": "BOARDONE01", "file": "one.course", "sha256": sha},
        {"code": "BOARDBAD01", "file": "one.course", "sha256": "0" * 64}]}))
    sw, sn = put("p", "with.course", b"with"), put("p", "without.course", b"without")
    (tmp_path / "p" / "pairs.json").write_text(json.dumps({"pairs": [{
        "with": {"code": "PAIRWITH01", "file": "with.course", "sha256": sw},
        "without": {"code": "PAIRNONE01", "file": "without.course", "sha256": sn}}]}))
    so = put("s", "board.course", b"single")
    (tmp_path / "s" / "board.json").write_text(json.dumps({"code": "SINGLEONE1", "sha256": so}))
    got = course_index(tmp_path)
    assert {k: v[0] for k, v in got.items()} == {
        "BOARDONE01": b"one", "PAIRWITH01": b"with", "PAIRNONE01": b"without",
        "SINGLEONE1": b"single"}  # BOARDBAD01 fails its hash, so is left out
