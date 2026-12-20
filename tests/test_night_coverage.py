# Path: traxgen/tests/test_night_coverage.py
"""The coverage finish line over synthetic deliver.json files (s57-t3).

`main` is run against folders these tests write, with `reachable` swapped for a
fixed wanted set, so each test reads one property without the search's cost. The
one test that runs the real search uses a three-kind palette.
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest

import scripts.night_coverage as nc
from traxgen.__main__ import SETS, palette
from traxgen.boards import STANDARD_SQUARE
from traxgen.route_search import search
from traxgen.types import TileKind

S, C, G = TileKind.STARTER, TileKind.CURVE, TileKind.GOAL_RAIL

# A flat course: launch pad, one curve, a goal rail. Its placements are WANTED below.
FLAT = [["STARTER", [-6, 4], 0], ["CURVE", [-6, 5], 0], ["GOAL_RAIL", [-5, 5], 4]]
WANTED = {
    (S, "rotation", 0),
    (S, "rail", False),
    (S, "raised", False),
    (C, "rotation", 0),
    (C, "rail", False),
    (C, "raised", False),
    (G, "rotation", 4),
    (G, "rail", False),
    (G, "raised", False),
}


def write_run(root: Path, stamp: str, rows: list[dict], delivered: list[str], **top) -> None:
    """One deliver run's folder with its deliver.json."""
    folder = root / stamp
    folder.mkdir(parents=True)
    manifest = {
        "palette": SETS["vertical-starter"].name,
        "count": 1,
        **top,
        "rows": rows,
        "delivered": delivered,
    }
    (folder / "deliver.json").write_text(json.dumps(manifest))


def row(code: str, tiles: list, **extra) -> dict:
    return {"name": "c1", "code": code, "tiles": tiles, "delivered": True, **extra}


@pytest.fixture
def fixed_wanted(monkeypatch):
    monkeypatch.setattr(nc, "reachable", lambda *a, **k: set(WANTED))


def test_met(tmp_path, fixed_wanted, capsys):
    write_run(tmp_path, "20261201-000000", [row("AAAAAAAAAA", FLAT)], ["AAAAAAAAAA"])
    assert nc.main([], root=tmp_path) == 0
    assert "coverage: MET" in capsys.readouterr().out


def test_missing_counts_each_placement(tmp_path, fixed_wanted, capsys):
    # The goal turned: GOAL_RAIL r4 was never handed out.
    tiles = [FLAT[0], FLAT[1], ["GOAL_RAIL", [-5, 5], 1]]
    write_run(tmp_path, "20261201-000000", [row("AAAAAAAAAA", tiles)], ["AAAAAAAAAA"])
    assert nc.main([], root=tmp_path) == 1
    out = capsys.readouterr().out
    assert "coverage: 1 of 9 placements missing" in out
    assert "-r4" in out


def test_empty_folder_misses_everything(tmp_path, fixed_wanted, capsys):
    assert nc.main([], root=tmp_path) == 1
    out = capsys.readouterr().out
    assert "0 handed-out course(s)" in out
    assert "coverage: 9 of 9 placements missing" in out


def test_played_but_not_handed_out_is_ignored(tmp_path, fixed_wanted, capsys):
    # The row says delivered (it finished), but the run handed out only its count's
    # worth, and this code was not among them.
    write_run(tmp_path, "20261201-000000", [row("AAAAAAAAAA", FLAT)], [])
    assert nc.main([], root=tmp_path) == 1
    assert "coverage: 9 of 9 placements missing" in capsys.readouterr().out


def test_a_failed_grader_hands_out_nothing(tmp_path, fixed_wanted, capsys):
    write_run(
        tmp_path,
        "20261201-000000",
        [row("AAAAAAAAAA", FLAT)],
        ["AAAAAAAAAA"],
        grader="failed: control hash",
    )
    assert nc.main([], root=tmp_path) == 1


def test_since_skips_older_runs(tmp_path, fixed_wanted, capsys):
    write_run(tmp_path, "20261130-000000", [row("AAAAAAAAAA", FLAT)], ["AAAAAAAAAA"])
    assert nc.main(["--since", "20261201-000000"], root=tmp_path) == 1
    assert nc.main(["--since", "20261130-000000"], root=tmp_path) == 0


def test_all_three_row_layouts_read_the_same_heights(tmp_path):
    rails = [["STARTER", [-2, -2], 0], ["CURVE", [-2, 1], 0], ["GOAL_BASIN", [-2, 2], 1]]
    write_run(
        tmp_path,
        "20261201-000000",
        [
            row(
                "NEWNEWNEW1",
                rails,
                rails=[{"from": 0, "direction": 0, "drop": 4}],
                heights=[4, 0, 0],
            ),
            row("OLDOLDOLD1", rails, rail={"direction": 0, "drop": 4, "length": 3}),
            row("FLATFLAT01", FLAT),
        ],
        ["NEWNEWNEW1", "OLDOLDOLD1", "FLATFLAT01"],
    )
    courses = {c.code: c for c in nc.handed_out(tmp_path)}
    assert courses["NEWNEWNEW1"].route == courses["OLDOLDOLD1"].route
    new = nc.placements(courses["NEWNEWNEW1"].route)
    assert (S, "raised", True) in new and (S, "rail", True) in new
    assert (C, "rail", True) in new and (C, "raised", False) in new
    assert (G, "rail", False) in nc.placements(courses["FLATFLAT01"].route)


def test_a_level_route_raises_its_first_two_tiles():
    level = [
        ["STARTER", [-3, 3], 0],
        ["DROP", [-3, 4], 1],
        ["CATCH", [-3, 4], 3],
        ["GOAL_RAIL", [-2, 4], 0],
    ]
    got = nc.placements(nc.route_of(row("LEVELLEVEL", level)))
    assert (TileKind.DROP, "raised", True) in got
    assert (TileKind.CATCH, "raised", False) in got


def test_heights_that_disagree_with_the_rails_are_refused():
    bad = row("BADBADBAD1", FLAT, rails=[{"from": 0, "direction": 0, "drop": 4}], heights=[0, 0, 0])
    with pytest.raises(ValueError, match="heights"):
        nc.route_of(bad)


def test_palettes_line(tmp_path, fixed_wanted, capsys):
    write_run(
        tmp_path,
        "20261201-000000",
        [row("AAAAAAAAAA", FLAT)],
        ["AAAAAAAAAA"],
        palette="palette STARTER=1,CURVE=1,GOAL_RAIL=1 on X",
    )
    assert nc.main(["--palettes", "1"], root=tmp_path) == 0
    assert "palettes: MET" in capsys.readouterr().out
    assert nc.main(["--palettes", "2"], root=tmp_path) == 1
    assert "palettes: 1 of 2" in capsys.readouterr().out


def test_reachable_is_what_the_checked_search_places():
    """The wanted set equals the placements of every VALID route the search finds, so
    a placement is wanted exactly when some VALID route can hold it."""
    inventory = palette(SETS["vertical-starter"], {S: 1, C: 1, G: 1})
    got = nc.reachable(inventory, max_middle=1, max_rails=1)
    full: set = set()
    for route in search(
        inventory, plate_offsets=STANDARD_SQUARE, max_middle=1, rails=True, max_rails=1, levels=True
    ):
        full |= nc.placements(route)
    assert got == full
    assert (C, "rail", True) in got  # a rail out of the pad lands on the curve


# --- the missing set as data, and a cover over it (s57-t18) -------------------------

SMALL = palette(SETS["vertical-starter"], {S: 1, C: 1, G: 1})


@pytest.fixture(scope="module")
def small_pool() -> nc.CoverPool:
    return nc.cover_pool(SMALL, set(), max_middle=1, max_rails=1)


def test_missing_is_the_tables_minus_marks_as_data(tmp_path, fixed_wanted):
    tiles = [FLAT[0], FLAT[1], ["GOAL_RAIL", [-5, 5], 1]]
    write_run(tmp_path, "20261201-000000", [row("AAAAAAAAAA", tiles)], ["AAAAAAAAAA"])
    assert nc.missing(tmp_path, SMALL) == {(G, "rotation", 4)}
    assert nc.label((G, "rotation", 4)) == "GOAL_RAIL r4"


def test_with_nothing_seen_the_pool_misses_what_reachable_wants(small_pool):
    assert small_pool.missing == nc.reachable(SMALL, max_middle=1, max_rails=1)
    assert set(small_pool.routes) == small_pool.missing
    assert not small_pool.refused


def test_every_pooled_route_is_valid_and_holds_its_placement(small_pool):
    for placement, routes in small_pool.routes.items():
        assert 1 <= len(routes) <= 3
        for route in routes:
            assert placement in nc.placements(route)
            assert nc._is_valid(route, SMALL, STANDARD_SQUARE)


def test_seen_placements_are_not_missing(small_pool):
    seen = {(C, "rail", True), (G, "rotation", 4)}
    pool = nc.cover_pool(SMALL, seen, max_middle=1, max_rails=1)
    assert pool.missing == small_pool.missing - seen


def test_a_placement_whose_every_route_is_refused_is_named(small_pool):
    pool = nc.cover_pool(SMALL, set(), max_middle=1, max_rails=1, check=lambda _r: False)
    assert not pool.routes
    assert pool.refused == small_pool.missing


def test_accept_failures_do_not_use_up_the_tries():
    """`accept` is cheap and not counted: with one try allowed, a filter that turns
    down most routes still leaves each railed placement its accepted witness."""
    pool = nc.cover_pool(
        SMALL, set(), max_middle=1, max_rails=1, accept=lambda r: bool(r.rails), tries=1
    )
    assert (C, "rail", True) in pool.routes
    assert all(r.rails for rs in pool.routes.values() for r in rs)


def test_greedy_cover_picks_only_new_placements(small_pool):
    picks = nc.greedy_cover(small_pool, 100)
    gains = [gain for _, gain in picks]
    assert all(gains)
    assert sum(len(g) for g in gains) == len(set().union(*gains))  # disjoint
    assert set().union(*gains) == set(small_pool.routes)
    for route, gain in picks:
        assert gain <= nc.placements(route)
    assert len(gains[0]) == max(len(g) for g in gains)  # the biggest first


def test_greedy_cover_stops_at_n_and_on_an_empty_pool(small_pool):
    assert len(nc.greedy_cover(small_pool, 1)) == 1
    assert nc.greedy_cover(nc.CoverPool(frozenset(), {}, frozenset()), 5) == []


# --- verified and unverified valid both count (s57-t21) ------------------------------


def test_a_row_written_before_labels_reads_verified(tmp_path):
    write_run(tmp_path, "20261201-000000", [row("AAAAAAAAAA", FLAT)], ["AAAAAAAAAA"])
    [course] = nc.handed_out(tmp_path)
    assert course.label == nc.VERIFIED


def test_unverified_valid_courses_count_and_are_listed_apart(tmp_path, fixed_wanted, capsys):
    # The verified course turns its goal to r1; only the unverified one holds GOAL_RAIL r4.
    turned = [FLAT[0], FLAT[1], ["GOAL_RAIL", [-5, 5], 1]]
    write_run(
        tmp_path,
        "20261201-000000",
        [
            row("AAAAAAAAAA", turned, label="verified"),
            row("BBBBBBBBBB", FLAT, label="unverified valid"),
        ],
        ["AAAAAAAAAA", "BBBBBBBBBB"],
        unverified=["BBBBBBBBBB"],
    )
    assert nc.main([], root=tmp_path) == 0
    out = capsys.readouterr().out
    assert "coverage: MET" in out
    assert "1 verified, 1 unverified valid" in out
    assert "~r4" in out and "+r0" in out
    assert "covered by unverified-valid courses only" in out and "GOAL_RAIL r4" in out
    assert "unverified: BBBBBBBBBB" in out


def test_a_goal_hidden_course_is_listed_with_its_mark(tmp_path, fixed_wanted, capsys):
    """Colby's call 3: deliver.json's row carries `goal_hidden`; coverage counts the course
    like any unverified-valid one and names the bucket. A row from before s59 lacks it."""
    turned = [FLAT[0], FLAT[1], ["GOAL_RAIL", [-5, 5], 1]]
    write_run(
        tmp_path,
        "20261201-000000",
        [
            row("AAAAAAAAAA", turned, label="unverified valid"),
            row("BBBBBBBBBB", FLAT, label="unverified valid", goal_hidden=True),
        ],
        ["AAAAAAAAAA", "BBBBBBBBBB"],
        unverified=["AAAAAAAAAA", "BBBBBBBBBB"],
        goal_hidden=["BBBBBBBBBB"],
    )
    assert [c.marks for c in nc.handed_out(tmp_path)] == [frozenset(), {"goal_hidden"}]
    assert nc.main([], root=tmp_path) == 0
    out = capsys.readouterr().out
    assert "0 verified, 2 unverified valid (1 goal hidden)\n" in out
    assert "  unverified: AAAAAAAAAA (20261201-000000)\n" in out
    assert "  unverified: BBBBBBBBBB (20261201-000000), goal hidden\n" in out


def test_a_switch_one_marble_course_is_counted_and_listed_with_its_mark(
    tmp_path, fixed_wanted, capsys,
):
    """Colby's call 8: deliver.json's row carries `switch_one_marble`, verified or not.
    The first line counts the bucket; an unverified line names every mark it holds."""
    turned = [FLAT[0], FLAT[1], ["GOAL_RAIL", [-5, 5], 1]]
    write_run(
        tmp_path,
        "20261201-000000",
        [
            row("AAAAAAAAAA", turned, label="verified", switch_one_marble=True),
            row("BBBBBBBBBB", FLAT, label="unverified valid", goal_hidden=True,
                switch_one_marble=True),
            row("CCCCCCCCCC", FLAT, label="unverified valid", goal_hidden=False,
                switch_one_marble=False),
        ],
        ["AAAAAAAAAA", "BBBBBBBBBB", "CCCCCCCCCC"],
        unverified=["BBBBBBBBBB", "CCCCCCCCCC"],
        goal_hidden=["BBBBBBBBBB"],
        switch_one_marble=["AAAAAAAAAA", "BBBBBBBBBB"],
    )
    assert nc.main([], root=tmp_path) == 0
    out = capsys.readouterr().out
    assert "1 verified, 2 unverified valid (1 goal hidden); 2 switch one marble\n" in out
    assert "  unverified: BBBBBBBBBB (20261201-000000), goal hidden, switch one marble\n" in out
    assert "  unverified: CCCCCCCCCC (20261201-000000)\n" in out


def test_a_rejected_row_never_counts(tmp_path, fixed_wanted, capsys):
    # deliver never lists a rejected code as delivered; the label alone changes nothing.
    write_run(
        tmp_path,
        "20261201-000000",
        [row("AAAAAAAAAA", FLAT, label="rejected", delivered=False)],
        [],
    )
    assert nc.main([], root=tmp_path) == 1


def test_seen_placements_can_keep_to_one_label(tmp_path):
    write_run(
        tmp_path,
        "20261201-000000",
        [row("BBBBBBBBBB", FLAT, label="unverified valid")],
        ["BBBBBBBBBB"],
    )
    assert nc.seen_placements(tmp_path) == WANTED
    assert nc.seen_placements(tmp_path, labels=frozenset({nc.VERIFIED})) == set()


# --- a stored label that a later reading corrected (s59-t54, s59-t61) ----------------
# deliver.json is never rewritten: it still says verified. Coverage reads each label
# through `label_corrections.reported_label`, as `night_report` does.

CORRECTED = "MZUAK96LU6"  # one of Colby's call 15 codes: stored verified, goal hidden
TURNED = [FLAT[0], FLAT[1], ["GOAL_RAIL", [-5, 5], 1]]  # every placement of FLAT but r4


def test_a_corrected_code_is_read_as_unverified_valid_goal_hidden(tmp_path):
    write_run(
        tmp_path,
        "20261207-000000",
        [row("AAAAAAAAAA", TURNED, label="verified"), row(CORRECTED, FLAT, label="verified")],
        ["AAAAAAAAAA", CORRECTED],
    )
    plain, fixed = nc.handed_out(tmp_path)
    assert (plain.label, plain.marks, plain.corrected) == (nc.VERIFIED, frozenset(), None)
    assert (fixed.label, fixed.marks) == (nc.UNVERIFIED, {nc.GOAL_HIDDEN})
    assert fixed.corrected is not None and fixed.corrected.stored == nc.VERIFIED


def test_a_corrected_code_no_longer_counts_as_seen_to_finish(tmp_path, fixed_wanted, capsys):
    """Only the corrected course holds GOAL_RAIL r4, so r4 is covered and not seen to
    finish: `~`, and off the verified count."""
    write_run(
        tmp_path,
        "20261207-000000",
        [row("AAAAAAAAAA", TURNED, label="verified"), row(CORRECTED, FLAT, label="verified")],
        ["AAAAAAAAAA", CORRECTED],
    )
    assert nc.main([], root=tmp_path) == 0
    out = capsys.readouterr().out
    assert "1 verified, 1 unverified valid (1 goal hidden)\n" in out
    assert "~r4" in out and "+r0" in out
    assert "covered by unverified-valid courses only" in out and "GOAL_RAIL r4" in out
    assert (
        f"  unverified: {CORRECTED} (20261207-000000), goal hidden "
        "(corrected from verified: Colby's call 15, 2026-12-19)\n"
    ) in out
    verified_only = nc.seen_placements(tmp_path, labels=frozenset({nc.VERIFIED}))
    assert (G, "rotation", 4) not in verified_only and (G, "rotation", 1) in verified_only


def test_a_corrected_code_in_a_row_from_before_labels_is_corrected_too(tmp_path):
    # A row with no label reads as verified, which is the label the correction replaces.
    write_run(tmp_path, "20261201-000000", [row(CORRECTED, FLAT)], [CORRECTED])
    [course] = nc.handed_out(tmp_path)
    assert (course.label, course.marks) == (nc.UNVERIFIED, {nc.GOAL_HIDDEN})


def test_a_corrected_code_stored_under_another_label_is_left_as_stored(tmp_path):
    write_run(
        tmp_path,
        "20261207-000000",
        [row(CORRECTED, FLAT, label="unverified valid")],
        [CORRECTED],
        unverified=[CORRECTED],
    )
    [course] = nc.handed_out(tmp_path)
    assert (course.label, course.marks, course.corrected) == (nc.UNVERIFIED, frozenset(), None)
