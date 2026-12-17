"""D104's guard, narrowed to a switch a second marble reaches, and the *switch, one marble* mark.

Path: traxgen/tests/test_switch_guard.py

Colby's call 8 (s59): where a pad releases several marbles and each switch is reached by one,
the one-marble tables decide and the verdict carries the mark (s59-t5). Where two of them
reach one switch, which arrives first decides its lever (s48-t4), so the state search decides
over every order, and its answer follows the words that name the switch (s59-t17).

Every course is one launch pad P at rotation 0 on a lone plate, so its marbles leave by
world sides 0 (E), 2 (NW) and 4 (SW), wherever a piece takes them in.
"""

from __future__ import annotations

import scripts.probe_rails as probe_rails
from traxgen.domain import Course
from traxgen.graph import goal_rotation_for
from traxgen.hex import HexVector
from traxgen.layout import TilePlacement, build_course
from traxgen.track_graph import SECOND_MARBLE, Doorway, TrackStatus, check_course
from traxgen.types import TileKind

P = HexVector(y=-3, x=2)


def at(dy: int, dx: int) -> HexVector:
    return P + HexVector(y=dy, x=dx)


# Cells around P, all on the lone plate and none a half-hole.
S = at(0, 1)  # P's East neighbour: P's side-0 marble enters it by world side 3
A, B = at(-1, 0), at(-1, 1)  # P's side-2 marble: A, then B, then into S by world side 2
C, D, E = at(1, -1), at(1, 0), at(1, 1)  # P's side-4 marble: C, D, E, then into S by side 5
NE_OF_S = at(-1, 2)
FAR = at(-1, 3)

# Each piece's rotation turns the marble the way the route needs it, by
# `track_graph`'s tables: CURVE 0<->2 and 3<->4, CROSS 1<->4 and 2<->5.
SOUTH_ROUTE = (
    (TileKind.CURVE, C, 3),  # in by world 1, out by 0
    (TileKind.CROSS, D, 2),  # in by 3, out by 0
    (TileKind.CURVE, E, 5),  # in by 3, out by 2: into S by its world side 5
)
NORTH_ROUTE = (
    (TileKind.CURVE, A, 2),  # in by world 5, out by 0
    (TileKind.CURVE, B, 3),  # in by 3, out by 5: into S by its world side 2
)


def course(*tiles: tuple[TileKind, HexVector, int]) -> Course:
    """P and `tiles`, each (kind, world cell, rotation), on one lone plate."""
    return build_course(
        plate_world_positions=(HexVector(y=0, x=0),),
        tiles=(
            TilePlacement(TileKind.STARTER, 0, P, 0),
            *(TilePlacement(k, 0, cell, r) for k, cell, r in tiles),
        ),
    )


def goal(cell: HexVector, travel: int) -> tuple[TileKind, HexVector, int]:
    """A GOAL_RAIL on `cell` catching a marble travelling `travel`."""
    return (TileKind.GOAL_RAIL, cell, goal_rotation_for(travel))


def switch_beside_a_goal(first: tuple[TileKind, HexVector, int]) -> Course:
    """Two marbles: P's side-2 marble through a SWITCH_LEFT into a goal, and `first` on P's
    side 0. The switch at A, turned 3, is entered by its own side 2 and leaves by its 4,
    world 1."""
    return course(first, (TileKind.SWITCH_LEFT, A, 3), goal(A.neighbor(1), 1))


# --- what the guard lets in, marked ----------------------------------------------


def test_a_second_marble_that_never_reaches_the_switch_is_checked_and_marked() -> None:
    """The shape of s58-t48's 2,584: the pad's other marble runs straight into a goal."""
    verdict = check_course(switch_beside_a_goal(goal(S, 0)))
    assert verdict.status is TrackStatus.VALID, verdict
    assert verdict.switch_one_marble


def test_a_marked_course_can_be_invalid() -> None:
    """The other marble rolls off a curve into an empty cell: lost, whatever the lever does."""
    verdict = check_course(switch_beside_a_goal((TileKind.CURVE, S, 0)))
    assert verdict.status is TrackStatus.INVALID, verdict
    assert verdict.reason == "dead end: nothing behind this doorway"
    assert verdict.switch_one_marble


def test_two_marbles_and_no_switch_carry_no_mark() -> None:
    verdict = check_course(course(goal(S, 0), goal(A, 2)))
    assert verdict.status is TrackStatus.VALID
    assert not verdict.switch_one_marble


def test_one_marble_through_a_switch_carries_no_mark() -> None:
    """D104's one-marble case was never guarded: P's only joined side is the switch's."""
    verdict = check_course(course((TileKind.SWITCH_LEFT, A, 3), goal(A.neighbor(1), 1)))
    assert verdict.status is TrackStatus.VALID
    assert not verdict.switch_one_marble


# --- where two marbles reach one switch, the state search decides --------------------


def at_the_switch(verdict_cell: HexVector) -> str:
    return f"{SECOND_MARBLE} the SWITCH_LEFT at {(verdict_cell.y, verdict_cell.x)}: "


def both_into_side_2() -> Course:
    """Both marbles join in a THREEWAY at S (own sides 1 and 3, out by 5) and enter a switch at
    NE_OF_S by its side 2, with a goal past each branch. The first leaves by its branch 4,
    flipping the lever, and the second by 0 (s58-t43), in either order."""
    return course(
        (TileKind.THREEWAY, S, 2),
        *SOUTH_ROUTE,
        (TileKind.SWITCH_LEFT, NE_OF_S, 2),  # in by world 4, its own 2
        goal(NE_OF_S.neighbor(0), 0),  # past its branch 4
        goal(NE_OF_S.neighbor(2), 2),  # past its branch 0
    )


def test_two_marbles_that_finish_in_every_order_are_valid() -> None:
    """Unmarked: two marbles do reach one switch. The answer is the search's, after the
    words that name the switch."""
    verdict = check_course(both_into_side_2())
    assert verdict.status is TrackStatus.VALID, verdict
    assert verdict.reason == at_the_switch(NE_OF_S) + (
        "every marble ends in a goal, in every order (2 ways)"
    )
    assert not verdict.switch_one_marble


def test_two_marbles_into_one_switch_where_one_order_finishes_are_unmeasured() -> None:
    """s48-t4's board in miniature: P's side-0 marble enters S by its held side 4, the
    side-4 marble by its branch 0. If the side-4 marble is first, the lever flips and both
    pass into the goal; if the side-0 marble is first, it is held. Orders disagree, so
    UNMEASURED, at the second marble's doorway into the switch. Without the guard the walk
    says INVALID."""
    verdict = check_course(
        course((TileKind.SWITCH_LEFT, S, 5), *SOUTH_ROUTE, goal(NE_OF_S, 1))
    )
    assert verdict.status is TrackStatus.UNMEASURED, verdict
    assert verdict.reason.startswith(at_the_switch(S) + "orders disagree: 1 of 2 ways")
    assert verdict.at == Doorway(cell=S, side=5)
    assert not verdict.switch_one_marble


def test_two_marbles_that_join_before_a_switch_are_invalid() -> None:
    """The marbles meet in a THREEWAY at S, and both go on through a curve into a switch by
    its branch 0. The first passes and flips the lever, which then holds the second: lost in
    every order. The walk follows the second marble only as far as the join, so the guard
    walks each marble alone. Without that this reads VALID, marked."""
    verdict = check_course(
        course(
            (TileKind.THREEWAY, S, 2),
            *SOUTH_ROUTE,
            (TileKind.CURVE, NE_OF_S, 4),  # in by world 4, out by 0
            (TileKind.SWITCH_LEFT, FAR, 3),  # in by own 0, out by own 2: world 5
            goal(FAR.neighbor(5), 5),
        )
    )
    assert verdict.status is TrackStatus.INVALID, verdict
    assert verdict.reason.startswith(at_the_switch(FAR) + "every order loses a marble; one: ")
    assert verdict.reason.endswith("its lever at SWITCH_RIGHT, holds a marble entering by its "
                                   "side 0")
    assert not verdict.switch_one_marble


def test_a_second_marble_against_a_switch_side_that_takes_none_is_lost() -> None:
    """P's side-0 marble passes S (own 0 -> 2) into a goal; the side-2 marble runs into S by
    its own side 5, which takes no marble. Arriving counts, so the search decides: that
    marble is lost in every order, whatever it does to the lever, which no run has measured."""
    verdict = check_course(course((TileKind.SWITCH_LEFT, S, 3), *NORTH_ROUTE, goal(E, 5)))
    assert verdict.status is TrackStatus.INVALID, verdict
    assert verdict.reason.endswith("dead end: SWITCH_LEFT has no way in here")
    assert verdict.at == Doorway(cell=S, side=2)


def test_a_step_no_run_measured_is_the_unknown_before_the_order() -> None:
    """The board above with P and the north route 2 up: both marbles reach S only by stepping
    down beside it, which no run has measured. The search stops there, so the course reads
    UNMEASURED for that step, as the walk gives it: the shape of all 15 of s59-t16's
    second-marble courses."""
    board = course((TileKind.SWITCH_LEFT, S, 3), *NORTH_ROUTE, goal(E, 5))
    verdict = check_course(probe_rails.raised(board, {P: 2, A: 2, B: 2}))
    assert verdict.status is TrackStatus.UNMEASURED, verdict
    assert verdict.reason == "pieces side by side at heights 2 and 0: unmeasured"
    assert verdict.at == Doorway(cell=S, side=3)
    assert not verdict.switch_one_marble
