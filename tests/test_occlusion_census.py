# Path: traxgen/tests/test_occlusion_census.py
"""The occlusion census on synthetic layouts and frames (s57-t20).

Two halves. The *hidden* test runs on courses built here from routes (one is
E6YBPSFZ9B's, rebuilt byte for byte), and is held to the trail reader's own
refusal: every goal the reader refuses as drawn under the raised route must be
hidden here too. The *earlier frames* test runs on frames drawn here: a plain
board, a grey ball moving toward a goal, and a pink trail growing behind it, so
where and when the ball enters the goal's circle is known exactly. Nothing reads
`screenshots/`.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pytest
from PIL import Image, ImageDraw

import scripts.occlusion_census as oc
from traxgen import trail
from traxgen.boards import STANDARD_SQUARE
from traxgen.hex import HexVector as H
from traxgen.route_search import Route, course_of
from traxgen.serializer import serialize_course
from traxgen.types import TileKind as K

LEVEL = H(y=-2, x=0)
# E6YBPSFZ9B (s55-t69): launch pad and DROP on a level, CATCH below, a switch, and a
# goal rail drawn under the level on screen though not under it in the world (s57-t2).
E6_TILES = (
    (K.STARTER, H(y=-2, x=1), 0),
    (K.DROP, H(y=-2, x=2), 1),
    (K.CATCH, H(y=-2, x=2), 3),
    (K.SWITCH_LEFT, H(y=-1, x=2), 0),
    (K.GOAL_RAIL, H(y=0, x=1), 5),
)
E6_SHA256 = "bc2750ce3e1c1eda9a0e448bfa360552a37294a1756a86eefe785839d8357a00"


def level_course(goal: tuple[int, int], tiles=E6_TILES[:3]):
    route = Route((*tiles, (K.GOAL_RAIL, H(y=goal[0], x=goal[1]), 0)), (), LEVEL)
    return course_of(route, plate_offsets=STANDARD_SQUARE)


def hidden(course) -> list[tuple[str, ...]]:
    things = oc.hiders(course)
    return [oc.hidden_by(g, things) for g in oc.goals_of(course)]


# --- Hidden ----------------------------------------------------------------------


def test_e6_rebuilds_byte_for_byte_and_its_goal_is_hidden_by_the_level():
    course = course_of(
        Route(E6_TILES, (), LEVEL), plate_offsets=STANDARD_SQUARE, title="traxgen-deliver-3"
    )
    assert hashlib.sha256(serialize_course(course)).hexdigest() == E6_SHA256
    assert hidden(course) == [("level", "tower")]
    # The reader takes it: its own rule looks only at the pad and drop piece.
    assert oc.reader_refusal(course) is None


def test_a_flat_course_hides_nothing():
    route = Route(
        ((K.STARTER, H(y=-6, x=4), 0), (K.CURVE, H(y=-6, x=5), 0), (K.GOAL_RAIL, H(y=-5, x=5), 4))
    )
    course = course_of(route, plate_offsets=STANDARD_SQUARE)
    assert hidden(course) == [()]


def test_a_goal_far_from_the_level_is_not_hidden():
    assert hidden(level_course((-6, 4))) == [()]


def test_every_goal_the_reader_refuses_as_hidden_is_hidden_here():
    """The census uses the reader's yardstick on more things, so it must find at least
    every goal the reader refuses. Swept over every goal cell around one level."""
    refused = 0
    for y in range(-7, 3):
        for x in range(-4, 9):
            try:
                course = level_course((y, x))
            except ValueError:  # no plate owns the cell
                continue
            why = oc.reader_refusal(course)
            if why is not None and "drawn under" in why:
                refused += 1
                assert all(hidden(course)), (y, x)
    assert refused >= 1  # the sweep is not vacuous: (-2, 3) is one


def _goal(height: int = 0) -> oc.Goal:
    return oc.Goal(K.GOAL_RAIL, (0, 1), 0, height)


def test_a_hider_counts_only_when_it_stands_higher_than_the_goal():
    p = _goal().point
    over = oc.Hider("raised piece", p, p, trail.STRETCH_PX, 5, frozenset({(1, 1)}))
    assert oc.hidden_by(_goal(), [over]) == ("raised piece",)
    assert oc.hidden_by(_goal(height=5), [over]) == ()


def test_a_hider_beyond_one_cell_step_does_not_count():
    x, y = _goal().point
    far = (x, y - trail.STRETCH_PX - 1)
    assert oc.hidden_by(_goal(), [oc.Hider("tower", far, far, trail.STRETCH_PX, 14)]) == ()


def test_the_rail_into_the_goal_and_the_goals_own_stand_do_not_count():
    p = _goal().point
    into = oc.Hider("rail", p, p, trail.STRETCH_PX, 3, frozenset({(0, 1), (0, 2)}))
    over = oc.Hider("rail", p, p, trail.STRETCH_PX, 3, frozenset({(1, 1), (1, 2)}))
    stand = oc.Hider("tower", p, p, trail.STRETCH_PX, 14, frozenset({(0, 1)}))
    assert oc.hidden_by(_goal(), [into, stand]) == ()
    assert oc.hidden_by(_goal(), [into, over]) == ("rail",)


def test_a_rail_counts_only_where_it_passes_over_the_goal_higher_than_it():
    """A rail falling from 6 to 0 across the goal's point: higher than the goal there
    when the goal is on the ground, not when the rail reaches the ground at the goal."""
    x, y = _goal().point
    half = trail.HANDOFF_PX

    def rail(a, b, ends):
        return oc.Hider("rail", a, b, half, max(ends), frozenset({(5, 5), (6, 6)}), ends)

    across = rail((x - 50, y), (x + 50, y), (6, 0))  # 3 stackers up over the goal
    landing = rail((x - 100, y), (x, y), (6, 0))  # on the ground at the goal's point
    beside = rail((x - 50, y + half + 1), (x + 50, y + half + 1), (6, 6))
    assert oc.hidden_by(_goal(), [across]) == ("rail",)
    assert oc.hidden_by(_goal(), [landing]) == ()
    assert oc.hidden_by(_goal(), [beside]) == ()


def test_census_counts_add_up(tmp_path):
    runs = []
    for name, goal in (("refused", (-2, 3)), ("clear", (-6, 4))):
        path = tmp_path / f"{name}.course"
        path.write_bytes(serialize_course(level_course(goal)))
        runs.append(oc.DiskRun(name, "test", path, tmp_path / name, None, None))
    c = oc.census(runs)
    assert c.read == 2
    assert [r.code for r in c.clear] == ["clear"]
    assert [(h.run.code, h.by, h.reading) for h in c.hidden] == [("refused", ("level",), "refused")]
    assert [r.code for r in c.reader_hidden] == ["refused"]


def test_search_share_counts_by_goal_and_shape(monkeypatch):
    import traxgen.route_search as rs

    monkeypatch.setattr(rs, "_is_valid", lambda *a, **k: True)
    flat = Route(
        ((K.STARTER, H(y=-6, x=4), 0), (K.CURVE, H(y=-6, x=5), 0), (K.GOAL_RAIL, H(y=-5, x=5), 4))
    )
    refused = Route((*E6_TILES[:3], (K.GOAL_RAIL, H(y=-2, x=3), 0)), (), LEVEL)
    e6 = Route(E6_TILES, (), LEVEL)
    s = oc.search_share(routes=[flat, refused, e6])
    assert sum(s.valid.values()) == 3
    assert sum(s.hidden.values()) == 2
    assert sum(s.refused.values()) == 1
    assert dict(s.shape_valid) == {"flat": 1, "level": 2}
    assert dict(s.shape_hidden) == {"level": 2}
    assert dict(s.catch_hidden) == {3: 2}


# --- Earlier frames ----------------------------------------------------------------

SIZE = (2400, 1080)
BOARD = (40, 110, 200)
MARBLE = (170, 170, 180)
PINK = (200, 40, 140)
GOAL = (1300.0, 500.0)


def _frame(trail_to: float | None, marble_at: float | None, extra=()) -> Image.Image:
    im = Image.new("RGB", SIZE, BOARD)
    d = ImageDraw.Draw(im)
    if trail_to is not None:
        d.line((1000, 500, trail_to, 500), fill=PINK, width=6)
    if marble_at is not None:
        d.ellipse((marble_at - 10, 490, marble_at + 10, 510), fill=MARBLE)
    for (x, y), r, colour in extra:
        d.ellipse((x - r, y - r, x + r, y + r), fill=colour)
    return im


def _write_run(folder: Path, frames: list[Image.Image], times: list[float] | None) -> Path:
    folder.mkdir()
    _frame(None, None).save(folder / "before.png")
    for i, im in enumerate(frames):
        im.save(folder / f"after_{i:02d}.png")
    meta = {"frames": len(frames), "tap_time": 0.5}
    if times is not None:
        meta["frame_times"] = times
    (folder / "frames.json").write_text(json.dumps(meta))
    return folder


@pytest.fixture
def rolling(tmp_path) -> Path:
    """A ball rolling east along y=500 toward GOAL, 0.5 s a frame, leaving a trail;
    it is inside the goal's circle only in frame 2, and gone in the last frame."""
    frames = [
        _frame(1100, 1100),
        _frame(1200, 1200),
        _frame(1290, 1290),
        _frame(1300, None),
    ]
    return _write_run(tmp_path / "run", frames, [1.0, 1.5, 2.0, 2.5])


def test_the_ball_is_seen_in_the_frame_where_it_is_inside_the_goal(rolling):
    r = oc.read_frames(rolling, GOAL)
    marbles = [s for s in r.sightings if s.what == "marble"]
    assert [(s.frame, round(s.distance)) for s in marbles] == [(2, 10)]
    # Frames 0 and 1 hold the ball too, outside the circle.
    assert sorted({i for i, _ in r.marbles}) == [0, 1, 2]


def test_the_trail_head_is_seen_when_it_reaches_the_circle(rolling):
    r = oc.read_frames(rolling, GOAL)
    assert [s.frame for s in r.sightings if s.what == "trail head"] == [2]


def test_speed_and_gaps_come_from_frame_times(rolling):
    r = oc.read_frames(rolling, GOAL)
    assert r.gap_around(0) == (0.5, 0.5)
    assert r.gap_around(2) == (0.5, 0.5)
    assert [round(v) for v in r.speeds()] == [200, 180]


def test_no_frame_times_means_no_spacing(tmp_path):
    folder = _write_run(
        tmp_path / "run", [_frame(1100, 1100), _frame(1200, 1200), _frame(1300, None)], None
    )
    r = oc.read_frames(folder, GOAL)
    assert r.times is None
    assert r.gap_around(0) == (None, None)
    assert r.speeds() == []


def test_a_sparkle_a_faint_glow_and_a_celebration_are_not_the_ball(tmp_path):
    white = ((GOAL[0], GOAL[1] - 20), 6, (255, 255, 255))
    faint = ((GOAL[0] + 20, GOAL[1] + 20), 10, (80, 150, 240))  # summed change 120
    stars = tuple(((1500 + 60 * i, 200), 8, MARBLE) for i in range(oc.CELEBRATION_SPOTS))
    frames = [
        _frame(1100, None, (white, faint)),
        _frame(1100, None, stars),
        _frame(1100, None),
    ]
    r = oc.read_frames(_write_run(tmp_path / "run", frames, [1.0, 1.5, 2.0]), GOAL)
    assert r.marbles == ()
    assert [s for s in r.sightings if s.what == "marble"] == []


def test_table2_prints_the_pooled_speed_and_needed_spacing(rolling, capsys):
    reading = oc.read_frames(rolling, GOAL)
    c = oc.Census(1, [], [], [], [], [])
    oc.print_table2(c, {}, [reading])
    out = capsys.readouterr().out
    assert "2 pairs" in out
    assert "190 px/s" in out  # median of 200 and 180
    assert "0.47 s apart or closer" in out  # 90 px / 190 px/s
