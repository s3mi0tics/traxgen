"""The unknowns planner: its ranking, its boards, and the s60 night plan that plays them (s59-t16).

Path: traxgen/tests/test_plan_unknowns.py
"""

from __future__ import annotations

from collections import Counter
from pathlib import Path

import pytest

import scripts.plan_unknowns as pu
from scripts.height_pieces import E, build, off, rot_for, starter_rot
from scripts.height_pieces import Test as Layout
from scripts.night import ProbeRound, load_plan
from traxgen.parser import parse_course
from traxgen.serializer import serialize_course
from traxgen.track_graph import TrackStatus, check_course
from traxgen.trail import layout_and_hidden
from traxgen.types import TileKind as K

PLAN = Path(pu.__file__).resolve().parent / "night_plans" / "s60-unknowns.json"
CASES = [(b, c) for b in pu.BOARDS for c in b.cases]
BUILT = {c.name: c.make() for _, c in CASES}


@pytest.mark.parametrize(("b", "case"), CASES, ids=[c.name for _, c in CASES])
def test_each_course_is_pinned_uploaded_and_ready(b: pu.Board, case: pu.Case) -> None:
    course = BUILT[case.name]
    data = serialize_course(course)
    assert pu.sha256_of(course) == case.sha256
    assert serialize_course(parse_course(data)) == data
    assert case.code is not None
    assert pu.problems(b, case, course) == []


def test_tests_read_unmeasured_on_their_rule_and_controls_valid() -> None:
    for b, case in CASES:
        verdict = check_course(BUILT[case.name])
        if case.refusal is None:
            assert verdict.status is TrackStatus.VALID, case.name
        else:
            assert verdict.status is TrackStatus.UNMEASURED, case.name
            assert pu.detail(verdict.reason) == case.refusal, case.name
            assert b.lift(BUILT[case.name]).status is TrackStatus.VALID, case.name


def test_each_lift_lifts_its_own_rule_and_no_other() -> None:
    """Every other board's lift leaves a test UNMEASURED: no lift passes everything."""
    for b, case in CASES:
        if case.refusal is None:
            continue
        for other in pu.BOARDS:
            if other is not b:
                lifted = other.lift(BUILT[case.name])
                assert lifted.status is TrackStatus.UNMEASURED, (case.name, other.name)


def test_a_lift_still_reads_the_course() -> None:
    """Lifted, a step into a basin turned away is a dead end, not VALID."""
    away = build(Layout("away",((K.STARTER, (0, 0), starter_rot(E), 2),
                               (K.GOAL_BASIN, off(E), 0, 0))))[1]
    assert check_course(away).status is TrackStatus.UNMEASURED
    assert pu.step_joins(away).status is TrackStatus.INVALID


def test_the_trail_reader_reads_each_course_with_its_goal_in_view() -> None:
    for name, course in BUILT.items():
        layout, hidden = layout_and_hidden(course)
        assert len(layout.pads) == 1 and len(layout.goals) == 1, name
        assert hidden == (), name


def test_walk_labels_drop_the_cell_and_heights() -> None:
    assert pu.walk_label("pieces side by side at heights 5 and 0: unmeasured") == pu.SIDE_BY_SIDE
    assert pu.walk_label("a second marble reaches the SWITCH_LEFT at (1, 2): which reaches it "
                         "first decides its lever (s48-t4)") == "a second marble at a switch"
    unknown = pu.walk_label("cell (3, -1) holds more than one tile")
    assert unknown == "cell (y, x) holds more than one tile"


@pytest.mark.parametrize(("catch_up", "far_up"), [(0, 0), (0, 4), (4, 0)])
def test_catch_rail_falls_measures_each_end_from_the_catch(catch_up: int, far_up: int) -> None:
    course = build(Layout("catch", ((K.CATCH, (0, 0), rot_for(2, E), catch_up),
                                    (K.GOAL_BASIN, off(E, E), 0, far_up)),
                          rails=(((0, 0), False, off(E, E), False, E),)))[1]
    assert list(pu.catch_rail_falls(course)) == [far_up - catch_up]


def test_catch_rail_falls_reads_the_boards_catch_under_its_drop() -> None:
    assert list(pu.catch_rail_falls(BUILT["catch_rail"])) == [0]
    assert list(pu.catch_rail_falls(BUILT["catch_beside"])) == []


def test_search_tally_checks_every_stride_th_course_only() -> None:
    built: list[str] = []

    def maker(name: str):
        def make():
            built.append(name)
            return BUILT[name]
        return make

    names = ["step2", "step0", "step5", "bernoulli_left"]
    tally = pu.search_tally([maker(n) for n in names], stride=2)
    assert (tally.candidates, tally.checked, built) == (4, 2, ["step0", "bernoulli_left"])
    assert tally.statuses == Counter({"VALID": 1, "UNMEASURED": 1})

    every = pu.search_tally([maker(n) for n in names], stride=1)
    assert every.labels[pu.SIDE_BY_SIDE] == 2
    assert sum(every.forms[pu.SIDE_BY_SIDE].values()) == 2
    # The corpus' word for it: one row per unknown across both pools.
    assert every.labels["BERNOULLI_SMALL_LEFT rails"] == 1


def test_corpus_tally_counts_whole_course_and_walk_reasons() -> None:
    tally = pu.corpus_tally([BUILT["step2"], BUILT["bernoulli_left"], BUILT["step0"]])
    assert (tally.tracks, tally.colby_tracks) == (3, 3)
    assert tally.labels[pu.SIDE_BY_SIDE] == 1
    assert tally.labels["BERNOULLI_SMALL_LEFT rails"] == 1
    assert sum(tally.labels.values()) == 2
    assert tally.colby_labels == tally.labels


def test_rank_puts_the_search_first_then_colbys_tracks_then_all() -> None:
    search = pu.SearchTally(100, 10, Counter(), Counter({"a": 1, "b": 3}), {})
    corpus = pu.CorpusTally(50, 5, Counter({"c": 40, "d": 9, "a": 2}), Counter({"d": 2}))
    ranked = pu.rank(search, corpus)
    assert [u.label for u in ranked] == ["b", "a", "d", "c"]
    assert [u.buildable for u in ranked] == [True, True, True, False]
    assert pu.plan_note(ranked[-1]).startswith("not from his set")


def test_every_planned_board_exists() -> None:
    names = {b.name for b in pu.BOARDS}
    assert {p.board for p in pu.PLANS.values() if p.board} == names


def test_the_night_plan_plays_every_board_once_with_its_codes() -> None:
    plan = load_plan(PLAN, repeat=False, seed=0)
    rounds = [r for r in plan.rounds if isinstance(r, ProbeRound)]
    assert len(rounds) == len(plan.rounds) == len(pu.BOARDS)
    for rnd, b in zip(rounds, pu.BOARDS, strict=True):
        assert rnd.name == b.name
        assert rnd.probe == tuple(c.code for c in b.cases)
        assert rnd.judge == f"scripts.plan_unknowns --judge {b.name}"
        assert rnd.declared == b.declared


def test_judge_says_no_run_where_no_frames_are(tmp_path: Path) -> None:
    for b in pu.BOARDS:
        lines = pu.judge(b.name, tmp_path)
        assert lines[0] == f"{b.name}: {b.declared}"
        assert [line.split(":")[0] for line in lines[1:]] == [f"{c.name} {c.code}" for c in b.cases]
        assert all("no run" in line for line in lines[1:])
