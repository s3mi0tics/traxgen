"""The trail decides the finish: layout from the course file, verdict, burst as backup (s53-t7).

Path: traxgen/tests/test_trail.py
"""

from __future__ import annotations

import hashlib
import io
import json
import math
from pathlib import Path

import pytest
from PIL import Image, ImageDraw

from traxgen import trail as trail_mod
from traxgen.android import (
    DEFAULT_SCREENSHOT_DIR,
    FinishReading,
    FinishStatus,
    judge_finish,
    placement_of,
)
from traxgen.boards import STANDARD_SQUARE
from traxgen.domain import Course
from traxgen.hex import HEX_DIRECTIONS, HexVector
from traxgen.layout import TilePlacement, build_course, owning_plate
from traxgen.parser import parse_course
from traxgen.ring_board import screen_position
from traxgen.route_search import Route, course_of
from traxgen.serializer import serialize_course
from traxgen.track_graph import TrackStatus, TrackVerdict, check_course
from traxgen.trail import (
    GAP_PX,
    HANDOFF_PX,
    IN_GOAL_PX,
    NEAR_PX,
    FinishLabel,
    TrailEnd,
    TrailLayout,
    TrailReading,
    TrailUnreadableError,
    decide_finish,
    drop_column,
    earlier_frames,
    goals_under_level,
    judge_trail,
    label_run,
    piece_point,
    read_run,
    screen_point,
    tile_heights,
    trail_layout,
)
from traxgen.types import TileKind

# X6XXWZV7FS, the generated curve-cross-curve route (s52-t20).
ROUTE = [
    (TileKind.STARTER, (-6, 4), 0),
    (TileKind.CURVE, (-6, 5), 0),
    (TileKind.CROSS, (-5, 4), 0),
    (TileKind.CURVE, (-4, 3), 1),
    (TileKind.GOAL_RAIL, (-4, 2), 4),
]
FRAME = (2400, 1080)


def course(
    tiles: list[tuple[TileKind, tuple[int, int], int]],
    plates: tuple[tuple[int, int], ...] = STANDARD_SQUARE,
) -> Course:
    """A course with each tile on whichever plate covers its world cell."""
    world = [HexVector(y=y, x=x) for y, x in plates]
    placed = []
    for kind, (y, x), rotation in tiles:
        found = owning_plate(world, HexVector(y=y, x=x))
        assert found is not None, (y, x)
        placed.append(TilePlacement(kind, found[0], found[1], rotation))
    return build_course(plate_world_positions=world, tiles=placed)


# --- where the trails are read ------------------------------------------------


def test_the_layout_is_the_course_files_pads_and_goals() -> None:
    """The goal rail at rotation 4 catches a marble travelling W (3): it arrives from (-4,3)."""
    assert trail_layout(course(ROUTE)) == TrailLayout(
        (("pad -6,4", (-6, 4)),), ((-4, 2),), (((-4, 2), 3),)
    )


def test_another_board_is_refused_not_read_through_the_wrong_map() -> None:
    lone = [(TileKind.STARTER, (-1, 1), 0), (TileKind.GOAL_RAIL, (-2, 1), 0)]
    with pytest.raises(TrailUnreadableError, match="standard square"):
        trail_layout(course(lone, plates=((0, 0),)))


def test_a_goal_piece_never_read_by_trail_is_refused() -> None:
    with pytest.raises(TrailUnreadableError, match="FINISH_TRIGGER"):
        trail_layout(course([*ROUTE, (TileKind.FINISH_TRIGGER, (-3, 0), 0)]))


# --- the verdict --------------------------------------------------------------


def png(img: Image.Image) -> bytes:
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def frames(*trails: tuple[tuple[int, int], tuple[int, int], float]) -> tuple[bytes, bytes]:
    """A blank board, and the same board with each trail drawn from beside its pad
    toward its target, `fraction` of the way."""
    before = Image.new("RGB", FRAME, (40, 140, 190))
    last = before.copy()
    draw = ImageDraw.Draw(last)
    for pad, target, fraction in trails:
        (sx, sy) = screen_position(HexVector(y=pad[0], x=pad[1]))
        (gx, gy) = screen_position(HexVector(y=target[0], x=target[1]))
        a = (sx + 0.4 * (gx - sx), sy + 0.4 * (gy - sy))
        b = (sx + fraction * (gx - sx), sy + fraction * (gy - sy))
        draw.line([a, b], fill=(230, 40, 140), width=5)
    return png(before), png(last)


# Pads more than two cells apart on screen, so neither claims the other's trail.
LAYOUT = TrailLayout((("A", (-3, 2)), ("B", (2, -4))), ((-2, 3), (3, -5)))


def test_every_trail_in_a_goal_is_a_finish() -> None:
    reading = judge_trail(*frames(((-3, 2), (-2, 3), 1.0), ((2, -4), (3, -5), 1.0)), LAYOUT)
    assert reading.finished is True
    assert reading.reason == "2 of 2 trails end in a goal"


def test_one_trail_short_of_its_goal_is_not_a_finish() -> None:
    reading = judge_trail(*frames(((-3, 2), (-2, 3), 1.0), ((2, -4), (3, -5), 0.3)), LAYOUT)
    assert reading.finished is False
    assert reading.reason == "1 of 2 trails end outside a goal"


def test_the_two_pads_are_far_enough_apart() -> None:
    """Guards the fixture: each pad's trail passes nowhere near the other pad."""
    a, b = (screen_position(HexVector(y=y, x=x)) for _, (y, x) in LAYOUT.pads)
    ga, gb = (screen_position(HexVector(y=y, x=x)) for y, x in LAYOUT.goals)
    assert min(math.dist(a, b), math.dist(a, gb), math.dist(b, ga)) > 2 * NEAR_PX


def test_a_pad_with_no_trail_beside_one_that_finished_is_still_a_finish() -> None:
    """A pad with no valid connection loads no marble (s52-t19)."""
    assert judge_trail(*frames(((-3, 2), (-2, 3), 1.0)), LAYOUT).finished is True


def test_no_trail_at_all_is_no_verdict_not_a_miss() -> None:
    """#24: a run can leave no trail; that says nothing about where the marble went."""
    reading = judge_trail(*frames(), LAYOUT)
    assert reading.finished is None


# --- a goal rail catches from one direction only (s55-t1, #81) ------------------

def _screen_heading(start: tuple[int, int], to: tuple[int, int]) -> int:
    """The world direction whose screen step points most nearly from cell `start` to `to`."""
    (sx, sy), (tx, ty) = (screen_position(HexVector(y=c[0], x=c[1])) for c in (start, to))
    o = screen_position(HexVector(0, 0))
    steps = [screen_position(HexVector(*HEX_DIRECTIONS[d])) for d in range(6)]
    return max(
        range(6),
        key=lambda d: ((tx - sx) * (steps[d][0] - o[0]) + (ty - sy) * (steps[d][1] - o[1]))
        / math.dist(steps[d], o),
    )


# A's trail runs (-3,2) -> (-2,3), two cells, along one screen direction.
A_HEADING = _screen_heading((-3, 2), (-2, 3))


def test_a_trail_arriving_the_way_the_rail_catches_is_a_finish() -> None:
    layout = TrailLayout(LAYOUT.pads, LAYOUT.goals, (((-2, 3), A_HEADING),))
    reading = judge_trail(*frames(((-3, 2), (-2, 3), 1.0)), layout)
    assert reading.finished is True
    assert reading.ends[0].heading == A_HEADING


@pytest.mark.parametrize("turn", [1, 2, 3, 4, 5])
def test_a_trail_reaching_a_turned_rail_is_unread_never_a_finish(turn: int) -> None:
    """NEJM79WSO7: the marble stops at the rail's foot, nearer its centre than real finishes."""
    layout = TrailLayout(LAYOUT.pads, LAYOUT.goals, (((-2, 3), (A_HEADING + turn) % 6),))
    reading = judge_trail(*frames(((-3, 2), (-2, 3), 1.0)), layout)
    assert reading.finished is None
    assert "against its catching direction" in reading.reason


def test_a_miss_elsewhere_still_decides_beside_an_unread_rail() -> None:
    layout = TrailLayout(LAYOUT.pads, LAYOUT.goals, (((-2, 3), (A_HEADING + 3) % 6),))
    reading = judge_trail(*frames(((-3, 2), (-2, 3), 1.0), ((2, -4), (3, -5), 0.3)), layout)
    assert reading.finished is False


def test_a_goal_with_no_catching_direction_keeps_the_distance_rule() -> None:
    """GOAL_BASIN takes a marble from its three entrances; distance alone decides there."""
    assert judge_trail(*frames(((-3, 2), (-2, 3), 1.0)), LAYOUT).finished is True


DATASET = Path("screenshots/trail_cases/s54t7_dataset.json")
# Launch pad on two stacker towers, 28 small stackers up (#37).
RAISED = {"PROBOOK12", "THIIEUH35Z", "W8IEN7MG92", "I4BA3N5V6Y", "8I8EVU4NCU"}


def test_the_labelled_runs_read_right() -> None:
    """s54-t7's labelled set, through judge_trail. Labels predate the rule.

    s55-t4: every finish reads finished, every miss reads not finished or unread
    (W8IEN7MG92 and NEJM79WSO7 stop against a turned rail), and every raised-pad
    run is read, none of them before s55-t4."""
    if not DATASET.exists():
        pytest.skip("no s54-t7 dataset on this machine")
    table: dict[tuple[str, object], int] = {}
    raised_read = 0
    for entry in json.loads(DATASET.read_text()):
        if not Path(entry["last"]).exists():
            continue
        layout = trail_layout(parse_course(Path(entry["course_path"]).read_bytes()))
        reading = judge_trail(
            Path(entry["before"]).read_bytes(), Path(entry["last"]).read_bytes(), layout
        )
        truth = "finished" if all(p["truth"] == "finished" for p in entry["pads"]) else "missed"
        table[(truth, reading.finished)] = table.get((truth, reading.finished), 0) + 1
        if entry["code"] in RAISED and any(e.end is not None for e in reading.ends):
            raised_read += 1
    assert table.get(("missed", True), 0) == 0
    assert table == {("finished", True): 17, ("missed", False): 10, ("missed", None): 2}
    assert raised_read == 12  # PROBOOK12, THIIEUH35Z, W8IEN7MG92, 5 + 4 runs of the turned goals


def test_a_tile_on_two_towers_stands_28_small_stackers_up() -> None:
    """PROBOOK12's launch pad: two closed towers of 14 small each, nothing between."""
    if not DATASET.exists():
        pytest.skip("no s54-t7 dataset on this machine")
    [entry] = [e for e in json.loads(DATASET.read_text()) if e["code"] == "PROBOOK12"]
    found = {
        (k, c): h for k, c, h in tile_heights(parse_course(Path(entry["course_path"]).read_bytes()))
    }
    assert found[(TileKind.STARTER, (1, -5))] == 28
    assert found[(TileKind.GOAL_RAIL, (-1, 4))] == 0


def test_a_generated_course_is_all_at_ground_level() -> None:
    assert {h for _, _, h in tile_heights(course(ROUTE))} == {0}
    assert trail_layout(course(ROUTE)).heights == ()


def test_height_raises_the_screen_point_up_the_screen() -> None:
    gx, gy = screen_point((-3, 2))
    x, y = screen_point((-3, 2), 28)
    assert (gx, gy) == screen_position(HexVector(y=-3, x=2))
    assert y < gy - 190 and abs(x - gx) < 25


def test_a_trail_broken_behind_a_piece_is_one_trail() -> None:
    """A gap narrower than GAP_PX joins; the end is the far end of the far piece."""
    before = Image.new("RGB", FRAME, (40, 140, 190))
    last = before.copy()
    draw = ImageDraw.Draw(last)
    (sx, sy) = screen_position(HexVector(y=-3, x=2))
    (gx, gy) = screen_position(HexVector(y=-2, x=3))
    mid = (sx + 0.6 * (gx - sx), sy + 0.6 * (gy - sy))
    gap = (sx + 0.63 * (gx - sx), sy + 0.63 * (gy - sy))
    draw.line([(sx + 0.4 * (gx - sx), sy + 0.4 * (gy - sy)), mid], fill=(230, 40, 140), width=5)
    draw.line([gap, (gx, gy)], fill=(230, 40, 140), width=5)
    assert math.dist(mid, gap) < GAP_PX
    reading = judge_trail(png(before), png(last), LAYOUT)
    [end, _] = reading.ends
    assert end.end is not None and math.dist(end.end, (gx, gy)) < 5


# --- which reading decides ----------------------------------------------------

BURST_MISS = FinishReading(FinishStatus.NOT_FINISHED, 67, 10, "no burst", 1, 4765)
BURST_HIT = FinishReading(FinishStatus.FINISHED, 900, 10, "sparkle burst", 30, 15000)


def test_the_trail_decides_over_the_burst_both_ways() -> None:
    assert decide_finish(TrailReading(True, "1 of 1"), BURST_MISS)[0] is FinishStatus.FINISHED
    assert decide_finish(TrailReading(False, "1 of 1"), BURST_HIT)[0] is FinishStatus.NOT_FINISHED


def test_without_a_trail_verdict_the_burst_decides_and_says_it_is_a_guess() -> None:
    status, source = decide_finish(TrailReading(None, "trail not read: elsewhere"), BURST_HIT)
    assert status is FinishStatus.FINISHED and source.startswith("by burst, a guess")
    status, source = decide_finish(None, BURST_MISS)
    assert status is FinishStatus.NOT_FINISHED and "no course file given" in source


def _ends(n: int) -> tuple[TrailEnd, ...]:
    return tuple(TrailEnd(f"pad {i}", (i, i), (0, 0), 30.0, 100) for i in range(n))


def test_a_burst_over_several_trails_cannot_finish_an_unread_one() -> None:
    """s55-t2: WLTPUBTGFJ, one goal turned beside a pad that finished."""
    unread = TrailReading(None, "1 of 2 trails reach a goal rail against it", _ends(2))
    status, source = decide_finish(unread, BURST_HIT)
    assert status is FinishStatus.UNJUDGED and "cannot say whose" in source


def test_no_burst_over_several_trails_still_says_none_finished() -> None:
    unread = TrailReading(None, "1 of 2 trails reach a goal rail against it", _ends(2))
    assert decide_finish(unread, BURST_MISS)[0] is FinishStatus.NOT_FINISHED


def test_a_burst_over_one_unread_trail_still_decides_as_a_guess() -> None:
    unread = TrailReading(None, "1 of 1 trails reach a goal rail against it", _ends(1))
    status, source = decide_finish(unread, BURST_HIT)
    assert status is FinishStatus.FINISHED and source.startswith("by burst, a guess")


def test_a_run_that_did_not_play_or_end_stays_unjudged_whatever_the_trail() -> None:
    unjudged = FinishReading(FinishStatus.UNJUDGED, 0, 3, "the run had not ended")
    assert decide_finish(TrailReading(True, "1 of 1"), unjudged)[0] is FinishStatus.UNJUDGED


# --- the run that showed why (s53-t6) ------------------------------------------

RUN = DEFAULT_SCREENSHOT_DIR / "finish_frames" / "X6XXWZV7FS" / "run_2"


def test_the_saved_run_the_burst_missed_reads_finished_by_trail() -> None:
    """X6XXWZV7FS/run_2: the burst's frames fell between captures; the trail is in the goal."""
    if not (RUN / "frames.json").exists():
        pytest.skip("no saved frames for X6XXWZV7FS/run_2")
    n = json.loads((RUN / "frames.json").read_text())["frames"]
    shots = [(RUN / f"after_{i:02d}.png").read_bytes() for i in range(n)]
    before = (RUN / "before.png").read_bytes()
    burst = judge_finish(before, shots)
    trail = judge_trail(before, shots[-1], trail_layout(course(ROUTE)))
    assert burst.status is FinishStatus.NOT_FINISHED
    assert decide_finish(trail, burst) == (
        FinishStatus.FINISHED, "by trail: 1 of 1 trails end in a goal"
    )


def test_the_route_here_is_the_one_that_was_uploaded() -> None:
    """Guards the fixture: ROUTE must be X6XXWZV7FS's tiles as the search recorded them."""
    manifest = Path("screenshots/ring_board/routes.json")
    if not manifest.exists():
        pytest.skip("no routes manifest on this machine")
    [entry] = [e for e in json.loads(manifest.read_text()) if e["code"] == "X6XXWZV7FS"]
    assert entry["tiles"] == [[k.name, list(c), r] for k, c, r in ROUTE]



# --- what the reader refuses (s55-t27, from s55-t26) ---------------------------
# A transparent level alone is read: PROBOOK12's runs (s55-t4) have one.


def test_a_piece_that_drops_the_marble_out_of_sight_is_refused() -> None:
    """Every s55-t26 course with a DROP, SPIRAL, funnel or CATCH; the cannon courses,
    whose trails agreed with the burst, are still read. Since s55-t40 the refusal is
    narrower: a goal drawn under the raised part of the route, or a CATCH fed from
    beside rather than from a drop piece above it."""
    import scripts.height_pieces as hp

    hidden = {TileKind.DROP, TileKind.SPIRAL, TileKind.THREE_ENTRANCE_FUNNEL, TileKind.CATCH}
    for test in hp.TESTS:
        _, built = hp.build(test)
        kinds = {k for k, _, _, _ in test.base} | {k for k, _, _ in test.level}
        if kinds & hidden:
            with pytest.raises(TrailUnreadableError):
                trail_layout(built)
        else:
            assert trail_layout(built).pads


def test_rails_and_stackers_are_still_read() -> None:
    import scripts.probe_rails as pr

    for case in pr.build_cases():
        assert trail_layout(case.course).pads


# --- a drop piece over a CATCH: two trails, read in turn (s55-t40, #42) ----------
# d2-c1's layout (J3SD8BBGEF): a pad 7 up, a DROP on the level 6 up over a CATCH,
# and a goal on the ground beyond, drawn clear of the raised part of the route.
LEVEL = TrailLayout(
    (("pad -6,4", (-6, 4)),), ((-5, 2),), (), (((-6, 4), 7),),
    (("catch -4,2", (-4, 2)),), (((-4, 2), 6),),
)


def _level_frames(to_drop: bool, catch_to: tuple[float, float] | None) -> tuple[bytes, bytes]:
    """The pad's trail from beside the pad to the drop piece, and the CATCH's trail
    from beside the CATCH to `catch_to`."""
    before = Image.new("RGB", FRAME, (40, 140, 190))
    last = before.copy()
    draw = ImageDraw.Draw(last)
    pad, drop, catch = screen_point((-6, 4), 7), screen_point((-4, 2), 6), screen_point((-4, 2))
    if to_drop:
        draw.line([(pad[0] - 30, pad[1] + 5), drop], fill=(230, 40, 140), width=5)
    if catch_to is not None:
        draw.line([(catch[0] + 6, catch[1] + 6), catch_to], fill=(230, 40, 140), width=5)
    return png(before), png(last)


def test_a_marble_handed_to_the_catch_finishes_by_the_catchs_trail() -> None:
    reading = judge_trail(*_level_frames(True, screen_point((-5, 2))), LEVEL)
    assert reading.finished is True
    [pad, catch] = reading.ends
    assert pad.pad == "pad -6,4" and catch.pad == "catch -4,2" and catch.in_goal


def test_a_marble_handed_on_with_no_trail_leaving_the_catch_is_unread() -> None:
    reading = judge_trail(*_level_frames(True, None), LEVEL)
    assert reading.finished is None and "drop piece" in reading.reason


def test_a_catchs_trail_ending_away_from_the_goal_is_a_miss() -> None:
    cx, cy = screen_point((-4, 2))
    reading = judge_trail(*_level_frames(True, (cx - 90, cy - 20)), LEVEL)
    assert reading.finished is False


def test_a_pad_trail_stopping_short_of_the_drop_piece_is_a_miss() -> None:
    """Not handed on: the trail ends on the way, nowhere near a goal or the drop."""
    before, _ = _level_frames(False, None)
    last = Image.open(io.BytesIO(before)).copy()
    pad, drop = screen_point((-6, 4), 7), screen_point((-4, 2), 6)
    half = ((pad[0] + drop[0]) / 2, (pad[1] + drop[1]) / 2)
    ImageDraw.Draw(last).line([(pad[0] - 30, pad[1] + 5), half], fill=(230, 40, 140), width=5)
    assert judge_trail(before, png(last), LEVEL).finished is False


def test_the_level_fixture_keeps_its_two_trails_apart() -> None:
    """Guards the fixture: the CATCH's trail starts out of the pad's reach and more
    than GAP_PX from the drop end, so the two are not joined into one."""
    pad, drop, catch = screen_point((-6, 4), 7), screen_point((-4, 2), 6), screen_point((-4, 2))
    assert math.dist(pad, catch) > NEAR_PX
    assert math.dist(drop, (catch[0] + 6, catch[1] + 6)) > GAP_PX


HEIGHT_CASES = Path("screenshots/height_pieces/cases.json")
FINISH_FRAMES = Path("screenshots/finish_frames")
# s55-t32's first level run wrote no manifest; its codes, by course file.
DELIVER_1 = Path("screenshots/deliver/20261201-025512")
DELIVER_1_CODES = {"c1": "FTYBCZW3HO", "c2": "NLMMMXSPWR", "c3": "FEQPDCR5RO", "c4": "DTSNF9C6FW"}
DELIVER_2 = Path("screenshots/deliver/20261201-035839")


def _newest(folder: Path) -> Path:
    runs = [p for p in folder.glob("run_*") if p.is_dir()]
    return max(runs, key=lambda p: int(p.name[4:])) if runs else folder


def _level_runs() -> list[tuple[str, Path, Path, bool]]:
    """(name, course file, frames folder, finished) for every labelled level run on disk.

    Labels by burst and by eye on the frames (s55-t26, t28, t32, t37): the three
    flat-rail tests bounced back and did not finish; every other one finished."""
    runs = []
    for case in json.loads(HEIGHT_CASES.read_text()):
        if not case["name"].startswith("cannon"):
            runs.append((
                case["name"], HEIGHT_CASES.parent / case["file"],
                _newest(FINISH_FRAMES / case["code"]), not case["name"].endswith("_rail"),
            ))
    for name, code in DELIVER_1_CODES.items():
        runs.append((f"s55-t32 {name}", DELIVER_1 / f"{name}.course", DELIVER_1 / code, True))
    for row in json.loads((DELIVER_2 / "deliver.json").read_text())["rows"]:
        runs.append(
            (f"s55-t37 {row['name']}", DELIVER_2 / row["file"], DELIVER_2 / row["code"], True)
        )
    return runs


def test_the_level_runs_read_right() -> None:
    """s55-t40: no false finish, and every generated level course read finished.

    Before: all 23 were refused (UNREAD_ENDS). The 15 s55-t26/t28 boards stay
    unread: their goal is drawn beside the drop piece, under the raised part of the
    route, or their CATCH is fed from beside, whose trail curls (s55-t26)."""
    if not (HEIGHT_CASES.exists() and (DELIVER_2 / "deliver.json").exists()):
        pytest.skip("no level runs on this machine")
    table: dict[tuple[bool, object], int] = {}
    for _name, course_file, folder, finished in _level_runs():
        n = json.loads((folder / "frames.json").read_text())["frames"]
        course = parse_course(course_file.read_bytes())
        try:
            reading = judge_trail(
                (folder / "before.png").read_bytes(),
                (folder / f"after_{n - 1:02d}.png").read_bytes(),
                trail_layout(course),
            ).finished
        except TrailUnreadableError:
            reading = None
        table[(finished, reading)] = table.get((finished, reading), 0) + 1
    assert table.get((False, True), 0) == 0
    assert table == {(True, True): 8, (True, None): 12, (False, None): 3}


def test_a_pad_trail_ending_up_the_drop_pieces_column_is_handed_on() -> None:
    """s55-t60: a SPIRAL's trail circles its bowl above the piece's screen point, so
    the pad's trail ends up the screen from it, past HANDOFF_PX from the point."""
    before, _ = _level_frames(False, None)
    last = Image.open(io.BytesIO(before)).copy()
    pad = screen_point((-6, 4), 7)
    base, top = drop_column((-4, 2), 6)
    up = (base[0] + 0.6 * (top[0] - base[0]), base[1] + 0.6 * (top[1] - base[1]))
    assert math.dist(up, base) > 31.0
    catch, goal = screen_point((-4, 2)), screen_point((-5, 2))
    draw = ImageDraw.Draw(last)
    draw.line([(pad[0] - 30, pad[1] + 5), base, up], fill=(230, 40, 140), width=5)
    draw.line([(catch[0] + 6, catch[1] + 6), goal], fill=(230, 40, 140), width=5)
    reading = judge_trail(before, png(last), LEVEL)
    assert reading.finished is True, reading.reason


def _across(
    base: tuple[float, float], top: tuple[float, float], pad: tuple[float, float]
) -> tuple[float, float]:
    """The unit step across a drop column on screen, to the side away from `pad`."""
    span = math.dist(base, top)
    ux, uy = (top[1] - base[1]) / span, -(top[0] - base[0]) / span
    away = ux * (base[0] - pad[0]) + uy * (base[1] - pad[1]) >= 0
    return (ux, uy) if away else (-ux, -uy)


def _beside_the_column(
    *, catch_trail: bool, second_trail: bool = False, reach: float = 0.6
) -> tuple[bytes, bytes]:
    """The pad's trail running to the drop piece and stopping beside its column, `reach`
    of a cell step across it on the side away from the pad: at 0.6, outside the column's
    band, which runs up the screen only. With `catch_trail`, the CATCH's trail to the
    goal. With `second_trail`, a second trail from the pad that stops on the level,
    nowhere near the drop piece or the goal."""
    before, _ = _level_frames(False, None)
    last = Image.open(io.BytesIO(before)).copy()
    pad = screen_point((-6, 4), 7)
    base, top = drop_column((-4, 2), 6)
    # Across the column, on the side away from the pad, so the walk ends there.
    ux, uy = _across(base, top, pad)
    out = reach * math.dist(base, top)
    side = (base[0] + out * ux, base[1] + out * uy)
    catch, goal = screen_point((-4, 2)), screen_point((-5, 2))
    draw = ImageDraw.Draw(last)
    draw.line([(pad[0] - 30, pad[1] + 5), base, side], fill=(230, 40, 140), width=5)
    if catch_trail:
        draw.line([(catch[0] + 6, catch[1] + 6), goal], fill=(230, 40, 140), width=5)
    if second_trail:
        draw.line(
            [(pad[0] + 5, pad[1] + 32), (pad[0] + 10, pad[1] + 110)], fill=(230, 40, 140), width=5
        )
    return before, png(last)


def test_a_pad_trail_ending_beside_the_drop_piece_with_no_trail_leaving_the_catch_is_a_miss(
) -> None:
    """The column runs up the screen only: the same distance sideways, with no trail out
    of the CATCH, is a trail that stopped on the level, judged as it ends."""
    reading = judge_trail(*_beside_the_column(catch_trail=False), LEVEL)
    assert (reading.finished, reading.reason) == (False, "1 of 1 trails end outside a goal")


def test_a_pad_trail_ending_beside_the_drop_piece_is_handed_on_when_a_trail_leaves_the_catch(
) -> None:
    """s59-t63: a marble that left the CATCH came down the drop piece, so the pad's one
    trail is its stretch on top of the level when it ran into the piece and ends beside
    it, here 37 px from the column (the limits: s59-t68, t78). The same frames read a
    miss before, by the pad's trail (`YT4A9TV4UK`: 36.2 px from the column, against a
    31.2 px band, the marble in its goal)."""
    reading = judge_trail(*_beside_the_column(catch_trail=True), LEVEL)
    assert (reading.finished, reading.reason) == (True, "1 of 1 trails end in a goal")
    [pad, catch] = reading.ends
    assert pad.pad == "pad -6,4" and not pad.in_goal
    assert catch.pad == "catch -4,2" and catch.in_goal


def test_a_catchs_trail_that_misses_is_a_miss_whatever_the_pads_trail_did() -> None:
    """Handing the pad's stretch on never hides the marble: its trail out of the CATCH is
    still judged where it ends."""
    before, last = _beside_the_column(catch_trail=False)
    img = Image.open(io.BytesIO(last)).copy()
    cx, cy = screen_point((-4, 2))
    ImageDraw.Draw(img).line(
        [(cx + 6, cy + 6), (cx - 90, cy - 20)], fill=(230, 40, 140), width=5
    )
    reading = judge_trail(before, png(img), LEVEL)
    assert (reading.finished, reading.reason) == (False, "1 of 1 trails end outside a goal")
    [missed] = [e for e in reading.ends if e.end is not None and not e.in_goal
                and e.pad == "catch -4,2"]
    assert math.dist(missed.end, (cx - 90, cy - 20)) < 5


def test_a_second_trail_from_the_pad_is_still_judged_beside_a_trail_leaving_the_catch() -> None:
    """Two marbles from one launch pad (two connected ports, D106) leave two trails. With
    two pad trails on screen the reader cannot say which fed the drop piece, so it hands
    neither on beyond the column's band: the second marble's trail is judged where it
    stopped, and the run reads a miss though the CATCH's trail ends in the goal."""
    reading = judge_trail(*_beside_the_column(catch_trail=True, second_trail=True), LEVEL)
    assert (reading.finished, reading.reason) == (False, "2 of 3 trails end outside a goal")
    pad = screen_point((-6, 4), 7)
    ends = [e.end for e in reading.ends if e.pad == "pad -6,4"]
    assert len(ends) == 2
    assert any(math.dist(e, (pad[0] + 10, pad[1] + 110)) < 5 for e in ends)


def test_two_marbles_with_one_stretch_in_the_column_still_judge_the_other() -> None:
    """The first marble's stretch ends in the column's band and is handed on as before;
    the second pad trail is judged, and its miss decides."""
    before, last = _level_frames(True, screen_point((-5, 2)))
    img = Image.open(io.BytesIO(last)).copy()
    pad = screen_point((-6, 4), 7)
    ImageDraw.Draw(img).line(
        [(pad[0] + 5, pad[1] + 32), (pad[0] + 10, pad[1] + 110)], fill=(230, 40, 140), width=5
    )
    reading = judge_trail(before, png(img), LEVEL)
    assert (reading.finished, reading.reason) == (False, "1 of 2 trails end outside a goal")


def test_a_pad_trail_joined_to_the_catchs_is_judged_at_its_far_end() -> None:
    """s55-t70: where a pad stands beside its CATCH the two trails join into one, whose
    ends are the drop piece's column and the CATCH trail's end. That end lies in no
    pad's or CATCH's cell, so it is the marble's, and here it is a miss."""
    before, _ = _level_frames(False, None)
    last = Image.open(io.BytesIO(before)).copy()
    pad, catch = screen_point((-6, 4), 7), screen_point((-4, 2))
    base, _top = drop_column((-4, 2), 6)
    # Beyond HANDOFF_PX of every origin and nearer the pad than the drop piece is,
    # so the pad owns the trail and its far end from the pad is in the column.
    stop = (pad[0] - 60, pad[1])
    assert math.dist(stop, pad) > HANDOFF_PX and math.dist(stop, catch) > HANDOFF_PX
    assert math.dist(stop, pad) < math.dist(base, pad)
    assert math.dist(stop, screen_point((-5, 2))) > 45.0
    ImageDraw.Draw(last).line([stop, base], fill=(230, 40, 140), width=5)
    reading = judge_trail(before, png(last), LEVEL)
    assert reading.finished is False, reading.reason
    [end] = [e.end for e in reading.ends if e.end is not None]
    assert math.dist(end, stop) < 5


# --- a pad within reach of its CATCH: who owns the trail on the ground (s59-t63) ---------
# AMZOSGFDGO's layout, the funnel course turned 180 degrees: the pad stands 109 px from
# its CATCH on screen, inside NEAR_PX, and the basin is drawn clear of the raised route.
BESIDE = TrailLayout(
    (("pad -3,1", (-3, 1)),), ((-5, 4),), (), (((-3, 1), 7),),
    (("catch -4,2", (-4, 2)),), (((-4, 2), 7),), ((-5, 4),),
)
# Where the stretch on top of the level starts and ends, and where the one on the ground
# starts, as offsets from the pad's, the funnel's and the CATCH's screen points.
_TOP_FROM, _TOP_TO, _GROUND_FROM = (27, -28), (11, -11), (3, -15)


def _beside_frames(
    ground_to: tuple[float, float] | None,
    *,
    ground_from: tuple[float, float] = _GROUND_FROM,
    top_to: tuple[float, float] | None = None,
    through_the_piece: bool = False,
) -> tuple[bytes, bytes]:
    """The stretch on top of the level, from beside the pad into the funnel's column, and
    the stretch on the ground, from inside the CATCH's cell to `ground_to`. `ground_from`
    moves the ground stretch's start, an offset from the CATCH's point; `top_to` ends the
    stretch on top elsewhere, an offset from the CATCH's point too, and with
    `through_the_piece` it runs there by way of the drop piece's own point."""
    before = Image.new("RGB", FRAME, (40, 140, 190))
    last = before.copy()
    draw = ImageDraw.Draw(last)
    pad, catch = screen_point((-3, 1), 7), screen_point((-4, 2))
    base, _top = drop_column((-4, 2), 7)
    end = (base[0] + _TOP_TO[0], base[1] + _TOP_TO[1])
    if top_to is not None:
        end = (catch[0] + top_to[0], catch[1] + top_to[1])
    draw.line(
        [(pad[0] + _TOP_FROM[0], pad[1] + _TOP_FROM[1]), *([base] if through_the_piece else []),
         end],
        fill=(230, 40, 140), width=5,
    )
    if ground_to is not None:
        draw.line(
            [(catch[0] + ground_from[0], catch[1] + ground_from[1]), ground_to],
            fill=(230, 40, 140), width=5,
        )
    return png(before), png(last)


def test_the_beside_fixture_is_the_picture_that_was_misread() -> None:
    """Guards the fixture: the pad is within reach of the trail on the ground, which
    starts in the CATCH's cell; the stretch on top starts in no pad's or CATCH's cell and
    ends in the funnel's column; and the two are too far apart to join."""
    pad, catch = screen_point((-3, 1), 7), screen_point((-4, 2))
    base, top = drop_column((-4, 2), 7)
    start = (pad[0] + _TOP_FROM[0], pad[1] + _TOP_FROM[1])
    end = (base[0] + _TOP_TO[0], base[1] + _TOP_TO[1])
    ground = (catch[0] + _GROUND_FROM[0], catch[1] + _GROUND_FROM[1])
    assert math.dist(ground, catch) < HANDOFF_PX < math.dist(ground, pad) < NEAR_PX
    assert math.dist(start, pad) > HANDOFF_PX + 3 and math.dist(start, catch) > HANDOFF_PX + 3
    assert trail_mod._segment_px(end, base, top) < HANDOFF_PX - 3
    assert math.dist(end, catch) > HANDOFF_PX + 3
    assert math.dist(end, ground) > GAP_PX + 6


def test_a_trail_starting_in_the_catchs_cell_is_the_catchs_however_near_the_pad_stands() -> None:
    """s59-t63: before, the pad claimed the trail on the ground (it starts within NEAR_PX
    of the pad), no trail was left for the CATCH, and the stretch on top was then read
    backwards, as a trail joined to the CATCH's: "1 of 2 trails end outside a goal",
    the marble in its basin (`AMZOSGFDGO`)."""
    reading = judge_trail(*_beside_frames(BESIDE.goal_point((-5, 4))), BESIDE)
    assert (reading.finished, reading.reason) == (True, "1 of 1 trails end in a goal")
    [pad, catch] = reading.ends
    base, top = drop_column((-4, 2), 7)
    assert pad.pad == "pad -3,1" and trail_mod._segment_px(pad.end, base, top) < HANDOFF_PX
    assert catch.pad == "catch -4,2" and catch.in_goal


def test_a_trail_starting_in_the_catchs_cell_and_ending_outside_every_goal_is_a_miss() -> None:
    """Who owns the trail on the ground changes nothing about where it ends."""
    cx, cy = screen_point((-4, 2))
    reading = judge_trail(*_beside_frames((cx + 90, cy + 20)), BESIDE)
    assert (reading.finished, reading.reason) == (False, "1 of 1 trails end outside a goal")
    [catch] = [e for e in reading.ends if e.pad == "catch -4,2"]
    assert math.dist(catch.end, (cx + 90, cy + 20)) < 5 and not catch.in_goal


def test_with_no_trail_in_the_catchs_cell_the_pads_trail_is_read_as_before() -> None:
    """A CATCH with no trail of its own changes nothing: the stretch on top alone is
    still taken for a pad's trail joined to the CATCH's (s55-t70) and judged at its
    other end, beside the pad."""
    reading = judge_trail(*_beside_frames(None), BESIDE)
    assert (reading.finished, reading.reason) == (False, "1 of 1 trails end outside a goal")
    [pad, catch] = reading.ends
    start = screen_point((-3, 1), 7)
    start = (start[0] + _TOP_FROM[0], start[1] + _TOP_FROM[1])
    assert pad.pad == "pad -3,1" and math.dist(pad.end, start) < 5
    assert catch.end is None


# --- what two reviewers found, and the guards on the two rules (s59-t68, t78) -----------
# Drawn frames, not saved runs: each is a picture the reader could meet, made up to hold
# one edge of the two rules. None needs frames on disk, but the one test that says it
# reads a saved course and frame. c2, c3, c5, c1a and case A are the reviewers' names for
# their cases (`s59-hidden-goal-twins.md`, *What a reviewer found* and *What a second
# reviewer found*).
PINK = (230, 40, 140)


@pytest.mark.parametrize(("reach", "finished", "reason"), [
    (0.75, True, "1 of 1 trails end in a goal"),
    (0.82, False, "1 of 2 trails end outside a goal"),
])
def test_the_pads_one_trail_is_handed_on_only_when_it_ends_near_the_column(
    reach: float, finished: bool, reason: str
) -> None:
    """The limit on where the pad's one trail ends, from both sides (`ON_DROP_PX`, 50 px).
    A trail leaves the CATCH and ends in the goal. The pad's one trail runs through the
    drop piece's point and ends beside its column: 47 px from it, it is the stretch on
    top and is handed on; 52 px from it, it is judged where it ends. So a limit 4 px
    either way fails here. The limit was one cell step, 62.5 px, in s59-t68; a saved
    miss that ran through its drop piece ends 56.0 px out (`VPV5546NC4`), so s59-t78
    lowered it."""
    reading = judge_trail(*_beside_the_column(catch_trail=True, reach=reach), LEVEL)
    assert (reading.finished, reading.reason) == (finished, reason)
    [pad] = [e for e in reading.ends if e.pad == "pad -6,4"]
    off = trail_mod._segment_px(pad.end, *drop_column((-4, 2), 6))
    assert (46 < off < 48) if finished else (51 < off < 53)
    assert pad.column_px is not None and pad.column_px < 5


@pytest.mark.parametrize(("past", "finished", "reason"), [
    (14, True, "1 of 1 trails end in a goal"),
    (30, False, "1 of 2 trails end outside a goal"),
])
def test_the_pads_one_trail_is_handed_on_only_when_it_came_near_the_column(
    past: int, finished: bool, reason: str
) -> None:
    """How near the column the pad's one trail must come, from both sides (`INTO_DROP_PX`,
    20 px). A trail leaves the CATCH and ends in the goal. The pad's one trail runs past
    the drop piece's column on the pad's side and ends 40 px from it, inside the limit on
    its end. Passing 12 px from the column it went into the piece and is handed on;
    passing 28 px from it, it is a marble that never reached the piece, judged where it
    ends. On the saved runs the handed-on trails come within 10.1 px, and a marble that
    bounces back off the piece no nearer than 30.9 px."""
    before, last = _level_frames(False, screen_point((-5, 2)))
    img = Image.open(io.BytesIO(last)).copy()
    pad = screen_point((-6, 4), 7)
    base, top = drop_column((-4, 2), 6)
    ux, uy = _across(base, top, pad)

    def beside(t: float, out: float) -> tuple[float, float]:
        """The point `out` px from the column on the pad's side, `t` of the way up it."""
        x, y = base[0] + t * (top[0] - base[0]), base[1] + t * (top[1] - base[1])
        return (x - out * ux, y - out * uy)

    ImageDraw.Draw(img).line(
        [(pad[0] - 30, pad[1] + 5), beside(0.2, past), beside(0.9, 40)], fill=PINK, width=5
    )
    reading = judge_trail(before, png(img), LEVEL)
    assert (reading.finished, reading.reason) == (finished, reason)
    [own] = [e for e in reading.ends if e.pad == "pad -6,4"]
    assert 36 < trail_mod._segment_px(own.end, base, top) < 44
    assert (10.5 < own.column_px < 14) if finished else (25 < own.column_px < 30)


TWO_PADS = TrailLayout(
    (("pad -6,4", (-6, 4)), ("pad 2,-4", (2, -4))), ((-5, 2), (3, -5)), (),
    (((-6, 4), 7),), (("catch -4,2", (-4, 2)),), (((-4, 2), 6),),
)


def test_a_second_pads_marble_stopped_in_the_open_is_a_miss_though_a_trail_leaves_the_catch(
) -> None:
    """Case c2. Pad A's marble goes down the drop piece and finishes, and its stretch on
    top is not on screen (five saved runs have a CATCH trail and no pad trail,
    `C4ATDCL6V2` among them). Pad B's marble stops in the open, far from its goal.
    Without the guard B's trail was the one pad trail on screen and was handed on, and
    the run read finished."""
    before, last = _level_frames(False, screen_point((-5, 2)))
    img = Image.open(io.BytesIO(last)).copy()
    bx, by = screen_point((2, -4))
    ImageDraw.Draw(img).line([(bx + 40, by + 10), (bx + 160, by + 60)], fill=PINK, width=5)
    reading = judge_trail(before, png(img), TWO_PADS)
    assert (reading.finished, reading.reason) == (False, "1 of 2 trails end outside a goal")
    [missed] = [e for e in reading.ends if e.end is not None and not e.in_goal]
    assert missed.pad == "pad 2,-4" and math.dist(missed.end, (bx + 160, by + 60)) < 5


def test_a_trail_through_one_drop_piece_that_stops_short_of_another_is_judged() -> None:
    """Which column the 20 px is measured to: the one nearest the trail's end. Two drop
    pieces, each over a CATCH. The pad's one trail runs through the first one's point,
    carries on, and stops 40 px short of the second one's column. A trail leaves the
    second CATCH and ends in the goal. The pad's trail came within 20 px of a column, the
    first, but not of the one it ends beside, so it went into neither piece and is
    judged. No saved course has two drop pieces."""
    layout = TrailLayout(
        (("pad -6,4", (-6, 4)),), ((-3, -1),), (), (((-6, 4), 7),),
        (("catch -4,-1", (-4, -1)), ("catch -4,2", (-4, 2))), (((-4, -1), 6), ((-4, 2), 6)),
    )
    pad, far_catch = screen_point((-6, 4), 7), screen_point((-4, -1))
    goal = screen_point((-3, -1))
    first, _ = drop_column((-4, 2), 6)
    base, top = drop_column((-4, -1), 6)
    span = math.dist(first, top)
    stop = (top[0] + 40 * (first[0] - top[0]) / span, top[1] + 40 * (first[1] - top[1]) / span)
    assert HANDOFF_PX + 3 < trail_mod._segment_px(stop, base, top) < trail_mod.ON_DROP_PX - 3
    assert trail_mod._segment_px(stop, *drop_column((-4, 2), 6)) > trail_mod.ON_DROP_PX + 3
    before = Image.new("RGB", FRAME, (40, 140, 190))
    last = before.copy()
    draw = ImageDraw.Draw(last)
    draw.line([(pad[0] - 30, pad[1] + 5), first, stop], fill=PINK, width=5)
    draw.line([(far_catch[0] + 6, far_catch[1] + 6), goal], fill=PINK, width=5)
    reading = judge_trail(png(before), png(last), layout)
    assert (reading.finished, reading.reason) == (False, "1 of 2 trails end outside a goal")
    [own] = [e for e in reading.ends if e.pad == "pad -6,4"]
    assert math.dist(own.end, stop) < 5 and 34 < own.column_px < 42
    [beyond] = [e for e in reading.ends if e.pad == "catch -4,-1"]
    assert beyond.in_goal


# --- what a mutation review of s59-t68 left standing (s59-t78) ---------------------------
# 17 wrong versions of the two rules passed every test of s59-t68. The tests from here to
# case c5 hold the ones that can read a miss as finished: the count of pad trails, a CATCH
# trail near the column, the limit all round the column, and two drop pieces. Each pad
# trail that must be judged here runs through the column and stops inside the second
# rule's limit, so that only the thing under test keeps it judged.


def _through_the_column_and_beside_it(
    pad: tuple[float, float]
) -> tuple[tuple[float, float], tuple[float, float]]:
    """Two points for a trail that goes into LEVEL's drop piece high on its column and
    stops 37 px beside it, on the side away from `pad`: near enough to the column, and
    ending near enough, for the second rule to hand it on."""
    base, top = drop_column((-4, 2), 6)
    ux, uy = _across(base, top, pad)
    high = (base[0] + 0.8 * (top[0] - base[0]), base[1] + 0.8 * (top[1] - base[1]))
    out = 0.6 * math.dist(base, top)
    return high, (high[0] + out * ux, high[1] + out * uy)


def test_a_second_pad_trail_stopped_beside_the_column_is_judged_though_the_first_is_in_it(
) -> None:
    """Two trails leave the pad. The first ends in the column's band: its marble dropped,
    and its trail out of the CATCH ends in the goal. The second goes into the column
    higher up and stops 37 px beside it. With two pad trails on screen the second rule
    hands neither on, so the second is judged: a miss. This holds "exactly one pad trail"
    by a reading. Before, only the wording of a reason held it."""
    before, last = _level_frames(True, screen_point((-5, 2)))
    img = Image.open(io.BytesIO(last)).copy()
    pad = screen_point((-6, 4), 7)
    high, stop = _through_the_column_and_beside_it(pad)
    ImageDraw.Draw(img).line([(pad[0] - 30, pad[1] - 40), high, stop], fill=PINK, width=5)
    reading = judge_trail(before, png(img), LEVEL)
    assert (reading.finished, reading.reason) == (False, "1 of 2 trails end outside a goal")
    pads = [e for e in reading.ends if e.pad == "pad -6,4"]
    assert len(pads) == 2
    [second] = [e for e in pads if math.dist(e.end, stop) < 5]
    off = trail_mod._segment_px(second.end, *drop_column((-4, 2), 6))
    assert second.column_px < 5 and HANDOFF_PX + 3 < off < 47


# LEVEL with a second launch pad on the level, the other side of the drop piece.
TWO_ON_TOP = TrailLayout(
    (("pad -6,4", (-6, 4)), ("pad -2,1", (-2, 1))), ((-5, 2),), (),
    (((-6, 4), 7), ((-2, 1), 7)), (("catch -4,2", (-4, 2)),), (((-4, 2), 6),),
)


def test_a_second_pads_marble_stopped_beside_the_column_is_judged_though_the_first_dropped(
) -> None:
    """Two launch pads feed one drop piece. A's marble drops: its stretch ends in the
    column's band and its trail out of the CATCH ends in the goal. B's marble goes into
    the column higher up and stops 37 px beside it. One trail from each pad is still two
    pad trails, so B's is judged: a miss."""
    before, last = _level_frames(True, screen_point((-5, 2)))
    img = Image.open(io.BytesIO(last)).copy()
    b = screen_point((-2, 1), 7)
    assert math.dist(b, screen_point((-4, 2))) > NEAR_PX
    high, stop = _through_the_column_and_beside_it(b)
    ImageDraw.Draw(img).line([(b[0] + 30, b[1] - 3), high, stop], fill=PINK, width=5)
    reading = judge_trail(before, png(img), TWO_ON_TOP)
    assert (reading.finished, reading.reason) == (False, "1 of 2 trails end outside a goal")
    [missed] = [e for e in reading.ends if e.end is not None and math.dist(e.end, stop) < 5]
    off = trail_mod._segment_px(missed.end, *drop_column((-4, 2), 6))
    assert missed.pad == "pad -2,1" and not missed.in_goal
    assert missed.column_px < 5 and HANDOFF_PX + 3 < off < 47


@pytest.mark.parametrize("another_finishes", [False, True])
def test_a_catch_trail_that_stalls_beside_the_column_is_judged_never_handed_on(
    another_finishes: bool,
) -> None:
    """The second rule hands on a pad's trail, never a CATCH's. The pad's stretch ends at
    the column's top. A trail leaves the CATCH 13 px from the column's foot and stalls
    43 px from the column, outside the goal: near enough, and ending near enough, to be
    handed on if it were the pad's. It is the marble's trail on the ground, and it is
    judged where it ends: a miss, with one marble, and with a second CATCH trail that
    ends in the goal."""
    before, last = _level_frames(False, screen_point((-5, 2)) if another_finishes else None)
    img = Image.open(io.BytesIO(last)).copy()
    pad, (cx, cy) = screen_point((-6, 4), 7), screen_point((-4, 2))
    base, top = drop_column((-4, 2), 6)
    start, stop = (cx - 2, cy - 30), (cx - 45, cy - 30)
    assert math.dist(start, base) < 15 and math.dist(stop, screen_point((-5, 2))) > 65
    assert HANDOFF_PX + 3 < trail_mod._segment_px(stop, base, top) < 47
    draw = ImageDraw.Draw(img)
    draw.line([(pad[0] - 30, pad[1] + 5), top], fill=PINK, width=5)
    draw.line([start, stop], fill=PINK, width=5)
    reading = judge_trail(before, png(img), LEVEL)
    want = "1 of 2 trails end outside a goal" if another_finishes else (
        "1 of 1 trails end outside a goal")
    assert (reading.finished, reading.reason) == (False, want)
    [stalled] = [e for e in reading.ends if e.end is not None and math.dist(e.end, stop) < 5]
    assert stalled.pad == "catch -4,2" and stalled.column_px < 20 and not stalled.in_goal


@pytest.mark.parametrize("where", ["beside the top", "above the top", "below the base"])
@pytest.mark.parametrize(("out", "finished"), [(44, True), (56, False)])
def test_the_limit_on_the_end_is_measured_from_the_whole_column_all_round_it(
    where: str, out: int, finished: bool
) -> None:
    """The second rule's limit, 50 px, from the column's top and from below its foot, not
    only from beside its foot (where the two cases above hold it). The pad's one trail
    runs through the drop piece's point and ends 44 px from the column, handed on, or
    56 px from it, judged. A limit measured from the piece's point alone, or from a
    column standing on the ground, fails here."""
    before, _ = _level_frames(False, None)
    last = Image.open(io.BytesIO(before)).copy()
    pad, catch, goal = screen_point((-6, 4), 7), screen_point((-4, 2)), screen_point((-5, 2))
    base, top = drop_column((-4, 2), 6)
    span = math.dist(base, top)
    up = ((top[0] - base[0]) / span, (top[1] - base[1]) / span)
    side = _across(base, top, pad)
    path = {
        "beside the top": [base, top, (top[0] + out * side[0], top[1] + out * side[1])],
        "above the top": [base, (top[0] + out * up[0], top[1] + out * up[1])],
        "below the base": [base, (base[0] - out * up[0], base[1] - out * up[1])],
    }[where]
    assert abs(trail_mod._segment_px(path[-1], base, top) - out) < 0.01
    draw = ImageDraw.Draw(last)
    draw.line([(pad[0] - 30, pad[1] + 5), *path], fill=PINK, width=5)
    # The CATCH's trail starts on the goal's side of its cell, clear of a pad trail that
    # runs down through the cell.
    draw.line([(catch[0] + 25, catch[1] + 12), goal], fill=PINK, width=5)
    reading = judge_trail(before, png(last), LEVEL)
    want = (True, "1 of 1 trails end in a goal") if finished else (
        False, "1 of 2 trails end outside a goal")
    assert (reading.finished, reading.reason) == want
    [own] = [e for e in reading.ends if e.pad == "pad -6,4"]
    [ground] = [e for e in reading.ends if e.pad == "catch -4,2"]
    assert math.dist(own.end, path[-1]) < 6 and ground.in_goal


# LEVEL with a second drop piece over a second CATCH, far from the first. It sorts before
# (-4, 2), so the drop piece the marble uses is the second in the layout.
_FAR = (-6, -2)
TWO_DROPS = TrailLayout(
    (("pad -6,4", (-6, 4)),), ((-5, 2),), (), (((-6, 4), 7),),
    (("catch -6,-2", _FAR), ("catch -4,2", (-4, 2))), ((_FAR, 6), ((-4, 2), 6)),
)


def test_the_pads_one_trail_is_handed_on_beside_the_second_of_two_drop_pieces() -> None:
    """Any drop column, not every one and not the first: the picture of
    `test_a_pad_trail_ending_beside_the_drop_piece_is_handed_on_when_a_trail_leaves_the_catch`
    on a layout with a second drop piece far off. The second piece is on screen and more
    than 240 px from the pad, the CATCH and the goal."""
    far = screen_point(_FAR)
    assert 100 < far[0] < FRAME[0] - 100 and 100 < far[1] < FRAME[1] - 100
    for other in (screen_point((-6, 4), 7), screen_point((-4, 2)), screen_point((-5, 2))):
        assert math.dist(far, other) > NEAR_PX + 100
    reading = judge_trail(*_beside_the_column(catch_trail=True), TWO_DROPS)
    assert (reading.finished, reading.reason) == (True, "1 of 1 trails end in a goal")
    assert [e.pad for e in reading.ends if e.end is not None] == ["pad -6,4", "catch -4,2"]


@pytest.mark.parametrize("extra", [(-6, -2), (2, -4)])
def test_a_trail_starting_in_a_catchs_cell_is_named_for_that_catch_among_two(
    extra: tuple[int, int]
) -> None:
    """The first rule names the CATCH whose cell holds the trail's start, whichever place
    it has in the layout: BESIDE with a second CATCH elsewhere, sorted before it or
    after it."""
    relays = sorted(
        [("catch -4,2", (-4, 2)), (f"catch {extra[0]},{extra[1]}", extra)], key=lambda r: r[1]
    )
    layout = TrailLayout(
        BESIDE.pads, BESIDE.goals, (), BESIDE.heights, tuple(relays),
        tuple(sorted([((-4, 2), 7), (extra, 7)])), BESIDE.basins,
    )
    reading = judge_trail(*_beside_frames(layout.goal_point((-5, 4))), layout)
    assert (reading.finished, reading.reason) == (True, "1 of 1 trails end in a goal")
    assert [e.pad for e in reading.ends if e.end is not None] == ["pad -3,1", "catch -4,2"]


# Case c5's layout: LEVEL's pad, drop piece and CATCH, with the goal one cell from the CATCH.
PATCH = TrailLayout(
    (("pad -6,4", (-6, 4)),), ((-4, 1),), (), (((-6, 4), 7),),
    (("catch -4,2", (-4, 2)),), (((-4, 2), 6),),
)


def _patch_frames(*on_top: tuple[float, float]) -> tuple[bytes, bytes]:
    """The pad's trail from beside the pad through the points `on_top`, and a small changed
    patch (a lever, a marble that moved) from the CATCH's cell into the circle of the goal
    one cell away, which the reader takes for the CATCH's trail."""
    pad, catch, goal = screen_point((-6, 4), 7), screen_point((-4, 2)), screen_point((-4, 1))
    before = Image.new("RGB", FRAME, (40, 140, 190))
    last = before.copy()
    draw = ImageDraw.Draw(last)
    draw.line([(pad[0] - 30, pad[1] + 5), *on_top], fill=PINK, width=5)
    span = math.dist(goal, catch)
    ux, uy = (goal[0] - catch[0]) / span, (goal[1] - catch[1]) / span
    draw.line(
        [(catch[0] + 25 * ux, catch[1] + 25 * uy), (catch[0] + 60 * ux, catch[1] + 60 * uy)],
        fill=PINK, width=5,
    )
    return png(before), png(last)


@pytest.mark.parametrize("back", [103, 56, 35])
def test_a_marble_stopped_on_the_level_is_a_miss_though_a_patch_at_the_catch_reaches_a_goal(
    back: int,
) -> None:
    """Case c5. The marble never drops: its trail stops on the way to the drop piece,
    `back` px short of the piece's point, halfway there at 103. A small changed patch at
    the CATCH reaches a goal. In each picture the pad's trail is judged where it stops.
    At 103 px s59-t68's limit on the trail's end did that. At 56 and 35 px s59-t68 read
    finished: the trail ended within one cell step of the column and was handed on.
    s59-t78: a trail that never comes within `INTO_DROP_PX` of the column did not go
    into the piece."""
    pad, drop = screen_point((-6, 4), 7), screen_point((-4, 2), 6)
    span = math.dist(pad, drop)
    stop = (drop[0] + back * (pad[0] - drop[0]) / span, drop[1] + back * (pad[1] - drop[1]) / span)
    reading = judge_trail(*_patch_frames(stop), PATCH)
    assert (reading.finished, reading.reason) == (False, "1 of 2 trails end outside a goal")
    [patch] = [e for e in reading.ends if e.pad == "catch -4,2"]
    assert patch.in_goal, "guards the fixture: the patch is read as a CATCH trail in the goal"
    [own] = [e for e in reading.ends if e.pad == "pad -6,4"]
    assert abs(trail_mod._segment_px(own.end, *drop_column((-4, 2), 6)) - back) < 4


def test_a_marble_that_bounced_back_beside_the_drop_piece_is_a_miss_though_a_patch_reaches_a_goal(
) -> None:
    """The mutation reviewer's H2. Case c5's patch, with the pad's trail stopping 37 px
    from the column on the pad's side, where a marble that bounces back off the drop
    piece stops (32.6 px on a saved run). s59-t68 read finished: the trail ended within
    one cell step of the column and was handed on. It never comes within `INTO_DROP_PX`
    of the column, so it did not go into the piece and is judged where it stops: a miss.
    The saved runs hold the first half of this picture and not the second: five marbles
    bounced back, coming no nearer the column than 30.9 px, and none of them has a patch
    at its CATCH."""
    pad = screen_point((-6, 4), 7)
    base, top = drop_column((-4, 2), 6)
    ux, uy = _across(base, top, pad)
    out = 0.6 * math.dist(base, top)
    stop = (base[0] - out * ux, base[1] - out * uy)
    reading = judge_trail(*_patch_frames(stop), PATCH)
    assert (reading.finished, reading.reason) == (False, "1 of 2 trails end outside a goal")
    [own] = [e for e in reading.ends if e.pad == "pad -6,4"]
    assert math.dist(own.end, stop) < 5 and 33 < own.column_px < 40


def test_open_hole_a_marble_that_reaches_the_drop_piece_and_stops_beside_it_reads_finished(
) -> None:
    """NOT a wanted behaviour: an open hole, pinned so that it stays in view (what is left
    of case c5). The marble runs through the drop piece's point, does not go down, and
    stops 40 px beside the column. A small changed patch at the CATCH reaches a goal. The
    pad's trail came within `INTO_DROP_PX` of the column and ends within `ON_DROP_PX` of
    it, so the reader takes it for the stretch on top of a marble that dropped, hands it
    on, and reads the run finished by the patch.

    Which reader opened it: s59-t63's, with its second rule. The reader on main judges
    this trail where it ends, outside the column's 31.2 px band, and reads a miss
    (measured in s59-t78). No saved run has this shape: the nearest is `VPV5546NC4`, a
    miss that ran through its drop piece and ended 56.0 px out, with no trail at its
    CATCH. A reader that reads this a miss fails here, and that is the cue to pin the new
    reading."""
    pad = screen_point((-6, 4), 7)
    base, top = drop_column((-4, 2), 6)
    ux, uy = _across(base, top, pad)
    stop = (base[0] + 40 * ux, base[1] + 40 * uy)
    reading = judge_trail(*_patch_frames(base, stop), PATCH)
    assert (reading.finished, reading.reason) == (True, "1 of 1 trails end in a goal")
    [own] = [e for e in reading.ends if e.pad == "pad -6,4"]
    assert math.dist(own.end, stop) < 5 and not own.in_goal
    assert own.column_px < 5
    off = trail_mod._segment_px(own.end, base, top)
    assert HANDOFF_PX + 3 < off < trail_mod.ON_DROP_PX - 3


# C4ATDCL6V2's pad, CATCH and drop piece: the pad's raised top is drawn 24 px from the
# CATCH's point, so a trail that leaves the pad starts inside the CATCH's cell on screen
# (24 of the 114 level courses with a saved run and a readable layout, s59-t78).
_OVER_PAD, _OVER_CATCH, _OVER_HEIGHT = (-3, 3), (-3, 4), 7


def _pad_over_its_catch(goal: tuple[int, int], *, basin: bool) -> TrailLayout:
    return TrailLayout(
        (("pad -3,3", _OVER_PAD),), (goal,), (), ((_OVER_PAD, _OVER_HEIGHT),),
        (("catch -3,4", _OVER_CATCH),), ((_OVER_CATCH, _OVER_HEIGHT),), (goal,) if basin else (),
    )


@pytest.mark.parametrize(("ground", "from_column"), [
    (None, 219),
    (((39, -23), (50, -29)), 59),
    (((38, 12), (45, -40)), 51),
    (((39, -23), (36, -40)), 42),
])
def test_where_the_pad_is_drawn_over_its_catch_the_trail_on_the_ground_is_still_judged(
    ground: tuple[tuple[int, int], tuple[int, int]] | None, from_column: int
) -> None:
    """Case c3. The pad is drawn over its CATCH, so the stretch on top starts in the
    CATCH's cell. It ends at the bowl's far rim, 40 px from the column, inside a basin's
    circle; the basin stands 84 px clear of the raised route, so it is not hidden. The
    marble then leaves the CATCH and stops in the open. Four stops: 170 px out, away
    from the goal; one step out to the side, 59 px from the column (the design
    reviewer's); stalled just out of the CATCH, 51 px from the column (the mutation
    reviewer's H1); and 42 px from the column. Each `ground` is the drawn trail's two
    ends as offsets from the CATCH's point, the first 40 to 45 px from it; None is the
    first picture.

    The stretch on top is the pad's (s59-t78): a pad drawn this near its CATCH starts
    its own trail in the CATCH's cell, so a start there does not say the trail left the
    CATCH. Both trails are then pad trails and the one on the ground is judged. s59-t63
    called the stretch on top the CATCH's. s59-t68's limit then judged the trail on the
    ground only in the first picture: in the other three it ended within one cell step
    of the column, was handed on, and the run read finished by the stretch on top."""
    goal = (-3, 6)
    layout = _pad_over_its_catch(goal, basin=True)
    pad, catch = screen_point(_OVER_PAD, _OVER_HEIGHT), screen_point(_OVER_CATCH)
    base, top = drop_column(_OVER_CATCH, _OVER_HEIGHT)
    g = layout.goal_point(goal)
    vx, vy = top[0] - base[0], top[1] - base[1]
    t = max(0.0, min(1.0, ((g[0] - base[0]) * vx + (g[1] - base[1]) * vy) / (vx * vx + vy * vy)))
    foot = (base[0] + t * vx, base[1] + t * vy)
    k = 40 / math.dist(foot, g)
    rim = (foot[0] + k * (g[0] - foot[0]), foot[1] + k * (g[1] - foot[1]))
    start = (pad[0] + 6, pad[1] - 14)
    if ground is None:
        ux, uy = (catch[0] - g[0]) / math.dist(catch, g), (catch[1] - g[1]) / math.dist(catch, g)
        out = (catch[0] + 45 * ux, catch[1] + 45 * uy)
        stop = (catch[0] + 170 * ux, catch[1] + 170 * uy)
    else:
        out = (catch[0] + ground[0][0], catch[1] + ground[0][1])
        stop = (catch[0] + ground[1][0], catch[1] + ground[1][1])
    assert math.dist(start, catch) < HANDOFF_PX - 3 and math.dist(rim, g) < IN_GOAL_PX - 3
    assert trail_mod._segment_px(rim, base, top) > HANDOFF_PX + 3
    assert math.dist(out, catch) > HANDOFF_PX + 3 and math.dist(stop, g) > IN_GOAL_PX + 3
    assert abs(trail_mod._segment_px(stop, base, top) - from_column) < 2
    before = Image.new("RGB", FRAME, (40, 140, 190))
    last = before.copy()
    draw = ImageDraw.Draw(last)
    draw.line([start, foot, rim], fill=PINK, width=5)
    draw.line([out, stop], fill=PINK, width=5)
    reading = judge_trail(png(before), png(last), layout)
    assert (reading.finished, reading.reason) == (False, "1 of 2 trails end outside a goal")
    assert sorted(e.pad for e in reading.ends if e.end is not None) == ["pad -3,3", "pad -3,3"]
    [missed] = [e for e in reading.ends if e.end is not None and not e.in_goal]
    assert math.dist(missed.end, stop) < 5


def test_a_pad_drawn_over_its_catch_keeps_its_stretch_on_top_and_the_marbles_stop_is_judged(
) -> None:
    """The pad is drawn over its CATCH. The stretch on top starts in the CATCH's cell and
    ends in the column, and the marble then stops 41 px from the column, just out of the
    CATCH. Both trails are the pad's (s59-t78; s59-t63 called the first the CATCH's). That
    name is the right one: the stretch on top is the marble's way from the pad to the
    drop piece, it starts 15 px from the pad's point, and the reader before s59-t63 named
    it so. The stretch is handed on by where it ends, in the column's band, as before.
    The other trail is judged where it stops: a miss, not "no trail leaves its CATCH"."""
    layout = _pad_over_its_catch((-2, 5), basin=False)
    pad, catch = screen_point(_OVER_PAD, _OVER_HEIGHT), screen_point(_OVER_CATCH)
    base, top = drop_column(_OVER_CATCH, _OVER_HEIGHT)
    start, stop = (catch[0] + 38, catch[1] + 12), (base[0] + 40, base[1] + 8)
    assert math.dist(start, catch) > HANDOFF_PX + 3 and math.dist(start, pad) < NEAR_PX
    assert math.dist((pad[0] + 6, pad[1] - 14), pad) < 16
    assert HANDOFF_PX + 3 < trail_mod._segment_px(stop, base, top) < trail_mod.ON_DROP_PX - 3
    before = Image.new("RGB", FRAME, (40, 140, 190))
    last = before.copy()
    draw = ImageDraw.Draw(last)
    draw.line([(pad[0] + 6, pad[1] - 14), base], fill=PINK, width=5)
    draw.line([start, stop], fill=PINK, width=5)
    reading = judge_trail(png(before), png(last), layout)
    assert (reading.finished, reading.reason) == (False, "1 of 1 trails end outside a goal")
    assert [(e.pad, e.end is None) for e in reading.ends] == [
        ("pad -3,3", False), ("pad -3,3", False), ("catch -3,4", True),
    ]
    on_top, stopped = sorted(
        (e for e in reading.ends if e.end is not None), key=lambda e: math.dist(e.end, stop)
    )[::-1]
    assert trail_mod._segment_px(on_top.end, base, top) < HANDOFF_PX
    assert math.dist(stopped.end, stop) < 5 and not stopped.in_goal


def test_a_catch_trail_that_ends_in_the_column_does_not_hand_the_pads_trail_on() -> None:
    """The second rule needs a CATCH trail that is judged. Here the pad stands clear of
    its CATCH, 216 px away. The only trail at the CATCH runs from its cell up to the drop
    piece's point, so it is the CATCH's, it is handed on by where it ends, in the
    column's band, and no CATCH trail is judged. The pad's one trail runs through the
    column high up and stops 37 px beside it: near enough to the column, and ending near
    enough, for the second rule. It is still judged: a miss, not "no trail leaves its
    CATCH". (Until s59-t78 this was drawn with the pad over its CATCH, where s59-t63
    called the stretch on top the CATCH's; that picture is the test above.)"""
    pad, catch = screen_point((-6, 4), 7), screen_point((-4, 2))
    base, top = drop_column((-4, 2), 6)
    span = math.dist(base, top)
    ux, uy = _across(base, top, pad)
    high = (base[0] + 0.8 * (top[0] - base[0]), base[1] + 0.8 * (top[1] - base[1]))
    stop = (high[0] + 0.6 * span * ux, high[1] + 0.6 * span * uy)
    assert math.dist(pad, catch) > NEAR_PX
    assert HANDOFF_PX + 3 < trail_mod._segment_px(stop, base, top) < trail_mod.ON_DROP_PX - 3
    assert trail_mod._segment_px(base, (pad[0] - 30, pad[1] + 5), high) > GAP_PX + 12
    assert math.dist(stop, base) > GAP_PX + 12
    before = Image.new("RGB", FRAME, (40, 140, 190))
    last = before.copy()
    draw = ImageDraw.Draw(last)
    draw.line([(pad[0] - 30, pad[1] + 5), high, stop], fill=PINK, width=5)
    draw.line([(catch[0] + 6, catch[1] + 6), base], fill=PINK, width=5)
    reading = judge_trail(png(before), png(last), LEVEL)
    assert (reading.finished, reading.reason) == (False, "1 of 1 trails end outside a goal")
    [own, at_catch] = reading.ends
    assert own.pad == "pad -6,4" and math.dist(own.end, stop) < 5
    assert own.column_px < 5
    assert at_catch.pad == "catch -4,2"
    assert trail_mod._segment_px(at_catch.end, base, top) < HANDOFF_PX


# JQAOFUC5K8's launch pad, CATCH, drop piece and basin (deliver 20261218-142035, c1): a
# course the search built and deliver played. The pad's raised top is drawn 24.4 px from
# the CATCH's point.
CASE_A = TrailLayout(
    (("pad 4,-3", (4, -3)),), ((5, -1),), (), (((4, -3), 7),),
    (("catch 4,-2", (4, -2)),), (((4, -2), 7),), ((5, -1),),
)
# The reviewer's case A in screen pixels: the stretch on top, from the pad's top round
# the bowl to its upper-left rim, and the trail on the ground, the marble stopping one
# step out of the CATCH.
_A_TOP = [(905, 480), (922, 440), (900, 420), (872, 418)]
_A_GROUND = [(881, 489), (862, 480)]
_A_RUN = Path("screenshots/deliver/20261218-142035")


def _case_a(before: Image.Image) -> tuple[bytes, bytes]:
    last = before.copy()
    draw = ImageDraw.Draw(last)
    draw.line(_A_TOP, fill=PINK, width=5)
    draw.line(_A_GROUND, fill=PINK, width=5)
    return png(before), png(last)


def test_case_a_a_marble_stopped_one_step_out_of_the_catch_under_its_pad_is_a_miss() -> None:
    """Case A, drawn on a blank frame with a played course's layout, so it needs no saved
    frames. The pad is drawn over its CATCH. The stretch on top starts in the CATCH's
    cell and ends at the bowl's rim, inside the basin's circle and outside the column's
    band. The marble then stops on the ground one step out of the CATCH, short of the
    basin, 56 px from the column: within the one cell step that was s59-t68's limit.
    Under s59-t68's reader the stretch on top was the CATCH's, a finish in the goal, and
    the marble's own trail was the pad's one trail, handed on: finished. Both are pad
    trails (s59-t78), so the stop is judged."""
    pad, catch = screen_point((4, -3), 7), screen_point((4, -2))
    base, top = drop_column((4, -2), 7)
    goal = CASE_A.goal_point((5, -1))
    assert math.dist(pad, catch) < HANDOFF_PX
    assert math.dist(_A_TOP[0], catch) < HANDOFF_PX - 3
    assert math.dist(_A_TOP[-1], goal) < IN_GOAL_PX - 3
    assert trail_mod._segment_px(_A_TOP[-1], base, top) > HANDOFF_PX + 3
    assert math.dist(_A_GROUND[0], catch) > HANDOFF_PX + 3
    stop_off = trail_mod._segment_px(_A_GROUND[-1], base, top)
    assert HANDOFF_PX + 3 < stop_off < trail_mod.STRETCH_PX - 3
    assert math.dist(_A_GROUND[-1], goal) > IN_GOAL_PX + 3
    reading = judge_trail(*_case_a(Image.new("RGB", FRAME, (40, 140, 190))), CASE_A)
    assert (reading.finished, reading.reason) == (False, "1 of 2 trails end outside a goal")
    assert sorted(e.pad for e in reading.ends if e.end is not None) == ["pad 4,-3", "pad 4,-3"]
    [missed] = [e for e in reading.ends if e.end is not None and not e.in_goal]
    assert math.dist(missed.end, _A_GROUND[-1]) < 5


def test_case_a_on_the_played_courses_own_bytes_and_frame_is_a_miss_and_rejected() -> None:
    """Case A again, on what was played: `JQAOFUC5K8`'s course bytes, held to their
    sha256, and its saved `before.png`, with the same two trails drawn on it. Nothing here
    was played: the trails are drawn. It shows what the drawn test cannot: the layout is
    the parser's, the frame has the real pieces in it, and the reading goes through
    `read_run` and `label_run`. The rules call the course VALID, so under s59-t68's
    reader the label was verified. Skips where the frames are not on this machine."""
    if not (_A_RUN / "JQAOFUC5K8" / "before.png").exists():
        pytest.skip("no deliver 20261218-142035 run on this machine")
    data = (_A_RUN / "c1.course").read_bytes()
    assert hashlib.sha256(data).hexdigest().startswith("847c9bc98d7c2926")
    played = parse_course(data)
    assert trail_layout(played) == CASE_A
    before, last = _case_a(Image.open(_A_RUN / "JQAOFUC5K8" / "before.png").convert("RGB"))
    reading = read_run(before, [last], played)
    assert (reading.finished, reading.reason) == (False, "1 of 2 trails end outside a goal")
    rules = check_course(played)
    assert rules.status is TrackStatus.VALID
    label = label_run(reading, HIT, placement="active", rules=rules)
    assert label.label is FinishLabel.REJECTED and label.reason.startswith("seen to miss")


def test_two_trails_out_of_the_catch_are_both_judged() -> None:
    """One trail out of the CATCH ends in the goal and another ends in the open: a miss.
    Handing the pad's stretch on takes no CATCH trail out of the judging."""
    before, last = _level_frames(True, screen_point((-5, 2)))
    img = Image.open(io.BytesIO(last)).copy()
    cx, cy = screen_point((-4, 2))
    ImageDraw.Draw(img).line([(cx - 14, cy - 8), (cx - 90, cy - 20)], fill=PINK, width=5)
    reading = judge_trail(before, png(img), LEVEL)
    assert (reading.finished, reading.reason) == (False, "1 of 2 trails end outside a goal")
    assert sorted(e.in_goal for e in reading.ends if e.pad == "catch -4,2") == [False, True]


@pytest.mark.parametrize(("ground_from", "owners"), [
    ((-14, 23), ["catch -4,2", "pad -3,1"]),
    ((-20, 32), ["pad -3,1", "pad -3,1"]),
])
def test_the_catchs_cell_ends_half_a_cell_step_from_its_point(
    ground_from: tuple[int, int], owners: list[str]
) -> None:
    """The first rule's edge, 31.2 px (`HANDOFF_PX`). A trail on the ground that starts
    27 px from the CATCH is the CATCH's. One that starts 38 px from it, and within
    NEAR_PX of the pad, is still the pad's. This pins where the cell ends, so that a
    wider cell (45 px, or a whole cell step) fails here. It does not say the second
    reading is the wanted one: with no trail of its own the CATCH leaves the stretch on
    top to the s55-t70 rule, which reads it backwards."""
    catch, pad = screen_point((-4, 2)), screen_point((-3, 1), 7)
    out = math.hypot(*ground_from)
    assert (out < HANDOFF_PX - 3) if "catch -4,2" in owners else (HANDOFF_PX + 3 < out < 42)
    assert math.dist((catch[0] + ground_from[0], catch[1] + ground_from[1]), pad) < NEAR_PX
    reading = judge_trail(
        *_beside_frames(BESIDE.goal_point((-5, 4)), ground_from=ground_from), BESIDE
    )
    assert sorted(e.pad for e in reading.ends if e.end is not None) == owners
    in_goal = [e for e in reading.ends if e.end is not None and e.in_goal]
    assert len(in_goal) == 1 and math.dist(in_goal[0].end, BESIDE.goal_point((-5, 4))) < 8


@pytest.mark.parametrize(("pad_cell", "apart", "owner"), [
    ((-5, 2), 79, "pad -5,2"),
    ((-3, 1), 109, "catch -4,2"),
])
def test_a_start_in_the_catchs_cell_names_the_catch_only_where_no_pad_is_drawn_over_it(
    pad_cell: tuple[int, int], apart: int, owner: str
) -> None:
    """The first rule's cut on how near the pad stands, from both sides
    (`PAD_OVER_CATCH_PX`, 95 px; s59-t78). One trail starts 15 px from the CATCH's point
    and ends in the open. With the pad drawn 109 px from the CATCH (`AMZOSGFDGO`'s
    layout) the trail is the CATCH's. With the pad drawn 79 px from it, a pad 7 up on
    the next cell, the pad keeps it: a pad's own trail has started up to 63.8 px from
    the pad's point on the saved runs, so that near a CATCH it can start in the CATCH's
    cell, and the start does not say which piece the trail left."""
    layout = TrailLayout(
        ((f"pad {pad_cell[0]},{pad_cell[1]}", pad_cell),), ((-5, 4),), (), ((pad_cell, 7),),
        (("catch -4,2", (-4, 2)),), (((-4, 2), 7),), ((-5, 4),),
    )
    pad, catch = screen_point(pad_cell, 7), screen_point((-4, 2))
    assert abs(math.dist(pad, catch) - apart) < 1
    start, stop = (catch[0] + 3, catch[1] - 15), (catch[0], catch[1] + 170)
    assert math.dist(start, catch) < HANDOFF_PX - 3
    assert math.dist(start, pad) < NEAR_PX and math.dist(stop, pad) > math.dist(start, pad)
    before = Image.new("RGB", FRAME, (40, 140, 190))
    last = before.copy()
    ImageDraw.Draw(last).line([start, stop], fill=PINK, width=5)
    reading = judge_trail(png(before), png(last), layout)
    assert (reading.finished, reading.reason) == (False, "1 of 1 trails end outside a goal")
    [end] = [e for e in reading.ends if e.end is not None]
    assert end.pad == owner and math.dist(end.end, stop) < 5


def test_a_stretch_on_top_that_ends_in_the_catchs_cell_below_a_drop_is_still_the_pads() -> None:
    """`K2VFHAFPEO`'s picture, drawn. A DROP's trail runs down through the piece and ends
    below it: 17 px from the CATCH, inside its cell, and 36 px from the column, outside
    its band. It is the pad's all the same, because it starts at the pad: the first rule
    looks at a trail's start, not at its far end or at any pixel in the cell. The trail
    on the ground starts in the CATCH's cell and ends in the goal, so the pad's trail is
    handed on: it went through the piece's own point (`K2VFHAFPEO`'s comes within 3.7 px
    of the column) and ends within the second rule's limit."""
    catch = screen_point((-4, 2))
    base, top = drop_column((-4, 2), 7)
    below = (catch[0] - 10, catch[1] - 14)
    assert math.dist(below, catch) < HANDOFF_PX - 3
    assert HANDOFF_PX + 3 < trail_mod._segment_px(below, base, top) < trail_mod.ON_DROP_PX - 3
    reading = judge_trail(
        *_beside_frames(
            BESIDE.goal_point((-5, 4)), ground_from=(14, 10), top_to=(-10, -14),
            through_the_piece=True,
        ),
        BESIDE,
    )
    assert (reading.finished, reading.reason) == (True, "1 of 1 trails end in a goal")
    [pad, ground] = reading.ends
    assert pad.pad == "pad -3,1" and math.dist(pad.end, below) < 5
    assert pad.column_px is not None and pad.column_px < 5
    assert ground.pad == "catch -4,2" and ground.in_goal


def _two_marbles_drawn_as_one_trail(
    *, in_column: bool
) -> tuple[TrailReading, tuple[float, float]]:
    """The reading of one pad launching two marbles whose trails touch at the pad, and
    where marble 2 stopped. Marble 1 goes down the drop piece and finishes, its stretch on
    top ending in the column's band (`in_column`) or 37 px beside it. Marble 2 stops on
    the level, 250 px from the goal."""
    before, _ = _level_frames(False, None)
    last = Image.open(io.BytesIO(before)).copy()
    pad, goal = screen_point((-6, 4), 7), screen_point((-5, 2))
    base, top = drop_column((-4, 2), 6)
    catch = screen_point((-4, 2))
    start = (pad[0] - 30, pad[1] + 5)
    stopped = (start[0] + 100 * math.cos(math.radians(-50)),
               start[1] + 100 * math.sin(math.radians(-50)))
    assert math.dist(stopped, goal) > 200 and trail_mod._segment_px(stopped, base, top) > 200
    draw = ImageDraw.Draw(last)
    if in_column:
        draw.line([start, base], fill=PINK, width=5)
    else:
        span = math.dist(base, top)
        ux, uy = _across(base, top, pad)
        draw.line(
            [start, base, (base[0] + 0.6 * span * ux, base[1] + 0.6 * span * uy)],
            fill=PINK, width=5,
        )
    draw.line([(catch[0] + 6, catch[1] + 6), goal], fill=PINK, width=5)
    draw.line([start, stopped], fill=PINK, width=5)
    return judge_trail(before, png(last), LEVEL), stopped


def test_open_hole_older_than_s59_t63_two_marbles_as_one_trail_ending_in_the_column() -> None:
    """NOT a wanted behaviour: an open hole, pinned so that it stays in view (case c1c).
    One pad launches two marbles, and their trails touch at the pad, so the reader walks
    them as one trail. Marble 1's stretch ends in the column's band and is handed on.
    Marble 2 stops on the level. The reader takes marble 2's end for the trail's start
    and never judges it: the run reads finished.

    Which reader opened it: none of this lineage. The reader on main, before s59-t63,
    reads this picture finished too (measured in s59-t78). The reader does not count
    marbles. A reader that reads this a miss fails here, and that is the cue to pin the
    new reading.

    This test holds no rule in place. A mutation review of s59-t68 found it catches no
    wrong version by itself, and no wrong count of pad trails at all: the two marbles'
    trails touch and read as one pad trail whatever the count rule says. The count is
    held by the two tests of a second pad trail stopped beside the column."""
    reading, stopped = _two_marbles_drawn_as_one_trail(in_column=True)
    assert (reading.finished, reading.reason) == (True, "1 of 1 trails end in a goal")
    assert all(math.dist(e.end, stopped) > 100 for e in reading.ends if e.end is not None)


def test_open_hole_opened_by_s59_t63_two_marbles_as_one_trail_ending_beside_the_column(
) -> None:
    """NOT a wanted behaviour: an open hole, pinned so that it stays in view (case c1a).
    As the test above, with marble 1's stretch ending 37 px beside the column, outside
    its 31.2 px band and inside the second rule's limit (`ON_DROP_PX`).

    Which reader opened it: s59-t63's, with its second rule. The reader on main reads
    this picture missed, "1 of 2 trails end outside a goal": marble 1's stretch ends
    outside the band, so main judges it where it ends (measured in s59-t78). The second
    rule hands that trail on, and marble 2 is then never judged. So this branch widens
    the hole, from a stretch ending within 31.2 px of the column to one ending within
    `ON_DROP_PX` of it. A reader that reads this a miss fails here, and that is the cue
    to pin the new reading. Like the test above it holds no count of pad trails in
    place: the touching trails read as one."""
    reading, stopped = _two_marbles_drawn_as_one_trail(in_column=False)
    assert (reading.finished, reading.reason) == (True, "1 of 1 trails end in a goal")
    assert all(math.dist(e.end, stopped) > 100 for e in reading.ends if e.end is not None)
    [on_top] = [e for e in reading.ends if e.pad == "pad -6,4"]
    off = trail_mod._segment_px(on_top.end, *drop_column((-4, 2), 6))
    assert HANDOFF_PX + 3 < off < trail_mod.ON_DROP_PX - 3


DELIVER_3 = Path("screenshots/deliver/20261201-055747")


def test_s55_t53s_four_level_runs_read_finished_by_trail() -> None:
    """s55-t53, live: all four finished by burst (30, 33, 34, 21). The two SPIRAL
    courses (c2, c4) read not finished before s55-t60: the pad's trail ended in the
    spiral's bowl, 35-37 px up the screen from its point, outside HANDOFF_PX."""
    if not (DELIVER_3 / "deliver.json").exists():
        pytest.skip("no s55-t53 run on this machine")
    got = {}
    for row in json.loads((DELIVER_3 / "deliver.json").read_text())["rows"]:
        folder = DELIVER_3 / row["code"]
        n = json.loads((folder / "frames.json").read_text())["frames"]
        reading = judge_trail(
            (folder / "before.png").read_bytes(),
            (folder / f"after_{n - 1:02d}.png").read_bytes(),
            trail_layout(parse_course((DELIVER_3 / row["file"]).read_bytes())),
        )
        got[row["code"]] = reading.finished
    assert got == {
        "P5X6ED4FYH": True, "WRHWR4OWJN": True, "NKTHN5GQFC": True, "5G54M37F4X": True,
    }


DELIVER_4 = Path("screenshots/deliver/20261201-062425")


def test_s55_t64s_spiral_runs_beside_their_catch_read_finished_by_trail() -> None:
    """s55-t64, live: c1 and c3 finished by burst (8, 34) and read unread, "no trail
    leaves its CATCH". Each pad stands beside its CATCH, so the CATCH's trail joins
    the pad's into one whose ends are the spiral's column and the goal (s55-t70)."""
    if not (DELIVER_4 / "deliver.json").exists():
        pytest.skip("no s55-t64 run on this machine")
    got = {}
    for row in json.loads((DELIVER_4 / "deliver.json").read_text())["rows"]:
        folder = DELIVER_4 / row["code"]
        n = json.loads((folder / "frames.json").read_text())["frames"]
        reading = judge_trail(
            (folder / "before.png").read_bytes(),
            (folder / f"after_{n - 1:02d}.png").read_bytes(),
            trail_layout(parse_course((DELIVER_4 / row["file"]).read_bytes())),
        )
        got[row["code"]] = reading.finished
    assert got == {
        "AE9JFGXT6M": True, "PNBK2BRUTI": True, "FJ3Q3YSONC": True, "YS9PXAGVNZ": True,
    }


DELIVER = Path("screenshots/deliver")
# Deliver candidates the night rejected as "seen to miss: 1 of 2 trails end outside a
# goal", each a one-pad level course in the orientation the search builds. Code: its
# round and course file, the file's sha256 (first 16), where the pad's stretch on top of
# the level ends, and the end of the CATCH's trail with its distance from the goal in px.
REJECTED_BY_THE_STRETCH_ON_TOP = {
    "T4345FD3PA": ("20261218-125727", "c4", "9104f4f155db9887", (1204, 603), (1113, 741), 15.0),
    "K2VFHAFPEO": ("20261220-034421", "c3", "ade8eb7581ad44f6", (953, 642), (1065, 563), 23.5),
    "3OF3VHZCM5": ("20261220-053000", "c1", "1f01ce2ea9709942", (939, 544), (767, 572), 17.9),
    "MH33G5AEOQ": ("20261220-053000", "c2", "57d24c1f4f34e875", (1029, 680), (1242, 650), 11.1),
}


def _deliver_run(stamp: str, name: str, sha: str, code: str) -> TrailReading:
    """The reader's reading of one saved deliver run, held to its course file's sha256;
    skips where the frames are not on this machine."""
    run = DELIVER / stamp / code
    if not (run / "frames.json").exists():
        pytest.skip(f"no deliver {stamp} run on this machine")
    data = (DELIVER / stamp / f"{name}.course").read_bytes()
    assert hashlib.sha256(data).hexdigest().startswith(sha)
    n = json.loads((run / "frames.json").read_text())["frames"]
    after = [(run / f"after_{i:02d}.png").read_bytes() for i in range(n)]
    return read_run((run / "before.png").read_bytes(), after, parse_course(data))


@pytest.mark.parametrize("code", sorted(REJECTED_BY_THE_STRETCH_ON_TOP))
def test_a_course_deliver_rejected_reads_finished_by_the_catchs_trail(code: str) -> None:
    """A characterization test (s59-t63): it pins what the reader says about a saved run.
    In each the marble rests in its goal (crops, `s59-hidden-goal-twins.md`, *The reader
    fix*), and before s59-t63 the stretch on top of the level was judged as a second
    trail. The pad's trail ends 31.5 to 36.8 px from the drop piece's column, outside
    its 31.2 px band, so all four need the second rule; all but `3OF3VHZCM5` need the
    first too, their trail on the ground starting 20 to 25 px from the CATCH and within
    NEAR_PX of the pad. Their stored label is the old reader's own reading; whether that
    makes them known misses is Colby's call."""
    stamp, name, sha, on_top, in_goal, from_goal = REJECTED_BY_THE_STRETCH_ON_TOP[code]
    reading = _deliver_run(stamp, name, sha, code)
    assert (reading.finished, reading.reason) == (True, "1 of 1 trails end in a goal")
    [pad, catch] = reading.ends
    assert pad.pad.startswith("pad ") and not pad.in_goal
    assert pad.end == pytest.approx(on_top, abs=3)
    assert catch.pad.startswith("catch ") and catch.end == pytest.approx(in_goal, abs=3)
    assert catch.distance_px == pytest.approx(from_goal, abs=3)


def test_a_cannon_at_a_levels_edge_still_reads_a_miss_by_its_first_marbles_trail() -> None:
    """A characterization test (s59-t63): it pins what the reader says today about one
    saved run, right or wrong. Here it looks wrong, by another cause than the stretch on
    top of the level, and s59-t63's rules do not touch it. `UYKOZ983K9` has a CANNON
    where the level's plate ends. The pad's marble stops in the cannon and the cannon's
    own marble goes on: it is at the goal rail's closed end in frame 00. The first
    marble's trail is drawn faint under the plate and ends 39 px short of where the
    second starts, against a 12 px joining gap, so the reader judges it as a trail that
    ends outside every goal. A reader that reads this run finished fails here, and that
    is the cue to pin the new reading."""
    reading = _deliver_run("20261220-053000", "c8", "666becc7390285bc", "UYKOZ983K9")
    assert (reading.finished, reading.reason) == (False, "1 of 2 trails end outside a goal")
    ends = sorted((e for e in reading.ends if e.end is not None), key=lambda e: e.in_goal)
    assert [e.pad for e in ends] == ["pad -1,0", "pad -1,0"]
    assert [e.in_goal for e in ends] == [False, True]
    assert ends[0].end == pytest.approx((1316, 475), abs=3)
    assert ends[1].end == pytest.approx((1195, 430), abs=3)


# --- three labels and earlier frames (s57-t21) ------------------------------------

VALID = TrackVerdict(TrackStatus.VALID, "every route ends in a goal")
INVALID = TrackVerdict(TrackStatus.INVALID, "dead end")
HIT = FinishReading(FinishStatus.FINISHED, 900, 10, "sparkle burst", 30)
MISS = FinishReading(FinishStatus.NOT_FINISHED, 9, 10, "no burst", 0)
NOT_RUN = FinishReading(FinishStatus.UNJUDGED, 0, 10, "the stop square never showed", 0,
                        started=False)
NOT_ENDED = FinishReading(FinishStatus.UNJUDGED, 0, 10, "the run had not ended", 0)
UNREAD = TrailReading(None, "1 of 1 trails reach a goal rail against its catching direction")


def test_a_trail_seen_in_the_goal_is_verified() -> None:
    got = label_run(TrailReading(True, "1 of 1 trails end in a goal"), MISS,
                    placement="active", rules=VALID)
    assert got.label is FinishLabel.VERIFIED
    assert got.burst == "burst says not_finished"


def test_a_trail_seen_to_miss_is_rejected_whatever_the_rules_and_burst() -> None:
    got = label_run(TrailReading(False, "1 of 1 trails end outside a goal"), HIT,
                    placement="active", rules=VALID)
    assert got.label is FinishLabel.REJECTED and got.reason.startswith("seen to miss")


def test_cannot_tell_on_a_valid_course_with_an_active_button_is_unverified_valid() -> None:
    got = label_run(UNREAD, MISS, placement="active", rules=VALID)
    assert got.label is FinishLabel.UNVERIFIED_VALID


def test_a_burst_saying_finished_does_not_verify_an_unverified_course() -> None:
    got = label_run(UNREAD, HIT, placement="active", rules=VALID)
    assert got.label is FinishLabel.UNVERIFIED_VALID
    assert got.burst == "burst says finished"
    assert got.line().endswith("; burst says finished)")


@pytest.mark.parametrize(
    ("reading", "burst", "placement", "rules", "why"),
    [
        (UNREAD, MISS, "inactive", VALID, "play button inactive"),
        (TrailReading(True, "ok"), MISS, "inactive", VALID, "play button inactive"),
        (UNREAD, NOT_ENDED, "active", VALID, "run not judged"),
        (UNREAD, NOT_RUN, "inactive", VALID, "play button inactive"),
        (UNREAD, MISS, "active", INVALID, "rules say invalid"),
        (UNREAD, MISS, "active", None, "no track rules"),
        (UNREAD, MISS, None, VALID, "play button not read"),
        (None, HIT, "active", None, "no track rules"),
    ],
)
def test_everything_else_is_rejected(reading, burst, placement, rules, why) -> None:
    got = label_run(reading, burst, placement=placement, rules=rules)
    assert got.label is FinishLabel.REJECTED
    assert why in got.reason


def test_a_course_that_never_played_has_its_own_label_and_is_never_handed_out() -> None:
    """s59-t26: `deliver.judge` gives it to a run with no load or no frame after play."""
    assert FinishLabel.NOT_PLAYED.value == "not played"
    assert FinishLabel.NOT_PLAYED not in trail_mod.HANDED_OUT


@pytest.mark.parametrize("placement", ["active", None])
@pytest.mark.parametrize("rules", [VALID, INVALID, None])
def test_a_run_whose_play_never_started_is_not_played(placement, rules) -> None:
    """s59-t34: loaded, the button not pale, and the stop square in no frame: the run
    never happened, so nothing was seen to fail, whatever the rules say."""
    got = label_run(UNREAD, NOT_RUN, placement=placement, rules=rules)
    assert got.label is FinishLabel.NOT_PLAYED
    assert got.reason == "play never started: the stop square never showed"


@pytest.mark.parametrize("code", ["UZZS7P4JUP", "G8N55XYU7J"])
def test_a_pale_button_whose_stop_square_never_showed_stays_rejected(code: str) -> None:
    """s59-t34: the day night's step-down boards. The app refuses the layout, so play
    never starts; the pale button says why, and it decides before not played."""
    folder = DEFAULT_SCREENSHOT_DIR / "finish_frames" / code
    if not (folder / "frames.json").exists():
        pytest.skip(f"no saved run of {code} on this machine")
    meta = json.loads((folder / "frames.json").read_text())
    before = (folder / "before.png").read_bytes()
    shots = [(folder / f"after_{i:02d}.png").read_bytes() for i in range(meta["frames"])]
    burst = judge_finish(before, shots)
    assert burst.started is False
    got = label_run(None, burst, placement=placement_of(meta), rules=None)
    assert (got.label, got.reason) == (FinishLabel.REJECTED, "play button inactive")


def test_earlier_frames_verify_only_a_course_the_rules_call_valid() -> None:
    seen = TrailReading(True, "earlier frames: ...", frame=3)
    assert label_run(seen, MISS, placement="active", rules=VALID).label is FinishLabel.VERIFIED
    assert label_run(seen, MISS, placement="active", rules=INVALID).label is FinishLabel.REJECTED


@pytest.mark.parametrize("placement", ["active", None])
@pytest.mark.parametrize(
    ("rules", "why"),
    [
        (INVALID, "rules say invalid"),
        (TrackVerdict(TrackStatus.UNMEASURED, "no rule for this step"), "rules say unmeasured"),
        (None, "no track rules"),
    ],
)
def test_a_last_frame_finish_verifies_only_a_course_the_rules_call_valid(
    rules, why, placement
) -> None:
    """Colby's s59 call 14 (s59-t53): the camera and the rules must agree, in plain view
    as under a level (s59-t30). Before, a last-frame finish verified with no rules asked.
    A button that was not read (`placement=None`) changes neither answer (s59-t61)."""
    seen = TrailReading(True, "1 of 1 trails end in a goal")
    assert seen.frame is None
    assert label_run(seen, HIT, placement=placement, rules=VALID).label is FinishLabel.VERIFIED
    got = label_run(seen, HIT, placement=placement, rules=rules)
    assert got.label is FinishLabel.REJECTED
    assert why in got.reason and "1 of 1 trails end in a goal" in got.reason


# One pad, one goal; the synthetic trail is drawn in explicit screen pixels near it.
ONE = TrailLayout((("A", (-3, 2)),), ((-2, 3),))
GOAL = screen_point((-2, 3))


Leg = tuple[tuple[float, float], tuple[float, float], int]


def growing(*legs: Leg) -> tuple[bytes, list[bytes]]:
    """A blank board and the frames after play: each leg (from, to, frames) draws the
    trail from `from` to `to` over that many frames, one piece per frame, and the last
    frame holds the whole trail."""
    board = Image.new("RGB", FRAME, (40, 140, 190))
    cur = board.copy()
    shots = []
    for a, b, n in legs:
        for k in range(1, n + 1):
            p = (a[0] + (b[0] - a[0]) * (k - 1) / n, a[1] + (b[1] - a[1]) * (k - 1) / n)
            q = (a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n)
            ImageDraw.Draw(cur).line([p, q], fill=(230, 40, 140), width=5)
            shots.append(png(cur))
    shots.append(shots[-1])  # the run ended: nothing new in the last capture
    return png(board), shots


FAR = (GOAL[0] + 200, GOAL[1])


def test_a_trail_that_comes_into_the_goal_and_stops_there_is_finished() -> None:
    before, shots = growing((FAR, GOAL, 5))
    got = earlier_frames(before, shots, ONE)
    assert got is not None and got.finished is True and got.frame == 4


def test_a_marble_that_reaches_the_goal_and_rolls_back_out_is_not_finished() -> None:
    """s57-t20's drop_side2_rail: the trail head is in the goal at frame 1, and the
    trail then grows out of it again."""
    out = (GOAL[0], GOAL[1] + 2 * IN_GOAL_PX)
    before, shots = growing((FAR, GOAL, 3), (GOAL, out, 3))
    assert any(  # the head was in the goal, as s57-t20 counted it
        math.dist(q, GOAL) <= IN_GOAL_PX for q in trail_mod.growth(before, shots)[2]
    )
    assert earlier_frames(before, shots, ONE) is None


def test_a_trail_that_never_came_from_outside_the_goal_says_nothing() -> None:
    """Everything grew inside the circle, as on a height board whose pad sits by its
    goal: where the marble went cannot be told from where the trail grew."""
    near = (GOAL[0] + 30, GOAL[1])
    before, shots = growing((near, GOAL, 4))
    assert earlier_frames(before, shots, ONE) is None


def test_a_trail_that_stops_outside_the_goal_is_no_verdict_not_a_miss() -> None:
    before, shots = growing((FAR, (GOAL[0] + 100, GOAL[1]), 4))
    assert earlier_frames(before, shots, ONE) is None


def test_earlier_frames_are_not_read_with_two_pads() -> None:
    before, shots = growing((FAR, GOAL, 5))
    two = TrailLayout((("A", (-3, 2)), ("B", (2, -4))), ((-2, 3),))
    assert earlier_frames(before, shots, two) is None


# s58's hidden-goal layout: a drop piece 7 up over a CATCH at (-3,4), the goal at (-3,5)
# on the ground beside it. The goal's circle holds the drop piece's column.
DROPPED = TrailLayout(
    (("pad -1,4", (-1, 4)),), ((-3, 5),),
    relays=(("catch -3,4", (-3, 4)),), drops=(((-3, 4), 7),),
)
DROP_GOAL = screen_point((-3, 5))
DROP_FAR = (DROP_GOAL[0] + 200, DROP_GOAL[1])


def test_the_goals_own_point_lies_in_the_drop_pieces_column() -> None:
    """Guards the fixture: on this layout the goal's circle and the column overlap."""
    ((a, b),) = [drop_column(c, h) for c, h in DROPPED.drops]
    assert trail_mod._segment_px(DROP_GOAL, a, b) < HANDOFF_PX


def test_growth_in_a_drop_pieces_column_is_never_the_marble_arriving() -> None:
    """s58-t30: the marble circling a funnel grows the trail inside the goal's circle,
    in the drop piece's column, before it reaches the goal. Where a trail ending there
    is handed on (`judge_trail`), its growth there is not arrival either."""
    rest = (DROP_GOAL[0] - 16, DROP_GOAL[1] - 16)  # where the marble rested on s58's runs
    before, shots = growing((DROP_FAR, (DROP_GOAL[0] + 40, DROP_GOAL[1]), 4),
                            ((rest[0] + 7, rest[1] + 2), rest, 1))
    final = trail_mod.growth(before, shots)[4]
    assert final and all(math.dist(q, DROP_GOAL) <= IN_GOAL_PX for q in final)
    assert earlier_frames(before, shots, DROPPED) is None


def test_growth_in_the_goal_clear_of_the_drop_piece_still_finishes() -> None:
    before, shots = growing((DROP_FAR, (DROP_GOAL[0] + 42, DROP_GOAL[1] + 2), 4),
                            ((DROP_GOAL[0] + 36, DROP_GOAL[1] + 2),
                             (DROP_GOAL[0] + 26, DROP_GOAL[1] + 2), 1))
    got = earlier_frames(before, shots, DROPPED)
    assert got is not None and got.finished is True and got.frame == 4


def test_read_run_asks_earlier_frames_only_when_the_last_frame_cannot_tell(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    asked = []

    def earlier(*_a):
        asked.append(True)
        return TrailReading(True, "earlier frames: in", frame=0)

    monkeypatch.setattr(trail_mod, "earlier_frames", earlier)
    before, last = frames(((-6, 4), (-4, 2), 1.0))
    for last_frame, want in [(False, False), (True, True), (None, True)]:
        monkeypatch.setattr(trail_mod, "judge_trail",
                            lambda *_a, f=last_frame: TrailReading(f, "last frame"))
        asked.clear()
        got = read_run(before, [last], course(ROUTE))
        assert got.finished is want
        assert bool(asked) is (last_frame is None)  # a seen miss is never overruled


def test_a_course_with_no_readable_layout_is_no_verdict() -> None:
    lone = [(TileKind.STARTER, (-1, 1), 0), (TileKind.GOAL_RAIL, (-2, 1), 0)]
    before, last = frames()
    got = read_run(before, [last], course(lone, plates=((0, 0),)))
    assert got.finished is None and "standard square" in got.reason


def test_the_hidden_goal_height_boards_under_three_labels() -> None:
    """The 13 height boards whose goal is drawn under the level: the last frame read 8
    of the 10 finishes as misses and all 3 misses as finishes (s57-t21), so it cannot
    tell there. Read whole, no miss is handed out (the rules refuse the 3 flat rails,
    whose marble bounces back) and no finish is rejected by its last frame."""
    if not HEIGHT_CASES.exists():
        pytest.skip("no height boards on this machine")
    table: dict[tuple[bool, str], int] = {}
    for case in json.loads(HEIGHT_CASES.read_text()):
        if case["name"].startswith(("cannon", "catch")):
            continue  # the cannons have no goal to hide; a CATCH fed from beside is refused
        folder = _newest(FINISH_FRAMES / case["code"])
        meta = json.loads((folder / "frames.json").read_text())
        shots = [(folder / f"after_{i:02d}.png").read_bytes() for i in range(meta["frames"])]
        before = (folder / "before.png").read_bytes()
        parsed = parse_course((HEIGHT_CASES.parent / case["file"]).read_bytes())
        reading = read_run(before, shots, parsed)
        assert reading.finished is None and reading.goal_hidden, case["name"]
        got = label_run(reading, judge_finish(before, shots), placement="active",
                        rules=check_course(parsed))
        # Only an unverified-valid board is in the goal-hidden bucket (s59).
        assert got.goal_hidden is (got.label is FinishLabel.UNVERIFIED_VALID), case["name"]
        finished = not case["name"].endswith("_rail")
        table[(finished, got.label.value)] = table.get((finished, got.label.value), 0) + 1
    assert table.get((False, "verified"), 0) == table.get((False, "unverified valid"), 0) == 0
    assert table.get((False, "rejected")) == 3
    assert sum(v for (f, _), v in table.items() if f) == 10


def test_earlier_frames_never_overrule_a_goal_rail_reached_against_its_catch(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """#81: a marble stopped at a turned rail's foot grows its trail inside the goal's
    circle, so earlier frames would call it finished. Where the last frame saw the trail
    reach a goal in clear view, its 'cannot tell' stands."""
    monkeypatch.setattr(trail_mod, "earlier_frames",
                        lambda *_a: TrailReading(True, "earlier frames: in", frame=0))
    end = TrailEnd("pad -6,4", (1670, 512), (-4, 2), 8.4, 2000, 5)
    monkeypatch.setattr(trail_mod, "judge_trail", lambda *_a: TrailReading(
        None, "1 of 1 trails reach a goal rail against its catching direction", (end,)))
    before, last = frames(((-6, 4), (-4, 2), 1.0))
    assert read_run(before, [last], course(ROUTE)).finished is None


def test_the_turned_goal_runs_on_disk_stay_unread() -> None:
    """NEJM79WSO7 and W8IEN7MG92 (s54-t7), the two labelled misses the last frame leaves
    unread: read whole, they stay unread, and the rules reject both."""
    if not DATASET.exists():
        pytest.skip("no s54-t7 dataset on this machine")
    seen = set()
    for entry in json.loads(DATASET.read_text()):
        code = entry["code"]
        if code not in {"NEJM79WSO7", "W8IEN7MG92"} or not Path(entry["last"]).exists():
            continue
        seen.add(code)
        folder = Path(entry["last"]).parent
        n = int(Path(entry["last"]).stem.split("_")[1]) + 1
        shots = [(folder / f"after_{i:02d}.png").read_bytes() for i in range(n)]
        before = Path(entry["before"]).read_bytes()
        parsed = parse_course(Path(entry["course_path"]).read_bytes())
        reading = read_run(before, shots, parsed)
        assert reading.finished is None and reading.frame is None, code
        got = label_run(reading, judge_finish(before, shots), placement="active",
                        rules=check_course(parsed))
        assert got.label is FinishLabel.REJECTED, code
    assert seen == {"NEJM79WSO7", "W8IEN7MG92"}


# --- earlier frames on s58's hidden-goal finishes (s58-t45) ------------------------

DELIVER_S58 = Path("screenshots/deliver")
# Handed out verified on 2026-12-07 through earlier frames; all three finished by eye
# (s58-t23). (deliver folder, course file, sha256 of the course played).
HIDDEN_GOAL_FINISHES = {
    "MZUAK96LU6": ("20261207-224309", "c1.course",
                   "922d2e971dc2bf441c7e44efc6e43f1729e580bdab60efc5c7dddc7f68b0c847"),
    "TV7WBR7QUI": ("20261207-231939", "c5.course",
                   "608f7091c01e2381ac68bd19223490d89c51224f14ea2f0acb9321f4da525dbd"),
    "XM353ZDJNJ": ("20261207-231939", "c6.course",
                   "59ec34da46a695c0e127ac957037e8ed6e2e8e99a3ca990d2cd5f4063bfb7765"),
}


def _played(code: str) -> tuple[Course, bytes, list[bytes], dict]:
    stamp, name, sha = HIDDEN_GOAL_FINISHES[code]
    folder = DELIVER_S58 / stamp / code
    if not (folder / "frames.json").exists():
        pytest.skip(f"no saved run of {code} on this machine")
    data = (DELIVER_S58 / stamp / name).read_bytes()
    assert hashlib.sha256(data).hexdigest() == sha, code
    meta = json.loads((folder / "frames.json").read_text())
    shots = [(folder / f"after_{i:02d}.png").read_bytes() for i in range(meta["frames"])]
    return parse_course(data), (folder / "before.png").read_bytes(), shots, meta


def test_a_marble_still_in_the_funnel_is_not_read_as_arrived() -> None:
    """s58-t30's cut test: XM353ZDJNJ's run cut after frame 5, the marble gone down the
    funnel's hole and not yet at the goal, read verified before s58-t45."""
    parsed, before, shots, _ = _played("XM353ZDJNJ")
    layout, _ = trail_mod.layout_and_hidden(parsed)
    assert earlier_frames(before, shots[:6], layout) is None


@pytest.mark.parametrize("code", sorted(HIDDEN_GOAL_FINISHES))
def test_tonights_hidden_goal_finishes_are_unverified_valid(code: str) -> None:
    """Their marble rests inside the drop piece's column (s58-t45), so the reader cannot
    tell its arrival from the drop by where the trail grew: no verdict. The rules pass
    them, so they are still handed out, labelled unverified valid in the goal-hidden
    bucket (s59): their goal is drawn under the raised part of the route."""
    parsed, before, shots, meta = _played(code)
    layout, _ = trail_mod.layout_and_hidden(parsed)
    assert earlier_frames(before, shots, layout) is None  # s58-t45, asked or not
    reading = read_run(before, shots, parsed)
    assert reading.finished is None and reading.frame is None and reading.goal_hidden
    got = label_run(reading, judge_finish(before, shots), placement=meta["placement"],
                    rules=check_course(parsed))
    assert got.label is FinishLabel.UNVERIFIED_VALID and got.goal_hidden


# --- the goal-hidden bucket (Colby's calls 3 and 5, s59) ---------------------------

# E6YBPSFZ9B's route (s55-t69): pad and DROP on a level, CATCH below, a switch, and a
# goal rail on the ground that the level's plate is drawn over.
E6_ROUTE = Route(
    (
        (TileKind.STARTER, HexVector(y=-2, x=1), 0),
        (TileKind.DROP, HexVector(y=-2, x=2), 1),
        (TileKind.CATCH, HexVector(y=-2, x=2), 3),
        (TileKind.SWITCH_LEFT, HexVector(y=-1, x=2), 0),
        (TileKind.GOAL_RAIL, HexVector(y=0, x=1), 5),
    ),
    (),
    HexVector(y=-2, x=0),
)
E6 = course_of(E6_ROUTE, plate_offsets=STANDARD_SQUARE)


def _last_frame_reads(monkeypatch: pytest.MonkeyPatch, finished: bool | None) -> list[int]:
    """The last frame says `finished`; earlier frames would verify. Returns their calls."""
    asked: list[int] = []

    def earlier(*_a):
        asked.append(1)
        return TrailReading(True, "earlier frames: in", frame=1)

    monkeypatch.setattr(trail_mod, "earlier_frames", earlier)
    monkeypatch.setattr(trail_mod, "judge_trail",
                        lambda *_a: TrailReading(finished, "the last frame"))
    return asked


def test_the_level_plate_is_drawn_over_e6s_goal_and_over_no_flat_goal() -> None:
    assert trail_mod.layout_and_hidden(E6)[1] == ()  # not under the raised route
    assert goals_under_level(E6) == ((0, 1),)
    assert goals_under_level(course(ROUTE)) == ()


@pytest.mark.parametrize("finished", [True, False, None])
def test_under_a_level_every_reading_is_goal_hidden_and_asks_no_earlier_frames(
    monkeypatch: pytest.MonkeyPatch, finished: bool | None,
) -> None:
    """Option 3: a seen miss under a level's plate is "cannot tell". Earlier frames are
    not asked there, nor where the last frame says nothing: a hidden goal is the rules'
    alone (call 3), even where earlier frames would see the marble come in. Since
    s59-t30 a seen finish there is "cannot tell" too; until then this test pinned it
    as a finish, verified without asking the rules."""
    asked = _last_frame_reads(monkeypatch, finished)
    got = read_run(b"", [b""], E6)
    assert got.finished is None and got.goal_hidden
    assert got.reason.startswith("goal (0, 1) is drawn under a level, so the last frame")
    assert not asked


def _e6_frames(rail_rotation: int) -> tuple[bytes, bytes]:
    """A blank board, and the same board with a trail from beside E6's CATCH into its
    goal, its final stretch along the way a goal rail at `rail_rotation` catches."""
    before = Image.new("RGB", FRAME, (40, 140, 190))
    last = before.copy()
    catch, goal = screen_point((-2, 2)), screen_point((0, 1))
    o = screen_position(HexVector(0, 0))
    to = screen_position(HexVector(*HEX_DIRECTIONS[trail_mod.catching_direction(rail_rotation)]))
    step = (to[0] - o[0], to[1] - o[1])
    back = 1.5 * trail_mod.STRETCH_PX / math.hypot(*step)
    turn = (goal[0] - back * step[0], goal[1] - back * step[1])
    ImageDraw.Draw(last).line(
        [(catch[0] + 6, catch[1] + 6), turn, goal], fill=(230, 40, 140), width=5
    )
    return png(before), png(last)


@pytest.mark.parametrize(
    ("rail_rotation", "status", "label", "mark"),
    [
        (5, TrackStatus.VALID, FinishLabel.UNVERIFIED_VALID, True),  # E6's own rail
        (0, TrackStatus.INVALID, FinishLabel.REJECTED, False),  # turned: no way in
    ],
)
def test_a_seen_finish_under_a_level_is_left_to_the_rules(
    rail_rotation: int, status: TrackStatus, label: FinishLabel, mark: bool,
) -> None:
    """Morning item 6(b), s59-t30: the last frame sees the trail end in a goal under a
    level's plate, the way the rail catches. Until s59-t30 that was verified without
    asking the rules, even with the rail turned so the rules call the course a dead
    end. Now the rules alone decide: unverified valid in the goal-hidden bucket when
    they pass it, rejected when they do not."""
    route = Route((*E6_ROUTE.tiles[:-1], (TileKind.GOAL_RAIL, HexVector(y=0, x=1), rail_rotation)),
                  (), E6_ROUTE.level)
    parsed = course_of(route, plate_offsets=STANDARD_SQUARE)
    rules = check_course(parsed)
    assert rules.status is status, rules.reason
    before, last = _e6_frames(rail_rotation)
    assert judge_trail(before, last, trail_layout(parsed)).finished is True  # seen to finish
    reading = read_run(before, [last], parsed)
    assert reading.finished is None and reading.goal_hidden
    got = label_run(reading, HIT, placement="active", rules=rules)
    assert (got.label, got.goal_hidden) == (label, mark)


@pytest.mark.parametrize("finished", [True, False])
def test_a_seen_finish_or_miss_in_clear_view_stands(
    monkeypatch: pytest.MonkeyPatch, finished: bool,
) -> None:
    asked = _last_frame_reads(monkeypatch, finished)
    got = read_run(b"", [b""], course(ROUTE))
    assert got.finished is finished and not got.goal_hidden and not asked


@pytest.mark.parametrize("finished", [True, False, None])
def test_a_goal_under_the_raised_route_is_goal_hidden_whatever_any_frame_says(
    monkeypatch: pytest.MonkeyPatch, finished: bool | None,
) -> None:
    asked = _last_frame_reads(monkeypatch, finished)
    monkeypatch.setattr(trail_mod, "layout_and_hidden", lambda _c: (ONE, ((-2, 3),)))
    got = read_run(b"", [b""], course(ROUTE))
    assert got.finished is None and got.goal_hidden and not asked
    assert "drawn under the raised part of the route" in got.reason


HIDDEN = TrailReading(None, "goal (0, 1) is drawn under a level", goal_hidden=True)


@pytest.mark.parametrize(
    ("reading", "placement", "rules", "label", "mark"),
    [
        (HIDDEN, "active", VALID, FinishLabel.UNVERIFIED_VALID, True),
        (HIDDEN, "active", INVALID, FinishLabel.REJECTED, False),
        (HIDDEN, "inactive", VALID, FinishLabel.REJECTED, False),
        (UNREAD, "active", VALID, FinishLabel.UNVERIFIED_VALID, False),
        (TrailReading(True, "1 of 1 trails end in a goal"), "active", VALID,
         FinishLabel.VERIFIED, False),
    ],
)
def test_only_an_unverified_valid_course_with_its_goal_hidden_carries_the_mark(
    reading, placement, rules, label, mark,
) -> None:
    got = label_run(reading, MISS, placement=placement, rules=rules)
    assert (got.label, got.goal_hidden) == (label, mark)


E6_RUN = DEFAULT_SCREENSHOT_DIR / "deliver" / "20261201-065004"
E6_SHA256 = "bc2750ce3e1c1eda9a0e448bfa360552a37294a1756a86eefe785839d8357a00"


def test_e6ybpsfz9b_finished_reads_cannot_tell_and_goes_out_in_the_goal_hidden_bucket() -> None:
    """s58-t6's one run the rule changes: it finished, its trail fades under the level's
    frame, and the last frame read a miss, rejected before s59. Earlier frames alone see
    it come in at frame 1, but a hidden goal is the rules' alone: unverified valid."""
    folder = E6_RUN / "E6YBPSFZ9B"
    if not (folder / "frames.json").exists():
        pytest.skip("no saved run of E6YBPSFZ9B on this machine")
    data = (E6_RUN / "c3.course").read_bytes()
    assert hashlib.sha256(data).hexdigest() == E6_SHA256
    parsed = parse_course(data)
    meta = json.loads((folder / "frames.json").read_text())
    before = (folder / "before.png").read_bytes()
    shots = [(folder / f"after_{i:02d}.png").read_bytes() for i in range(meta["frames"])]
    assert judge_trail(before, shots[-1], trail_layout(parsed)).finished is False
    layout, _ = trail_mod.layout_and_hidden(parsed)
    seen = earlier_frames(before, shots, layout)
    assert seen is not None and seen.frame == 1
    reading = read_run(before, shots, parsed)
    assert reading.finished is None and reading.goal_hidden
    got = label_run(reading, judge_finish(before, shots), placement=placement_of(meta),
                    rules=check_course(parsed))
    assert got.label is FinishLabel.UNVERIFIED_VALID and got.goal_hidden


# deliver's planted level miss (branch s58-t20, Colby's call 2): a CATCH turned two
# sides away from its goal, uploaded as 9SJW2ZA42P.
LEVEL_MISS = Route(
    (
        (TileKind.STARTER, HexVector(y=-2, x=1), 0),
        (TileKind.DROP, HexVector(y=-1, x=0), 5),
        (TileKind.CATCH, HexVector(y=-1, x=0), 3),
        (TileKind.GOAL_RAIL, HexVector(y=-1, x=-1), 4),
    ),
    level=HexVector(y=-3, x=2),
)
LEVEL_MISS_SHA256 = "6c0a8da4275edfdac89f2e812b4a1b743c76b086fdfb413ecdaf3cdfb549ccf2"


def test_the_planted_level_miss_is_still_a_seen_miss_and_rejected() -> None:
    """Its goal is drawn clear of the level, so option 3 leaves its miss seen: the grader
    that plays it in every boot still sees it rejected."""
    parsed = course_of(LEVEL_MISS, plate_offsets=STANDARD_SQUARE,
                       title="traxgen-lm-drop_catch_turned")
    assert hashlib.sha256(serialize_course(parsed)).hexdigest() == LEVEL_MISS_SHA256
    assert goals_under_level(parsed) == () and trail_mod.layout_and_hidden(parsed)[1] == ()
    folder = DEFAULT_SCREENSHOT_DIR / "finish_frames" / "9SJW2ZA42P"
    if not (folder / "frames.json").exists():
        pytest.skip("no saved run of 9SJW2ZA42P on this machine")
    meta = json.loads((folder / "frames.json").read_text())
    before = (folder / "before.png").read_bytes()
    shots = [(folder / f"after_{i:02d}.png").read_bytes() for i in range(meta["frames"])]
    reading = read_run(before, shots, parsed)
    assert reading.finished is False and not reading.goal_hidden
    got = label_run(reading, judge_finish(before, shots), placement=placement_of(meta),
                    rules=check_course(parsed))
    assert got.label is FinishLabel.REJECTED


# --- a basin is read where it is drawn (s59-t39, t41) -------------------------------

# The bernoulli board's three courses (scripts/plan_unknowns.py), played 2026-12-18, and
# the runs of each this test was written from, by folder ("" is the code's own folder).
# Named, not globbed: a later replay writes run_3 and must not change what is read. Every
# marble finished, by the burst and, for 53BGHGUWAD's run_1, by eye: its trail crosses the
# basin's floor and stops at the far rim.
BERNOULLI_RUNS = {
    "53BGHGUWAD": ("", "run_1", "run_2"),
    "R4TEGL8DMT": ("",),
    "KSI4JZPSIC": ("", "run_1", "run_2"),
}


def _past_the_basin(cell: tuple[int, int], height: int) -> tuple[bytes, bytes]:
    """A trail from a pad at (-3, 2) stopping 32 px past where a basin on `cell`, `height`
    small stackers up, is drawn, on the side away from its cell's point on the ring map,
    as 53BGHGUWAD's does."""
    ring = screen_point(cell, height)
    drawn = piece_point(TileKind.GOAL_BASIN, cell, height)
    step = 32 / math.dist(drawn, ring)
    stop = (drawn[0] + step * (drawn[0] - ring[0]), drawn[1] + step * (drawn[1] - ring[1]))
    assert math.dist(stop, ring) > IN_GOAL_PX + 3  # guards the fixture
    pad = screen_point((-3, 2))
    start = (pad[0] + 0.4 * (stop[0] - pad[0]), pad[1] + 0.4 * (stop[1] - pad[1]))
    assert math.dist(start, pad) < NEAR_PX  # the pad claims the trail
    before = Image.new("RGB", FRAME, (40, 140, 190))
    last = before.copy()
    ImageDraw.Draw(last).line([start, stop], fill=(230, 40, 140), width=5)
    return png(before), png(last)


def test_a_basin_is_measured_from_where_it_is_drawn_and_a_goal_rail_is_not() -> None:
    """In a basin, and a miss at any other goal on the same cell."""
    frames = _past_the_basin((-2, 3), 0)
    basin = TrailLayout((("A", (-3, 2)),), ((-2, 3),), basins=((-2, 3),))
    other = TrailLayout((("A", (-3, 2)),), ((-2, 3),))
    assert judge_trail(*frames, basin).finished is True
    assert judge_trail(*frames, other).finished is False


def test_a_raised_basin_is_measured_from_where_it_is_drawn_raised() -> None:
    """A basin 6 small stackers up (the labelled raised basins' height) is read where a
    basin is drawn, raised RAISE_PX per stacker: neither the ground point nor the ring
    map's raised point would hold a trail stopped at its far rim."""
    frames = _past_the_basin((-2, 3), 6)
    raised = TrailLayout((("A", (-3, 2)),), ((-2, 3),), heights=(((-2, 3), 6),),
                         basins=((-2, 3),))
    ground = TrailLayout((("A", (-3, 2)),), ((-2, 3),), basins=((-2, 3),))
    ring = TrailLayout((("A", (-3, 2)),), ((-2, 3),), heights=(((-2, 3), 6),))
    assert judge_trail(*frames, raised).finished is True
    assert judge_trail(*frames, ground).finished is False
    assert judge_trail(*frames, ring).finished is False


# A generated level route ending in a basin, one of the 900 of 36,948 in s59-t41's search
# sample whose basin is hidden at its ring-map point and clear where it is drawn.
CLEAR_BASIN = Route(
    (
        (TileKind.STARTER, HexVector(y=-5, x=4), 0),
        (TileKind.DROP, HexVector(y=-3, x=2), 5),
        (TileKind.CATCH, HexVector(y=-3, x=2), 4),
        (TileKind.CROSS, HexVector(y=-3, x=3), 1),
        (TileKind.GOAL_BASIN, HexVector(y=-3, x=4), 1),
    ),
    rails=((0, 4, 0),),
    level=HexVector(y=-2, x=0),
    level_tiles=(1,),
)


def test_a_basin_is_hidden_by_where_it_is_drawn_not_by_its_ring_map_point() -> None:
    """The hidden-goal test places a basin where the reader measures it: this one's
    ring-map point is within one cell step of the line from the raised launch pad to the
    DROP, and the basin as drawn is clear of it, so the trail reader reads the course."""
    parsed = course_of(CLEAR_BASIN, plate_offsets=STANDARD_SQUARE)
    layout = trail_layout(parsed)  # not refused as hidden
    [(pad, pad_up)] = [(c, h) for c, h in layout.heights if c not in layout.goals]
    [(drop, drop_up)] = layout.drops
    line = (screen_point(pad, pad_up), screen_point(drop, drop_up))
    goal = (-3, 4)
    assert layout.basins == (goal,) and goals_under_level(parsed) == ()
    # guards the fixture: at its ring-map point the basin would be hidden, and refused
    assert trail_mod._segment_px(screen_point(goal), *line) < trail_mod.STRETCH_PX


@pytest.mark.parametrize("code", sorted(BERNOULLI_RUNS))
def test_a_marble_stopped_anywhere_in_its_basin_reads_finished(code: str) -> None:
    """53BGHGUWAD's marble enters its basin from the down-right and stops at the far rim:
    23 px from where the basin is drawn, 45.6 px from its cell's point on the ring map,
    which read a miss on all three runs before s59-t39. The other two boards' marbles
    stop on the near side and read finished either way."""
    import scripts.plan_unknowns as pu

    [case] = [c for b in pu.BOARDS for c in b.cases if c.code == code]
    built = case.make()
    assert pu.sha256_of(built) == case.sha256
    runs = [FINISH_FRAMES / code / name for name in BERNOULLI_RUNS[code]]
    if not all((run / "frames.json").exists() for run in runs):
        pytest.skip(f"no saved runs of {code} on this machine")
    for run in runs:
        n = json.loads((run / "frames.json").read_text())["frames"]
        shots = [(run / f"after_{i:02d}.png").read_bytes() for i in range(n)]
        reading = read_run((run / "before.png").read_bytes(), shots, built)
        assert (reading.finished, reading.reason) == (True, "1 of 1 trails end in a goal"), run
