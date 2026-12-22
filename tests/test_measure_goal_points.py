"""Offline tests for scripts/measure_goal_points.py's fitting and scoring (s57-t1).

Path: traxgen/tests/test_measure_goal_points.py
"""

from __future__ import annotations

import math
from pathlib import Path

import pytest
from PIL import Image, ImageDraw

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
from scripts.score_trail_maps import RING_CENTROID, Run
from traxgen.boards import STANDARD_SQUARE
from traxgen.hex import HexVector
from traxgen.layout import build_course, world_placements
from traxgen.serializer import serialize_course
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


def test_a_basin_end_is_measured_from_the_point_the_reader_uses(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A trail that stops where its basin is drawn ends 0 px from its goal to the reader
    (`trail.piece_point`), so its offset is near (0, 0). Before s59-t74 every goal was
    measured from its cell's ring-map point (`trail.screen_point`), 22 px away here.

    RING_CENTROID is the map the reader ships with (tests/test_score_trail_maps.py), so
    the reader as loaded stands in for `use_map(RING_CENTROID)`. The real `use_map` reloads
    `traxgen.trail` under every test that runs after this one."""
    pad_cell, basin_cell = (-5, 2), (-5, 5)
    plates = [HexVector(y=y, x=x) for y, x in STANDARD_SQUARE]
    course = build_course(plate_world_positions=plates, tiles=world_placements(plates, [
        (TileKind.STARTER, HexVector(*pad_cell), 0),
        (TileKind.GOAL_BASIN, HexVector(*basin_cell), 0),
    ]))
    pad = trail.screen_point(pad_cell)
    drawn = trail.piece_point(TileKind.GOAL_BASIN, basin_cell)
    assert math.dist(drawn, trail.screen_point(basin_cell)) > 15  # guards the fixture
    lead = 8 / math.dist(drawn, pad)  # starts 8 px from the pad
    start = (pad[0] + lead * (drawn[0] - pad[0]), pad[1] + lead * (drawn[1] - pad[1]))
    before = Image.new("RGB", (2400, 1080), (40, 140, 190))
    last = before.copy()
    ImageDraw.Draw(last).line([start, drawn], fill=(230, 40, 140), width=5)
    before.save(tmp_path / "before.png")
    last.save(tmp_path / "last.png")
    (tmp_path / "basin.course").write_bytes(serialize_course(course))
    run = Run("basin", "drawn", tmp_path / "basin.course", tmp_path / "before.png",
              tmp_path / "last.png", True)
    monkeypatch.setattr(mgp, "_use_map", lambda m: trail)
    monkeypatch.setattr(trail, "IN_GOAL_PX", trail.IN_GOAL_PX)  # `collect` lifts the cut

    [[end]] = mgp.collect([run], RING_CENTROID).values()

    assert end.key == ("GOAL_BASIN", 0)
    assert math.hypot(*end.offset) < 4.0
