"""The switch guard census counts each course by what the narrowed guard does with it (s59-t5).

Path: traxgen/tests/test_switch_guard_census.py
"""

from __future__ import annotations

from collections import Counter

from scripts.switch_guard_census import Census, count, report, switch_courses
from tests.test_switch_guard import (
    NE_OF_S,
    SOUTH_ROUTE,
    A,
    S,
    course,
    goal,
    switch_beside_a_goal,
)
from traxgen.graph import placed_tiles
from traxgen.route_search import basin_rotation
from traxgen.track_graph import SWITCH_KINDS, TrackStatus
from traxgen.types import TileKind

VALID, INVALID = TrackStatus.VALID, TrackStatus.INVALID


def test_count_splits_switch_courses_by_the_old_guard() -> None:
    """One course of each kind, its fate fixed by how it was built."""
    courses = [
        # One marble: the old guard let it through, so it is unmarked.
        course((TileKind.SWITCH_LEFT, A, 3), goal(A.neighbor(1), 1)),
        # Marked VALID, within the set: its second goal is the set's one basin.
        switch_beside_a_goal((TileKind.GOAL_BASIN, S, basin_rotation(0))),
        # Marked VALID, but two GOAL_RAILs where the set has one.
        switch_beside_a_goal(goal(S, 0)),
        # Marked INVALID: the second marble is lost off a curve.
        switch_beside_a_goal((TileKind.CURVE, S, 0)),
        # Refused: both marbles reach the switch at S.
        course((TileKind.SWITCH_LEFT, S, 5), *SOUTH_ROUTE, goal(NE_OF_S, 1)),
    ]
    census = count(courses)
    assert census.switch_courses == 5
    assert census.unmarked == Counter({VALID: 1})
    assert census.refused == 1
    assert census.marked == Counter({VALID: 2, INVALID: 1})
    assert census.marked_valid_passing_validate == 1
    assert census.old_guard == 4


def test_every_candidate_it_counts_holds_a_switch() -> None:
    courses = list(switch_courses(max_pieces=1))
    assert courses
    for c in courses:
        assert any(t.kind in SWITCH_KINDS for t in placed_tiles(c))


def test_the_report_quotes_s58_t48_only_at_its_depth() -> None:
    census = Census(switch_courses=3, refused=1, marked=Counter({VALID: 2}))
    (old,) = [line for line in report(census, with_s58=True) if "old guard" in line]
    assert old.split()[0] == "3"
    assert old.endswith("(s58-t48: 2,584)")
    assert not any("s58-t48" in line for line in report(census, with_s58=False))
