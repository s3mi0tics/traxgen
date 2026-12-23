"""Offline tests for scripts/score_trail_maps.py's maps and summary arithmetic (s56-t1),
and for the reader being left as it was after a map is tried (s59-t80)."""

from __future__ import annotations

import json
import math
import subprocess
import sys
from pathlib import Path

import pytest
from PIL import Image, ImageDraw

import traxgen.trail as trail
from scripts.score_trail_maps import (
    DATASET,
    DELIVER,
    FINISH_FRAMES,
    HEIGHT_CASES,
    LEVEL_DELIVER_1,
    LEVEL_DELIVERS,
    PIECE_CENTRE,
    RING_CENTROID,
    ROOT,
    Run,
    Score,
    flips,
    labelled_runs,
    score,
    summary,
    use_map,
)
from traxgen import ring_board
from traxgen.boards import STANDARD_SQUARE
from traxgen.hex import HEX_DIRECTIONS, HexVector
from traxgen.layout import build_course, world_placements
from traxgen.ring_board import STANDARD_SQUARE_SCREEN
from traxgen.serializer import serialize_course
from traxgen.trail import COLUMN_PX, IN_GOAL_PX, RAISE_PX, FinishLabel, TrailEnd, piece_point
from traxgen.types import TileKind


def _run(name: str, label: bool) -> Run:
    p = Path("x")
    return Run(name, "test", p, p, p, label)


def test_the_reader_still_runs_on_the_ring_centroid_map() -> None:
    """s56-t1 measured the piece-centre map and did not ship it: one point per cell
    cannot hold a goal rail whose drawn centre moves with its rotation. The script's
    RING_CENTROID must stay what the library ships, constants included."""
    assert RING_CENTROID.affine == STANDARD_SQUARE_SCREEN
    assert RING_CENTROID.in_goal_px == IN_GOAL_PX
    assert RING_CENTROID.raise_px == RAISE_PX


def test_summary_counts_a_false_finish_and_takes_each_runs_nearest_end() -> None:
    scores = [
        Score(_run("a", True), True, (12.0, 40.0)),
        Score(_run("b", True), True, (20.0,)),
        Score(_run("c", False), True, (25.0,)),  # a false finish
        Score(_run("d", False), False, (60.0,)),
        Score(_run("e", False), None, ()),  # unread: no distance
    ]
    assert summary(scores) == {
        "runs": 5,
        "false_finishes": 1,
        "finished_max": 20.0,
        "finished_median": 16.0,
        "missed_min": 25.0,
    }


def test_flips_names_only_runs_whose_verdict_changed() -> None:
    a = [Score(_run("x", True), True, ()), Score(_run("y", False), False, ())]
    b = [Score(_run("x", True), True, ()), Score(_run("y", False), True, ())]
    assert flips(a, b) == [("y", False, True)]


def test_the_piece_centre_map_puts_each_cell_where_a_basin_is_drawn() -> None:
    """PIECE_CENTRE is where `trail.piece_point` draws a ground-level basin, at every
    cell, so a refit of BASIN_SCREEN moves it too (s59-t46: it held a copy of the numbers)."""
    (a, b, c), (d, e, f) = PIECE_CENTRE.affine
    for y, x in ((0, 0), (7, -4), (-6, 4), (3, 2), (-2, -5)):
        px, py = piece_point(TileKind.GOAL_BASIN, (y, x))
        assert math.isclose(a * y + b * x + c, px, abs_tol=1e-9)
        assert math.isclose(d * y + e * x + f, py, abs_tol=1e-9)


# --- The labelled runs are found from the root, not the working directory (s59-t76) ---


def _played(folder: Path) -> None:
    """A run's folder as `labelled_runs` needs it: one frame after play, and its count."""
    folder.mkdir(parents=True)
    (folder / "frames.json").write_text(json.dumps({"frames": 1}))
    (folder / "after_00.png").write_bytes(b"")
    (folder / "before.png").write_bytes(b"")


def _checkout_with_one_run_per_source(root: Path) -> list[str]:
    """Build one labelled run under each path the script reads; returns their names in
    the order `labelled_runs` gives them."""
    heights = root / HEIGHT_CASES
    heights.parent.mkdir(parents=True)
    case = {"name": "drop_side0", "code": "HEIGHT0001", "file": "h.course"}
    heights.write_text(json.dumps([case]))
    (heights.parent / "h.course").write_bytes(b"")
    _played(root / FINISH_FRAMES / "HEIGHT0001")

    _played(root / LEVEL_DELIVER_1 / "FTYBCZW3HO")
    (root / LEVEL_DELIVER_1 / "c1.course").write_bytes(b"")

    level = root / LEVEL_DELIVERS[0]
    _played(level / "LEVEL00002")
    (level / "l.course").write_bytes(b"")
    (level / "deliver.json").write_text(
        json.dumps({"rows": [{"code": "LEVEL00002", "file": "l.course"}]})
    )

    kept = root / "kept"  # the dataset names its files by absolute path, wherever they are
    _played(kept)
    (kept / "d.course").write_bytes(b"")
    dataset = root / DATASET
    dataset.parent.mkdir(parents=True)
    dataset.write_text(
        json.dumps(
            [
                {
                    "code": "DATASET003",
                    "course_path": str(kept / "d.course"),
                    "before": str(kept / "before.png"),
                    "last": str(kept / "after_00.png"),
                    "pads": [{"truth": "finished"}],
                }
            ]
        )
    )

    later = root / DELIVER / "20990101-000000"
    _played(later / "DELIVER004")
    (later / "m.course").write_bytes(b"")
    (later / "deliver.json").write_text(
        json.dumps(
            {
                "rows": [
                    {
                        "code": "DELIVER004",
                        "file": "m.course",
                        "verdict": "not finished",
                        "source": "by trail: 1 of 1 trails end outside a goal",
                    }
                ]
            }
        )
    )
    return ["drop_side0", "FTYBCZW3HO", "LEVEL00002", "DATASET003", "DELIVER004"]


def test_labelled_runs_are_read_from_the_root_whatever_the_working_directory(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Until s59-t76 every path was relative to the working directory, so from another
    folder the script found no runs and said nothing. One run under each path it reads:
    all five are found from another folder, each with files that can be opened from there."""
    root, elsewhere = tmp_path / "checkout", tmp_path / "elsewhere"
    elsewhere.mkdir()
    names = _checkout_with_one_run_per_source(root)

    monkeypatch.chdir(elsewhere)
    runs = list(labelled_runs(root))
    assert [r.name for r in runs] == names
    assert [r.label for r in runs] == [True, True, True, True, False]
    assert all(r.course.exists() and r.before.exists() and r.last.exists() for r in runs)

    monkeypatch.chdir(root)
    assert list(labelled_runs(root)) == runs


@pytest.mark.skipif(not (ROOT / DATASET).exists(), reason="no labelled runs on this machine")
def test_the_runs_on_this_machine_are_the_same_from_another_folder(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """With no root given, the root is the checkout this script is in."""
    monkeypatch.chdir(ROOT)
    here = list(labelled_runs())
    monkeypatch.chdir(tmp_path)
    assert here and list(labelled_runs()) == here


# --- Trying another map leaves the reader as it was (s59-t80) -------------------------

VERIFIED = FinishLabel.VERIFIED
PAD_CELL, GOAL_CELL = (-5, 2), (-5, 5)


def assert_reader_is_as_imported() -> None:
    """The reader's cut, raise and column have the values this file imported before any
    test ran, and its classes, enum members, module and screen map are the same objects.
    The map is held to `is` too: a reload of `ring_board` leaves an equal copy behind."""
    assert (trail.IN_GOAL_PX, trail.RAISE_PX, trail.COLUMN_PX) == (IN_GOAL_PX, RAISE_PX, COLUMN_PX)
    assert trail.FinishLabel is FinishLabel and trail.FinishLabel.VERIFIED is VERIFIED
    assert trail.TrailEnd is TrailEnd and trail.piece_point is piece_point
    assert sys.modules["traxgen.trail"] is trail
    assert ring_board.STANDARD_SQUARE_SCREEN is STANDARD_SQUARE_SCREEN


def one_trail_run(folder: Path, goal: TileKind, end: tuple[float, float]) -> Run:
    """A run on disk, labelled finished: a launch pad on PAD_CELL, a `goal` piece on
    GOAL_CELL, and one straight trail drawn from beside the pad to screen point `end`."""
    plates = [HexVector(y=y, x=x) for y, x in STANDARD_SQUARE]
    course = build_course(plate_world_positions=plates, tiles=world_placements(plates, [
        (TileKind.STARTER, HexVector(*PAD_CELL), 0),
        (goal, HexVector(*GOAL_CELL), 0),
    ]))
    pad = trail.screen_point(PAD_CELL)
    lead = 8 / math.dist(end, pad)  # the trail starts 8 px from the pad
    start = (pad[0] + lead * (end[0] - pad[0]), pad[1] + lead * (end[1] - pad[1]))
    before = Image.new("RGB", (2400, 1080), (40, 140, 190))
    last = before.copy()
    ImageDraw.Draw(last).line([start, end], fill=(230, 40, 140), width=5)
    before.save(folder / "before.png")
    last.save(folder / "last.png")
    (folder / "one.course").write_bytes(serialize_course(course))
    return Run(
        "one", "drawn", folder / "one.course", folder / "before.png", folder / "last.png", True
    )


def test_use_map_points_the_reader_at_a_map_only_inside_its_with() -> None:
    """Inside, the reader places cells by the map, with the map's cut and raise, and its
    cell step is the map's own shortest step. Outside, it is the reader as shipped."""
    (a, b, c), (d, e, f) = PIECE_CENTRE.affine
    with use_map(PIECE_CENTRE) as reader:
        cut, lift, stretch, column = (
            reader.IN_GOAL_PX, reader.RAISE_PX, reader.STRETCH_PX, reader.COLUMN_PX
        )
        assert reader.screen_point((3, 2)) == pytest.approx((a * 3 + b * 2 + c, d * 3 + e * 2 + f))
        assert (cut, lift) == (PIECE_CENTRE.in_goal_px, PIECE_CENTRE.raise_px)
        origin = reader.screen_point((0, 0))
        steps = [math.dist(origin, reader.screen_point(step)) for step in HEX_DIRECTIONS]
        assert stretch == pytest.approx(min(steps))
        assert math.hypot(*column) == pytest.approx(stretch)
    assert_reader_is_as_imported()


def test_use_map_puts_the_reader_back_when_the_work_inside_fails() -> None:
    """A read that raises inside the `with` must not leave the reader on the map tried."""
    with pytest.raises(RuntimeError, match="the read failed"), use_map(PIECE_CENTRE):
        raise RuntimeError("the read failed")
    assert_reader_is_as_imported()


def test_score_reads_under_the_map_it_is_given_and_leaves_the_reader_as_it_was(
    tmp_path: Path,
) -> None:
    """Both maps place a basin where it is drawn (s59-t39), so only their cut differs
    there: a trail that stops 36 px short of the basin is in the goal by the ring-centroid
    map's 45 px and out of it by the piece-centre map's 28 px."""
    basin, pad = piece_point(TileKind.GOAL_BASIN, GOAL_CELL), trail.screen_point(PAD_CELL)
    short = 36 / math.dist(basin, pad)
    end = (basin[0] + short * (pad[0] - basin[0]), basin[1] + short * (pad[1] - basin[1]))
    run = one_trail_run(tmp_path, TileKind.GOAL_BASIN, end)

    [old], [new] = score([run], RING_CENTROID), score([run], PIECE_CENTRE)

    assert (old.finished, new.finished) == (True, False)
    assert old.distances == new.distances == (pytest.approx(36, abs=4),)
    assert_reader_is_as_imported()


# --- The suite's own check: a test that leaves the reader changed fails, by name ------
#     (`reader_left_as_found` in tests/conftest.py, s59-t80)

PLANTED = '''\
import importlib
import sys
import types

import traxgen.trail as trail
from traxgen import ring_board

CUT, LABEL, MAP = trail.IN_GOAL_PX, trail.FinishLabel, ring_board.STANDARD_SQUARE_SCREEN


def test_sets_the_cut():
    trail.IN_GOAL_PX = float("inf")  # planted


def test_adds_a_name():
    trail.SECOND_CUT = 1.0  # planted


def test_reloads_the_reader():
    importlib.reload(trail)  # planted


def test_swaps_the_module():
    sys.modules["traxgen.trail"] = types.ModuleType("traxgen.trail")  # planted


def test_moves_the_map():
    ring_board.STANDARD_SQUARE_SCREEN = ((1.0, 0.0, 0.0), (0.0, 1.0, 0.0))  # planted


def test_patches_the_cut_and_pytest_puts_it_back(monkeypatch):
    monkeypatch.setattr(trail, "IN_GOAL_PX", 1.0)


def test_after_the_leaks_the_reader_is_the_one_the_run_started_with():
    assert trail.IN_GOAL_PX is CUT and not hasattr(trail, "SECOND_CUT")
    assert trail.FinishLabel is LABEL
    assert sys.modules["traxgen.trail"] is trail
    assert ring_board.STANDARD_SQUARE_SCREEN is MAP
'''
# Each leaking test, and what the check says it changed.
LEAKING = {
    "test_sets_the_cut": f"trail.IN_GOAL_PX: {IN_GOAL_PX!r} -> inf",
    "test_adds_a_name": "trail.SECOND_CUT was added",
    "test_reloads_the_reader": "names of trail hold new objects, as after a reload: ",
    "test_swaps_the_module": "Python has another module loaded as traxgen.trail",
    "test_moves_the_map": f"ring_board.STANDARD_SQUARE_SCREEN: {STANDARD_SQUARE_SCREEN!r} -> ",
}


def _run_planted(folder: Path, test_file: str) -> subprocess.CompletedProcess[str]:
    """Run `test_file` in its own pytest, under a copy of this suite's conftest and no
    other configuration. From the repo's root, so `traxgen` is this checkout's."""
    folder.mkdir()
    (folder / "pytest.ini").write_text("[pytest]\n")
    (folder / "conftest.py").write_text(Path(__file__).with_name("conftest.py").read_text())
    (folder / "test_planted.py").write_text(test_file)
    return subprocess.run(
        [sys.executable, "-m", "pytest", "-q", "-ra", "-p", "no:cacheprovider", str(folder)],
        cwd=ROOT, capture_output=True, text=True, check=False, timeout=600,
    )


@pytest.mark.integration
def test_a_test_that_leaves_the_reader_changed_fails_by_name(tmp_path: Path) -> None:
    """Five planted leaks (a value set, a name added, the module reloaded, the module
    swapped, the map moved) each fail their own test, named, at its teardown. The two tests
    after them pass: a monkeypatch is not a leak, and the reader they see is the one the
    run started with. With the planted lines taken out, the same file passes."""
    leaking = _run_planted(tmp_path / "planted", PLANTED)
    assert leaking.returncode == 1, leaking.stdout + leaking.stderr
    for name, what in LEAKING.items():
        assert f"ERROR at teardown of {name} " in leaking.stdout, leaking.stdout
        said = [line for line in leaking.stdout.splitlines() if line.startswith(
            f"test_planted.py::{name} left the trail reader changed: "
        )]
        assert len(said) == 1 and what in said[0], leaking.stdout
    assert "7 passed, 5 errors in" in leaking.stdout, leaking.stdout

    clean = "\n".join(
        "    pass" if line.endswith("# planted") else line for line in PLANTED.splitlines()
    )
    assert clean.count("    pass") == len(LEAKING)
    passing = _run_planted(tmp_path / "clean", clean)
    assert passing.returncode == 0, passing.stdout + passing.stderr
    assert "7 passed in" in passing.stdout, passing.stdout
