# Path: traxgen/tests/test_probe_step_sides.py
"""Offline tests for scripts/probe_step_sides.py (s59-t69): no network, no emulator.

Each test's first comment says what it would catch. The drawn runs (`play`, `on_disk`) are
s59-t66's, imported from its test file; the reader and the upload are faked as there.
"""

from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path

import pytest
from PIL import Image, ImageDraw

import scripts.probe_step_sample as sample
import scripts.probe_step_sides as sides
import scripts.probe_step_turned as turned
from scripts.night import ProbeRound, load_plan
from scripts.probe_twins import moves, turn_course
from tests.test_probe_step_turned import on_disk, play
from traxgen.parser import parse_course
from traxgen.track_graph import PAD_STEP_OPEN_PLAYED, TrackStatus, check_course
from traxgen.types import TileKind

REPO = Path(sides.__file__).resolve().parents[1]
PLAN = REPO / "scripts" / "night_plans" / "s59-step-sides.json"
REPORT = (REPO / "allostatik" / "knowledge" / "task_reports"
          / "2026-12-21-s59-t69-step-open-sides.md")
EACH = pytest.mark.parametrize("pick", sides.PICKS, ids=[p.name for p in sides.PICKS])
F, M, R = turned.FINISHED, turned.MISSED, turned.REFUSED
CT, NR = turned.CANNOT_TELL, turned.NO_RUN


# What the track rules say of a marble that did go down each pick's step, as s59-t69's report
# gave it under main's first step rule (its table; 12 miss, 2 finish anyway, 4 cannot tell).
MISS = "would visibly miss (dead end: nothing behind this doorway)"
RAIL = "would visibly miss (dead end: the rail rises {}: the marble does not get up it (s55-t11))"
ANYWAY = "would finish anyway (every route ends in a goal)"
SWITCH = ("cannot tell (a second marble reaches the {} at {}: which reaches it first decides "
          "its lever (s48-t4))")
STEPPING = {
    **{f"{piece}-f{fall}": MISS for piece in ("cross-s1", "cross-s5", "curve-s0", "curve-s3",
                                              "curve-s4") for fall in (2, 5)},
    "threeway-s1-f5": RAIL.format(5), "threeway-s3-f2": RAIL.format(2),
    "goal-basin-s0-f5": ANYWAY, "goal-basin-s4-f2": ANYWAY,
    "switch-left-s0-f2": SWITCH.format("SWITCH_LEFT", "(1, 2)"),
    "switch-left-s4-f5": SWITCH.format("SWITCH_LEFT", "(0, 3)"),
    "switch-right-s0-f2": SWITCH.format("SWITCH_RIGHT", "(1, 0)"),
    "switch-right-s4-f5": SWITCH.format("SWITCH_RIGHT", "(0, 4)"),
}
# Each pick's launch pad and the lower piece beside it, as main's refusal named them (s59-t69).
STEPS = {
    "cross-s1-f2": ((0, 4), (1, 3)),
    "cross-s1-f5": ((0, 4), (1, 3)),
    "cross-s5-f2": ((1, 3), (0, 3)),
    "cross-s5-f5": ((1, 3), (0, 3)),
    "curve-s0-f2": ((1, -2), (0, -2)),
    "curve-s0-f5": ((1, -2), (0, -2)),
    "curve-s3-f2": ((1, -3), (0, -3)),
    "curve-s3-f5": ((1, -3), (0, -3)),
    "curve-s4-f2": ((1, -2), (2, -3)),
    "curve-s4-f5": ((1, -2), (2, -3)),
    "goal-basin-s0-f5": ((0, 5), (1, 4)),
    "goal-basin-s4-f2": ((1, 3), (0, 3)),
    "switch-left-s0-f2": ((0, 3), (1, 2)),
    "switch-left-s4-f5": ((1, 3), (0, 3)),
    "switch-right-s0-f2": ((0, 1), (1, 0)),
    "switch-right-s4-f5": ((1, 4), (0, 4)),
    "threeway-s1-f5": ((0, 4), (1, 3)),
    "threeway-s3-f2": ((1, 4), (0, 4)),
}


@EACH
def test_each_pick_holds_its_one_shape_and_the_checker_as_it_stands_reads_it_valid(
    pick: sides.Pick,
) -> None:
    # Catches a pick that holds another shape than its own, one that is not valid once its
    # step is read as no connection, and one the narrowed rule does not read: each pick's
    # shape is a played one (s59-t70), so the checker reads the course valid by its route.
    course, wrong = pick.build()
    assert wrong == []
    low, side, fall = pick.key
    assert (TileKind[low], side, fall) in PAD_STEP_OPEN_PLAYED
    verdict = check_course(course)
    assert verdict.status is TrackStatus.VALID and verdict.reason == "every route ends in a goal"
    assert sides.read_as(course, steps_down=False).status is TrackStatus.VALID
    assert sides.keys_of(course) == [pick.key]
    assert len(pick.fields()["tiles"]) >= 3 and len(pick.fields()["rails"]) == 1


@EACH
def test_a_marble_down_each_pick_s_step_is_read_as_a_true_join(pick: sides.Pick) -> None:
    # Catches the join read as no connection, which the narrowed rule's own walk would do:
    # then every pick would "finish anyway". Each line must be the one s59-t69 reported.
    course, _ = pick.build()
    assert sides.stepping(course) == STEPPING[pick.name]
    down = sides.read_as(course, steps_down=True)
    if STEPPING[pick.name].startswith("would visibly miss"):
        assert down.status is TrackStatus.INVALID and down.reason.startswith("dead end: ")


@EACH
def test_each_pick_s_step_is_found_from_the_course_where_the_refusal_named_it(
    pick: sides.Pick,
) -> None:
    # Catches the step found somewhere else than before, which would move the disc the judge
    # counts trail in.
    step = sides.step_of(pick.build()[0])
    assert step is not None
    pad, low = ((tile.world_pos.y, tile.world_pos.x) for tile in step)
    assert (pad, low) == STEPS[pick.name] and step[0].kind is TileKind.STARTER


def test_the_table_holds_every_shape_once_as_played_picked_or_named() -> None:
    # Catches a shape reported played because another side of the same piece was, a shape
    # with two picks, and a shape with neither a play, a pick nor a reason.
    picked = [pick.key for pick in sides.PICKS]
    assert len(set(picked)) == len(picked) <= sides.MAX_UPLOADS
    assert not set(picked) & set(sides.PLAYED) and not set(picked) & set(sides.NO_PICK)
    assert set(sides.SHAPES) == set(picked) | set(sides.PLAYED) | set(sides.NO_PICK)
    lines = sides.table(sides.publish({})[0])
    assert len(lines) == len(sides.SHAPES)
    assert sum("played before" in line for line in lines) == len(sides.PLAYED)
    assert sum("; pick " in line for line in lines) == len(sides.PICKS)


def test_the_played_shapes_are_the_step_sample_s_own() -> None:
    # Catches a shape called played that the sample's open-side courses do not hold.
    if not sample.MANIFEST.exists():
        pytest.skip("the step sample's manifest is not on this machine")
    held: dict[sides.Key, str] = {}
    for row in json.loads(sample.MANIFEST.read_text())["courses"]:
        course = parse_course((sample.OUT_DIR / row["file"]).read_bytes())
        for key in sides.keys_of(course):
            held.setdefault(key, row["code"])
    assert held == dict(sides.PLAYED)


def test_the_shape_key_ignores_how_the_piece_is_turned() -> None:
    # Catches a side counted in the board's frame: the same face of the lower piece must give
    # the same shape at every angle the course can be turned to.
    original = turned.TURNED[2].original()  # PNDV98O5I7, played: a CURVE's side 2, fall 5
    assert sides.keys_of(original) == sides.keys_of(turned.TURNED[2].build()[0]) == [
        ("CURVE", 2, 5)]
    course, _ = sides.PICKS[0].build()
    angles = {}
    for turn in moves(course):
        angles.setdefault(turn.steps, turn)
    assert len(angles) >= 3
    for turn in angles.values():
        assert sides.keys_of(turn_course(course, turn)) == [sides.PICKS[0].key]


def test_the_step_reads_as_a_join_or_as_no_connection_and_the_checker_is_left_alone() -> None:
    # Catches the two readings swapped, and a patch left on the checker after a reading.
    course = turned.TURNED[2].original()
    assert sides.read_as(course, steps_down=False).status is TrackStatus.VALID
    down = sides.read_as(course, steps_down=True)
    assert down.status is TrackStatus.INVALID and down.reason.startswith("dead end")
    assert sides.stepping(course).startswith("would visibly miss (dead end")
    after = check_course(course)  # PNDV98O5I7 is a played shape: valid, as before the readings
    assert after.status is TrackStatus.VALID and after.reason == "every route ends in a goal"
    assert sides.step_of(course) is not None and sides.keys_of(course) == [("CURVE", 2, 5)]


def test_a_pick_the_camera_cannot_follow_is_refused_and_never_uploaded(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    # Catches a pick whose goal or route is drawn close under a higher piece, or hidden from
    # the reader, going out as a board; and a second upload of a course that has a code.
    sent: list[bytes] = []

    def upload(data: bytes) -> str:
        sent.append(data)
        return f"NEWCODE{len(sent):03d}"

    dry, files = sides.publish({})
    assert all(not row["wrong"] and row["code"] is None for row in dry)
    assert all(b"traxgen" not in data for data in files.values())  # no project name goes out
    rows, _ = sides.publish({dry[0]["sha256"]: "KEPTCODE01"}, upload)
    assert rows[0]["code"] == "KEPTCODE01" and len(sent) == len(sides.PICKS) - 1
    assert sent[0] == files[dry[1]["file"]]
    sides.publish({row["sha256"]: row["code"] for row in rows}, upload)
    assert len(sent) == len(sides.PICKS) - 1
    with monkeypatch.context() as patched:
        patched.setattr(turned, "crowded", lambda course: ["goal drawn 20.6 px from its pad"])
        rows, _ = sides.publish({}, upload)
        assert all(row["code"] is None and row["wrong"] for row in rows)
    monkeypatch.setattr(sample, "unseen", lambda course: "goal drawn under a level")
    assert sides.PICKS[0].build()[1] == ["goal drawn under a level"]
    assert len(sent) == len(sides.PICKS) - 1


@pytest.mark.parametrize(("word", "trails", "on_step", "outcome"), [
    (F, 1, 0, "a"), (F, 1, sides.STEP_MIN - 1, "a"),
    (R, 0, 0, "b"), (R, 1, 99, "b"),
    (M, 1, 0, "c"), (F, 2, 0, "c"), (F, 1, sides.STEP_MIN, "c"), (M, 2, 99, "c"),
    (CT, 1, 0, None), (NR, 0, 0, None), (CT, 2, 99, None),
])
def test_which_outcome_one_run_supports(
    word: str, trails: int, on_step: int, outcome: str | None
) -> None:
    # Catches a pale button read as a miss, two trails or a trail on the step passed as a
    # finish, and a run that gave no result counted for anything.
    assert sides.run_outcome(word, trails, on_step) == outcome


@pytest.mark.parametrize(("runs", "outcome"), [
    (["a", "a"], "a"), (["b", "b"], "b"), (["c", "c"], "c"),
    (["a", "c"], "d"), (["a", "b"], "d"), (["b", "c"], "d"), (["a", "c", "a"], "d"),
    ([], "f"), (["a"], "f"), (["c"], "f"), (["a", None], "f"), ([None, None], "f"),
    (["a", None, "a"], "a"),  # the one replay of a run that gave no result
])
def test_which_declared_outcome_a_pick_s_runs_come_to(
    runs: list[str | None], outcome: str
) -> None:
    # Catches a result claimed from one run, and runs called alike when one gave no result.
    assert sides.pick_outcome(runs) == outcome


def test_the_judge_prints_each_run_then_alike_then_outcomes_then_shapes(tmp_path: Path) -> None:
    # Catches two trails passed as a finish, a pale button read as a miss, runs reported
    # alike without both being read, and a shape line that says more than its pick's runs.
    rows = [{**row, "code": f"SIDE{i:06d}"} for i, row in enumerate(sides.publish({})[0])]
    names = [row["name"] for row in rows]
    frames = tmp_path / "frames"
    on_disk(frames, *(f"SIDE{i:06d}/run_{n}" for i in range(5) for n in (1, 2)))
    words = {f"SIDE{i:06d}/run_{n}": word for i, pair in enumerate(
        [(F, F), (R, R), ("two", "two"), (F, M), (F, CT)]) for n, word in enumerate(pair, 1)}

    def read(course: object, run: Path) -> turned.Reading:
        word = words[f"{run.parent.name}/{run.name}"]
        ends = "pad ends 9.0 px from goal (1, 1)"
        if word == "two":  # the reader found two trails from the one pad, both in the goal
            word, ends = F, f"{ends}, pad ends 12.0 px from goal (1, 1)"
        button = "pale button" if word == R else "white button"
        return turned.Reading(word, f"[{run.name}] {button}; trail: made up ({ends}) -> {word}")

    out = sides.judge(rows, frames_root=frames, read=read, on_step=lambda course, run: 0)
    made = "white button; trail: made up (pad ends 9.0 px from goal (1, 1))"
    assert out[0] == (f"{names[0]} SIDE000000 1 trail(s), 0 px on the step: [run_1] {made} "
                      "-> finished")
    assert out[2] == f"{names[0]} SIDE000000: its runs ended alike: run_1 finished, run_2 finished"
    assert out[3].endswith("[run_1] pale button; trail: made up (pad ends 9.0 px from goal "
                           "(1, 1)) -> refused")
    assert out[5] == f"{names[1]} SIDE000001: its runs ended alike: run_1 refused, run_2 refused"
    assert out[6].startswith(f"{names[2]} SIDE000002 2 trail(s), 0 px on the step: [run_1] white")
    assert out[8] == (f"{names[2]} SIDE000002: its runs ended alike: run_1 finished, 2 trails, "
                      "run_2 finished, 2 trails")
    assert out[11] == f"{names[3]} SIDE000003: its runs DIFFER: run_1 finished, run_2 missed"
    assert out[14] == (f"{names[4]} SIDE000004: fewer than two runs gave a result: "
                       "run_1 finished, run_2 cannot tell")
    verdicts = [line for line in out if re.match(r"\([abcdf]\) ", line)]
    assert [line[:3] for line in verdicts] == ["(a)", "(b)", "(c)", "(d)", "(f)"]
    assert [line.split(": ")[-1].split(", ")[0] for line in verdicts[:4]] == [
        f"{names[i]} SIDE{i:06d}" for i in range(4)]
    assert verdicts[4].count("SIDE") == len(rows) - 4
    shapes = out[-len(sides.SHAPES):]
    said = [next(line.split(": ")[-1] for line in shapes if f"pick {name} " in line)
            for name in names[:5]]
    assert said == ["played as the rule says", "refused", "missed, or a marble down the step",
                    "its runs differ", "no result"]
    stepped = sides.judge(rows[:1], frames_root=frames, read=read,
                          on_step=lambda course, run: sides.STEP_MIN)
    assert stepped[2].endswith(
        "run_1 finished, trail on the step, run_2 finished, trail on the step")
    assert next(line for line in stepped if line.startswith("(a)")).endswith(": none")
    assert next(line for line in stepped if line.startswith("(c)")).endswith(
        f": {names[0]} SIDE000000")


def test_trail_on_the_step_is_counted_from_the_frames(tmp_path: Path) -> None:
    # Catches a marble that went down the step passing unseen: the reader joins two trails
    # from one pad into one, so the judge counts trail on the step itself.
    pick = sides.PICKS[0]
    course, _ = pick.build()
    play(tmp_path / "run_1", course, 1.0, placement="active")
    play(tmp_path / "run_2", course, 1.0, placement="active")
    clean = sides.step_px(course, tmp_path / "run_1")
    heights = {cell: (kind, h) for kind, cell, h in sides.tile_heights(course)}
    pad, low = STEPS[pick.name]
    a = sides.screen_point(pad, heights[pad][1])
    b = sides.piece_point(heights[low][0], low, heights[low][1])
    last = Image.open(tmp_path / "run_2" / "after_00.png")
    ImageDraw.Draw(last).line([a, b], fill=(230, 40, 140), width=5)
    last.save(tmp_path / "run_2" / "after_00.png")
    assert clean < sides.STEP_MIN <= sides.step_px(course, tmp_path / "run_2") - clean
    (tmp_path / "run_3").mkdir()
    (tmp_path / "run_3" / "frames.json").write_text('{"frames": 0}')
    assert sides.step_px(course, tmp_path / "run_3") == 0


def test_the_night_reads_the_plan_and_plays_every_pick_twice() -> None:
    # Catches a plan the night refuses, a round over 12 codes, a pick played once or left
    # out, and a round judged by the wrong judge.
    rounds = load_plan(PLAN, repeat=False, seed=0).rounds
    assert all(isinstance(r, ProbeRound) and r.runs == 2 and len(r.probe) <= 12
               and r.judge == "scripts.probe_step_sides --judge" for r in rounds)
    codes = [code for r in rounds for code in r.probe]
    assert len(set(codes)) == len(codes) == len(sides.PICKS)
    if not sides.MANIFEST.exists():
        pytest.skip("the manifest is under screenshots/, not on this machine")
    held = json.loads(sides.MANIFEST.read_text())["courses"]
    assert codes == [row["code"] for row in held]
    sent: list[bytes] = []  # every pick has its code, so an upload run sends nothing
    rows, _ = sides.publish({row["sha256"]: row["code"] for row in held}, sent.append)
    assert sent == [] and [row["code"] for row in rows] == codes
    assert sides.MANIFEST.parts[-3:] == ("screenshots", "step_sides", "manifest.json")
    assert [row["sha256"] for row in held] == [
        hashlib.sha256(data).hexdigest() for data in sides.publish({})[1].values()]


def test_the_plan_declares_the_task_s_outcomes_word_for_word() -> None:
    # Catches a plan whose declared outcomes drifted from the ones the task's report wrote
    # down before any play.
    opened = next(line for line in REPORT.read_text().splitlines()
                  if line.startswith("- **Outcomes declared before any live run:**"))
    outcomes = dict(re.findall(r"\(([a-f])\) (.*?)(?= \([a-f]\) |$)", opened))
    assert sorted(outcomes) == list("abcdf")
    for r in load_plan(PLAN, repeat=False, seed=0).rounds:
        assert all(f"({k}) {outcomes[k]}" in r.declared for k in "abcdf")


# A step the rule does not read: a side no play turned to a pad with a way out, a fall no
# play held, and (s59-t77) a played shape with a wall at the pad's last port.
UNREAD = [
    (TileKind.GOAL_BASIN, 2, 2, None), (TileKind.CROSS, 2, 5, None),
    (TileKind.CURVE, 2, 7, None), (TileKind.CURVE, 2, 2, (TileKind.CURVE, 1, 2)),
]


@pytest.mark.parametrize(("low", "side", "fall", "third"), UNREAD,
                         ids=lambda v: v.name if isinstance(v, TileKind) else str(v))
def test_the_probe_reads_a_step_no_play_has_held_from_the_course(
    low: TileKind, side: int, fall: int, third: tuple[TileKind, int, int] | None
) -> None:
    """What s59-t71 is for: the probe picks boards for steps the rule does not read yet, so
    it must find such a step in the course, not in the rule's answer. Every pick is a played
    shape now, and a probe that read the step back from the rule would pass every test of
    the picks. With no step found, `step_px` counts nothing and the judge never says so."""
    from tests.test_track_graph import pad_above

    course = pad_above(low, side, fall, way_out="piece", third=third)
    assert check_course(course).status is TrackStatus.UNMEASURED
    assert sides.keys_of(course) == [(low.name, side, fall)]
    step = sides.step_of(course)
    assert step is not None and (step[0].kind, step[1].kind) == (TileKind.STARTER, low)
    apart = sides.read_as(course, steps_down=False)
    assert (apart.status, apart.reason) == (TrackStatus.VALID, "every route ends in a goal")
    down = sides.read_as(course, steps_down=True)
    assert down.status is not TrackStatus.UNMEASURED or "side by side" not in down.reason


def test_a_course_with_two_steps_below_the_pad_has_no_one_step() -> None:
    """`step_of` is None unless there is exactly one step: the judge's disc has one place."""
    from scripts.plan_unknowns import step_shapes
    from tests.test_track_graph import pad_above

    course = pad_above(TileKind.CURVE, 2, 2, way_out="piece", third=(TileKind.GOAL_BASIN, 1, 0))
    assert len(step_shapes(course)) == 2
    assert sides.step_of(course) is None


@pytest.mark.parametrize("side", [5, 3])
def test_a_pad_6_above_a_catch_is_no_step_the_probe_or_the_shapes_list(side: int) -> None:
    """The CATCH step is a join, not a pad step: `_Walk._pad_above` leaves it out."""
    from scripts.height_pieces import E, W, build, off, rot_for, starter_rot
    from scripts.height_pieces import Test as Layout
    from scripts.plan_unknowns import step_shapes
    from traxgen.hex import HexVector
    from traxgen.route_search import basin_rotation

    crot = rot_for(side, W)
    out = (2 + crot) % 6
    goal = HexVector(*off(E)).neighbor(out)
    course = build(Layout("pad-catch", (
        (TileKind.STARTER, (0, 0), starter_rot(E), 6),
        (TileKind.CATCH, off(E), crot, 0),
        (TileKind.GOAL_BASIN, (goal.y, goal.x), basin_rotation(out), 0),
    )))[1]
    assert check_course(course).status is TrackStatus.VALID
    assert step_shapes(course) == ()
    assert sides.step_of(course) is None
