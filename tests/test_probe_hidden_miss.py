# Path: traxgen/tests/test_probe_hidden_miss.py
"""The planted hidden-goal misses (s58-t30): one tile turned from a played hidden-goal
finish, goal still hidden where the reader asks earlier frames, refused by the rules,
and the bytes uploaded the bytes rebuilt."""

from __future__ import annotations

import hashlib
import json

import pytest

from scripts.eval_hidden_miss import level_hidden
from scripts.occlusion_census import goals_of, hidden_by, hiders
from scripts.probe_hidden_miss import (
    AWAY,
    BASES,
    CATCH_CELL,
    GOAL_CELL,
    LEVEL,
    MANIFEST,
    OUT_DIR,
    UNDER_LEVEL,
    Frames,
    base_course,
    build_candidates,
    cut_short,
    geometry,
    judge,
    publish,
)
from scripts.probe_level_miss import errors, hidden, usable
from traxgen import trail
from traxgen.android import FinishReading, FinishStatus
from traxgen.hex import HexVector
from traxgen.route_search import CATCH_EXIT, LEVEL_CELLS, LEVEL_PILLARS
from traxgen.serializer import serialize_course
from traxgen.track_graph import TrackStatus, check_course

# The courses played and handed out verified on 2026-12-07 (deliver.json, s58-t23).
PLAYED = {
    "MZUAK96LU6": "922d2e971dc2bf441c7e44efc6e43f1729e580bdab60efc5c7dddc7f68b0c847",
    "TV7WBR7QUI": "608f7091c01e2381ac68bd19223490d89c51224f14ea2f0acb9321f4da525dbd",
    "XM353ZDJNJ": "59ec34da46a695c0e127ac957037e8ed6e2e8e99a3ca990d2cd5f4063bfb7765",
}
# The candidates' bytes, as built and uploaded in s58-t30.
BUILT = {
    "funnel_goal_turned1": "41a8d8dcd42225d9d0cebec399eee5f7eba2f072333628c6c21dc6d3f5245fe0",
    "funnel_goal_turned2": "4df611f245944ed7358068087f31479fb8ab82d777b342a623fc1264c4979c09",
    "funnel_goal_turned3": "d23b9c0746b3070146381298e61b5f5a07aec070f3cea63adb68969175ee4091",
    "funnel_goal_turned4": "14fc111a992253acb03b21cae34b119421cbc960dd1e9be489e6ee916edc76c7",
    "funnel_goal_turned5": "b16ad92f67736c8ef6fdf4b4179311f6748953bf7930bfda961c7aae5575db98",
    "funnel_catch_away": "4a52a368c49c51e8864e23b68309a45f7ada16f3245eca7f8f75b4373dfc08be",
    "rail_funnel_catch_under_level":
        "bd545a17d7c9e10b779041e5ea8cdd04c5220ee4ddaa305e66bb09224b3748f8",
    "spiral_catch_under_level": "ce891b6512f2c2d1add9dd75e41b04a79a850fe6c8db07aba2613c26c7bb3570",
}
DELIVER = OUT_DIR.parent / "deliver" / "20261207-224309"


def _frames(run):
    n = json.loads((run / "frames.json").read_text())["frames"]
    return (run / "before.png").read_bytes(), [
        (run / f"after_{i:02d}.png").read_bytes() for i in range(n)
    ]


@pytest.fixture(scope="module")
def cands():
    return build_candidates()


def test_each_base_rebuilds_to_the_course_played_and_the_rules_pass_it():
    assert {b.code: b.sha256 for b in BASES} == PLAYED
    for b in BASES:
        course = base_course(b)
        assert hashlib.sha256(serialize_course(course)).hexdigest() == PLAYED[b.code], b.code
        assert check_course(course).status is TrackStatus.VALID, b.code
        assert not errors(course), b.code


def test_each_candidate_rebuilds_to_the_bytes_uploaded(cands):
    assert {c.name: c.sha256 for c in cands} == BUILT
    assert len(set(BUILT.values())) == len(BUILT) >= 3


def test_each_is_one_tile_turned_from_its_base(cands):
    for c in cands:
        before, after = c.base.route, c.route
        assert (after.rails, after.level, after.level_tiles) == (
            before.rails, before.level, before.level_tiles
        )
        pairs = zip(before.tiles, after.tiles, strict=True)
        turned = [i for i, (a, b) in enumerate(pairs) if a != b]
        assert len(turned) == 1, (c.name, turned)
        assert before.tiles[turned[0]][:2] == after.tiles[turned[0]][:2], c.name
        assert not errors(c.course), c.name


def test_every_goal_is_hidden_so_the_reader_asks_earlier_frames(cands):
    for c in cands:
        _, reader = trail.layout_and_hidden(c.course)
        assert reader == ((GOAL_CELL.y, GOAL_CELL.x),), c.name
        assert level_hidden(c.course) == reader, c.name
        things = hiders(c.course)
        assert all("level" in hidden_by(g, things) for g in goals_of(c.course)), c.name


def test_the_rules_refuse_every_candidate_so_d134_rejects_it_whatever_earlier_frames_say(cands):
    fooled = trail.TrailReading(True, "earlier frames: in the goal", frame=3)
    burst = FinishReading(FinishStatus.FINISHED, 500, 10, "sparkle burst", peak_sparkles=20)
    for c in cands:
        rules = check_course(c.course)
        assert rules.status is TrackStatus.INVALID and rules.reason.startswith("dead end"), c.name
        labelled = trail.label_run(fooled, burst, placement="active", rules=rules)
        assert labelled.label is trail.FinishLabel.REJECTED, (c.name, labelled)
        assert c.change.expect in tuple(Frames)


def test_the_goal_turns_are_the_five_wrong_rotations_and_only_the_reversed_rail_ends_in_the_circle(
    cands,
):
    turned = [c for c in cands if c.change.name.startswith("goal_turned")]
    base = turned[0].base.route.tiles[3][2]
    assert sorted(c.route.tiles[3][2] for c in turned) == sorted(set(range(6)) - {base})
    for c in turned:
        tips = geometry(c)["rail_tips_px"]
        ends_inside = min(tips) <= trail.IN_GOAL_PX  # type: ignore[call-overload]
        assert ends_inside == (c.change.expect is Frames.VERIFIED), (c.name, tips)


def test_the_drop_piece_and_the_cells_boundary_are_drawn_inside_the_goals_circle(cands):
    g = geometry(cands[0])
    assert g["drop_px"] < trail.IN_GOAL_PX  # type: ignore[operator]
    assert g["boundary_px"] < trail.IN_GOAL_PX < g["catch_px"]  # type: ignore[operator]


def test_a_turned_catch_lets_the_marble_out_where_named(cands):
    footprint = {LEVEL + HexVector(y=y, x=x) for y, x in LEVEL_CELLS}
    pillars = {LEVEL + HexVector(y=y, x=x) for y, x in LEVEL_PILLARS}
    turned = {c.name: c for c in cands if c.change.out is not None}
    assert set(turned) == {
        "rail_funnel_catch_under_level", "spiral_catch_under_level", "funnel_catch_away"
    }
    for c in turned.values():
        out = (c.route.tiles[2][2] + CATCH_EXIT) % 6
        assert out == c.change.out and c.seen == (
            CATCH_CELL.neighbor(out), CATCH_CELL.neighbor(out).neighbor(out)
        )
        # The ground under the level is free: the funnel's pad stands on the level over (-3,3).
        up = c.route.level_tiles
        ground = {cell for i, (_, cell, _) in enumerate(c.route.tiles) if i not in up}
        assert all(usable(s) and s not in ground and s not in pillars for s in c.seen), c.name
        over = hidden(c.course, c.seen)
        if out == UNDER_LEVEL:
            assert all(s in footprint for s in c.seen), c.name
            assert all("level" in over[(s.y, s.x)] for s in c.seen), c.name
        else:
            assert out == AWAY
            far = c.seen[-1]
            assert far not in footprint and (far.y, far.x) not in over, c.name  # in view
    assert all(geometry(c)["miss_cells_px"][0] > trail.IN_GOAL_PX for c in turned.values())


def test_the_manifest_on_disk_names_the_rebuilt_bytes(cands):
    if not MANIFEST.exists():
        pytest.skip("no manifest on disk: run scripts.probe_hidden_miss")
    rows = json.loads(MANIFEST.read_text())
    assert [r["name"] for r in rows] == [c.name for c in cands]
    for row, c in zip(rows, cands, strict=True):
        assert row["sha256"] == BUILT[c.name], c.name
        data = (OUT_DIR / row["file"]).read_bytes()
        assert hashlib.sha256(data).hexdigest() == row["sha256"], c.name
        assert row["checker"] == TrackStatus.INVALID.value
        assert row["reader_hidden"] == [[GOAL_CELL.y, GOAL_CELL.x]]
        assert row["expect_label"] == "rejected"


def test_judge_flags_a_played_hidden_finish_handed_out_though_earlier_frames_cannot_verify_it():
    course = DELIVER / "c1.course"
    if not (course.exists() and (DELIVER / "MZUAK96LU6" / "frames.json").exists()):
        pytest.skip("MZUAK96LU6's course and frames are not on disk")
    row = {
        "name": "base", "file": "../deliver/20261207-224309/c1.course", "code": "MZUAK96LU6",
        "sha256": hashlib.sha256(course.read_bytes()).hexdigest(),
        "expect_earlier_frames": "none",
    }
    (line,) = judge([row], frames_root=DELIVER)
    # A real finish whose last growth lies in the drop piece's column, so earlier frames
    # cannot tell arrival from the drop and give no verdict (s58-t45; s58-t30 pinned the
    # old "verified" here). The rules pass it, so the label still hands it out, unverified
    # valid, which for a planted miss is the failure the judge must flag.
    assert line.startswith(
        "base MZUAK96LU6 [MZUAK96LU6]: FAILS as a planted miss; earlier frames alone none"
    )
    assert "label unverified valid (" in line
    (line,) = judge([{**row, "code": None}], frames_root=DELIVER)
    assert line == "base None: no saved run"


def test_cut_short_the_funnels_growth_alone_no_longer_reads_verified_before_the_marble_arrives():
    """XM353ZDJNJ's marble circles the funnel to f4 and sits at the goal from f6 (s58-t23,
    by eye). Cut after f5, as it drops, earlier frames said verified until s58-t45: growth
    inside the goal's circle that is the drop piece, not arrival (s58-t30). Growth in a
    drop piece's column is never arrival now, so no cut reads verified. The spiral's cut at
    its CATCH (f1) never did."""
    bases = {b.code: b for b in BASES}
    funnel, spiral = bases["XM353ZDJNJ"], bases["TV7WBR7QUI"]
    if not ((funnel.run / "frames.json").exists() and (spiral.run / "frames.json").exists()):
        pytest.skip("the bases' played runs are not on disk")
    before, shots = _frames(funnel.run)
    lines = cut_short(before, shots[:6], base_course(funnel))
    assert lines == [f"cut after f{k:02d}: none" for k in range(1, 6)]
    before, shots = _frames(spiral.run)
    assert cut_short(before, shots[:2], base_course(spiral)) == ["cut after f01: none"]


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
