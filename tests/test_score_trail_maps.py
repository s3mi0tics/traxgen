"""Offline tests for scripts/score_trail_maps.py's maps and summary arithmetic (s56-t1)."""

from __future__ import annotations

import json
import math
from pathlib import Path

import pytest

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
    summary,
)
from traxgen.ring_board import STANDARD_SQUARE_SCREEN
from traxgen.trail import IN_GOAL_PX, RAISE_PX, piece_point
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
