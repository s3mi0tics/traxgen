"""The race result reader (s58-t18): each route's finish time from its own trail.

Path: traxgen/tests/test_race_result.py

Synthetic frames first: two routes whose trails touch, marbles that hide their
trail's end while they rest, and a burst over the board after both finished.
Then runs on disk, which skip when the frames are absent: OGIVHBFRK7's run_2
(three launch pads, six marbles, s50-t2) and two race routes played alone (s55).
"""

from __future__ import annotations

import hashlib
import io
import json
import math
import os
from itertools import pairwise
from pathlib import Path

import pytest
from PIL import Image, ImageDraw

from scripts import race_result as rr
from scripts.analyze_run_times import SCREENS
from scripts.probe_race import ROUTES
from traxgen.boards import STANDARD_SQUARE
from traxgen.route_search import course_of
from traxgen.serializer import serialize_course
from traxgen.trail import piece_point, pieces, screen_point, trail_mask
from traxgen.types import TileKind

W, H = 2400, 1080
GREY, PINK, SILVER, WHITE = (128, 128, 128), (200, 30, 120), (225, 225, 235), (255, 255, 255)
MARBLE_R = 7

# Two lanes that pinch together in the middle: 10 px apart there, with 12 px wide
# trails, so the trails touch and the mask holds them as one piece.
PATH_A = ((600.0, 300.0), (800.0, 330.0), (1000.0, 300.0))
PATH_B = ((600.0, 370.0), (800.0, 340.0), (1000.0, 370.0))
LENGTH = math.dist(PATH_A[0], PATH_A[1]) + math.dist(PATH_A[1], PATH_A[2])


def _along(path: tuple[tuple[float, float], ...], length: float) -> list[tuple[float, float]]:
    """The path's points up to `length` px along it."""
    out = [path[0]]
    left = length
    for a, b in pairwise(path):
        step = math.dist(a, b)
        if left <= step:
            t = left / step
            out.append((a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1])))
            return out
        out.append(b)
        left -= step
    return out


def _png(img: Image.Image) -> bytes:
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def _image(png: bytes) -> Image.Image:
    return Image.open(io.BytesIO(png)).convert("RGB")


def _frame(heads: dict[int, float], marbles: dict[int, float], burst: bool = False) -> bytes:
    """Lane 0 (A) and 1 (B) drawn to `heads` px, with a marble at each `marbles` position."""
    img = Image.new("RGB", (W, H), GREY)
    d = ImageDraw.Draw(img)
    paths = (PATH_A, PATH_B)
    for lane, head in heads.items():
        d.line(_along(paths[lane], head), fill=PINK, width=12)
    for lane, at in marbles.items():
        x, y = _along(paths[lane], at)[-1]
        d.ellipse((x - MARBLE_R, y - MARBLE_R, x + MARBLE_R, y + MARBLE_R), fill=SILVER)
    if burst:  # one celebration over the board, both goals and the pinch included
        for x, y in ((1000, 300), (1000, 370), (800, 335), (700, 320)):
            d.ellipse((x - 30, y - 30, x + 30, y + 30), fill=WHITE)
    return _png(img)


# A arrives at frame 2 and B at frame 3; each marble rests on its trail's end for
# two frames and vanishes; the burst covers the board in frame 5 and is gone by 6.
A_HEADS = [150, 300, LENGTH, LENGTH, LENGTH, LENGTH, LENGTH]
B_HEADS = [120, 250, 330, LENGTH, LENGTH, LENGTH, LENGTH]
A_MARBLE = [150, 300, LENGTH, LENGTH, None, None, None]
B_MARBLE = [120, 250, 330, LENGTH, LENGTH, None, None]


Race = tuple[bytes, list[bytes]]


def _race(burst_frames: tuple[int, ...] = (5,)) -> Race:
    before = _frame({}, {})
    shots = []
    for i in range(len(A_HEADS)):
        marbles = {k: m for k, m in ((0, A_MARBLE[i]), (1, B_MARBLE[i])) if m is not None}
        shots.append(_frame({0: A_HEADS[i], 1: B_HEADS[i]}, marbles, burst=i in burst_frames))
    return before, shots


LANES = (rr.Lane("A", PATH_A), rr.Lane("B", PATH_B))
CLOCK = rr.Clock((1.0, 1.5, 2.0, 2.5, 3.0, 3.5, 4.0), 0.4, "from the tap")


@pytest.fixture(scope="module")
def race() -> Race:
    return _race()


def test_the_two_trails_touch_so_a_connected_piece_would_hold_both(race: Race) -> None:
    """Guards the fixture: the mask holds the two trails as one piece, which is what a
    reader following connected trails (`trail.read`) would give one pad."""
    before, shots = race
    assert len(pieces(trail_mask(_image(before), _image(shots[-1])))) == 1


def test_touching_trails_each_finish_at_their_own_frame(race: Race) -> None:
    before, shots = race
    a, b = rr.read_frames(before, shots, LANES)
    assert (a.outcome, a.frame) == (rr.Outcome.FINISHED, 2)
    assert (b.outcome, b.frame) == (rr.Outcome.FINISHED, 3)


def test_finish_times_are_the_middle_of_the_frame_gap_from_the_tap(race: Race) -> None:
    before, shots = race
    a, b = rr.read_frames(before, shots, LANES, CLOCK)
    assert (a.time, a.error) == (1.35, 0.25)  # between 1.5 and 2.0, less the tap at 0.4
    assert (b.time, b.error) == (1.85, 0.25)
    assert rr.spread((a, b)) == (0.5, 0.5)


def test_a_resting_marble_hiding_its_trails_end_does_not_delay_the_finish(race: Race) -> None:
    """A's end is revealed only when its marble vanishes (frame 4): still frame 2."""
    before, shots = race
    drawn = rr.drawn_at(_image(before), [_image(s) for s in shots])
    mine = rr.split(drawn, LANES)["A"]
    assert max(f for f, _, _ in mine) == 4  # the reveal happens
    assert rr.lane_finish(LANES[0], mine, len(shots)).frame == 2


def test_the_burst_over_the_board_after_a_finish_moves_no_finish() -> None:
    """The burst over both goals and the pinch in frames 4 and 5, after both marbles
    arrived and while B's still rests on its end: no change."""
    before, shots = _race(burst_frames=(4, 5))
    a, b = rr.read_frames(before, shots, LANES)
    assert (a.frame, b.frame) == (2, 3)


def test_a_marble_that_rolls_on_past_its_goal_ends_outside_it() -> None:
    before = _frame({}, {})
    past = ((600.0, 300.0), (800.0, 330.0), (1000.0, 300.0), (1090.0, 287.0))
    shots = []
    for head in (150, 300, LENGTH, LENGTH + 90, LENGTH + 90):
        img = Image.open(io.BytesIO(before)).convert("RGB")
        ImageDraw.Draw(img).line(_along(past, head), fill=PINK, width=12)
        shots.append(_png(img))
    [a] = rr.read_frames(before, shots, LANES[:1])
    assert a.outcome is rr.Outcome.OUTSIDE and a.time is None


def test_a_trail_that_reaches_its_end_only_in_the_last_frame_is_unread(race: Race) -> None:
    before, shots = race
    a, b = rr.read_frames(before, shots[:4], LANES)  # B arrives in frame 3, the last here
    assert a.outcome is rr.Outcome.FINISHED
    assert b.outcome is rr.Outcome.UNREAD and "last frame" in b.reason


def test_a_route_with_no_trail_is_unread_and_the_run_has_no_spread(race: Race) -> None:
    before, shots = race
    nowhere = rr.Lane("C", ((600.0, 700.0), (1000.0, 700.0)))
    out = rr.read_frames(before, shots, (*LANES, nowhere), CLOCK)
    assert out[2].outcome is rr.Outcome.UNREAD
    assert rr.spread(out) is None


def test_a_route_into_a_basin_is_judged_from_where_the_basin_is_drawn() -> None:
    """race_search's routes end in GOAL_BASINs: a marble stopped at the basin's far rim,
    32 px past where it is drawn and away from its cell's ring-map point, finished."""
    cell = (-2, 3)
    course = course_of(ROUTES["5RQ7ODFG6K"].route, plate_offsets=STANDARD_SQUARE)
    [lane] = rr.lanes_for([("r", [(TileKind.STARTER, (-3, 2)), (TileKind.GOAL_BASIN, cell)])],
                          course)
    ring, drawn = screen_point(cell), piece_point(TileKind.GOAL_BASIN, cell)
    away = 32 / math.dist(drawn, ring)
    stop = (round(drawn[0] + away * (drawn[0] - ring[0])),
            round(drawn[1] + away * (drawn[1] - ring[1])))
    assert math.dist(stop, ring) > rr.IN_GOAL_PX  # guards the fixture
    finish = rr.lane_finish(lane, [(0, lane.place(stop)[1], stop)], frames=2)
    assert finish.outcome is rr.Outcome.FINISHED


def test_the_lane_counts_on_past_its_goal() -> None:
    lane = rr.Lane("L", ((0.0, 0.0), (100.0, 0.0)))
    assert lane.place((150.0, 3.0)) == (3.0, 150.0)
    assert lane.place((-20.0, 0.0)) == (20.0, 0.0)  # but not back past its launch pad


# --- the clock ----------------------------------------------------------------------

def test_the_first_frames_bracket_opens_at_the_clocks_start() -> None:
    assert CLOCK.bracket(0) == pytest.approx((0.0, 0.6))
    assert CLOCK.bracket(3) == pytest.approx((1.6, 2.1))


def _saved_run(folder: Path, record: dict, mtimes: list[float]) -> None:
    folder.mkdir()
    (folder / "frames.json").write_text(json.dumps(record))
    for name, t in zip(["before", *(f"after_{i:02d}" for i in range(len(mtimes) - 1))],
                       mtimes, strict=True):
        (folder / f"{name}.png").write_bytes(b"")
        os.utime(folder / f"{name}.png", (t, t))


def test_a_run_with_no_recorded_clock_is_timed_by_file_times_and_says_so(tmp_path: Path) -> None:
    folder = tmp_path / "old"
    _saved_run(folder, {"frames": 3}, [100.0, 101.0, 101.7, 102.9])
    clock = rr.run_clock(folder, {"frames": 3}, 3)
    assert clock is not None and "file times" in clock.source
    assert clock.times == pytest.approx((1.0, 1.7, 2.9)) and clock.start == 0.0


def test_a_run_with_no_usable_clock_gets_no_times_never_even_spacing(tmp_path: Path) -> None:
    folder = tmp_path / "rewritten"
    _saved_run(folder, {"frames": 3}, [100.0, 101.0, 100.5, 102.9])  # a frame rewritten
    assert rr.run_clock(folder, {"frames": 3}, 3) is None
    assert rr.timed(rr.LaneFinish("A", rr.Outcome.FINISHED, "", 2), None).time is None


def test_the_recorded_clock_wins_and_times_count_from_the_tap(tmp_path: Path) -> None:
    folder = tmp_path / "new"
    record = {"frames": 2, "tap_time": 0.8, "frame_times": [1.4, 2.0]}
    _saved_run(folder, record, [100.0, 101.0, 101.5])
    clock = rr.run_clock(folder, record, 2)
    assert clock == rr.Clock((1.4, 2.0), 0.8, "from the tap")


# --- runs on disk ----------------------------------------------------------------

OGIV = SCREENS / "finish_frames" / "OGIVHBFRK7" / "run_2"
OGIV_1 = SCREENS / "finish_frames" / "OGIVHBFRK7" / "run_1"
OGIV_MANIFEST = SCREENS / "ring_board" / "two_marbles_run2.json"


def _ogiv_lanes() -> list[rr.Lane]:
    """OGIVHBFRK7's six routes: each launch pad, two X-intersections, a goal rail."""
    lanes = []
    for test in json.loads(OGIV_MANIFEST.read_text())["tests"]:
        pad = tuple(test["tiles"][0][1])
        path = [pad]
        for kind, cell, _ in test["tiles"][1:]:
            path.append(tuple(cell))
            if kind == "GOAL_RAIL":
                lanes.append(rr.Lane(f"goal {cell}", tuple(screen_point(c) for c in path)))
                path = [pad]
    return lanes


def test_ogivhbfrk7_run_2_all_six_marbles_finish_in_frame_1() -> None:
    """Three launch pads, two marbles each (D106): all six trails reach their ends
    between the first two frames, 0.73 s apart, so the spread is 0 within a frame."""
    if not (OGIV / "frames.json").exists() or not OGIV_MANIFEST.exists():
        pytest.skip("no saved frames for OGIVHBFRK7/run_2")
    lanes = _ogiv_lanes()
    assert len(lanes) == 6
    run = rr.read_run(OGIV, lanes)
    assert [f.frame for f in run.finishes] == [1] * 6
    assert all(f.outcome is rr.Outcome.FINISHED for f in run.finishes)
    assert run.clock is not None and "file times" in run.clock.source  # no tap_time then
    assert rr.spread(run.finishes)[0] == 0.0


def test_ogivhbfrk7_run_1_resting_marbles_hiding_16_px_still_count_as_arrived() -> None:
    """Frames 2 s apart: every marble rests on its goal by the first frame, two of them
    hiding 15.7 and 15.3 px of trail, so all six finish in frame 0 (END_PX's late side)."""
    if not (OGIV_1 / "frames.json").exists() or not OGIV_MANIFEST.exists():
        pytest.skip("no saved frames for OGIVHBFRK7/run_1")
    run = rr.read_run(OGIV_1, _ogiv_lanes())
    assert [f.frame for f in run.finishes] == [0] * 6


# The race routes' solo runs (s55, deliver): recorded clocks, so times from the tap.
SOLO = {
    # In frame 1 its marble was still rolling up the goal rail, 23.1 px short of the
    # end (END_PX's early side); it rests from frame 2.
    "5RQ7ODFG6K": (SCREENS / "deliver" / "20261201-061625" / "5RQ7ODFG6K", 2, 1.469, 0.294),
    # Two switches: their levers reset at the run's end and show 452 px of trail
    # mid-route, frame 9; the finish stays where the trail's end stopped.
    "4STFJHJMMX": (SCREENS / "deliver" / "20261201-061625" / "4STFJHJMMX", 2, 1.368, 0.298),
}


@pytest.mark.parametrize("name", sorted(SOLO))
def test_a_race_route_played_alone_finishes_where_its_trail_stopped(name: str) -> None:
    folder, frame, time, error = SOLO[name]
    if not (folder / "frames.json").exists():
        pytest.skip(f"no saved frames for {name}")
    route = ROUTES[name].route
    tiles = [(k, (c.y, c.x)) for k, c, _ in route.tiles]
    [lane] = rr.lanes_for([(name, tiles)], course_of(route, plate_offsets=STANDARD_SQUARE))
    [f] = rr.read_run(folder, [lane]).finishes
    assert (f.outcome, f.frame, f.time, f.error) == (rr.Outcome.FINISHED, frame, time, error)


def test_the_command_reads_a_race_board_and_its_routes_solo_runs(
    capsys: pytest.CaptureFixture[str],
) -> None:
    """The control board (s58-t9): runs or not, the command reads it, and its three
    routes' solo runs read the same way as above."""
    if not (SCREENS / "race" / "race.json").exists():
        pytest.skip("no race manifest on this machine")
    assert rr.main(["5TL7F4FEKC"]) == 0
    out = capsys.readouterr().out
    assert out.startswith("control 5TL7F4FEKC (control): routes QNDW55SXSO, BMI7FRTGAW, YOOHOJH6DS")
    if (SOLO["5RQ7ODFG6K"][0].parent / "QNDW55SXSO" / "frames.json").exists():
        assert "QNDW55SXSO 1.03 +- 0.30 s (frame 1)" in out


def _race_search_manifest(tmp_path: Path, code: str | None) -> Path:
    """A manifest laid out as `scripts.race_search` writes it (s58-t44): rows with name,
    kind, file, sha256, routes whose tiles are [kind, [y, x], rotation], a code once
    uploaded, and no `solo_run` on its routes."""
    route = ROUTES["5RQ7ODFG6K"].route
    data = serialize_course(course_of(route, plate_offsets=STANDARD_SQUARE))
    (tmp_path / "long_1.course").write_bytes(data)
    row = {
        "name": "long_1", "kind": "race", "file": "long_1.course",
        "sha256": hashlib.sha256(data).hexdigest(),
        "routes": [{"name": "1a",
                    "tiles": [[k.name, [c.y, c.x], r] for k, c, r in route.tiles]}],
    }
    if code:
        row["code"] = code
    path = tmp_path / "race_search.json"
    path.write_text(json.dumps({"task": "s58-t44", "rows": [row]}))
    return path


def test_manifest_reads_a_race_search_row_and_says_how_to_play_an_unplayed_board(
    tmp_path: Path, capsys: pytest.CaptureFixture[str],
) -> None:
    manifest = _race_search_manifest(tmp_path, "ABCDE12345")
    assert rr.main(["--manifest", str(manifest), "--screens", str(tmp_path)]) == 0
    out = capsys.readouterr().out
    assert out.startswith("long_1 ABCDE12345 (race): routes 1a")
    assert "no runs on disk yet; play it with: uv run python -m scripts.probe_finish_frames " \
           "--link --runs 3 ABCDE12345" in out


def test_manifest_with_a_wrong_hash_is_skipped_by_its_own_name(
    tmp_path: Path, capsys: pytest.CaptureFixture[str],
) -> None:
    manifest = _race_search_manifest(tmp_path, "ABCDE12345")
    (tmp_path / "long_1.course").write_bytes(b"changed")
    assert rr.main(["--manifest", str(manifest), "--screens", str(tmp_path)]) == 0
    assert "does not match its sha256 in race_search.json; skipped" in capsys.readouterr().out


def test_a_missing_manifest_is_named_and_exits_1(
    tmp_path: Path, capsys: pytest.CaptureFixture[str],
) -> None:
    assert rr.main(["--manifest", str(tmp_path / "nope.json")]) == 1
    assert f"no race manifest at {tmp_path / 'nope.json'}" in capsys.readouterr().out
