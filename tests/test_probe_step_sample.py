"""The step-down rule's sample: the old checker, the choice, the judge and the plan (s59-t60).

Path: traxgen/tests/test_probe_step_sample.py
"""

from __future__ import annotations

import hashlib
import json
import random
from pathlib import Path
from types import ModuleType

import pytest
from hypothesis import given
from hypothesis import strategies as st
from PIL import Image, ImageDraw

import scripts.probe_step_sample as pss
from scripts.night import ProbeRound, load_plan
from scripts.plan_unknowns import Shape, board
from scripts.probe_twins import BOARDS, board_cells
from traxgen import track_graph
from traxgen.android import PLACEMENT_KEY, STOP_SQUARE_CORNER, FinishReading, FinishStatus
from traxgen.boards import STANDARD_SQUARE
from traxgen.graph import goal_rotation_for
from traxgen.hex import HexVector
from traxgen.ring_board import under_toolbar
from traxgen.route_search import Route, course_of, usable_cell
from traxgen.track_graph import TrackStatus, TrackVerdict, check_course
from traxgen.trail import TrailReading, label_run, layout_and_hidden, screen_point
from traxgen.types import TileKind as K

VALID, INVALID = TrackStatus.VALID, TrackStatus.INVALID
PLAN = Path(pss.__file__).resolve().parent / "night_plans" / "s59-step-sample.json"

# Two rows of the s59-t60 sample (every 97th search course), as `--sample` saved them. In
# each a rail falls 5 to the basin, which stands beside the launch pad: a wall to the pad
# in the first, an opening in the second. s59-t38's rule turned the first VALID and the
# second INVALID; the app played both, and since s59-t64 the checker reads both VALID.
NEWLY_VALID = {
    "index": 3270452,
    "tiles": [["STARTER", [3, -5], 0], ["CURVE", [3, -4], 1], ["CURVE", [2, -3], 0],
              ["GOAL_BASIN", [2, -5], 0]],
    "rails": [[2, 3, 5]], "level": None, "level_tiles": [0, 1],
    "old": "UNMEASURED", "old_reason": "pieces side by side at heights 5 and 0: unmeasured",
    "new": "VALID", "new_reason": "every route ends in a goal",
}
OPEN_SIDE_PLAYED = {
    "index": 2668179,
    "tiles": [["STARTER", [1, 4], 0], ["CURVE", [2, 3], 4], ["CURVE", [0, 3], 2],
              ["GOAL_BASIN", [0, 4], 1]],
    "rails": [[1, 2, 5]], "level": None, "level_tiles": [0, 1],
    "old": "UNMEASURED", "old_reason": "pieces side by side at heights 5 and 0: unmeasured",
    "new": "VALID", "new_reason": "every route ends in a goal",
}
# The second row changed by hand into a refused board's form (`G8N55XYU7J`): the first CURVE
# moved off the pad's port, so the basin below is the pad's only neighbour, and the basin
# turned so its side 2 faces the pad. No marble loads. The search builds no such course; it
# stands in for a course the rule turns INVALID. (Until s59-t77 the CURVE stayed at the
# port, turned to a wall. No play held that pad form, and it now reads UNMEASURED.)
NEWLY_INVALID = {
    **OPEN_SIDE_PLAYED,
    "tiles": [["STARTER", [1, 4], 0], ["CURVE", [2, 1], 1], ["CURVE", [0, 3], 2],
              ["GOAL_BASIN", [0, 4], 3]],
    "rails": [[1, 1, 5]],
    "new": "INVALID", "new_reason": "no valid connection to the starter: no marble loads",
}
# A flat course no step rule touches: a pad and a goal rail beside it.
PAD = HexVector(y=3, x=-5)
PLAIN = Route(((K.STARTER, PAD, 0), (K.GOAL_RAIL, PAD.neighbor(0), goal_rotation_for(0))))


@pytest.fixture(scope="module")
def old() -> ModuleType:
    return pss.checker_before_rule()


# --- The checker before the rule -----------------------------------------------------------

@pytest.mark.parametrize(("name", "case", "reads"), [
    ("step-down", "step2", INVALID),  # UZZS7P4JUP, refused
    ("step-closed", "basin_closed", VALID),  # FAMAHTUWHZ, finished
])
def test_a_played_step_board_is_unmeasured_before_the_rule_and_read_as_played_on_main(
    old: ModuleType, name: str, case: str, reads: TrackStatus
) -> None:
    course = next(c for c in board(name).cases if c.name == case).make()
    assert old.check_course(course).status.name == "UNMEASURED"
    assert check_course(course).status is reads


def test_the_old_checker_is_the_one_before_the_rule_and_mains_is_not(
    old: ModuleType,
) -> None:
    assert pss.not_the_old_checker(old) == []
    assert len(pss.not_the_old_checker(track_graph)) == 22  # every step board, read as played


def test_the_sample_keeps_the_courses_whose_status_the_rule_changed(
    old: ModuleType,
) -> None:
    routes = [pss.route_of(NEWLY_VALID), PLAIN, pss.route_of(NEWLY_INVALID),
              pss.route_of(OPEN_SIDE_PLAYED)]
    data = pss.sample(routes, 1, old)
    assert (data["walked"], data["checked"]) == (4, 4)
    assert data["before"] == {"UNMEASURED": 3, "VALID": 1}
    assert data["after"] == {"VALID": 3, "INVALID": 1}
    assert [(row["index"], row["old"], row["new"]) for row in data["changed"]] == [
        (1, "UNMEASURED", "VALID"), (3, "UNMEASURED", "INVALID"), (4, "UNMEASURED", "VALID")]
    assert [row["new_reason"] for row in data["changed"]] == [
        NEWLY_VALID["new_reason"], NEWLY_INVALID["new_reason"], OPEN_SIDE_PLAYED["new_reason"]]
    assert pss.route_of(data["changed"][0]) == routes[0]
    assert pss.sample(routes, 3, old)["checked"] == 1  # a stride skips the rest unchecked


def test_a_changed_course_is_described_by_its_lower_piece_side_and_pad_height() -> None:
    valid, invalid = pss.describe(NEWLY_VALID), pss.describe(NEWLY_INVALID)
    assert valid is not None and invalid is not None
    assert (valid.new, valid.shapes) == (VALID, (Shape(K.GOAL_BASIN, False, 5),))
    assert (invalid.new, invalid.shapes) == (INVALID, (Shape(K.GOAL_BASIN, True, 5),))
    assert valid.group == "GOAL_BASIN, closed side, pad 5 up"
    assert invalid.group == "GOAL_BASIN, open side, pad 5 up"
    assert valid.before == "UNMEASURED: pieces side by side at heights 5 and 0: unmeasured"
    assert valid.unseen is None and invalid.unseen is None


def test_an_ending_no_play_could_read_is_named_as_the_reader_and_deliver_decide_it() -> None:
    plates = tuple(HexVector(y=y, x=x) for y, x in STANDARD_SQUARE)
    pad = next(c for c in sorted(board_cells(), key=lambda c: (c.y, c.x))
               if under_toolbar(c) and usable_cell(plates, c.neighbor(0)))
    covered = Route(((K.STARTER, pad, 0), (K.GOAL_RAIL, pad.neighbor(0), goal_rotation_for(0))))
    assert pss.unseen(course_of(covered, plate_offsets=STANDARD_SQUARE)) == (
        "a tile is drawn under the toolbar")
    bucket = next(p for b in BOARDS for p in b.pairs if p.code == "E6YBPSFZ9B").original()
    assert pss.unseen(bucket) == "goal (0, 1) is drawn under a level"
    assert pss.unseen(course_of(PLAIN, plate_offsets=STANDARD_SQUARE)) is None


# --- The choice ----------------------------------------------------------------------------

def sampled(index: int, shape: Shape, new: TrackStatus = VALID,
            unseen: str | None = None) -> pss.Sampled:
    return pss.Sampled(index, PLAIN, new, "UNMEASURED: a step", (shape,), unseen)


BIG = [sampled(i, Shape(K.GOAL_BASIN, False, 2)) for i in range(1, 51)]
MID = [sampled(100 + i, Shape(K.CURVE, False, 5)) for i in range(10)]
HIDDEN = [sampled(200 + i, Shape(K.GOAL_RAIL, False, 7), unseen="goal under a level")
          for i in range(3)]
ONE = [sampled(300, Shape(K.SWITCH_LEFT, False, 2))]
REFUSED = [sampled(400 + i, Shape(K.CURVE, True, 2), INVALID) for i in range(5)]
ROWS = BIG + MID + HIDDEN + ONE + REFUSED


def indexes(picks: list[pss.Sampled]) -> list[int]:
    return [pick.index for pick in picks]


def test_the_choice_does_not_depend_on_the_order_the_sample_is_given_in() -> None:
    first = pss.choose(ROWS, VALID, 8)
    for seed in range(5):
        shuffled = random.Random(seed).sample(ROWS, len(ROWS))
        assert pss.choose(shuffled, VALID, 8) == first


def test_every_group_gets_a_course_before_any_group_gets_a_second() -> None:
    assert [pick.group for pick in pss.choose(ROWS, VALID, 4)] == [
        BIG[0].group, MID[0].group, HIDDEN[0].group, ONE[0].group]
    shares = [pick.group for pick in pss.choose(ROWS, VALID, 8)]
    assert [shares.count(g[0].group) for g in (BIG, MID, HIDDEN, ONE)] == [3, 2, 2, 1]


def test_a_groups_picks_are_spaced_through_it_and_are_not_its_first_ones() -> None:
    assert indexes(pss.choose(BIG, VALID, 3)) == [9, 26, 42]
    assert indexes(pss.choose(BIG, VALID, 1)) == [26]


def test_only_the_courses_main_reads_that_way_are_chosen_and_never_more_than_there_are() -> None:
    assert indexes(pss.choose(ROWS, INVALID, 8)) == [400, 401, 402, 403, 404]
    assert all(pick.new is VALID for pick in pss.choose(ROWS, VALID, 24))


def test_a_course_with_an_ending_no_play_could_read_is_picked_only_where_its_group_has_no_other(
) -> None:
    shape = Shape(K.GOAL_BASIN, False, 2)
    mixed = [sampled(i, shape, unseen=None if i % 2 else "goal under a level")
             for i in range(10)]
    assert all(pick.unseen is None for pick in pss.choose(mixed, VALID, 5))
    assert len(pss.choose(mixed, VALID, 9)) == 5  # the hidden five are never drawn on
    assert [pick.unseen for pick in pss.choose(HIDDEN, VALID, 2)] == ["goal under a level"] * 2


@given(st.lists(st.integers(1, 30), min_size=1, max_size=6), st.integers(0, 40))
def test_the_choice_is_distinct_and_no_group_is_two_ahead_of_one_with_courses_left(
    sizes: list[int], count: int
) -> None:
    rows = [sampled(1000 * g + i, Shape(K.CURVE, False, g + 1))
            for g, size in enumerate(sizes) for i in range(size)]
    picks = pss.choose(rows, VALID, count)
    assert len(set(indexes(picks))) == len(picks) == min(count, len(rows))
    share = [sum(pick.shapes[0].rise == g + 1 for pick in picks) for g in range(len(sizes))]
    for mine, size in zip(share, sizes, strict=True):
        assert mine == size or mine >= max(share) - 1


# --- The judge -----------------------------------------------------------------------------

def a_play(
    placement: str | None, finished: bool | None, *, started: bool = True,
    burst: FinishStatus = FinishStatus.NOT_FINISHED, rules: TrackStatus = VALID,
) -> pss.Play:
    """Synthetic readings, labelled by the grader's own `label_run`."""
    trail = TrailReading(finished, "synthetic trail")
    reading = FinishReading(burst, 0, 3, "synthetic burst", started=started)
    label = label_run(trail, reading, placement=placement,
                      rules=TrackVerdict(rules, "synthetic rules"))
    return pss.Play(placement, trail, reading, label)


NEVER_STARTED = {"started": False, "burst": FinishStatus.UNJUDGED}


@pytest.mark.parametrize(("play", "unseen", "said"), [
    (a_play("active", True), None, pss.AGREE),
    (a_play("active", True, burst=FinishStatus.FINISHED), None, pss.AGREE),
    (a_play("active", False), None, pss.DISAGREE),
    (a_play("active", False, burst=FinishStatus.FINISHED), None, pss.DISAGREE),
    (a_play("inactive", None, **NEVER_STARTED), None, pss.DISAGREE),
    # A hidden goal is never a failure of the rule, whatever the reader says it saw.
    (a_play("active", None), "goal (0, 1) is drawn under a level", pss.CANNOT_TELL),
    (a_play("active", False), "a tile is drawn under the toolbar", pss.CANNOT_TELL),
    (a_play("active", True), "a tile is drawn under the toolbar", pss.CANNOT_TELL),
    (a_play("inactive", None, **NEVER_STARTED), "goal (0, 1) is drawn under a level",
     pss.DISAGREE),
    # The burst alone decides nothing.
    (a_play("active", None, burst=FinishStatus.FINISHED), None, pss.CANNOT_TELL),
    (a_play("active", None, burst=FinishStatus.NOT_FINISHED), None, pss.CANNOT_TELL),
    # A run that never started, had not ended, or has no button reading is no reading.
    (a_play("active", None, **NEVER_STARTED), None, pss.CANNOT_TELL),
    (a_play("active", False, burst=FinishStatus.UNJUDGED), None, pss.CANNOT_TELL),
    (a_play(None, False), None, pss.CANNOT_TELL),
    (a_play("inactive", None, burst=FinishStatus.FINISHED), None, pss.CANNOT_TELL),
    (None, None, pss.CANNOT_TELL),
])
def test_a_newly_valid_course_agrees_only_when_verified_and_disagrees_only_when_seen(
    play: pss.Play | None, unseen: str | None, said: str
) -> None:
    assert pss.agreement(VALID, play, unseen)[0] == said


@pytest.mark.parametrize(("play", "said"), [
    (a_play("inactive", None, rules=INVALID, **NEVER_STARTED), pss.AGREE),
    (a_play("active", True, rules=INVALID), pss.DISAGREE),
    (a_play("active", False, rules=INVALID), pss.DISAGREE),
    (a_play("active", None, rules=INVALID), pss.DISAGREE),
    (a_play("active", None, rules=INVALID, **NEVER_STARTED), pss.CANNOT_TELL),
    (a_play("inactive", None, rules=INVALID, burst=FinishStatus.FINISHED), pss.CANNOT_TELL),
    (a_play(None, None, rules=INVALID, burst=FinishStatus.FINISHED), pss.CANNOT_TELL),
    (None, pss.CANNOT_TELL),
])
def test_a_newly_invalid_course_agrees_on_a_pale_button_and_disagrees_when_the_app_plays_it(
    play: pss.Play | None, said: str
) -> None:
    assert pss.agreement(INVALID, play, None)[0] == said


def frame(*, stop: bool = False, trail: tuple[tuple[float, float], tuple[float, float]] | None
          = None) -> Image.Image:
    image = Image.new("RGB", (2400, 1080), (40, 140, 190))
    draw = ImageDraw.Draw(image)
    draw.rectangle(STOP_SQUARE_CORNER, fill=(221, 232, 161) if stop else (180, 204, 50))
    if trail is not None:
        draw.line(trail, fill=(230, 40, 140), width=5)
    return image


def run_on_disk(folder: Path, placement: str, frames: list[Image.Image]) -> None:
    folder.mkdir(parents=True)
    frame().save(folder / "before.png")
    for i, image in enumerate(frames):
        image.save(folder / f"after_{i:02d}.png")
    (folder / "frames.json").write_text(json.dumps({"frames": len(frames),
                                                    PLACEMENT_KEY: placement}))


def manifest(tmp_path: Path, codes: dict[str, str]) -> list[dict[str, object]]:
    picks = [pss.describe(NEWLY_VALID), pss.describe(NEWLY_INVALID)]
    rows, files = pss.publish([p for p in picks if p is not None], known={},
                              upload=lambda data: codes[hashlib.sha256(data).hexdigest()])
    for name, data in files.items():
        (tmp_path / name).write_bytes(data)
    return rows


def codes_for() -> dict[str, str]:
    rows, _ = pss.publish([p for p in map(pss.describe, (NEWLY_VALID, NEWLY_INVALID))
                           if p is not None], known={})
    return {str(row["sha256"]): f"CODE{i}" for i, row in enumerate(rows)}


def test_the_judge_reads_each_played_course_against_the_rule_and_totals_them(
    tmp_path: Path,
) -> None:
    rows = manifest(tmp_path, codes_for())
    valid = course_of(pss.route_of(NEWLY_VALID), plate_offsets=STANDARD_SQUARE)
    layout, _ = layout_and_hidden(valid)
    (sx, sy), (gx, gy) = screen_point(layout.pads[0][1]), layout.goal_point(layout.goals[0])
    whole = ((sx + 0.2 * (gx - sx), sy + 0.2 * (gy - sy)), (gx, gy))
    run_on_disk(tmp_path / "frames" / "CODE0", "active", [frame(stop=True), frame(trail=whole)])
    run_on_disk(tmp_path / "frames" / "CODE1", "inactive", [frame(), frame()])

    head, line, total = pss.judge(VALID, rows, out_dir=tmp_path, frames_root=tmp_path / "frames")
    assert head == f"declared for each: {pss.DECLARED[VALID]}"
    assert line.startswith("valid-01 CODE0 (") and "placement active" in line
    assert line.endswith("-> AGREE: verified: 1 of 1 trails end in a goal")
    assert total == "valid: 1 agree, 0 disagree, 0 cannot tell, of 1"

    _, line, total = pss.judge(INVALID, rows, out_dir=tmp_path, frames_root=tmp_path / "frames")
    assert line.startswith("invalid-01 CODE1 (") and "placement inactive" in line
    assert line.endswith("-> AGREE: refused: a pale play button and no play")
    assert total == "invalid: 1 agree, 0 disagree, 0 cannot tell, of 1"


def test_a_played_miss_and_a_refusal_of_a_valid_course_disagree_and_go_to_colby(
    tmp_path: Path,
) -> None:
    rows = manifest(tmp_path, codes_for())
    valid = course_of(pss.route_of(NEWLY_VALID), plate_offsets=STANDARD_SQUARE)
    layout, _ = layout_and_hidden(valid)
    (sx, sy), (gx, gy) = screen_point(layout.pads[0][1]), layout.goal_point(layout.goals[0])
    away = ((sx - 0.2 * (gx - sx), sy - 0.2 * (gy - sy)),  # the basin stands beside the pad
            (sx - 2.0 * (gx - sx), sy - 2.0 * (gy - sy)))
    run_on_disk(tmp_path / "miss" / "CODE0", "active", [frame(stop=True), frame(trail=away)])
    run_on_disk(tmp_path / "pale" / "CODE0", "inactive", [frame(), frame()])
    run_on_disk(tmp_path / "pale" / "CODE1", "active", [frame(stop=True), frame()])

    out = pss.judge(VALID, rows, out_dir=tmp_path, frames_root=tmp_path / "miss")
    assert "-> DISAGREE: seen to miss" in out[1]
    assert out[2:] == ["valid: 0 agree, 1 disagree, 0 cannot tell, of 1",
                       "each disagreeing code and its shape go to Colby"]
    out = pss.judge(VALID, rows, out_dir=tmp_path, frames_root=tmp_path / "pale")
    assert out[1].endswith("-> DISAGREE: refused, a pale play button: the closed-side half "
                           "is wrong here")
    out = pss.judge(INVALID, rows, out_dir=tmp_path, frames_root=tmp_path / "pale")
    assert "-> DISAGREE: the app played it" in out[1]


def test_a_course_never_played_or_changed_on_disk_cannot_tell(tmp_path: Path) -> None:
    rows = manifest(tmp_path, codes_for())
    out = pss.judge(VALID, rows, out_dir=tmp_path, frames_root=tmp_path / "none")
    assert out[1].endswith("no run -> CANNOT TELL: no frames on disk")
    (tmp_path / "frames" / "CODE0").mkdir(parents=True)
    (tmp_path / "frames" / "CODE0" / "frames.json").write_text('{"error": "LoadError: x"}')
    out = pss.judge(VALID, rows, out_dir=tmp_path, frames_root=tmp_path / "frames")
    assert out[1].endswith("no run -> CANNOT TELL: LoadError: x")
    (tmp_path / "valid-01.course").write_bytes(b"another course")
    out = pss.judge(VALID, rows, out_dir=tmp_path, frames_root=tmp_path / "frames")
    assert out[1].endswith("does not match the manifest's sha256 -> CANNOT TELL")
    assert out[2] == "valid: 0 agree, 0 disagree, 1 cannot tell, of 1"


# --- Uploading and the plan ----------------------------------------------------------------

def test_an_upload_keeps_known_codes_stops_at_its_limit_and_saves_after_each() -> None:
    picks = [p for p in map(pss.describe, (NEWLY_VALID, NEWLY_INVALID)) if p is not None]
    dry, files = pss.publish(picks, known={})
    assert [(row["name"], row["code"], row["declared"]) for row in dry] == [
        ("valid-01", None, "valid"), ("invalid-01", None, "invalid")]
    assert [hashlib.sha256(files[str(row["file"])]).hexdigest() for row in dry] == [
        row["sha256"] for row in dry]
    assert [row["checker"] for row in dry] == ["valid", "invalid"]

    sent: list[bytes] = []
    saved: list[list[object]] = []

    def upload(data: bytes) -> str:
        sent.append(data)
        return f"NEW{len(sent)}"

    rows, _ = pss.publish(picks, known={str(dry[0]["sha256"]): "KEPT"}, upload=upload,
                          save=lambda rows, files: saved.append([r["code"] for r in rows]))
    assert [row["code"] for row in rows] == ["KEPT", "NEW1"]
    assert sent == [files["invalid-01.course"]] and saved == [["KEPT", "NEW1"]]
    rows, _ = pss.publish(picks, known={}, upload=upload, limit=1)
    assert [row["code"] for row in rows] == ["NEW2", None]


def test_the_night_accepts_the_plan_and_each_round_has_its_judge() -> None:
    rounds = load_plan(PLAN, repeat=False, seed=0).rounds
    assert all(isinstance(r, ProbeRound) for r in rounds)
    assert [(r.name, r.judge, r.runs) for r in rounds] == [
        ("step-sample-valid", "scripts.probe_step_sample --judge valid", 1),
        ("step-sample-invalid", "scripts.probe_step_sample --judge invalid", 1),
    ]
    codes = [code for r in rounds for code in r.probe]
    assert len(set(codes)) == len(codes) <= pss.MAX_UPLOADS
    assert [len(r.probe) <= pss.PICKS[status]
            for r, status in zip(rounds, (VALID, INVALID), strict=True)] == [True, True]
