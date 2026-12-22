# Path: traxgen/tests/test_probe_step_turned.py
"""Offline tests for scripts/probe_step_turned.py (s59-t66, s59-t73): no network, no emulator.

Each test's first comment says what it would catch. Three ideas used here, for a reader new
to them. A *fake* stands in for something slow or outside the test's reach: `fake_reader`
answers for the trail reader, and an upload is a function that only writes down what it was
sent. *Injection* is how the fake gets in: the function under test takes the real thing as
an argument with a default (`read=read_one`, `upload=None`), and the test passes its own.
A *fixture* is setup that pytest runs for every test naming it as an argument: `uploaded`
points the probe at a temporary folder and swaps in the fake upload, so a test that runs the
whole command (`main`) cannot touch the saved manifest or the network. `monkeypatch` is
pytest's own fixture for such a swap, and it undoes the swap when the test ends.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
from dataclasses import replace
from pathlib import Path

import pytest
from PIL import Image, ImageDraw

import scripts.probe_step_sample as sample
import scripts.probe_step_turned as pst
from scripts.night import ProbeRound, load_plan
from scripts.probe_twins import Turn, same_course
from traxgen.android import PLACEMENT_KEY
from traxgen.boards import STANDARD_SQUARE
from traxgen.domain import Course
from traxgen.graph import placed_tiles
from traxgen.heights import tile_heights
from traxgen.hex import HexVector
from traxgen.route_search import Route, course_of
from traxgen.serializer import serialize_course
from traxgen.track_graph import check_course
from traxgen.trail import layout_and_hidden, screen_point
from traxgen.types import TileKind

REPO = Path(pst.__file__).resolve().parents[1]
PLAN = REPO / "scripts" / "night_plans" / "s59-step-turned.json"
FIRST_PLAN = REPO / "scripts" / "night_plans" / "s59-step-sample.json"
REPORT = (REPO / "allostatik" / "knowledge" / "task_reports"
          / "2026-12-20-s59-t66-step-turned-boards.md")
EACH = pytest.mark.parametrize("t", pst.TURNED, ids=[t.code for t in pst.TURNED])
F, M, R, CT, NR = pst.FINISHED, pst.MISSED, pst.REFUSED, pst.CANNOT_TELL, pst.NO_RUN


def pieces(course: Course) -> set[tuple[str, int, int, int, int]]:
    """Every tile as (kind, y, x, rotation, height)."""
    heights = {(kind, cell): h for kind, cell, h in tile_heights(course)}
    return {(t.kind.name, t.world_pos.y, t.world_pos.x, t.hex_rotation,
             heights[t.kind, (t.world_pos.y, t.world_pos.x)]) for t in placed_tiles(course)}


def rails(course: Course) -> set[frozenset[tuple[int, int, int]]]:
    """Every rail as its two ends, each (y, x, the world direction its side faces)."""
    world = {la.layer_id: la.world_hex_position for la in course.layer_construction_data}
    out = set()
    for rail in course.rail_construction_data:
        ends = []
        for e in (rail.exit_1_identifier, rail.exit_2_identifier):
            cell = world[e.retainer_id] + e.cell_local_hex_pos
            ends.append((cell.y, cell.x, (2 - e.side_hex_rot) % 6))  # edge s faces (2 - s) % 6
        out.add(frozenset(ends))
    return out


@EACH
def test_each_turned_course_is_its_original_turned_half_round(t: pst.Turned) -> None:
    # Catches a piece, a rotation, a height or a rail side that did not turn with the course.
    # The half turn is restated here without probe_twins: a cell (y, x) goes to (-y, -x)
    # plus the slide, and every rotation and rail side goes round by three.
    (dy, dx), original, (course, _) = t.shift, t.original(), t.build()
    assert pieces(course) == {(kind, dy - y, dx - x, (rot + 3) % 6, h)
                              for kind, y, x, rot, h in pieces(original)}
    assert rails(course) == {frozenset((dy - y, dx - x, (side + 3) % 6) for y, x, side in rail)
                             for rail in rails(original)}
    assert len(rails(course)) == 1 and len(pieces(course)) == 5


@EACH
def test_the_checker_reads_each_turned_course_as_its_original(t: pst.Turned) -> None:
    # Catches a turned course the checker asks different questions of, or one that fails the
    # set check, hides its goal from the reader, or crowds a lower piece.
    course, wrong = t.build()
    assert wrong == []
    assert same_course(t.original(), course, Turn(3, HexVector(*t.shift))) == []
    assert check_course(course).status is check_course(t.original()).status


def test_the_guard_refuses_each_original_and_accepts_each_turned_course() -> None:
    # Catches a guard that stops measuring from raised points, or whose cut has moved: the
    # three layouts the reader lost must be refused and their half turns accepted.
    first, _, third = pst.TURNED
    assert [pst.gaps(t.original())[0][:3] for t in pst.TURNED] == [
        (20.6, "GOAL_BASIN (-2, 4)", True), (24.4, "GOAL_RAIL (2, -3)", True),
        (32.0, "CURVE (1, -3)", False)]
    assert all(pst.crowded(t.original()) for t in pst.TURNED)
    assert all(pst.crowded(t.build()[0]) == [] for t in pst.TURNED)
    # PNDV98O5I7's original is refused for the CURVE under its pad, not for its goal: the
    # goal alone, 92.6 px from the nearest higher piece, would pass.
    assert min(g.px for g in pst.gaps(third.original()) if g.goal) == 92.6
    assert [min(g.px for g in pst.gaps(t.build()[0])) for t in pst.TURNED] == [
        110.0, 110.7, 96.7]
    assert pst.figures(first.build()[0]).startswith(
        "goal to each higher piece: STARTER (5, -5) 7 up 110.0 px, ")


def in_cell_order(course: Course) -> bytes:
    """The course's bytes with each layer's cells listed by cell, so two files that hold the
    same pieces and differ only in the order they list them come out alike."""
    return serialize_course(replace(course, layer_construction_data=tuple(
        replace(layer, cell_construction_datas=tuple(sorted(
            layer.cell_construction_datas,
            key=lambda c: (c.local_hex_position.y, c.local_hex_position.x))))
        for layer in course.layer_construction_data)))


@EACH
def test_s59_t64_s_row_builds_the_course_turned_here(t: pst.Turned) -> None:
    # Catches a note row that is another course than the one uploaded. The row, built as the
    # search builds a row, must hold the same pieces and rail, byte for byte once both files
    # list their pieces in one order. 7JYKF7CBWR's differs only in that order.
    course, _ = t.build()
    tiles = tuple((TileKind[kind], HexVector(*cell), rot) for kind, cell, rot in t.tiles)
    noted = course_of(Route(tiles, (t.rail,)), plate_offsets=STANDARD_SQUARE,
                      title=course.meta_data.title)
    assert in_cell_order(noted) == in_cell_order(course)
    assert (serialize_course(noted) == serialize_course(course)) is (t.code != "7JYKF7CBWR")


def test_the_packed_originals_are_the_sample_s_uploaded_files() -> None:
    # Catches a course turned from bytes that were never the played course.
    if not sample.MANIFEST.exists():
        pytest.skip("the step sample's manifest is not on this machine")
    rows = {row["code"]: row for row in json.loads(sample.MANIFEST.read_text())["courses"]}
    for t in pst.TURNED:
        on_disk = (sample.OUT_DIR / rows[t.code]["file"]).read_bytes()
        assert t.sha256 == rows[t.code]["sha256"] == hashlib.sha256(on_disk).hexdigest()
        assert serialize_course(t.original()) == on_disk


def test_publish_uploads_each_course_once_and_never_a_refused_one(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    # Catches a second upload of a course that has a code, and an upload of a refused board.
    sent: list[bytes] = []
    saves: list[list[str | None]] = []

    def upload(data: bytes) -> str:
        sent.append(data)
        return f"NEWCODE{len(sent):03d}"

    dry, files = pst.publish([])
    assert sent == [] and [row["code"] for row in dry] == [None, None, None]
    assert all(not row["wrong"] and row["checker"] in ("valid", "invalid") for row in dry)
    rows, _ = pst.publish([{**dry[0], "code": "KEPTCODE01"}], upload,
                          lambda rows, files: saves.append([r["code"] for r in rows]))
    assert [row["code"] for row in rows] == ["KEPTCODE01", "NEWCODE001", "NEWCODE002"]
    assert sent == [files[dry[1]["file"]], files[dry[2]["file"]]]
    assert saves == [["KEPTCODE01", "NEWCODE001", None], ["KEPTCODE01", "NEWCODE001", "NEWCODE002"]]
    assert all(b"traxgen" not in data for data in files.values())  # no project name goes out
    rows, _ = pst.publish(rows, upload)
    assert len(sent) == 2
    monkeypatch.setattr(pst, "crowded", lambda course: ["a goal under its pad"])
    rows, _ = pst.publish([], upload)
    assert len(sent) == 2 and all(row["code"] is None and row["wrong"] for row in rows)


LONG_AGO = 10**18  # 2001, in nanoseconds: a time no write in a test can stamp


@pytest.fixture
def uploaded(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> list[bytes]:
    """`main` pointed at an empty temporary folder, with an upload that only writes down what
    it was sent and answers MADEUP001, MADEUP002 and so on. The list is what it was sent."""
    monkeypatch.setattr(pst, "OUT_DIR", tmp_path / "step_turned")
    monkeypatch.setattr(pst, "MANIFEST", tmp_path / "step_turned" / "manifest.json")
    sent: list[bytes] = []

    def upload(data: bytes) -> tuple[str, int]:
        sent.append(data)
        return f"MADEUP{len(sent):03d}", 1

    monkeypatch.setattr("traxgen.uploader.upload_course_with_retry", upload)
    return sent


def as_found(folder: Path) -> dict[str, tuple[str, int]]:
    """Every file in `folder`: its bytes' sha256 and the time it was last written."""
    return {path.name: (hashlib.sha256(path.read_bytes()).hexdigest(), path.stat().st_mtime_ns)
            for path in sorted(folder.iterdir())}


def aged(folder: Path) -> dict[str, tuple[str, int]]:
    """`as_found`, after every file's time is set long ago: a file written again then shows a
    new time, even when it is written with the bytes it already held."""
    for path in folder.iterdir():
        os.utime(path, ns=(LONG_AGO, LONG_AGO))
    return as_found(folder)


def test_upload_saves_each_new_code_and_a_run_with_nothing_to_upload_writes_nothing(
    uploaded: list[bytes], monkeypatch: pytest.MonkeyPatch
) -> None:
    # Catches a first upload that does not save its code, and a run that uploads nothing yet
    # writes the manifest or a course file again, even with the bytes it already held.
    assert pst.main(["--upload"]) == 0
    rows = json.loads(pst.MANIFEST.read_text())["courses"]
    assert [row["code"] for row in rows] == ["MADEUP001", "MADEUP002", "MADEUP003"]
    assert [(pst.OUT_DIR / row["file"]).read_bytes() for row in rows] == uploaded
    assert [row["sha256"] for row in rows] == [hashlib.sha256(d).hexdigest() for d in uploaded]

    def refuse(data: bytes) -> tuple[str, int]:
        raise AssertionError("every course has a code: nothing may be uploaded")

    monkeypatch.setattr("traxgen.uploader.upload_course_with_retry", refuse)
    before = aged(pst.OUT_DIR)
    assert pst.main(["--upload"]) == 0 and pst.main([]) == 0
    assert as_found(pst.OUT_DIR) == before


def test_a_board_that_builds_other_bytes_keeps_its_stored_code_and_file(
    uploaded: list[bytes], capsys: pytest.CaptureFixture[str]
) -> None:
    # Catches a stored code or its uploaded file lost once the board builds other bytes, that
    # board uploaded a second time, and a course with no code yet left without one.
    assert pst.main(["--upload"]) == 0
    held = json.loads(pst.MANIFEST.read_text())["courses"]
    # The first course's stored upload is made one of other bytes than the board builds now.
    was = b"the bytes that were uploaded"
    held[0] = {**held[0], "sha256": hashlib.sha256(was).hexdigest(), "bytes": len(was)}
    (pst.OUT_DIR / held[0]["file"]).write_bytes(was)
    pst.MANIFEST.write_text(json.dumps({"courses": held}))
    before = aged(pst.OUT_DIR)
    capsys.readouterr()
    refused = pst.main(["--upload"])
    said = capsys.readouterr().out.splitlines()
    assert len(uploaded) == 3 and as_found(pst.OUT_DIR) == before
    assert said[0].startswith("valid-07-turn180: ") and said[0].endswith("; code None")
    assert said[1].startswith("  board: the manifest holds code MADEUP001 for other bytes ")
    assert held[0]["sha256"] in said[1] and held[0]["file"] in said[1]
    assert refused == 2  # the exit code of a board the guard refuses
    # A second course has no code yet: it alone is uploaded, and the first row still stands.
    held[1] = {**held[1], "code": None}
    pst.MANIFEST.write_text(json.dumps({"courses": held}))
    assert pst.main(["--upload"]) == 2
    assert uploaded[3:] == [(pst.OUT_DIR / held[1]["file"]).read_bytes()]
    assert json.loads(pst.MANIFEST.read_text())["courses"] == [
        held[0], {**held[1], "code": "MADEUP004"}, held[2]]
    assert (pst.OUT_DIR / held[0]["file"]).read_bytes() == was


def play(folder: Path, course: Course, reach: float, **meta: object) -> None:
    """A run on disk whose one trail runs from beside the pad `reach` of the way to the goal."""
    layout, _ = layout_and_hidden(course)
    sx, sy = screen_point(layout.pads[0][1], dict(layout.heights).get(layout.pads[0][1], 0))
    gx, gy = layout.goal_point(layout.goals[0])
    before = Image.new("RGB", (2400, 1080), (40, 140, 190))
    last = before.copy()
    ImageDraw.Draw(last).line(
        [(sx + 0.2 * (gx - sx), sy + 0.2 * (gy - sy)),
         (sx + reach * (gx - sx), sy + reach * (gy - sy))], fill=(230, 40, 140), width=5)
    folder.mkdir(parents=True)
    before.save(folder / "before.png")
    last.save(folder / "after_00.png")
    (folder / "frames.json").write_text(json.dumps({"frames": 1, **meta}))


def test_a_run_is_read_by_its_button_then_its_trail_and_never_by_its_burst(
    tmp_path: Path,
) -> None:
    # Catches a pale button read as a miss or a finish, a burst that decides, and a run that
    # did not load counted as a reading.
    course, _ = pst.TURNED[0].build()
    white = {PLACEMENT_KEY: "active"}
    play(tmp_path / "run_1", course, 1.0, **white, finish="not_finished", finish_sparkles=0)
    play(tmp_path / "run_2", course, 0.5, **white, finish="finished", finish_sparkles=24)
    play(tmp_path / "run_3", course, 1.0, **{PLACEMENT_KEY: "inactive"}, finish="finished")
    play(tmp_path / "run_4", course, 1.0, **white, error="LoadError: never loaded")
    play(tmp_path / "run_5", course, 1.0, finish="finished")  # no button reading at all
    play(tmp_path / "run_6", course, 1.0, **white)
    (tmp_path / "run_6" / "after_00.png").unlink()
    read = {run.name: pst.read_one(course, run) for run in pst.runs_of(tmp_path)}
    assert [r.word for r in read.values()] == [F, M, R, NR, CT, NR]
    assert read["run_1"].line.startswith(
        "[run_1] white button; trail: 1 of 1 trails end in a goal (pad 5,-5 ends ")
    assert read["run_1"].line.endswith(
        "px from goal (5, -6)); burst not_finished, 0 sparkles -> finished")
    assert read["run_2"].line.endswith("burst finished, 24 sparkles -> missed")
    assert "1 of 1 trails end outside a goal" in read["run_2"].line
    assert read["run_3"].line.startswith("[run_3] pale button; trail: no play to read;")
    assert "LoadError: never loaded" in read["run_4"].line
    assert read["run_5"].line.startswith("[run_5] button not read;")
    assert "run not read: FileNotFoundError" in read["run_6"].line


def test_the_runs_of_a_code_are_its_own_folder_then_each_numbered_one(tmp_path: Path) -> None:
    # Catches run_10 sorted before run_2, and a folder with no frames.json counted as a run.
    for name in (".", "run_2", "run_10", "run_1"):
        (tmp_path / name).mkdir(exist_ok=True)
        (tmp_path / name / "frames.json").write_text("{}")
    (tmp_path / "run_3").mkdir()
    assert [p.name for p in pst.runs_of(tmp_path)] == [tmp_path.name, "run_1", "run_2", "run_10"]
    assert pst.runs_of(tmp_path / "never-played") == []


@pytest.mark.parametrize(("words", "outcome"), [
    ([F, F], "a"), ([M, M], "b"), ([R, R], "c"),
    ([F, M], "d"), ([F, R], "d"), ([M, R], "d"), ([F, M, F], "d"),
    ([], "f"), ([F], "f"), ([M], "f"), ([F, CT], "f"), ([CT, NR], "f"),
    ([F, CT, F], "a"), ([NR, M, M], "b"),  # the one replay of a run that gave no result
])
def test_which_declared_outcome_a_turned_course_s_runs_come_to(
    words: list[str], outcome: str
) -> None:
    # Catches a finish claimed from one run, and runs called alike when one gave no result.
    assert pst.turned_outcome(words) == outcome


def fake_reader(words: dict[str, str]) -> object:
    """A reader that answers from `words`, keyed by code/run (or the code, for its own
    folder), in place of the trail reader."""
    def read(course: Course, run: Path) -> pst.Reading:
        key = run.name if run.parent.name == "frames" else f"{run.parent.name}/{run.name}"
        return pst.Reading(words[key], f"[{run.name}] made up -> {words[key]}")
    return read


def on_disk(root: Path, *labels: str) -> None:
    for label in labels:
        (root / label).mkdir(parents=True)
        (root / label / "frames.json").write_text("{}")


def test_the_turned_judge_prints_each_run_then_alike_then_the_outcomes(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # Catches runs reported alike without both being read, a missing outcome line, and a
    # board whose goal is hidden counted as a reading.
    rows = [{**row, "code": code} for row, code in
            zip(pst.publish([])[0], ("TURNED0001", "TURNED0002", "TURNED0003"), strict=True)]
    frames = tmp_path / "frames"
    on_disk(frames, "TURNED0001/run_1", "TURNED0001/run_2", "TURNED0002/run_1",
            "TURNED0002/run_2", "TURNED0003/run_1")
    read = fake_reader({"TURNED0001/run_1": F, "TURNED0001/run_2": F, "TURNED0002/run_1": F,
                        "TURNED0002/run_2": M, "TURNED0003/run_1": CT})
    out = pst.judge_turned(rows, frames_root=frames, read=read)
    assert out[:3] == [
        "valid-07-turn180 TURNED0001 [run_1] made up -> finished",
        "valid-07-turn180 TURNED0001 [run_2] made up -> finished",
        "valid-07-turn180 TURNED0001: its runs ended alike: run_1 finished, run_2 finished"]
    assert out[5] == ("valid-20-turn180 TURNED0002: its runs DIFFER: run_1 finished, "
                      "run_2 missed")
    assert out[7] == ("invalid-01-turn180 TURNED0003: fewer than two runs gave a result: "
                      "run_1 cannot tell")
    assert [line.split(": ")[-1] for line in out[8:]] == [
        "valid-07-turn180 TURNED0001", "none", "none", "valid-20-turn180 TURNED0002",
        "invalid-01-turn180 TURNED0003"]
    assert [line[:3] for line in out[8:]] == ["(a)", "(b)", "(c)", "(d)", "(f)"]
    stale = [{**rows[0], "sha256": "0" * 64}, *rows[1:]]
    assert pst.judge_turned(stale, frames_root=frames, read=read)[0] == (
        "valid-07-turn180: no board to read: the manifest holds no code for these bytes")
    monkeypatch.setattr(pst, "crowded", lambda course: ["goal drawn 20.6 px from its pad"])
    hidden = pst.judge_turned(rows, frames_root=frames, read=read)
    assert len(hidden) == 8 and hidden[3].startswith("(a)") and hidden[3].endswith(": none")
    assert hidden[0] == "valid-07-turn180: no board to read: goal drawn 20.6 px from its pad"


def test_three_runs_that_differ_are_still_d_and_its_line_promises_no_deciding_play(
    tmp_path: Path,
) -> None:
    # Catches a majority taken from three runs, and an outcome line that says a further play
    # decides when the judge lets none decide. The runs are XTTLUL934M's as played: two read
    # as misses, then one as a finish.
    rows = [{**row, "code": f"TURNED000{n}"} for n, row in enumerate(pst.publish([])[0], 1)]
    frames = tmp_path / "frames"
    on_disk(frames, "TURNED0001", "TURNED0001/run_1", "TURNED0001/run_2")
    read = fake_reader({"TURNED0001": M, "TURNED0001/run_1": M, "TURNED0001/run_2": F})
    out = pst.judge_turned(rows, frames_root=frames, read=read)
    assert out[3] == ("valid-07-turn180 TURNED0001: its runs DIFFER: TURNED0001 missed, "
                      "run_1 missed, run_2 finished")
    differ = next(line for line in out if line.startswith("(d) "))
    assert differ.endswith(": valid-07-turn180 TURNED0001")
    assert "Colby decides" in differ and "play decides" not in differ


@pytest.mark.parametrize(("first", "later", "said"), [
    (F, [F], pst.ALIKE), (M, [M], pst.ALIKE), (F, [NR, F], pst.ALIKE),
    (F, [M], pst.DIFFERENT), (M, [F], pst.DIFFERENT), (F, [R], pst.DIFFERENT),
    (F, [F, M], pst.DIFFERENT),
    (F, [], pst.NOT_TWICE), (None, [F], pst.NOT_TWICE), (None, [], pst.NOT_TWICE),
    (F, [CT], pst.NO_RESULT), (F, [NR], pst.NO_RESULT), (CT, [F], pst.NO_RESULT),
])
def test_what_a_first_play_and_its_later_runs_say_together(
    first: str | None, later: list[str], said: str
) -> None:
    # Catches a course played once counted as alike, a pale button taken for a miss, and a
    # run that gave no result compared as if it had.
    assert pst.second_verdict(first, later) == said


def test_the_second_judge_tells_the_first_play_from_the_later_ones(tmp_path: Path) -> None:
    # Catches the second play compared against anything but the first play's own frames:
    # the first play is the folder the first night recorded, wherever it sorts among the runs.
    data = serialize_course(pst.TURNED[0].original())
    (tmp_path / "one.course").write_bytes(data)
    rows = [{"name": f"valid-0{i}", "code": code, "file": "one.course",
             "sha256": hashlib.sha256(data).hexdigest()}
            for i, code in enumerate(("ONCE000001", "SAME000002", "DIFF000003", "LATE000004"), 1)]
    frames, night = tmp_path / "frames", tmp_path / "night"
    on_disk(frames, "ONCE000001", "SAME000002", "SAME000002/run_1", "DIFF000003",
            "DIFF000003/run_1", "LATE000004", "LATE000004/run_1")
    night.mkdir()
    (night / "round_01_probe.json").write_text(json.dumps({"ONCE000001": {}, "SAME000002": {}}))
    (night / "round_02_probe.json").write_text(
        json.dumps({"DIFF000003": {}, "LATE000004/run_1": {}}))
    first = pst.first_plays(night)
    assert first["LATE000004"] == "LATE000004/run_1" and first["ONCE000001"] == "ONCE000001"
    read = fake_reader({"ONCE000001": F, "SAME000002": M, "SAME000002/run_1": M,
                        "DIFF000003": F, "DIFF000003/run_1": M,
                        "LATE000004": R, "LATE000004/run_1": F})
    out = pst.judge_second(rows, first, out_dir=tmp_path, frames_root=frames, read=read)
    assert out == [
        "valid-01 ONCE000001: first [ONCE000001] made up -> finished => NOT PLAYED TWICE",
        "valid-02 SAME000002: first [SAME000002] made up -> missed | later [run_1] made up "
        "-> missed => ALIKE",
        "valid-03 DIFF000003: first [DIFF000003] made up -> finished | later [run_1] made up "
        "-> missed => DIFFERENT",
        "valid-04 LATE000004: first [run_1] made up -> finished | later [LATE000004] made up "
        "-> refused => DIFFERENT",
        "4 courses: 1 alike, 2 different, 1 not played twice, 0 cannot tell",
        "first plays: 3 finished, 1 missed",
    ]
    nothing = pst.judge_second(rows[:1], {}, out_dir=tmp_path, frames_root=frames, read=read)
    assert nothing[0].startswith("valid-01 ONCE000001: first: no run on disk | later ")
    assert nothing[0].endswith("=> NOT PLAYED TWICE")
    (tmp_path / "one.course").write_bytes(b"another course")
    changed = pst.judge_second(rows[:1], first, out_dir=tmp_path, frames_root=frames, read=read)
    assert changed[0].endswith("the course file is not the manifest's => CANNOT TELL")


def test_the_night_reads_the_plan_and_each_round_has_its_judge() -> None:
    # Catches a plan the night refuses, a round over 12 codes, a sample course left out or
    # played twice, and a round judged by the wrong judge.
    rounds = load_plan(PLAN, repeat=False, seed=0).rounds
    assert all(isinstance(r, ProbeRound) for r in rounds)
    assert [(r.name, r.runs, r.judge, len(r.probe)) for r in rounds] == [
        ("step-turned", 2, "scripts.probe_step_turned --judge turned", 3),
        ("step-sample-again-1", 1, "scripts.probe_step_turned --judge second", 12),
        ("step-sample-again-2", 1, "scripts.probe_step_turned --judge second", 12),
        ("step-sample-again-3", 1, "scripts.probe_step_turned --judge second", 12),
    ]
    again = [code for r in rounds[1:] for code in r.probe]
    played = [code for r in json.loads(FIRST_PLAN.read_text()) for code in r["probe"]]
    assert again == played and len(set(again)) == 36
    assert not set(rounds[0].probe) & set(again)


def test_the_plan_names_only_codes_in_the_two_manifests() -> None:
    # Catches a plan that plays a code no manifest holds, or a turned course left out.
    if not (pst.MANIFEST.exists() and sample.MANIFEST.exists()):
        pytest.skip("the manifests are under screenshots/, not on this machine")
    rounds = load_plan(PLAN, repeat=False, seed=0).rounds
    turned = json.loads(pst.MANIFEST.read_text())["courses"]
    drawn = json.loads(sample.MANIFEST.read_text())["courses"]
    assert list(rounds[0].probe) == [row["code"] for row in turned]
    assert [row["sha256"] for row in turned] == [row["sha256"] for row in pst.publish([])[0]]
    assert [code for r in rounds[1:] for code in r.probe] == [row["code"] for row in drawn]


def test_the_plan_declares_the_task_s_outcomes_word_for_word() -> None:
    # Catches a plan whose declared outcomes drifted from the ones the task's report wrote
    # down before any play.
    opened = next(line for line in REPORT.read_text().splitlines()
                  if line.startswith("- **Outcomes declared before any live run:**"))
    outcomes = dict(re.findall(r"\(([a-f])\) (.*?)(?= \([a-f]\) |$)", opened))
    assert sorted(outcomes) == list("abcdef")
    rounds = load_plan(PLAN, repeat=False, seed=0).rounds
    assert all(f"({k}) {outcomes[k]}" in rounds[0].declared for k in "abcdf")
    assert all(f"({k}) {outcomes[k]}" in r.declared for r in rounds[1:] for k in "ef")
    assert len({r.declared for r in rounds[1:]}) == 1
