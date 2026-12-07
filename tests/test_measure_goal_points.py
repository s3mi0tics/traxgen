"""Offline tests for scripts/measure_goal_points.py's fitting and scoring (s57-t1).

Path: traxgen/tests/test_measure_goal_points.py
"""

from __future__ import annotations

import math

from scripts.measure_goal_points import (
    FIT_PX,
    GoalEnd,
    critical,
    fit_points,
    margin,
    zero_points,
)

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
