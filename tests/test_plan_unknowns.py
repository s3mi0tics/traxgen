"""The unknowns planner: its ranking, its boards, and the night plans that play them (s59-t16,
s59-t32).

Path: traxgen/tests/test_plan_unknowns.py
"""

from __future__ import annotations

import json
import re
from collections import Counter
from pathlib import Path

import pytest

import scripts.plan_unknowns as pu
from scripts.height_pieces import NE, NW, SE, E, W, build, off, rot_for, starter_rot
from scripts.height_pieces import Test as Layout
from scripts.night import ProbeRound, load_plan
from traxgen.domain import Course
from traxgen.parser import parse_course
from traxgen.route_search import basin_rotation
from traxgen.serializer import serialize_course
from traxgen.track_graph import TrackStatus, check_course
from traxgen.trail import layout_and_hidden
from traxgen.types import TileKind as K

PLANS_DIR = Path(pu.__file__).resolve().parent / "night_plans"
PLAN_FILES = ("s60-unknowns.json", "s59-followup.json", "s59-generalize.json",
              "s59-remaining-steps.json")
CASES = [(b, c) for b in pu.BOARDS for c in b.cases]
BUILT = {c.name: c.make() for _, c in CASES}


def raised_curve(basin_rot: int) -> Course:
    """A pad and a CURVE 2 up at one height, then a step down 2 into a GOAL_BASIN: a step from
    a piece that is not a launch pad, which no board has measured (s59-t38)."""
    return build(Layout("raised-curve", ((K.STARTER, (0, 0), starter_rot(E), 2),
                                         (K.CURVE, off(E), rot_for(2, W), 2),
                                         (K.GOAL_BASIN, off(E, NE), basin_rot, 0))))[1]


TOWARD = raised_curve(basin_rotation(NE))  # the basin's open side to the curve
AWAY = raised_curve(basin_rotation(NE) + 1)  # its closed side


@pytest.mark.parametrize(("b", "case"), CASES, ids=[c.name for _, c in CASES])
def test_each_course_is_pinned_uploaded_and_ready(b: pu.Board, case: pu.Case) -> None:
    course = BUILT[case.name]
    data = serialize_course(course)
    assert pu.sha256_of(course) == case.sha256
    assert serialize_course(parse_course(data)) == data
    assert case.code is not None
    assert pu.problems(b, case, course) == []


def test_tests_read_unmeasured_on_their_rule_or_as_played_and_controls_valid() -> None:
    for b, case in CASES:
        verdict = check_course(BUILT[case.name])
        if case.refusal is None:
            assert verdict.status is TrackStatus.VALID, case.name
        elif case.reads is not None:
            assert verdict.status is case.reads, case.name
        else:
            assert verdict.status is TrackStatus.UNMEASURED, case.name
            assert pu.detail(verdict.reason) == case.refusal, case.name
            assert b.lift(BUILT[case.name]).status is TrackStatus.VALID, case.name


def test_each_lift_lifts_its_own_rule_and_no_other() -> None:
    """Every other rule's lift leaves a test UNMEASURED: no lift passes everything."""
    for b, case in CASES:
        if case.refusal is None or case.reads is not None:
            continue
        for other in pu.BOARDS:
            if other.lift is not b.lift:
                lifted = other.lift(BUILT[case.name])
                assert lifted.status is TrackStatus.UNMEASURED, (case.name, other.name)


def test_a_lift_still_reads_the_course() -> None:
    """Lifted, a step into a basin turned away is a dead end, not VALID."""
    assert check_course(AWAY).status is TrackStatus.UNMEASURED
    assert pu.step_joins(AWAY).status is TrackStatus.INVALID
    assert pu.step_joins(TOWARD).status is TrackStatus.VALID


def test_the_trail_reader_reads_each_course_with_its_goal_in_view() -> None:
    for name, course in BUILT.items():
        layout, hidden = layout_and_hidden(course)
        assert len(layout.pads) == 1 and layout.goals, name
        assert hidden == (), name


@pytest.mark.parametrize("name", ["step-closed", "step-open", "generalize-closed",
                                  "generalize-open", "remaining-closed", "remaining-open"])
def test_each_step_control_is_its_test_with_one_height_changed(name: str) -> None:
    """The lower piece raised to the pad, or the pad lowered to it; nothing else moves."""
    from traxgen.heights import tile_heights

    cases = {c.name: c for c in pu.board(name).cases}
    tests = [c for c in cases.values() if c.refusal is not None]
    assert tests and len(cases) == 2 * len(tests)
    for test in tests:
        before = sorted(tile_heights(BUILT[test.name]))
        after = sorted(tile_heights(BUILT[f"{test.name}_control"]))
        changed = [(a, b) for a, b in zip(before, after, strict=True) if a != b]
        assert len(changed) == 1, test.name
        (kind, cell, was), (kind2, cell2, now) = changed[0]
        high, low = (int(h) for h in re.findall(r"heights (\d+) and (\d+)", test.refusal)[0])
        assert (kind, cell) == (kind2, cell2) and {was, now} == {high, low}, test.name


def test_step_of_names_the_lower_piece_and_whether_its_side_takes_a_marble() -> None:
    # The basin is entered from the SW, world side 4: its side 4 - rotation faces the curve.
    entered = (NE + 3) % 6
    toward, away = (entered - basin_rotation(NE)) % 6, (entered - basin_rotation(NE) - 1) % 6
    assert pu.step_of(TOWARD, check_course(TOWARD)) == pu.Step(K.CURVE, 2, K.GOAL_BASIN, 0,
                                                               toward, True)
    assert pu.step_of(AWAY, check_course(AWAY)) == pu.Step(K.CURVE, 2, K.GOAL_BASIN, 0,
                                                           away, False)
    form = pu.form_of(TOWARD, check_course(TOWARD))
    assert form == f"CURVE 2 beside GOAL_BASIN 0, its side {toward} open"
    assert pu.step_of(BUILT["step2"], check_course(BUILT["step2"])) is None  # measured now
    assert pu.step_of(BUILT["bernoulli_left"], check_course(BUILT["bernoulli_left"])) is None


def test_pad_steps_read_each_step_test_as_its_shape_and_each_control_as_none() -> None:
    shapes = {name: [pu.shape_of(s) for s in pu.pad_steps(course)]
              for name, course in BUILT.items()}
    assert shapes["step2"] == [pu.Shape(K.GOAL_BASIN, True, 2)]
    assert shapes["step5"] == [pu.Shape(K.GOAL_BASIN, True, 5)]
    assert shapes["basin_closed"] == [pu.Shape(K.GOAL_BASIN, False, 2)]
    assert shapes["curve_closed"] == [pu.Shape(K.CURVE, False, 5)]
    assert shapes["goal_rail_closed"] == [pu.Shape(K.GOAL_RAIL, False, 2)]
    assert shapes["curve_open"] == [pu.Shape(K.CURVE, True, 2)]
    for _b, case in CASES:
        if case.refusal is None:
            assert shapes[case.name] == [], case.name
    # A rail from a raised pad is no step (rail_over's CURVE sits under the rail).
    assert shapes["straight5"] == shapes["rail_over_curve"] == []


def test_pad_steps_read_every_port_not_only_where_the_walk_stopped() -> None:
    """A pad 2 up with a closed CURVE side at its E port and a closed basin side at its NW
    port: neither is a connection, so no marble loads (s59-t64), and both are read.

    With the CURVE's open side 2 to the pad, the pad has a second lower piece at its ports.
    No play held that pad form, so the open step is unmeasured (s59-t77): the rule reads the
    closed step alone, and `step_shapes`, which is geometry, still lists both."""
    def two_steps(curve_side: int) -> Course:
        return build(Layout("two-steps", ((K.STARTER, (0, 0), starter_rot(E), 2),
                                          (K.CURVE, off(E), rot_for(curve_side, W), 0),
                                          (K.GOAL_BASIN, off(NW), rot_for(3, SE), 0))))[1]

    basin = pu.Step(K.STARTER, 2, K.GOAL_BASIN, 0, 3, False)
    closed = two_steps(1)
    verdict = check_course(closed)
    assert verdict.status is TrackStatus.INVALID
    assert verdict.reason == "no valid connection to the starter: no marble loads"
    assert pu.pad_steps(closed) == (pu.Step(K.STARTER, 2, K.CURVE, 0, 1, False), basin)

    mixed = two_steps(2)
    verdict = check_course(mixed)
    assert verdict.status is TrackStatus.UNMEASURED
    assert verdict.reason == "pieces side by side at heights 2 and 0: unmeasured"
    assert pu.pad_steps(mixed) == (basin,)
    assert [(s.low, s.opens) for s in pu.step_shapes(mixed)] == [
        (K.CURVE, True), (K.GOAL_BASIN, False)]


def test_each_shape_is_held_by_one_test_and_the_generalize_boards_add_only_new_ones() -> None:
    shapes = pu.board_shapes()
    assert all(len(tests) == 1 for tests in shapes.values()), shapes
    new = {name for b in ("generalize-closed", "generalize-open")
           for name in (c.name for c in pu.board(b).cases if c.refusal is not None)}
    assert len(new) == 8
    assert {s.low for s, (test,) in shapes.items() if test.split()[0] in new} >= {
        K.SWITCH_RIGHT, K.THREEWAY, K.CROSS}


def test_the_remaining_boards_hold_the_eight_shapes_s59_t42_left_with_no_board() -> None:
    """s59-t42's pad-step table ended with 8 sampled shapes no board held (s59-t44)."""
    shapes = pu.board_shapes()
    remaining = {c.name for b in ("remaining-closed", "remaining-open")
                 for c in pu.board(b).cases if c.refusal is not None}
    held = {s for s, (test,) in shapes.items() if test.split()[0] in remaining}
    assert len(remaining) == len(held) == 8
    assert held == {pu.Shape(K.GOAL_BASIN, False, 7), pu.Shape(K.SWITCH_LEFT, False, 2),
                    pu.Shape(K.GOAL_BASIN, False, 4), pu.Shape(K.SWITCH_RIGHT, True, 5),
                    pu.Shape(K.CROSS, False, 2), pu.Shape(K.CROSS, True, 2),
                    pu.Shape(K.THREEWAY, True, 5), pu.Shape(K.GOAL_RAIL, False, 4)}


def test_pad_step_report_lists_each_shape_with_its_tests_commonest_first() -> None:
    pads = Counter({pu.Shape(K.CURVE, False, 2): 6, pu.Shape(K.SWITCH_RIGHT, False, 2): 6,
                    pu.Shape(K.CROSS, True, 2): 1})
    lines = pu.pad_step_report(pads, 13, {pu.Shape(K.CURVE, False, 2): ["curve_closed2 ABC"]})
    assert lines[1].startswith("pad steps in the sample: 13 courses hold one; by shape "
                               "(13 in all)")
    assert lines[2:] == ["  CURVE, closed side, pad 2 up 6: curve_closed2 ABC",
                         "  SWITCH_RIGHT, closed side, pad 2 up 6: no board",
                         "  CROSS, open side, pad 2 up 1: no board"]
    assert pu.pad_step_report(Counter(), 0, {}) == []


def test_step_report_groups_by_the_lower_piece_and_the_fall() -> None:
    steps = Counter({pu.Step(K.STARTER, 2, K.GOAL_BASIN, 0, 2, True): 3,
                     pu.Step(K.STARTER, 5, K.CURVE, 0, 0, True): 2,
                     pu.Step(K.STARTER, 2, K.CURVE, 0, 1, False): 1})
    lines = pu.step_report(steps)
    assert lines[1] == "steps between heights in the search sample: 6"
    assert lines[-2] == ("  by the lower piece: GOAL_BASIN, open side 3; CURVE, open side 2; "
                         "CURVE, closed side 1")
    assert lines[-1] == "  by the fall: 2 4; 5 2"
    assert pu.step_report(Counter()) == []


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
            return {**BUILT, "raised_curve": TOWARD}[name]
        return make

    names = ["step2", "step0", "raised_curve", "bernoulli_left"]
    tally = pu.search_tally([maker(n) for n in names], stride=2)
    assert (tally.candidates, tally.checked, built) == (4, 2, ["step0", "bernoulli_left"])
    assert tally.statuses == Counter({"VALID": 1, "UNMEASURED": 1})

    every = pu.search_tally([maker(n) for n in names], stride=1)
    assert every.statuses == Counter({"INVALID": 1, "VALID": 1, "UNMEASURED": 2})
    assert every.labels[pu.SIDE_BY_SIDE] == 1
    assert sum(every.forms[pu.SIDE_BY_SIDE].values()) == 1
    assert [s.high for s in every.steps.elements()] == [K.CURVE]
    # A pad step counts whatever the verdict (step2 reads INVALID); the raised curve's step
    # is from a CURVE, not a pad.
    assert every.pads == Counter({pu.Shape(K.GOAL_BASIN, True, 2): 1})
    assert every.pad_courses == 1
    # The corpus' word for it: one row per unknown across both pools.
    assert every.labels["BERNOULLI_SMALL_LEFT rails"] == 1


def test_corpus_tally_counts_whole_course_and_walk_reasons() -> None:
    tally = pu.corpus_tally([TOWARD, BUILT["bernoulli_left"], BUILT["step0"]])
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
    assert {b for p in pu.PLANS.values() for b in p.boards} == names


def test_the_night_plans_play_every_board_once_with_its_codes() -> None:
    """Across the plans each board is played whole once, under its declared outcome; a
    replay plays some of a board's codes again under a declared outcome of its own."""
    whole: Counter = Counter()
    for name in PLAN_FILES:
        plan = load_plan(PLANS_DIR / name, repeat=False, seed=0)
        assert all(isinstance(r, ProbeRound) for r in plan.rounds), name
        for rnd in plan.rounds:
            assert isinstance(rnd, ProbeRound) and rnd.judge is not None
            b = pu.board(rnd.judge.removeprefix("scripts.plan_unknowns --judge "))
            assert rnd.judge == f"scripts.plan_unknowns --judge {b.name}"
            codes = tuple(c.code for c in b.cases)
            if rnd.probe == codes:
                assert (rnd.name, rnd.declared, rnd.runs) == (b.name, b.declared, 1)
                whole[b.name] += 1
            else:
                assert set(rnd.probe) < set(codes) and rnd.declared != b.declared, rnd.name
    assert whole == Counter({b.name: 1 for b in pu.BOARDS})


def test_judge_reads_a_pale_play_button_as_refused_on_every_run(tmp_path: Path) -> None:
    """A pale button is its own reading, not 'unread'; a replay's runs each get a line."""
    step2 = pu.board("step-down").cases[0]
    folder = tmp_path / step2.code
    for run, record in ((folder, {"error": "the app died"}),
                        (folder / "run_2", {"placement": "inactive", "frames": 0}),
                        (folder / "run_1", {"placement": "inactive", "frames": 0})):
        run.mkdir(parents=True, exist_ok=True)
        (run / "frames.json").write_text(json.dumps(record))
    lines = [line for line in pu.judge("step-down", tmp_path) if line.startswith("step2 ")]
    assert lines[0] == f"step2 {step2.code} [{step2.code}]: no run (the app died)"
    assert [line.split("]")[0] for line in lines[1:]] == [f"step2 {step2.code} [run_1",
                                                         f"step2 {step2.code} [run_2"]
    assert all(f"reads as: {pu.REFUSED};" in line for line in lines[1:])
    assert all("unread" not in line for line in lines)


def test_judge_says_no_run_where_no_frames_are(tmp_path: Path) -> None:
    for b in pu.BOARDS:
        lines = pu.judge(b.name, tmp_path)
        assert lines[0] == f"{b.name}: {b.declared}"
        assert [line.split(":")[0] for line in lines[1:]] == [f"{c.name} {c.code}" for c in b.cases]
        assert all("no run" in line for line in lines[1:])


# --- every played course against the checker, one row each (s59-t64) ------------------------

def test_a_refused_step_board_is_a_pad_with_no_other_way_out(tmp_path: Path) -> None:
    """What separates the 9 boards the app refused from the 13 it played: whether the pad
    has a way out besides the step. The lower piece's side does not. With no frames to
    read, each row takes the play its case records and says so."""
    rows = pu.board_rows(tmp_path)
    tests = [row for row in rows if row.steps]
    assert (len(rows), len(tests)) == (43, 22)
    assert Counter((row.ways_out, row.status, row.result) for row in tests) == Counter({
        (0, TrackStatus.INVALID, "refused"): 9,
        (1, TrackStatus.VALID, "finished"): 13,
    })
    assert all(("open side" in row.steps) == (row.ways_out == 0) for row in tests)
    assert all(row.agrees and row.result == "finished" for row in rows if not row.steps)
    recorded = "(as recorded: no frames here)"
    assert str(rows[0]) == ("UZZS7P4JUP | step-down/step2 | play 1 | GOAL_BASIN, open side, "
                            f"pad 2 up | 0 | INVALID | {pu.REFUSED} {recorded} | as played")
    assert str(rows[2]) == (f"PKASEE5GTD | step-down/step0 | play 1 | none | 1 | VALID | "
                            f"{pu.FINISH_ROUTE} {recorded} | as played")


def test_the_records_finishes_read_as_played() -> None:
    rows = pu.record_rows()
    assert Counter((row.result, row.status, row.agrees) for row in rows) == Counter({
        ("finished", TrackStatus.VALID, True): 17,
        ("missed", TrackStatus.INVALID, True): 3,
    })


def test_the_table_names_each_course_the_checker_does_not_read_as_played() -> None:
    def row(code: str, status: TrackStatus, result: str, steps: str = "",
            play: int = 1) -> pu.PlayedRow:
        return pu.PlayedRow(code, "sample/x", steps, 1, status, result, "the play", play)

    rows = [row("AAA", TrackStatus.VALID, "finished", "CURVE, open side, pad 2 up"),
            row("BBB", TrackStatus.VALID, "missed"),
            row("BBB", TrackStatus.VALID, "finished", play=2),
            row("CCC", TrackStatus.INVALID, "refused"),
            row("DDD", TrackStatus.INVALID, "finished"),
            row("EEE", TrackStatus.VALID, "unread"),
            row("FFF", TrackStatus.UNMEASURED, "finished")]
    assert [r.agrees for r in rows] == [True, False, True, True, False, None, None]
    lines = pu.played_table(rows)
    assert lines[2].endswith("| the play | NOT AS PLAYED")
    assert lines[-3] == ("play 1, 6 courses: 2 as played, 2 not, 2 with no reading; "
                         "not as played: BBB; not as played: DDD")
    assert lines[-2] == "play 2, 1 courses: 1 as played, 0 not, 0 with no reading"
    assert lines[-1] == ("1 hold a pad step; by the pad's other ways out and the checker's "
                         "reading: 1, VALID: 1")


@pytest.mark.parametrize("source", ["sample", "sides"])
def test_the_sample_and_side_rows_come_from_the_uploaded_files(
    source: str, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The step sample (s59-t60) and the side boards (s59-t69) are read the same way: the
    course from its uploaded file, a row per saved run."""
    import hashlib

    import scripts.probe_step_sample as sample

    monkeypatch.setattr(sample, "MANIFEST", tmp_path / "manifest.json")
    monkeypatch.setattr(pu, "SIDES_MANIFEST", tmp_path / "manifest.json")
    rows_of = {"sample": pu.sample_rows, "sides": pu.side_rows}[source]
    assert rows_of(tmp_path) == []  # no manifest on this machine
    data = serialize_course(BUILT["curve_closed"])
    (tmp_path / "valid-01.course").write_bytes(data)
    row = {"code": "ABC", "name": "valid-01", "file": "valid-01.course",
           "sha256": hashlib.sha256(data).hexdigest()}
    (tmp_path / "manifest.json").write_text(json.dumps({"courses": [row]}))
    assert [str(r) for r in rows_of(tmp_path)] == [
        f"ABC | {source}/valid-01 | play 1 | CURVE, closed side, pad 5 up | 1 | VALID | "
        "no run (no frames on disk) | no reading"]
    # Two saved runs of the course: a row per play, oldest first.
    for run, record in ((tmp_path / "ABC", {"placement": "inactive", "frames": 0}),
                        (tmp_path / "ABC" / "run_1", {"error": "the app died"})):
        run.mkdir(parents=True)
        (run / "frames.json").write_text(json.dumps(record))
    assert [(r.play, r.result, r.played) for r in rows_of(tmp_path)] == [
        (1, "unread", "no run (no frames after play)"), (2, "unread", "no run (the app died)")]
    (tmp_path / "valid-01.course").write_bytes(data + b"x")
    with pytest.raises(ValueError, match="does not match the manifest's sha256"):
        rows_of(tmp_path)



# --- the shapes the app has played (s59-t67) -------------------------------------------------

def test_step_shapes_are_geometry_and_list_a_step_the_rule_does_not_read() -> None:
    """`pad_steps` lists the steps the rule reads; `step_shapes` lists every pad above a
    lower piece, with the piece's own height and the pad's way out."""
    played = BUILT["curve_closed"]  # JEQ3HSZ7WB: a rail from the pad, a closed CURVE side
    assert pu.step_shapes(played) == (
        pu.PlayedShape(K.CURVE, False, 1, 0, 5, "a rail"),)
    assert str(pu.step_shapes(BUILT["step2"])[0]) == (
        "GOAL_BASIN, open side 2, on the plate, pad 2 above it, the pad's marble leaves by "
        "no way")
    # A pad 7 up over an open basin side, its only neighbour: outside the played falls.
    unplayed = build(Layout("open7", ((K.STARTER, (0, 0), starter_rot(E), 7),
                                      (K.GOAL_BASIN, off(E), basin_rotation(E), 0))))[1]
    assert pu.pad_steps(unplayed) == ()
    assert pu.step_shapes(unplayed) == (
        pu.PlayedShape(K.GOAL_BASIN, True, 2, 0, 7, pu.NO_WAY_OUT),)
    assert check_course(unplayed).status is TrackStatus.UNMEASURED
    assert all(pu.step_shapes(BUILT[c.name]) == () for _, c in CASES if c.refusal is None)


def test_the_shapes_table_says_what_the_played_steps_span() -> None:
    courses = [("AAA", "board/x", BUILT["curve_closed"]), ("BBB", "board/y", BUILT["step2"]),
               ("CCC", "board/z", BUILT["cross_open5"])]
    lines = pu.shapes_table(courses)
    assert lines[1] == ("AAA | board/x | CURVE, closed side 1, on the plate, pad 5 above it, "
                        "the pad's marble leaves by a rail")
    assert lines[4:] == [
        "3 played pad steps; they span:",
        "  closed side: kinds CURVE; heights 0; falls 5; ways out a rail; sides CURVE 1 at 5",
        "  open side, the pad has no other way out: kinds CROSS, GOAL_BASIN; heights 0; "
        "falls 2, 5; ways out no way; sides CROSS 1 at 5, GOAL_BASIN 2 at 2",
    ]


def test_the_envelope_lists_each_side_with_the_falls_it_was_played_at() -> None:
    """The side is part of an open shape (s59-t70): one piece's two sides are two entries,
    and one side's two falls are one."""
    def open_side(side: int, fall: int) -> pu.PlayedShape:
        return pu.PlayedShape(K.CURVE, True, side, 0, fall, "a piece at its height")

    spans = pu.played_envelope([open_side(2, 5), open_side(2, 2), open_side(0, 2)])
    assert spans["open side, the pad has another way out"]["sides"] == [
        "CURVE 0 at 2", "CURVE 2 at 2/5"]


def test_the_boards_among_the_played_step_courses_are_the_22_tests() -> None:
    boards = [(code, source) for code, source, _ in pu.played_step_courses()
              if not source.startswith(("sample/", "sides/"))]
    assert len(boards) == 22 and boards[0] == ("UZZS7P4JUP", "step-down/step2")


@pytest.mark.skipif(not pu.SIDES_MANIFEST.exists(),
                    reason="the side boards' uploaded courses are not on this machine")
def test_the_18_side_boards_are_among_the_played_step_courses() -> None:
    """Each as its manifest names it, last in the table, holding the one open side its
    row's shape says."""
    rows = json.loads(pu.SIDES_MANIFEST.read_text())["courses"]
    sides = [(code, source, course) for code, source, course in pu.played_step_courses()
             if source.startswith("sides/")]
    assert [(code, source) for code, source, _ in sides] == [
        (row["code"], f"sides/{row['name']}") for row in rows]
    assert len(sides) == 18
    for row, (_, _, course) in zip(rows, sides, strict=True):
        (step,) = pu.step_shapes(course)
        assert step.opens and [step.low.name, step.side, step.fall] == row["shape"]


def test_step_shapes_give_a_lower_piece_on_stackers_its_height_and_the_fall_to_it() -> None:
    """Every played lower piece stood on the plate, so its height is 0 and the fall is the
    pad's height in every played row. The tests that hold the played tables to the uploaded
    files lean on both fields to say so; here they differ."""
    from tests.test_track_graph import pad_above

    (step,) = pu.step_shapes(pad_above(K.CURVE, 2, 7, way_out="piece", low_up=2))
    assert (step.low, step.opens, step.side, step.low_up, step.fall) == (K.CURVE, True, 2, 2, 5)


def test_step_shapes_count_a_way_out_only_where_the_pad_s_marble_can_leave() -> None:
    """A CURVE at the pad's height with its closed side to the pad is no way out: the
    refused boards' group and the played group are told apart by this."""
    from tests.test_track_graph import pad_above

    (step,) = pu.step_shapes(pad_above(K.GOAL_BASIN, 0, 2, way_out="closed"))
    assert step.way_out == pu.NO_WAY_OUT
    (step,) = pu.step_shapes(pad_above(K.GOAL_BASIN, 0, 2, way_out="piece"))
    assert step.way_out == "a piece at its height"


def test_a_pale_play_button_is_a_refusal_whatever_trail_its_frames_show(tmp_path: Path) -> None:
    """`--played` reads each saved run with `read_play`. A pale button is the app refusing
    the layout, and is never read by its trail as a finish or a miss."""
    import scripts.probe_step_sides as sides
    from tests.test_probe_step_turned import play
    from traxgen.android import PLACEMENT_KEY

    course, _ = sides.PICKS[0].build()
    play(tmp_path / "pale", course, 1.0, **{PLACEMENT_KEY: "inactive"})
    play(tmp_path / "white", course, 1.0, **{PLACEMENT_KEY: "active"})
    assert pu.read_play(course, tmp_path / "pale") == ("refused", pu.REFUSED)
    assert pu.read_play(course, tmp_path / "white")[0] == "finished"
