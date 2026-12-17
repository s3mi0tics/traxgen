"""D104's guard, narrowed to a switch a second marble reaches, and the *switch, one marble* mark.

Path: traxgen/tests/test_switch_guard.py

Colby's call 8 (s59): a course whose pad releases several marbles reads UNMEASURED only
where two of them reach one switch, since which arrives first decides its lever (s48-t4).
The rest are checked by the one-marble tables and carry the mark (s59-t5).

Every course is one launch pad P at rotation 0 on a lone plate, so its marbles leave by
world sides 0 (E), 2 (NW) and 4 (SW), wherever a piece takes them in.
"""

from __future__ import annotations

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


# --- what the guard still refuses ---------------------------------------------------


def test_two_marbles_into_one_switch_are_unmeasured() -> None:
    """s48-t4's board in miniature: P's side-0 marble enters S by its held side 4, the
    side-4 marble by its branch 0. Alone, the first is held; after the second passes, the
    lever has flipped and it passes too. Without the guard the walk says INVALID."""
    verdict = check_course(
        course((TileKind.SWITCH_LEFT, S, 5), *SOUTH_ROUTE, goal(NE_OF_S, 1))
    )
    assert verdict.status is TrackStatus.UNMEASURED, verdict
    assert verdict.reason.startswith(f"{SECOND_MARBLE} the SWITCH_LEFT at {(S.y, S.x)}")
    assert verdict.at == Doorway(cell=S, side=5)
    assert not verdict.switch_one_marble


def test_two_marbles_that_join_before_a_switch_are_unmeasured() -> None:
    """The marbles meet in a THREEWAY at S (own sides 1 and 3, out by 5), and both go on
    through a curve into a switch. The walk follows the second marble only as far as the
    join, so the guard walks each marble alone. Without that this reads VALID."""
    verdict = check_course(
        course(
            (TileKind.THREEWAY, S, 2),
            *SOUTH_ROUTE,
            (TileKind.CURVE, NE_OF_S, 4),  # in by world 4, out by 0
            (TileKind.SWITCH_LEFT, FAR, 3),  # in by own 0, out by own 2: world 5
            goal(FAR.neighbor(5), 5),
        )
    )
    assert verdict.status is TrackStatus.UNMEASURED, verdict
    assert verdict.reason.startswith(f"{SECOND_MARBLE} the SWITCH_LEFT at {(FAR.y, FAR.x)}")


def test_a_second_marble_against_a_switch_side_that_takes_none_still_counts() -> None:
    """P's side-0 marble passes S (own 0 -> 2) into a goal; the side-2 marble runs into S by
    its own side 5, which takes no marble. Arriving counts: no run has rolled a marble into
    a shut side mid-route, so whether it moves the lever is not measured. Only a course
    that is not VALID anyway can read UNMEASURED by this."""
    verdict = check_course(course((TileKind.SWITCH_LEFT, S, 3), *NORTH_ROUTE, goal(E, 5)))
    assert verdict.status is TrackStatus.UNMEASURED, verdict
    assert verdict.at == Doorway(cell=S, side=2)
