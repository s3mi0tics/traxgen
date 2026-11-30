"""The script's own picks: a route for each measured middle piece's track (s52-t18, s54).

The walk itself is `traxgen.route_search`'s and is tested there; this file
covers only what the script adds on top of it -- `picks` and `uses_track`.

Path: traxgen/tests/test_search_routes.py
"""

from __future__ import annotations

import pytest

from scripts.search_routes import (
    course_of_on_standard_square,
    picks,
    search_vertical_starter,
    uses_track,
)
from traxgen.ring_board import under_toolbar
from traxgen.route_search import Route
from traxgen.track_graph import TrackStatus, check_course
from traxgen.types import TileKind


@pytest.fixture(scope="module")
def routes() -> list[Route]:
    return list(search_vertical_starter(max_middle=2))


def test_picks_cover_both_curve_tracks_and_the_cross(routes: list[Route]) -> None:
    chosen = picks(routes)
    # depth 2 here, so no three-piece pick; the script's default depth finds those
    assert {"gentle_curve", "sharp_curve", "cross"} <= set(chosen)
    assert uses_track(chosen["gentle_curve"], TileKind.CURVE, frozenset({0, 2}))
    assert uses_track(chosen["sharp_curve"], TileKind.CURVE, frozenset({3, 4}))
    for route in chosen.values():
        assert all(not under_toolbar(c) for _, c, _ in route.tiles)
        assert check_course(course_of_on_standard_square(route)).status is TrackStatus.VALID
