"""The route-search script: its picks and its manifest (s52-t18; the search itself is tested
in `test_route_search.py` since s54).

Path: traxgen/tests/test_search_routes.py
"""

from __future__ import annotations

import json

import pytest

from scripts import search_routes
from scripts.search_routes import Route, course_of, kinds, picks, uses_track
from traxgen.inventory import PRO_VERTICAL_STARTER_SET
from traxgen.plates import STANDARD_SQUARE
from traxgen.ring_board import under_toolbar
from traxgen.route_search import search
from traxgen.track_graph import TrackStatus, check_course
from traxgen.types import TileKind


@pytest.fixture(scope="module")
def routes() -> list[Route]:
    return list(search(PRO_VERTICAL_STARTER_SET, plate_offsets=STANDARD_SQUARE, max_middle=2))


def test_picks_cover_both_curve_tracks_and_the_cross(routes: list[Route]) -> None:
    chosen = picks(routes)
    # depth 2 here, so no three-piece pick; the script's default depth finds those
    assert {"gentle_curve", "sharp_curve", "cross"} <= set(chosen)
    assert uses_track(chosen["gentle_curve"], TileKind.CURVE, frozenset({0, 2}))
    assert uses_track(chosen["sharp_curve"], TileKind.CURVE, frozenset({3, 4}))
    assert kinds(chosen["cross"]) == ("CROSS",)
    for route in chosen.values():
        assert all(not under_toolbar(c) for _, c, _ in route.tiles)
        assert check_course(course_of(route)).status is TrackStatus.VALID


def test_the_script_writes_its_manifest(tmp_path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(search_routes, "OUT_DIR", tmp_path)
    assert search_routes.main(["--max-middle", "1"]) == 0
    rows = json.loads((tmp_path / "routes.json").read_text())
    assert {row["name"] for row in rows} == {"gentle_curve", "sharp_curve", "cross"}
    assert all(row["checker"] == "VALID" for row in rows)
    assert all(len(row["sha256"]) == 64 for row in rows)
