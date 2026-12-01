"""The trail decides the finish: layout from the course file, verdict, burst as backup (s53-t7).

Path: traxgen/tests/test_trail.py
"""

from __future__ import annotations

import io
import json
import math
from pathlib import Path

import pytest
from PIL import Image, ImageDraw

from traxgen.android import DEFAULT_SCREENSHOT_DIR, FinishReading, FinishStatus, judge_finish
from traxgen.domain import Course
from traxgen.hex import HEX_DIRECTIONS, HexVector
from traxgen.layout import TilePlacement, build_course, owning_plate
from traxgen.parser import parse_course
from traxgen.plates import STANDARD_SQUARE
from traxgen.ring_board import screen_position
from traxgen.trail import (
    GAP_PX,
    HANDOFF_PX,
    NEAR_PX,
    TrailEnd,
    TrailLayout,
    TrailReading,
    TrailUnreadableError,
    decide_finish,
    drop_column,
    judge_trail,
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


def test_a_pad_trail_ending_beside_the_drop_piece_is_not_handed_on() -> None:
    """The column runs up the screen only: the same distance sideways is a trail that
    stopped on the level, judged as it ends."""
    before, _ = _level_frames(False, None)
    last = Image.open(io.BytesIO(before)).copy()
    pad = screen_point((-6, 4), 7)
    base, top = drop_column((-4, 2), 6)
    # Across the column, on the side away from the pad, so the walk ends there.
    ux, uy = (top[1] - base[1]) / math.dist(base, top), -(top[0] - base[0]) / math.dist(base, top)
    if (ux * (base[0] - pad[0]) + uy * (base[1] - pad[1])) < 0:
        ux, uy = -ux, -uy
    side = (base[0] + 0.6 * math.dist(base, top) * ux, base[1] + 0.6 * math.dist(base, top) * uy)
    catch, goal = screen_point((-4, 2)), screen_point((-5, 2))
    draw = ImageDraw.Draw(last)
    draw.line([(pad[0] - 30, pad[1] + 5), base, side], fill=(230, 40, 140), width=5)
    draw.line([(catch[0] + 6, catch[1] + 6), goal], fill=(230, 40, 140), width=5)
    assert judge_trail(before, png(last), LEVEL).finished is False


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
