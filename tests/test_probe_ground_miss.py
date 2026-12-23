# Path: traxgen/tests/test_probe_ground_miss.py
"""Offline tests for scripts/probe_ground_miss.py (s59-t79): no network, no emulator.

Each test's first comment says what it would catch. Three ideas used here, for a reader new
to them. A *fake* stands in for something slow or outside the test's reach: an upload here
is a function that only writes down what it was sent. A *fixture* is setup that pytest runs
for every test naming it as an argument: `uploaded` points the probe at a temporary folder
and swaps in the fake upload, so a test that runs the whole command (`main`) cannot touch
the saved manifest or the network. A *drawn run* is a run folder made up for the test:
`play` paints a trail onto a plain frame and writes the record the phone would have left,
and the real trail reader then reads it, so the test covers the reading and the judging
together.
"""

from __future__ import annotations

import hashlib
import json
import re
from dataclasses import replace
from pathlib import Path

import pytest
from PIL import Image, ImageDraw

import scripts.probe_ground_miss as pgm
import scripts.probe_step_turned as pst
from scripts.night import ProbeRound, load_plan
from tests.test_probe_step_turned import aged, as_found
from traxgen.android import DEFAULT_SCREENSHOT_DIR, PLACEMENT_KEY
from traxgen.domain import Course
from traxgen.graph import placed_tiles
from traxgen.heights import tile_heights
from traxgen.hex import HexVector
from traxgen.parser import parse_course
from traxgen.plates import BASEPLATE_LAYER_KINDS
from traxgen.serializer import Writer, serialize_course, serialize_layer
from traxgen.track_graph import TrackStatus, check_course
from traxgen.trail import COLUMN_PX, DROPS, drop_column, piece_point, screen_point
from traxgen.types import TileKind

REPO = Path(pgm.__file__).resolve().parents[1]
PLAN = REPO / "scripts" / "night_plans" / "s59-ground-miss.json"
REPORT = (REPO / "allostatik" / "knowledge" / "task_reports"
          / "2026-12-22-s59-t79-ground-miss-control.md")
SHOTS = Path(DEFAULT_SCREENSHOT_DIR)
# Each original's deliver folder and course file, and the trail its own saved run left on
# the piece after its CATCH (`Seen.ground_px`).
DELIVER = {"T4345FD3PA": ("20261218-125727", "c4.course", 558),
           "K2VFHAFPEO": ("20261220-034421", "c3.course", 146),
           "JQAOFUC5K8": ("20261218-142035", "c1.course", 276)}
EACH = pytest.mark.parametrize("t", pgm.TWINS, ids=[t.code for t in pgm.TWINS])
WHITE, PALE = {PLACEMENT_KEY: "active"}, {PLACEMENT_KEY: "inactive"}


def pieces(course: Course) -> set[tuple[str, int, int, int, int]]:
    """Every tile as (kind, y, x, rotation, height)."""
    heights = {(kind, cell): h for kind, cell, h in tile_heights(course)}
    return {(t.kind.name, t.world_pos.y, t.world_pos.x, t.hex_rotation,
             heights[t.kind, (t.world_pos.y, t.world_pos.x)]) for t in placed_tiles(course)}


def from_the_level_on(course: Course) -> bytes:
    """The course file from its level's first byte to its last: the level with the launch
    pad and the drop piece on it, then every rail, pillar and wall. The file lists the
    baseplates first, so everything a ground change may touch comes before this."""
    [level] = [la for la in course.layer_construction_data
               if la.layer_kind not in BASEPLATE_LAYER_KINDS]
    w = Writer()
    serialize_layer(w, course.header.version, level)
    data = serialize_course(course)
    assert data.count(bytes(w.buf)) == 1
    return data[data.index(bytes(w.buf)):]


@EACH
def test_each_twin_s_level_is_its_original_s_byte_for_byte(t: pgm.Twin) -> None:
    # Catches a twin whose level, launch pad, drop piece, rail or pillar differs from the
    # course seen to drop its marble: then the drop is no longer known to work.
    was, (course, _) = t.original(), t.build()
    tail = from_the_level_on(was)
    assert len(tail) > 100 and serialize_course(course).endswith(tail)
    above = {p for p in pieces(was) if p[4] > 0}
    assert {p for p in pieces(course) if p[4] > 0} == above
    assert {p[0] for p in above} in ({"STARTER", "SPIRAL"}, {"STARTER", "DROP"})


@EACH
def test_each_twin_changes_one_ground_piece_the_goal_and_only_its_cell(t: pgm.Twin) -> None:
    # Catches a second ground piece moved or turned, a goal turned on the way, and a title
    # that still carries the project's name (each original's does).
    was, (course, wrong) = t.original(), t.build()
    goal = pgm.ground_goal(was)
    stood = (goal.kind.name, goal.world_pos.y, goal.world_pos.x, goal.hex_rotation, 0)
    assert wrong == []
    assert pieces(was) - pieces(course) == {stood}
    assert pieces(course) - pieces(was) == {(goal.kind.name, *t.goal_to, goal.hex_rotation, 0)}
    assert course.meta_data.title == f"ground-miss-{t.name}"
    assert b"traxgen" in serialize_course(was) and b"traxgen" not in serialize_course(course)
    assert replace(course.meta_data, title="") == replace(was.meta_data, title="")


@EACH
def test_the_checker_refuses_each_twin_for_the_ground_route_alone(t: pgm.Twin) -> None:
    # Catches a twin the checker calls VALID, and one refused for anything but the track
    # ending in the open on the cell where the goal stood.
    was, (course, _) = t.original(), t.build()
    verdict, stood = check_course(course), pgm.ground_goal(was).world_pos
    assert check_course(was).status is TrackStatus.VALID
    assert verdict.status is TrackStatus.INVALID
    assert verdict.reason == "dead end: nothing behind this doorway"
    assert verdict.at is not None and verdict.at.cell == stood and verdict.at.height == 0
    assert pgm.run_off(course)[0] == stood


@EACH
def test_the_goal_stands_clear_of_everything_the_marble_reaches(t: pgm.Twin) -> None:
    # Catches a goal set down where a marble off the track could roll into it, or near
    # enough for a trail's end to read as in it (45 px): the module's docstring says 250 px.
    course, _ = t.build()
    goal = pgm.ground_goal(course)
    at = piece_point(goal.kind, t.goal_to)
    reach = [screen_point((c.y, c.x)) for c in pgm.run_off(course, pgm.REACH_CELLS)]
    reach += [piece_point(kind, cell, h) for kind, cell, h in tile_heights(course)
              if cell != t.goal_to]
    assert min((at[0] - x) ** 2 + (at[1] - y) ** 2 for x, y in reach) ** 0.5 > 250
    assert all(HexVector(*t.goal_to).distance_to(c) >= pgm.CLEAR_CELLS
               for c in pgm.run_off(course, pgm.REACH_CELLS))


def test_a_goal_left_on_the_track_or_in_the_marble_s_way_is_no_board() -> None:
    # Catches the two boards that test nothing: the original itself (its goal where it
    # stood, VALID), and a goal moved along the line the marble runs off on.
    t = pgm.TWINS[1]
    stood = pgm.ground_goal(t.original()).world_pos
    _, wrong = replace(t, goal_to=(stood.y, stood.x)).build()
    assert any(line.startswith("the checker reads VALID ") for line in wrong)
    third = pgm.run_off(t.build()[0], 3)[2]
    _, wrong = replace(t, goal_to=(third.y, third.x)).build()
    assert wrong == [f"the goal stands {n} cells from ({c.y}, {c.x}), in the marble's way off "
                     "the track: under 3"
                     for n, c in zip((2, 1, 0, 1), pgm.run_off(t.build()[0], 4), strict=True)]


def test_the_crowding_guard_leaves_out_the_catch_and_nothing_else() -> None:
    # Catches a guard that stopped looking at the goal or the ground track: every line
    # probe_step_turned's guard gives for a twin is the CATCH under its level.
    for t in pgm.TWINS:
        course, _ = t.build()
        assert pgm.crowded(course) == []
        assert pst.crowded(course) and all(
            line.startswith("CATCH ") for line in pst.crowded(course))
    # PJ3DLR5LS2's goal stands 20.6 px from its raised pad: the guard still refuses it.
    assert pgm.crowded(pst.TURNED[0].original()) == pst.crowded(pst.TURNED[0].original())


def test_the_packed_originals_are_deliver_s_uploaded_files() -> None:
    # Catches a twin built from bytes that were never the played course.
    if not (SHOTS / "deliver" / DELIVER["JQAOFUC5K8"][0]).exists():
        pytest.skip("the deliver records are under screenshots/, not on this machine")
    for t in pgm.TWINS:
        stamp, name, _ = DELIVER[t.code]
        folder = SHOTS / "deliver" / stamp
        on_disk = (folder / name).read_bytes()
        [row] = [r for r in json.loads((folder / "deliver.json").read_text())["rows"]
                 if r.get("code") == t.code]
        assert t.sha256 == row["sha256"] == hashlib.sha256(on_disk).hexdigest()
        assert serialize_course(t.original()) == on_disk


# --- Uploading: the shape of probe_step_turned's tests since s59-t73 --------------------------

def test_publish_uploads_each_course_once_and_never_a_refused_one(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    # Catches a second upload of a course that has a code, and an upload of a refused board.
    sent: list[bytes] = []
    saves: list[list[str | None]] = []

    def upload(data: bytes) -> str:
        sent.append(data)
        return f"NEWCODE{len(sent):03d}"

    dry, files = pgm.publish([])
    assert sent == [] and [row["code"] for row in dry] == [None, None, None]
    assert all(not row["wrong"] and row["checker"] == "invalid" for row in dry)
    rows, _ = pgm.publish([{**dry[0], "code": "KEPTCODE01"}], upload,
                          lambda rows, files: saves.append([r["code"] for r in rows]))
    assert [row["code"] for row in rows] == ["KEPTCODE01", "NEWCODE001", "NEWCODE002"]
    assert sent == [files[dry[1]["file"]], files[dry[2]["file"]]]
    assert saves == [["KEPTCODE01", "NEWCODE001", None], ["KEPTCODE01", "NEWCODE001", "NEWCODE002"]]
    assert all(b"traxgen" not in data for data in files.values())  # no project name goes out
    rows, _ = pgm.publish(rows, upload)
    assert len(sent) == 2
    monkeypatch.setattr(pgm, "crowded", lambda course: ["a goal under its pad"])
    rows, _ = pgm.publish([], upload)
    assert len(sent) == 2 and all(row["code"] is None and row["wrong"] for row in rows)


@pytest.fixture
def uploaded(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> list[bytes]:
    """`main` pointed at an empty temporary folder, with an upload that only writes down what
    it was sent and answers MADEUP001, MADEUP002 and so on. The list is what it was sent."""
    monkeypatch.setattr(pgm, "OUT_DIR", tmp_path / "ground_miss")
    monkeypatch.setattr(pgm, "MANIFEST", tmp_path / "ground_miss" / "manifest.json")
    sent: list[bytes] = []

    def upload(data: bytes) -> tuple[str, int]:
        sent.append(data)
        return f"MADEUP{len(sent):03d}", 1

    monkeypatch.setattr("traxgen.uploader.upload_course_with_retry", upload)
    return sent


def test_upload_saves_each_new_code_and_a_run_with_nothing_to_upload_writes_nothing(
    uploaded: list[bytes], monkeypatch: pytest.MonkeyPatch
) -> None:
    # Catches a first upload that does not save its code, and a run that uploads nothing yet
    # writes the manifest or a course file again, even with the bytes it already held.
    assert pgm.main([]) == 0 and not pgm.OUT_DIR.exists()  # a plain run writes nothing
    assert pgm.main(["--upload"]) == 0
    rows = json.loads(pgm.MANIFEST.read_text())["courses"]
    assert [row["code"] for row in rows] == ["MADEUP001", "MADEUP002", "MADEUP003"]
    assert [(pgm.OUT_DIR / row["file"]).read_bytes() for row in rows] == uploaded
    assert [row["sha256"] for row in rows] == [hashlib.sha256(d).hexdigest() for d in uploaded]
    assert sorted(p.name for p in pgm.OUT_DIR.iterdir()) == sorted(
        ["manifest.json", *(row["file"] for row in rows)])

    def refuse(data: bytes) -> tuple[str, int]:
        raise AssertionError("every course has a code: nothing may be uploaded")

    monkeypatch.setattr("traxgen.uploader.upload_course_with_retry", refuse)
    before = aged(pgm.OUT_DIR)
    assert pgm.main(["--upload"]) == 0 and pgm.main([]) == 0
    assert as_found(pgm.OUT_DIR) == before


def test_a_board_that_builds_other_bytes_keeps_its_stored_code_and_file(
    uploaded: list[bytes], capsys: pytest.CaptureFixture[str]
) -> None:
    # Catches a stored code or its uploaded file lost once the board builds other bytes, that
    # board uploaded a second time, and a course with no code yet left without one.
    assert pgm.main(["--upload"]) == 0
    held = json.loads(pgm.MANIFEST.read_text())["courses"]
    # The first course's stored upload is made one of other bytes than the board builds now.
    was = b"the bytes that were uploaded"
    held[0] = {**held[0], "sha256": hashlib.sha256(was).hexdigest(), "bytes": len(was)}
    (pgm.OUT_DIR / held[0]["file"]).write_bytes(was)
    pgm.MANIFEST.write_text(json.dumps({"courses": held}))
    before = aged(pgm.OUT_DIR)
    capsys.readouterr()
    refused = pgm.main(["--upload"])
    said = capsys.readouterr().out.splitlines()
    assert len(uploaded) == 3 and as_found(pgm.OUT_DIR) == before
    assert said[0].startswith("spiral-switch: ") and said[0].endswith("; code None")
    assert said[1].startswith("  board: the manifest holds code MADEUP001 for other bytes ")
    assert held[0]["sha256"] in said[1] and held[0]["file"] in said[1]
    assert refused == 2  # the exit code of a board that was refused
    # A second course has no code yet: it alone is uploaded, and the first row still stands.
    held[1] = {**held[1], "code": None}
    pgm.MANIFEST.write_text(json.dumps({"courses": held}))
    assert pgm.main(["--upload"]) == 2
    assert uploaded[3:] == [(pgm.OUT_DIR / held[1]["file"]).read_bytes()]
    assert json.loads(pgm.MANIFEST.read_text())["courses"] == [
        held[0], {**held[1], "code": "MADEUP004"}, held[2]]
    assert (pgm.OUT_DIR / held[0]["file"]).read_bytes() == was


# --- Reading drawn runs ------------------------------------------------------------------------

Point = tuple[float, float]


def along(a: Point, b: Point, share: float) -> Point:
    return (a[0] + share * (b[0] - a[0]), a[1] + share * (b[1] - a[1]))


def play(folder: Path, course: Course, *, top: float = 1.0, ground: str | None = "open",
         **meta: object) -> None:
    """A drawn run of a twin. On top of the level, a trail from beside the launch pad `top`
    of the way to the drop piece (1.0: into it; 0: none). On the ground, a trail out of the
    CATCH through the piece after it, then to `ground`: "open" ends it on the second cell
    past the track's end, "goal" runs it on into the goal, "short" stops it on the first
    cell past the track, None draws none."""
    tiles = list(tile_heights(course))
    [pad] = [screen_point(cell, h) for kind, cell, h in tiles if kind is TileKind.STARTER]
    [drop] = [drop_column(cell, h)[0] for kind, cell, h in tiles if kind in DROPS]
    [catch] = [screen_point(cell) for kind, cell, _ in tiles if kind is TileKind.CATCH]
    piece = screen_point(pgm.after_catch(course)[1])
    first, second = (screen_point((c.y, c.x)) for c in pgm.run_off(course))
    goal = pgm.ground_goal(course)
    before = Image.new("RGB", (2400, 1080), (40, 140, 190))
    last = before.copy()
    draw = ImageDraw.Draw(last)
    if top:
        draw.line([along(pad, drop, 0.3), along(pad, drop, top)], fill=(230, 40, 140), width=5)
    if ground is not None:
        route = [along(catch, piece, 0.45), piece, first]
        route += {"open": [second], "short": [],
                  "goal": [piece_point(goal.kind, (goal.world_pos.y, goal.world_pos.x))]}[ground]
        draw.line(route, fill=(230, 40, 140), width=5)
    folder.mkdir(parents=True)
    before.save(folder / "before.png")
    last.save(folder / "after_00.png")
    (folder / "frames.json").write_text(json.dumps({"frames": 1, **meta}))


def outcome_of(course: Course, run: Path) -> tuple[str, str | None]:
    """A drawn run's reading by the real reader, and the outcome it supports."""
    reading = pst.read_one(course, run)
    seen = pgm.look(course, run) if reading.word in (pst.FINISHED, pst.MISSED,
                                                     pst.CANNOT_TELL) else None
    return reading.word, pgm.run_outcome(reading.word, seen)


@EACH
def test_a_drawn_drop_and_ground_miss_reads_missed_on_each_board(
    t: pgm.Twin, tmp_path: Path
) -> None:
    # Catches a board on which the reader cannot read its own expected play: a marble that
    # drops, runs the ground track and stops in the open must read missed, outcome a. A
    # burst that fired must not turn it into a finish.
    course, _ = t.build()
    play(tmp_path / "far", course, **WHITE, finish="finished", finish_sparkles=30)
    play(tmp_path / "near", course, ground="short", **WHITE)
    assert outcome_of(course, tmp_path / "far") == (pst.MISSED, "a")
    assert outcome_of(course, tmp_path / "near") == (pst.MISSED, "a")
    seen = pgm.look(course, tmp_path / "far")
    assert seen.ground_px >= 4 * pgm.GROUND_MIN
    kept = [line for line in seen.trails if not line.endswith(": no trail")]
    assert kept and all(re.fullmatch(
        r"(pad|catch) -?\d+,-?\d+: ends at \(\d+, \d+\), \d+\.\d px from goal "
        rf"\({t.goal_to[0]}, {t.goal_to[1]}\), \d+\.\d px from the drop piece's column", line)
        for line in kept)
    # The trail on the ground ends where it was drawn to, the second cell past the track:
    # 250 px or more from the goal, and as far from the drop piece's column as that cell is.
    # The column is restated here: the drop piece's point, and one cell step up the screen.
    figures = [tuple(float(n) for n in re.search(
        r", (\d+\.\d) px from goal .*, (\d+\.\d) px from the drop", line).groups())
        for line in kept]
    [(x, y)] = [screen_point(cell, h) for kind, cell, h in tile_heights(course) if kind in DROPS]
    second = pgm.run_off(course)[1]
    (ex, ey), (ux, uy) = screen_point((second.y, second.x)), COLUMN_PX
    up = max(0.0, min(1.0, ((ex - x) * ux + (ey - y) * uy) / (ux * ux + uy * uy)))
    to_column = ((ex - x - up * ux) ** 2 + (ey - y - up * uy) ** 2) ** 0.5
    assert max(goal for goal, _ in figures) > 250
    assert min(abs(column - to_column) for _, column in figures) < 6


def test_each_declared_outcome_from_a_drawn_run(tmp_path: Path) -> None:
    # Catches a finish that is not b, a pale button or a marble that never dropped read as
    # a miss (a), and a run with no trail or no frames counted as a reading.
    course, _ = pgm.TWINS[2].build()  # its goal is a basin, which takes a trail from any side
    drawn: dict[str, dict[str, object]] = {
        "a": WHITE,
        "b": {"ground": "goal", **WHITE},
        "c_no_trail": {"top": 0, "ground": None, **WHITE},
        "c_no_button": {},
        "d_pale": {**PALE, "finish": "finished"},
        "d_into_the_drop_only": {"ground": None, **WHITE},
        "none": {**WHITE, "error": "LoadError: never loaded"},
    }
    for name, how in drawn.items():
        play(tmp_path / name, course, **how)
    got = {name: outcome_of(course, tmp_path / name) for name in drawn}
    assert got == {
        "a": (pst.MISSED, "a"), "b": (pst.FINISHED, "b"),
        "c_no_trail": (pst.CANNOT_TELL, "c"), "c_no_button": (pst.CANNOT_TELL, "c"),
        "d_pale": (pst.REFUSED, "d"), "d_into_the_drop_only": (pst.CANNOT_TELL, "d"),
        "none": (pst.NO_RUN, None),
    }
    # A marble that stops on the level halfway to the drop piece: the reader sees a miss,
    # and it is the old planted miss again, d. Drawn on the first twin, whose launch pad
    # stands a whole cell step from its drop piece on screen.
    beside, _ = pgm.TWINS[0].build()
    play(tmp_path / "stopped", beside, top=0.5, ground=None, **WHITE)
    assert outcome_of(beside, tmp_path / "stopped") == (pst.MISSED, "d")
    assert pgm.look(beside, tmp_path / "stopped").ground_px == 0


@pytest.mark.parametrize(("runs", "outcome"), [
    (["a", "a"], "a"), (["c", "c"], "c"), (["d", "d"], "d"),
    (["a", "c"], "e"), (["a", "d"], "e"), (["c", "d"], "e"), (["a", "a", "c"], "e"),
    (["b", "b"], "b"), (["a", "b"], "b"), (["b"], "b"), (["a", "c", "b"], "b"),
    ([], "-"), (["a"], "-"), ([None, "a"], "-"), ([None, None], "-"),
    (["a", None, "a"], "a"),  # a play that did not load, played again
])
def test_which_declared_outcome_a_twin_s_plays_come_to(
    runs: list[str | None], outcome: str
) -> None:
    # Catches a miss claimed from one play, a majority taken from plays that differ, and a
    # finish on one play hidden behind "the plays differ".
    assert pgm.board_outcome(runs) == outcome


def test_the_judge_prints_each_run_its_trails_then_each_board_s_letter(tmp_path: Path) -> None:
    # Catches a run left out, a trail line missing, a board's letter claimed from one play,
    # and a board whose bytes the manifest does not hold read anyway.
    rows = [{**row, "code": code} for row, code in
            zip(pgm.publish([])[0], ("GROUND0001", "GROUND0002", "GROUND0003"), strict=True)]
    frames = tmp_path / "frames"
    first, second, third = (t.build()[0] for t in pgm.TWINS)
    play(frames / "GROUND0001", first, **WHITE)
    play(frames / "GROUND0001" / "run_1", first, ground="short", **WHITE)
    play(frames / "GROUND0002", second, **WHITE)
    play(frames / "GROUND0002" / "run_1", second, top=0, ground=None, **WHITE)
    play(frames / "GROUND0003", third, ground="goal", **WHITE, finish="not_finished")
    out = pgm.judge(rows, frames_root=frames)
    heads = [line for line in out if re.match(r"^\S+ GROUND000\d: ", line)]
    assert heads == [
        f"spiral-switch GROUND0001: (a) {pgm.HEADS['a']}: GROUND0001 a, run_1 a",
        f"drop-switch GROUND0002: (e) {pgm.HEADS['e']}: GROUND0002 a, run_1 c",
        f"pad-over-catch GROUND0003: (b) {pgm.HEADS['b']}: GROUND0003 b",
    ]
    assert out[0].startswith("spiral-switch GROUND0001 [GROUND0001] white button; trail: ")
    assert out[0].endswith("-> missed")
    assert out[1].startswith("spiral-switch GROUND0001 [GROUND0001] trail 1: pad -1,-1: ")
    ground = [line for line in out if "] on the ground: " in line]
    assert len(ground) == 5 and ground[0].endswith(
        "px of trail on the SWITCH_LEFT after the CATCH (the marble dropped at 40 or more) "
        "-> (a)")
    assert " on the ground: 0 px of trail on the SWITCH_LEFT " in ground[3]
    assert out[-6:] == [
        f"(a) {pgm.HEADS['a']}: spiral-switch GROUND0001",
        f"(b) {pgm.HEADS['b']}: pad-over-catch GROUND0003",
        f"(c) {pgm.HEADS['c']}: none", f"(d) {pgm.HEADS['d']}: none",
        f"(e) {pgm.HEADS['e']}: drop-switch GROUND0002", f"(-) {pgm.HEADS['-']}: none",
    ]
    stale = [{**rows[0], "sha256": "0" * 64}, *rows[1:]]
    again = pgm.judge(stale, frames_root=frames)
    assert again[0] == ("spiral-switch: no board to read: the manifest holds no code for "
                        "these bytes")
    assert again[-1] == f"(-) {pgm.HEADS['-']}: spiral-switch"
    once = pgm.judge(rows, frames_root=tmp_path / "never-played")
    assert once[0] == f"spiral-switch GROUND0001: (-) {pgm.HEADS['-']}: no run on disk"


def test_the_trail_on_the_ground_tells_a_saved_drop_from_a_saved_bounce() -> None:
    # Catches a count that no longer tells a marble that dropped from one that did not, on
    # real frames: the three originals' own runs, and OFCZ3TSZ3I, whose marble bounced back
    # off its drop piece (s58-t15). The figures are the ones GROUND_MIN's comment gives.
    bounced = SHOTS / "level_miss" / "drop_rail_rises.course"
    if not (bounced.exists() and (SHOTS / "finish_frames" / "OFCZ3TSZ3I").exists()):
        pytest.skip("the saved runs are under screenshots/, not on this machine")
    for t in pgm.TWINS:
        stamp, _, px = DELIVER[t.code]
        assert pgm.look(t.original(), SHOTS / "deliver" / stamp / t.code).ground_px == px
    never = pgm.look(parse_course(bounced.read_bytes()), SHOTS / "finish_frames" / "OFCZ3TSZ3I")
    assert never.ground_px == 0 and pgm.GROUND_MIN == 40


# --- The night plan ---------------------------------------------------------------------------

def test_the_night_reads_the_plan_three_codes_twice_then_this_judge() -> None:
    # Catches a plan the night refuses, a board left out or played once, and a round read
    # by another judge.
    [rnd] = load_plan(PLAN, repeat=False, seed=0).rounds
    assert isinstance(rnd, ProbeRound)
    assert (rnd.name, rnd.runs, rnd.judge, len(set(rnd.probe)), rnd.plays) == (
        "ground-miss", 2, "scripts.probe_ground_miss --judge", 3, 6)


def test_the_plan_names_the_manifest_s_codes_for_the_bytes_built_now() -> None:
    # Catches a plan that plays a code no manifest holds, and a manifest whose codes are for
    # other bytes than the twins build now.
    if not pgm.MANIFEST.exists():
        pytest.skip("the manifest is under screenshots/, not on this machine")
    [rnd] = load_plan(PLAN, repeat=False, seed=0).rounds
    held = json.loads(pgm.MANIFEST.read_text())["courses"]
    assert list(rnd.probe) == [row["code"] for row in held]
    assert [row["sha256"] for row in held] == [row["sha256"] for row in pgm.publish([])[0]]
    assert all((pgm.OUT_DIR / row["file"]).read_bytes() == data for row, data in
               zip(held, pgm.publish([])[1].values(), strict=True))


def test_the_plan_declares_the_task_s_outcomes_word_for_word() -> None:
    # Catches a plan whose declared outcomes drifted from the ones the task's report wrote
    # down before any play.
    opened = next(line for line in REPORT.read_text().splitlines()
                  if line.startswith("- **Outcomes declared before any live run:**"))
    outcomes = dict(re.findall(r"\(([a-e])\) (.*?)(?= \([a-e]\) |$)", opened))
    assert sorted(outcomes) == list("abcde") and sorted(pgm.HEADS) == list("-abcde")
    [rnd] = load_plan(PLAN, repeat=False, seed=0).rounds
    assert all(f"({k}) {outcomes[k]}" in rnd.declared for k in "abcde")
