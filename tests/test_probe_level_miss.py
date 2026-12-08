# Path: traxgen/tests/test_probe_level_miss.py
"""The planted level miss candidates (s58-t4): one change from a VALID level route,
goal in clear view, and the bytes on disk the bytes rebuilt."""

from __future__ import annotations

import hashlib
import json

import pytest

from scripts.occlusion_census import goals_of, hidden_by, hiders
from scripts.probe_level_miss import (
    MANIFEST,
    MISSES,
    OUT_DIR,
    build_candidates,
    errors,
    hidden,
    publish,
    usable,
)
from scripts.probe_trail_cases import side_gap
from traxgen.plates import STANDARD_SQUARE
from traxgen.route_search import CATCH_EXIT, course_of
from traxgen.track_graph import TrackStatus, check_course
from traxgen.trail import trail_layout


@pytest.fixture(scope="module")
def cands():
    return build_candidates()


def test_one_candidate_per_miss_and_drop_piece(cands):
    wanted = [f"{d.name.lower()}_{m.name}" for m in MISSES for d in m.drops]
    assert [c.name for c in cands] == wanted
    assert len(cands) >= 4
    assert len({c.sha256 for c in cands}) == len(cands)


def test_each_is_one_change_from_a_valid_level_route(cands):
    for c in cands:
        base = course_of(c.base, plate_offsets=STANDARD_SQUARE)
        assert check_course(base).status is TrackStatus.VALID, c.name
        assert not errors(base) and not errors(c.course), c.name
        assert c.route.level is not None and c.route.level == c.base.level
        turned = [
            i for i, (a, b) in enumerate(zip(c.base.tiles, c.route.tiles, strict=True)) if a != b
        ]
        changes = len(turned) + (c.base.rails != c.route.rails)
        assert changes == 1, (c.name, turned, c.base.rails, c.route.rails)
        assert all(c.base.tiles[i][:2] == c.route.tiles[i][:2] for i in turned)  # turned only


def test_goal_and_miss_cells_in_clear_view(cands):
    for c in cands:
        things = hiders(c.course)
        assert all(hidden_by(g, things) == () for g in goals_of(c.course)), c.name
        assert hidden(c.course, c.seen) == {}, c.name
        trail_layout(c.course)  # the trail reader takes it: no TrailUnreadableError


def test_the_rules_refuse_every_candidate(cands):
    for c in cands:
        verdict = check_course(c.course)
        assert verdict.status is TrackStatus.INVALID, (c.name, verdict)
        assert verdict.reason.startswith("dead end"), (c.name, verdict.reason)


def test_a_turned_catch_lets_the_marble_out_onto_bare_plate_away_from_its_goal(cands):
    turned = [c for c in cands if c.miss.name == "catch_turned"]
    assert turned
    for c in turned:
        was = (c.base.tiles[2][2] + CATCH_EXIT) % 6
        now = (c.route.tiles[2][2] + CATCH_EXIT) % 6
        assert side_gap(was, now) == 2
        spot = c.route.tiles[2][1]
        assert c.seen == (spot.neighbor(now), spot.neighbor(now).neighbor(now))
        on_route = {cell for _, cell, _ in c.route.tiles}
        assert all(usable(s) and s not in on_route for s in c.seen)


def test_the_manifest_on_disk_names_the_rebuilt_bytes(cands):
    if not MANIFEST.exists():
        pytest.skip("no manifest on disk: run scripts.probe_level_miss")
    rows = json.loads(MANIFEST.read_text())
    assert [r["name"] for r in rows] == [c.name for c in cands]
    for row, c in zip(rows, cands, strict=True):
        assert row["sha256"] == c.sha256, c.name
        data = (OUT_DIR / row["file"]).read_bytes()
        assert hashlib.sha256(data).hexdigest() == row["sha256"], c.name
        assert row["checker"] == TrackStatus.INVALID.value and row["hidden"] == {}


def test_judge_grades_a_saved_run_as_deliver_grades_its_planted_miss():
    from scripts.probe_level_miss import FRAMES, judge

    course = OUT_DIR.parent / "trail_cases" / "miss.course"
    if not (course.exists() and (FRAMES / "NEJM79WSO7").exists()):
        pytest.skip("NEJM79WSO7's course and frames are not on disk")
    row = {
        "name": "nejm", "file": "../trail_cases/miss.course", "code": "NEJM79WSO7",
        "sha256": hashlib.sha256(course.read_bytes()).hexdigest(),
    }
    (line,) = judge([row])
    assert line.startswith("nejm NEJM79WSO7 [") and "]: ok as a planted miss" in line
    assert "label rejected" in line
    (line,) = judge([{**row, "code": None}])
    assert line == "nejm None: no saved run"


def test_publish_keeps_known_codes_and_uploads_at_most_the_limit(cands):
    sent: list[bytes] = []

    def upload(data: bytes) -> str:
        sent.append(data)
        return f"CODE{len(sent):06d}"

    known = {cands[0].sha256: "KNOWN00000"}
    rows = publish(cands, known=known, upload=upload, limit=2)
    assert rows[0]["code"] == "KNOWN00000"
    assert [r.get("code") for r in rows[1:3]] == ["CODE000001", "CODE000002"]
    assert all("code" not in r for r in rows[3:])
    assert sent == [cands[1].data, cands[2].data]
    assert all("code" not in r for r in publish(cands, known={}))  # no upload: no codes
