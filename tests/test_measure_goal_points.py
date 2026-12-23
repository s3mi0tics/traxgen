"""Offline tests for scripts/measure_goal_points.py's fitting and scoring (s57-t1).

Path: traxgen/tests/test_measure_goal_points.py
"""

from __future__ import annotations

import math
from pathlib import Path

import scripts.measure_goal_points as mgp
import traxgen.trail as trail
from scripts.measure_goal_points import (
    FIT_PX,
    GoalEnd,
    critical,
    fit_points,
    margin,
    zero_points,
)
from scripts.score_trail_maps import PIECE_CENTRE, RING_CENTROID
from tests.test_score_trail_maps import GOAL_CELL, assert_reader_is_as_imported, one_trail_run
from traxgen.types import TileKind

RAIL0 = ("GOAL_RAIL", 0)
RAIL3 = ("GOAL_RAIL", 3)


def end(
    run: str, label: bool, offset: tuple[float, float], key=RAIL0, *, against=False, handed=False
) -> GoalEnd:
    return GoalEnd(run, label, key, offset, against, handed)


def test_the_point_is_the_median_of_finished_goal_ends_only() -> None:
    """Misses, handed-on ends and ends past FIT_PX do not move the point."""
    ends = [
        end("a", True, (-6.0, -4.0)),
        end("b", True, (-8.0, -2.0)),
        end("c", True, (-7.0, -3.0)),
        end("d", True, (-7.0, -3.0), key=RAIL3),
        end("m", False, (-33.0, -4.0)),
        end("h", True, (90.0, 0.0), handed=True),
        end("far", True, (FIT_PX + 1, 0.0)),
    ]
    assert fit_points(ends) == {RAIL0: (-7.0, -3.0), RAIL3: (-7.0, -3.0)}


def test_leaving_a_run_out_removes_its_ends_from_the_fit() -> None:
    ends = [end("a", True, (0.0, 0.0)), end("b", True, (10.0, 0.0)), end("b", True, (10.0, 2.0))]
    assert fit_points(ends, leave_out="b") == {RAIL0: (0.0, 0.0)}
    assert RAIL3 not in fit_points(ends, leave_out="b")


def test_a_finished_run_is_as_far_as_its_farthest_judged_end() -> None:
    pts = {RAIL0: (0.0, 0.0)}
    ends = [
        end("a", True, (3.0, 4.0)),
        end("a", True, (6.0, 8.0)),
        end("a", True, (200.0, 0.0), handed=True),
    ]
    assert critical(ends, pts) == 10.0


def test_a_miss_against_a_rails_catching_direction_is_never_a_false_finish() -> None:
    """The reader answers unread (in goal) or not finished (outside) at any radius."""
    assert critical([end("m", False, (1.0, 0.0), against=True)], {RAIL0: (0.0, 0.0)}) is None


def test_a_kind_and_rotation_with_no_point_is_infinitely_far() -> None:
    """Unmeasured is said, not guessed: the run cannot finish there."""
    assert critical([end("a", True, (0.0, 0.0), key=RAIL3)], {RAIL0: (0.0, 0.0)}) == math.inf


def test_leave_one_run_out_scores_each_run_against_points_it_did_not_fit() -> None:
    """Held out, run b is scored against the point a and a2 fit, 20 px from its end."""
    by_run = {
        "a": [end("a", True, (0.0, 0.0))],
        "a2": [end("a2", True, (0.0, 0.0))],
        "b": [end("b", True, (20.0, 0.0))],
        "m": [end("m", False, (40.0, 0.0))],
    }
    held_out = margin(by_run)
    assert (held_out.finished_max, held_out.finished_worst) == (20.0, "b")
    assert (held_out.missed_min, held_out.missed_nearest) == (40.0, "m")
    assert held_out.gap == 20.0
    one_point = margin(by_run, zero_points(by_run))
    assert one_point.gap == 20.0


def test_the_gap_goes_negative_when_a_miss_sits_inside_a_finish() -> None:
    """s56-t1's shape: two finishes at 33.5 px, a miss at 33.7."""
    by_run = {
        "f1": [end("f1", True, (33.3, 0.0))],
        "f2": [end("f2", True, (-33.5, 0.0))],
        "m": [end("m", False, (0.0, 33.7))],
    }
    mg = margin(by_run, zero_points(by_run))
    assert math.isclose(mg.gap, 0.2) and mg.finished_worst == "f2"
    mg = margin({**by_run, "m": [end("m", False, (0.0, 30.0))]}, zero_points(by_run))
    assert mg.gap < 0


def test_a_basin_end_is_measured_from_the_point_the_reader_uses(tmp_path: Path) -> None:
    """A trail that stops where its basin is drawn ends 0 px from its goal to the reader
    (`trail.piece_point`), so its offset is near (0, 0). Before s59-t74 every goal was
    measured from its cell's ring-map point (`trail.screen_point`), 22 px away here."""
    drawn = trail.piece_point(TileKind.GOAL_BASIN, GOAL_CELL)
    assert math.dist(drawn, trail.screen_point(GOAL_CELL)) > 15  # guards the fixture
    run = one_trail_run(tmp_path, TileKind.GOAL_BASIN, drawn)

    [[end]] = mgp.collect([run], RING_CENTROID).values()

    assert end.key == ("GOAL_BASIN", 0)
    assert math.hypot(*end.offset) < 4.0


def test_collect_reads_under_the_map_it_is_given_and_leaves_the_reader_as_it_was(
    tmp_path: Path,
) -> None:
    """A trail that stops on its goal rail's ring-map point is 0 px from the goal under
    the ring-centroid map, and under the piece-centre map as far from it as the two maps
    put that cell apart. Until s59-t80 `collect` left the reader on the map it was given,
    with its in-goal cut at infinity, for everything that ran after it."""
    ring = trail.screen_point(GOAL_CELL)
    (a, b, c), (d, e, f) = PIECE_CENTRE.affine
    piece = (a * GOAL_CELL[0] + b * GOAL_CELL[1] + c, d * GOAL_CELL[0] + e * GOAL_CELL[1] + f)
    assert math.dist(ring, piece) > 15  # guards the fixture
    run = one_trail_run(tmp_path, TileKind.GOAL_RAIL, ring)

    [[under_ring]] = mgp.collect([run], RING_CENTROID).values()
    [[under_piece]] = mgp.collect([run], PIECE_CENTRE).values()

    assert under_ring.key == under_piece.key == ("GOAL_RAIL", 0)
    assert math.hypot(*under_ring.offset) < 4.0
    assert math.dist(under_piece.offset, (ring[0] - piece[0], ring[1] - piece[1])) < 4.0
    assert_reader_is_as_imported()
