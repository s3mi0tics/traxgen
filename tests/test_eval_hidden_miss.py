# Path: traxgen/tests/test_eval_hidden_miss.py
"""The hidden-goal miss rules, scored offline (s58-t6, #44).

Two halves. The rules themselves run on readings made here: `trail.read_run` and
`trail.earlier_frames` are replaced, so each case says exactly what the last frame
and the earlier frames saw. The labelled set on disk pins the counts the proposal
quotes; those tests skip on a machine without `screenshots/`.
"""

from __future__ import annotations

from pathlib import Path

import pytest

import scripts.eval_hidden_miss as ehm
from traxgen import trail
from traxgen.android import FinishReading, FinishStatus
from traxgen.boards import STANDARD_SQUARE
from traxgen.hex import HexVector as H
from traxgen.route_search import Route, course_of
from traxgen.track_graph import TrackStatus, TrackVerdict
from traxgen.types import TileKind as K

Rule = ehm.Rule

# E6YBPSFZ9B's route (s55-t69; rebuilt byte for byte in test_occlusion_census): pad and
# DROP on a level, CATCH below, a switch, and a goal rail the level is drawn over.
LEVEL = H(y=-2, x=0)
E6 = course_of(
    Route(
        (
            (K.STARTER, H(y=-2, x=1), 0),
            (K.DROP, H(y=-2, x=2), 1),
            (K.CATCH, H(y=-2, x=2), 3),
            (K.SWITCH_LEFT, H(y=-1, x=2), 0),
            (K.GOAL_RAIL, H(y=0, x=1), 5),
        ),
        (),
        LEVEL,
    ),
    plate_offsets=STANDARD_SQUARE,
)
FLAT = course_of(
    Route(
        (
            (K.STARTER, H(y=-6, x=4), 0),
            (K.CURVE, H(y=-6, x=5), 0),
            (K.GOAL_RAIL, H(y=-5, x=5), 4),
        )
    ),
    plate_offsets=STANDARD_SQUARE,
)

SEEN_MISS = trail.TrailReading(False, "1 of 1 trails end outside a goal")
CANNOT = trail.TrailReading(None, "no trail beside any launch pad")
FINISHED = trail.TrailReading(True, "1 of 1 trails end in a goal")
CAME_IN = trail.TrailReading(True, "earlier frames: in", frame=7)


@pytest.fixture
def seen(monkeypatch: pytest.MonkeyPatch):
    """Set what the last frame and the earlier frames see; returns the earlier-frames calls."""
    asked: list[int] = []

    def set_(last: trail.TrailReading, earlier: trail.TrailReading | None) -> list[int]:
        monkeypatch.setattr(ehm.trail, "read_run", lambda *_a: last)

        def early(*_a):
            asked.append(1)
            return earlier

        monkeypatch.setattr(ehm.trail, "earlier_frames", early)
        return asked

    return set_


# --- Which goals are under a level --------------------------------------------------


def test_e6s_goal_is_under_a_level_and_a_flat_courses_is_not() -> None:
    assert ehm.level_hidden(E6) == ((0, 1),)
    assert ehm.level_hidden(FLAT) == ()


def test_the_level_plate_alone_finds_e6s_goal() -> None:
    """The library rule (s59-t3, this script's former plate_hidden): half a step from a
    level's cell, nothing else."""
    assert trail.goals_under_level(E6) == ((0, 1),)
    assert trail.goals_under_level(FLAT) == ()


def test_where_the_reader_reads_the_plate_finds_what_level_hidden_finds() -> None:
    """Swept over every goal cell around one level: on each course the reader reads,
    the level plate alone finds the same goals as the census's whole level rule, and
    the sweep holds both kinds (goals under the plate, and clear of it)."""
    pad_drop_catch = (
        (K.STARTER, H(y=-2, x=1), 0), (K.DROP, H(y=-2, x=2), 1), (K.CATCH, H(y=-2, x=2), 3),
    )
    under = clear = 0
    for y in range(-7, 3):
        for x in range(-4, 9):
            if (y, x) in {(-2, 1), (-2, 2)}:
                continue
            try:
                course = course_of(
                    Route((*pad_drop_catch, (K.GOAL_RAIL, H(y=y, x=x), 0)), (), LEVEL),
                    plate_offsets=STANDARD_SQUARE,
                )
            except ValueError:  # no plate owns the cell
                continue
            if ehm.oc.reader_refusal(course) is not None:
                continue
            assert trail.goals_under_level(course) == ehm.level_hidden(course), (y, x)
            under += bool(ehm.level_hidden(course))
            clear += not ehm.level_hidden(course)
    assert under >= 1 and clear >= 1


# --- The rules ------------------------------------------------------------------------


def test_today_keeps_a_seen_miss_under_a_level(seen) -> None:
    asked = seen(SEEN_MISS, CAME_IN)
    assert ehm.read_with(Rule.TODAY, b"", [b""], E6).finished is False
    assert not asked


def test_cannot_tell_turns_a_seen_miss_under_a_level_into_no_verdict(seen) -> None:
    seen(SEEN_MISS, None)
    got = ehm.read_with(Rule.CANNOT_TELL, b"", [b""], E6)
    assert got.finished is None and "drawn under a level" in got.reason


def test_earlier_only_keeps_the_miss_when_earlier_frames_cannot_say(seen) -> None:
    seen(SEEN_MISS, None)
    assert ehm.read_with(Rule.EARLIER_ONLY, b"", [b""], E6).finished is False


@pytest.mark.parametrize("rule", [Rule.CANNOT_TELL, Rule.EARLIER_ONLY])
def test_both_rules_take_earlier_frames_that_see_the_marble_come_in(seen, rule) -> None:
    seen(SEEN_MISS, CAME_IN)
    got = ehm.read_with(rule, b"", [b""], E6)
    assert got.finished is True and got.frame == 7


@pytest.mark.parametrize("rule", list(Rule))
def test_a_seen_miss_with_its_goal_in_clear_view_stands(seen, rule) -> None:
    asked = seen(SEEN_MISS, CAME_IN)
    assert ehm.read_with(rule, b"", [b""], FLAT).finished is False
    assert not asked


@pytest.mark.parametrize("rule", list(Rule))
@pytest.mark.parametrize("last", [FINISHED, CANNOT])
def test_only_a_seen_miss_is_touched(seen, rule, last) -> None:
    asked = seen(last, CAME_IN)
    assert ehm.read_with(rule, b"", [b""], E6) is last
    assert not asked


# --- What the label becomes -----------------------------------------------------------

VALID = TrackVerdict(TrackStatus.VALID, "every route ends in a goal")
INVALID = TrackVerdict(TrackStatus.INVALID, "a dead end")
BURST = FinishReading(FinishStatus.FINISHED, 900, 10, "sparkle burst", 30)


@pytest.mark.parametrize(
    ("rules", "want"),
    [(VALID, trail.FinishLabel.UNVERIFIED_VALID), (INVALID, trail.FinishLabel.REJECTED)],
)
def test_under_cannot_tell_the_rules_decide_a_hidden_miss(seen, rules, want) -> None:
    seen(SEEN_MISS, None)
    reading = ehm.read_with(Rule.CANNOT_TELL, b"", [b""], E6)
    assert trail.label_run(reading, BURST, placement="active", rules=rules).label is want


# --- The search -----------------------------------------------------------------------


def test_search_reach_counts_only_readable_routes_with_a_goal_under_a_level(monkeypatch):
    """A flat route, a level route the reader refuses (goal beside the drop), and E6's:
    only E6's is where a rule acts."""
    import traxgen.route_search as rs

    monkeypatch.setattr(rs, "_is_valid", lambda *a, **k: True)
    flat = Route(
        ((K.STARTER, H(y=-6, x=4), 0), (K.CURVE, H(y=-6, x=5), 0), (K.GOAL_RAIL, H(y=-5, x=5), 4))
    )
    pad_drop_catch = (
        (K.STARTER, H(y=-2, x=1), 0), (K.DROP, H(y=-2, x=2), 1), (K.CATCH, H(y=-2, x=2), 3),
    )
    refused = Route((*pad_drop_catch, (K.GOAL_RAIL, H(y=-2, x=3), 0)), (), LEVEL)
    e6 = Route(
        (*pad_drop_catch, (K.SWITCH_LEFT, H(y=-1, x=2), 0), (K.GOAL_RAIL, H(y=0, x=1), 5)),
        (),
        LEVEL,
    )
    r = ehm.search_reach(routes=[flat, refused, e6])
    assert (r.valid, r.readable, r.under_level) == (3, 2, 1)
    assert (r.plate_agrees, r.plate_extra) == (1, 0)
    assert dict(r.by_shape) == {"level": 1}
    assert dict(r.readable_by_shape) == {"flat": 1, "level": 1}
    assert dict(r.by_goal) == {("GOAL_RAIL", 5): 1}


# --- The labelled set on disk ---------------------------------------------------------

ON_DISK = Path("screenshots/trail_cases/s54t7_dataset.json").exists()
needs_disk = pytest.mark.skipif(not ON_DISK, reason="no labelled runs on this machine")


@pytest.fixture(scope="module")
def labelled() -> list[ehm.Case]:
    return ehm.cases()


@needs_disk
def test_the_labelled_set_and_its_goals_under_a_level(labelled) -> None:
    """142 runs, 15 missed; 18 have a goal under a level, all from s57-t20's census."""
    assert len(labelled) == 142
    assert sum(1 for c in labelled if not c.label) == 15
    under = [c for c in labelled if c.hidden]
    assert len(under) == 18
    assert sorted(c.name for c in under if not c.label) == [
        "drop_side2_rail", "spiral_side5_rail", "three_entrance_funnel_side0_rail",
    ]


@needs_disk
def test_option_3_moves_only_e6_and_into_the_goal_hidden_bucket(labelled) -> None:
    """Since s59-t3 ``today`` is option 3 (Colby's call 5). A goal under a level changes a
    run only where the last frame does not see a trail end in it. The reader refuses 13 of
    the 18 as hidden under the raised route (`trail.read_run`); of the 5 it reads, 4 end
    in the goal in the last frame, and E6YBPSFZ9B, a seen miss rejected before s59, now
    reads "cannot tell", marked goal hidden. Its earlier frames would see it come in at
    frame 1 (s58-t6), but a hidden goal is the rules' alone (call 3), so it goes out
    unverified valid, and the two wrappers find no seen miss left to change."""
    under = [c for c in labelled if c.hidden]
    readable = [c for c in under if oc_refusal(c) is None]
    assert len(under) - len(readable) == 13
    assert sorted(c.name for c in readable) == [
        "5G54M37F4X", "AE9JFGXT6M", "E6YBPSFZ9B", "FJ3Q3YSONC", "WRHWR4OWJN",
    ]
    scored = {c.name: ehm.score(c) for c in readable}
    today = {n: s.readings[Rule.TODAY].finished for n, s in scored.items()}
    assert today == {
        "5G54M37F4X": True, "AE9JFGXT6M": True, "E6YBPSFZ9B": None,
        "FJ3Q3YSONC": True, "WRHWR4OWJN": True,
    }
    for name, s in scored.items():
        assert trail.goals_under_level(s.case.course) == s.case.hidden, name
        if name != "E6YBPSFZ9B":
            assert {s.labels[r].label for r in Rule} == {trail.FinishLabel.VERIFIED}, name
            assert not any(s.labels[r].goal_hidden for r in Rule), name
    e6 = scored["E6YBPSFZ9B"]
    for rule in Rule:
        assert e6.readings[rule].goal_hidden and e6.readings[rule].frame is None, rule
        assert e6.labels[rule].label is trail.FinishLabel.UNVERIFIED_VALID, rule
        assert e6.labels[rule].goal_hidden, rule


def oc_refusal(case: ehm.Case) -> str | None:
    return ehm.oc.reader_refusal(case.course)
