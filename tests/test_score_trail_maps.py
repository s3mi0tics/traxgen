"""Offline tests for scripts/score_trail_maps.py's summary arithmetic (s56-t1)."""

from __future__ import annotations

from pathlib import Path

from scripts.score_trail_maps import RING_CENTROID, Run, Score, flips, summary
from traxgen.ring_board import STANDARD_SQUARE_SCREEN
from traxgen.trail import IN_GOAL_PX, RAISE_PX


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
