"""The route-search script: its picks and its manifest (the search: test_route_search.py).

Path: traxgen/tests/test_search_routes.py
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest

import scripts.search_routes as search_routes
from scripts.search_routes import picks, uses_track
from traxgen.plates import STANDARD_SQUARE
from traxgen.ring_board import under_toolbar
from traxgen.route_search import Route, course_of, search
from traxgen.serializer import serialize_course
from traxgen.track_graph import TrackStatus, check_course
from traxgen.types import TileKind


@pytest.fixture(scope="module")
def routes() -> list[Route]:
    """The script's own search: the s52 kinds (s55-t13)."""
    return list(search(search_routes.SEARCH_SET, plate_offsets=STANDARD_SQUARE, max_middle=2))


def test_picks_cover_both_curve_tracks_and_the_cross(routes: list[Route]) -> None:
    chosen = picks(routes)
    # depth 2 here, so no three-piece pick; the script's default depth finds those
    assert {"gentle_curve", "sharp_curve", "cross"} <= set(chosen)
    assert uses_track(chosen["gentle_curve"], TileKind.CURVE, frozenset({0, 2}))
    assert uses_track(chosen["sharp_curve"], TileKind.CURVE, frozenset({3, 4}))
    for route in chosen.values():
        assert all(not under_toolbar(c) for _, c, _ in route.tiles)
        course = course_of(route, plate_offsets=STANDARD_SQUARE)
        assert check_course(course).status is TrackStatus.VALID


def test_the_script_rebuilds_a_route_from_the_route_alone(routes: list[Route]) -> None:
    """s53's rebuild recipe calls `search_routes.course_of(route)` and checks the bytes."""
    route = picks(routes)["cross"]
    assert serialize_course(search_routes.course_of(route)) == serialize_course(
        course_of(route, plate_offsets=STANDARD_SQUARE)
    )


def test_the_manifest_lists_the_picks(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setattr(search_routes, "OUT_DIR", tmp_path)
    assert search_routes.main(["--max-middle", "1"]) == 0
    assert "VALID routes: 1473;" in capsys.readouterr().out
    rows = json.loads((tmp_path / "routes.json").read_text())
    assert [r["name"] for r in rows] == ["gentle_curve", "sharp_curve", "cross"]
    for row in rows:
        assert row["checker"] == "VALID"
        assert row["tiles"][0][0] == "STARTER" and row["tiles"][-1][0] == "GOAL_RAIL"
        assert "code" not in row
