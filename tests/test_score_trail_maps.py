"""Offline tests for scripts/score_trail_maps.py's maps and summary arithmetic (s56-t1)."""

from __future__ import annotations

import math
from pathlib import Path

from scripts.score_trail_maps import PIECE_CENTRE, RING_CENTROID, Run, Score, flips, summary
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
