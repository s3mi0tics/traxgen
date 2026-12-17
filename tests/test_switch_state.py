# Path: traxgen/tests/test_switch_state.py
"""The switch-state prototype (s58-t48) against every switch board the app has played, and
the search's own rules: every order tried, one lever per switch, a flip on every pass."""

from __future__ import annotations

import dataclasses
import hashlib
from collections.abc import Iterator, Mapping
from dataclasses import dataclass
from itertools import islice

import pytest

import scripts.probe_spiral_height as probe_spiral_height
from tests.test_track_graph import _level_route_with
from traxgen import track_graph
from traxgen.boards import STANDARD_SQUARE
from traxgen.domain import Course
from traxgen.graph import PlacedTile, goal_rotation_for
from traxgen.hex import HexVector
from traxgen.inventory import PRO_VERTICAL_STARTER_SET
from traxgen.layout import build_course, world_placements
from traxgen.plates import is_buildable_on_plate
from traxgen.ring_board import ring_board
from traxgen.route_search import Route, _plates, _starts, course_of
from traxgen.serializer import serialize_course
from traxgen.switch_state import FLIPPED, Outcome, Pass, Run, search, verdict_of
from traxgen.track_graph import (
    PIECE_RULES,
    SWITCH_ENTRANCES,
    SWITCH_LEFT_TRACKS,
    SWITCH_RIGHT_TRACKS,
    Board,
    Through,
    TrackStatus,
    TrackVerdict,
    check_course,
)
from traxgen.types import LayerKind, TileKind

PAD, SL, SR = TileKind.STARTER, TileKind.SWITCH_LEFT, TileKind.SWITCH_RIGHT
X, C, G, T = TileKind.CROSS, TileKind.CURVE, TileKind.GOAL_RAIL, TileKind.THREEWAY
PLATES = tuple(HexVector(y=y, x=x) for y, x in STANDARD_SQUARE)
Tile = tuple[TileKind, int, int, int]  # kind, world y, world x, rotation


def board_of(title: str, tiles: tuple[Tile, ...]) -> Course:
    """A standard-square course holding `tiles`, built the way the probes built theirs."""
    world = [(k, HexVector(y=y, x=x), r) for k, y, x, r in tiles]
    return build_course(
        plate_world_positions=PLATES, tiles=world_placements(PLATES, world), title=title
    )


@dataclass(frozen=True)
class Played:
    """A board the app played: its code, how to rebuild its exact bytes, and its tests."""

    code: str
    title: str
    sha256: str
    tests: Mapping[str, tuple[Tile, ...]]

    def course(self) -> Course:
        return board_of(self.title, tuple(t for tiles in self.tests.values() for t in tiles))


# s48-t4. Each pair: a switch at rotation 0, a near pad on the side that passes, and a far pad
# behind a curve or straight X-intersections on the side that holds a lone marble.
ZJR47DUFFX = Played("ZJR47DUFFX", "traxgen-switch-flip",
    "995e1500e532a781b3b068ac0c73b3f6d5d5fbbd0b9a5498784beb9884104dbf", {
    "left_pair": ((SL, -6, 4, 0), (PAD, -6, 5, 1), (C, -5, 3, 1), (PAD, -5, 2, 0)),
    "left_stop_only": ((SL, -3, -2, 0), (C, -2, -3, 1), (PAD, -2, -4, 0)),
    "right_pair": ((SR, 0, 1, 0), (PAD, 1, 0, 1), (C, 0, 2, 1), (PAD, -1, 3, 0)),
    "right_stop_only": ((SR, 3, -5, 0), (C, 3, -4, 1), (PAD, 2, -3, 0)),
})
W8IEN = Played("8WL7RXS9H4", "traxgen-switch-flip",
    "2109f0bc2cc567f447066d33480260b503f98d88e43ceee4882690b1190e56c0", {
    "left_pair": ((SL, -6, 4, 0), (PAD, -6, 5, 1), (X, -5, 3, 0), (X, -4, 2, 0), (X, -3, 1, 0),
                  (PAD, -2, 0, 1)),
    "right_pair": ((SR, 0, 1, 0), (PAD, 1, 0, 1), (X, 0, 2, 1), (X, 0, 3, 1), (X, 0, 4, 1),
                   (PAD, 0, 5, 1)),
})
SIX_CROSSES = Played("8D9CU5AEY3", "traxgen-switch-flip",
    "3dfc000ffe7af68424e2966480238eeb1bbff789130bc720dc4ea13e7d9735ae", {
    "left_pair": ((SL, -6, 4, 0), (PAD, -6, 5, 1), (X, -5, 3, 0), (X, -4, 2, 0), (X, -3, 1, 0),
                  (X, -2, 0, 0), (X, -1, -1, 0), (X, 0, -2, 0), (PAD, 1, -3, 1)),
    "right_pair": ((SR, 4, -5, 0), (PAD, 5, -6, 1), (X, 4, -4, 1), (X, 4, -3, 1), (X, 4, -2, 1),
                   (X, 4, -1, 1), (X, 4, 0, 1), (X, 4, 1, 1), (PAD, 4, 2, 1)),
})
# s50-t2 (D106): three pads, two joined ports each, every route into its own goal.
OGIVHBFRK7 = Played("OGIVHBFRK7", "traxgen-two-marbles",
    "e59604e31cd6186730a2f6313f3794256901c3914df89d24418c0783fc296278", {
    "ports_0_2": ((PAD, 1, 2, 0), (X, 1, 3, 1), (X, 1, 4, 1), (G, 1, 5, 1), (X, 0, 2, 0),
                  (X, -1, 2, 0), (G, -2, 2, 3)),
    "ports_2_4": ((PAD, 4, -3, 0), (X, 3, -3, 0), (X, 2, -3, 0), (G, 1, -3, 3), (X, 5, -4, 0),
                  (X, 6, -5, 0), (G, 7, -6, 5)),
    "ports_0_4": ((PAD, -5, 2, 0), (X, -5, 3, 1), (X, -5, 4, 1), (G, -5, 5, 1), (X, -4, 1, 0),
                  (X, -3, 0, 0), (G, -2, -1, 5)),
})
# s58-t13, played and read in s58-t43 (#31): two marbles into a switch by side 2 through a
# THREEWAY, the far one behind three X-intersections; the control is the far pad alone.
LEFT_SIDE2 = Played("YLEIFEK4QW", "traxgen-switch-side2-left",
    "8161b7581af005e57a170c75f4b32607f51674e1d2c6f0bd68c4880feb967332", {
    "left_pair": ((SL, -2, 2, 0), (T, -3, 2, 0), (PAD, -4, 2, 1), (X, -3, 1, 1), (X, -3, 0, 1),
                  (X, -3, -1, 1), (PAD, -3, -2, 0)),
    "left_far_only": ((SL, 4, -1, 0), (T, 3, -1, 0), (X, 3, -2, 1), (X, 3, -3, 1),
                      (X, 3, -4, 1), (PAD, 3, -5, 0)),
})
RIGHT_SIDE2 = Played("MDMUDDFDQT", "traxgen-switch-side2-right",
    "2f3171771aecfd8c641138bc8e8e04226ebfe731eabeba4ec9fcd4182f841ba0", {
    "right_pair": ((SR, -2, 2, 0), (T, -3, 2, 0), (PAD, -4, 2, 1), (X, -3, 1, 1), (X, -3, 0, 1),
                   (X, -3, -1, 1), (PAD, -3, -2, 0)),
    "right_far_only": ((SR, 4, -1, 0), (T, 3, -1, 0), (X, 3, -2, 1), (X, 3, -3, 1),
                       (X, 3, -4, 1), (PAD, 3, -5, 0)),
})
PLAYED = (ZJR47DUFFX, W8IEN, SIX_CROSSES, OGIVHBFRK7, LEFT_SIDE2, RIGHT_SIDE2)
# s48-t3's goal-less ring boards, rebuilt by the library, and the bytes they played as.
RING_SHA256 = {
    SL: ("Q7AE2SM7MC", "04dc1a72c6f15e1aec66b8b687199a92731b3428df8d11cc6a6c63026f8e051a"),
    SR: ("54TI3KWGTH", "981ed2c2e0eb4f78d8900754fe03e23d6b20052fbb653a475cacae9791a8b2a9"),
}


def outcomes_of(course: Course) -> frozenset[Outcome]:
    found = search(course)
    assert isinstance(found, frozenset), found
    return found


def run_from(outcome: Outcome, pad: tuple[int, int]) -> Run:
    (run,) = [r for r in outcome if r.pad == pad]
    return run


def pass_at(run: Run, switch: tuple[int, int]) -> Pass | None:
    return next((p for p in run.passes if p.switch == switch), None)


def cells(test: tuple[Tile, ...], kind: TileKind) -> list[tuple[int, int]]:
    return [(y, x) for k, y, x, _ in test if k is kind]


@pytest.mark.parametrize("played", PLAYED, ids=lambda p: p.code)
def test_every_board_rebuilds_to_the_bytes_the_app_played(played: Played) -> None:
    assert hashlib.sha256(serialize_course(played.course())).hexdigest() == played.sha256


@pytest.mark.parametrize("kind", [SL, SR], ids=lambda k: k.name)
def test_the_ring_boards_rebuild_to_the_bytes_the_app_played(kind: TileKind) -> None:
    data = serialize_course(ring_board(kind, goals=False).course)
    assert hashlib.sha256(data).hexdigest() == RING_SHA256[kind][1]


@pytest.mark.parametrize("played", [ZJR47DUFFX, W8IEN], ids=lambda p: p.code)
def test_s48_t4_a_pass_flips_the_lever_and_both_orders_are_tried(played: Played) -> None:
    """The app: the near marble left by side 2, then the far marble, entering by the side that
    holds a lone marble, left by side 2 too (frames in order on 8WL7RXS9H4; on ZJR47DUFFX
    both left by 2, order unseen). The model holds that as the near-first order, and tries
    the far-first order too, where the far marble is held and the near one meets a switch
    holding a marble, unmeasured."""
    found = outcomes_of(played.course())
    assert check_course(played.course()).status is TrackStatus.UNMEASURED
    for name, test in played.tests.items():
        if not name.endswith("pair"):
            continue
        ((kind, sy, sx, _),) = [t for t in test if t[0] in (SL, SR)]
        near, far = cells(test, PAD)
        seen = set()
        for outcome in found:
            first = pass_at(run_from(outcome, near), (sy, sx))
            second = pass_at(run_from(outcome, far), (sy, sx))
            assert second is not None
            if first is not None and first.lever is kind:
                assert first.left == 2 and second.lever is FLIPPED[kind] and second.left == 2
                seen.add("near first")
            else:
                assert second.lever is kind and second.left is None
                assert run_from(outcome, near).end.status is TrackStatus.UNMEASURED
                seen.add("far first")
        assert seen == {"near first", "far first"}, name


def test_s48_t4_the_lone_far_marbles_are_held_in_every_order() -> None:
    """ZJR47DUFFX's controls: the far pad alone, held by the lever as in s48-t3."""
    found = outcomes_of(ZJR47DUFFX.course())
    for name in ("left_stop_only", "right_stop_only"):
        test = ZJR47DUFFX.tests[name]
        ((kind, sy, sx, _),) = [t for t in test if t[0] in (SL, SR)]
        (pad,) = cells(test, PAD)
        for outcome in found:
            run = run_from(outcome, pad)
            assert run.passes == (Pass((sy, sx), run.passes[0].entered, kind, None),)
            assert run.end.status is TrackStatus.INVALID


@pytest.mark.parametrize("played", [LEFT_SIDE2, RIGHT_SIDE2], ids=lambda p: p.code)
def test_s58_t43_a_marble_in_by_side_2_flips_the_lever(played: Played) -> None:
    """The app (#31): the near marble left by the lever's branch for side 2 (LEFT 4, RIGHT
    0), the far marble by the other; the far pad alone left by the near marble's branch."""
    found = outcomes_of(played.course())
    for name, test in played.tests.items():
        ((kind, sy, sx, _),) = [t for t in test if t[0] in (SL, SR)]
        first_exit = {SL: 4, SR: 0}[kind]
        if name.endswith("far_only"):
            (pad,) = cells(test, PAD)
            for outcome in found:
                (one,) = run_from(outcome, pad).passes
                assert (one.entered, one.lever, one.left) == (2, kind, first_exit)
            continue
        near, far = sorted(cells(test, PAD), key=lambda c: c != (sy - 2, sx))
        orders = set()
        for outcome in found:
            a = pass_at(run_from(outcome, near), (sy, sx))
            b = pass_at(run_from(outcome, far), (sy, sx))
            assert a is not None and b is not None and a.entered == b.entered == 2
            first, second = (a, b) if a.lever is kind else (b, a)
            assert (first.left, second.lever, second.left) == (
                first_exit, FLIPPED[kind], 4 - first_exit
            )
            orders.add("near first" if first is a else "far first")
        assert orders == {"near first", "far first"}


def test_the_s58_t43_near_marble_is_the_one_beside_the_threeway() -> None:
    """The pair test above names the near pad by its place: two cells up from the switch."""
    for played in (LEFT_SIDE2, RIGHT_SIDE2):
        for name, test in played.tests.items():
            if name.endswith("pair"):
                ((_, sy, sx, _),) = [t for t in test if t[0] in (SL, SR)]
                assert (sy - 2, sx) in cells(test, PAD)


# s48-t3's rows, by ring rotation: the world side the marble left by, "held", or None for no
# marble (the pad sits on the switch's world side 5). Also in tests/test_track_graph.py.
RING_ROWS: dict[TileKind, dict[int, int | str | None]] = {
    SL: {0: None, 1: "held", 2: None, 3: 1, 4: None, 5: 1},
    SR: {0: None, 1: 3, 2: None, 3: 3, 4: None, 5: "held"},
}


@pytest.mark.parametrize("kind", [SL, SR], ids=lambda k: k.name)
def test_s48_t3_ring_boards_one_lever_per_switch(kind: TileKind) -> None:
    """Six rings, a marble in three: each meets its own switch's lever, so every order ends
    the same way, and each ring reads as the app played it."""
    board = ring_board(kind, goals=False)
    found = outcomes_of(board.course)
    assert len(found) == 1
    (outcome,) = found
    pads = {r.pad: r for r in outcome}
    for ring in board.rings:
        row = RING_ROWS[kind][ring.rotation]
        pad = (ring.starter.y, ring.starter.x)
        if row is None:
            assert pad not in pads
            continue
        (one,) = pads[pad].passes
        assert one.switch == (ring.centre.y, ring.centre.x) and one.lever is kind
        assert one.left == (None if row == "held" else row)


def test_s50_t2_six_marbles_from_three_pads_all_finish() -> None:
    """D106: every pad releases a marble per joined port, and all six reached their goals."""
    course = OGIVHBFRK7.course()
    assert check_course(course).reason == "3 starters; measured with one"
    found = outcomes_of(course)
    assert verdict_of(found).status is TrackStatus.VALID
    (outcome,) = found
    assert len(outcome) == 6


@pytest.mark.parametrize(("kind", "status"), [(SL, TrackStatus.VALID), (SR, TrackStatus.INVALID)])
def test_s49_one_marble_switch_boards_read_as_the_app_played_them(
    kind: TileKind, status: TrackStatus
) -> None:
    """DLYQPCH46H (SWITCH_LEFT) finished; its twin 8B3RSYR8XW (SWITCH_RIGHT) held the marble.
    Tiles from s49-t5's manifest; its title is not on disk, so the bytes are not pinned."""
    course = board_of("s49", ((PAD, -3, 2, 0), (kind, -3, 3, 3), (G, -2, 3, 0)))
    assert check_course(course).status is status
    found = outcomes_of(course)
    assert verdict_of(found).status is status


def test_s48_t4_six_crosses_is_a_board_the_model_gets_wrong() -> None:
    """8D9CU5AEY3: on six flat X-intersections the app lost both far marbles before the switch
    (one stopped on the line, one left it). The model has no such loss: its far marble
    reaches the switch in every order."""
    found = outcomes_of(SIX_CROSSES.course())
    for test in SIX_CROSSES.tests.values():
        ((_, sy, sx, _),) = [t for t in test if t[0] in (SL, SR)]
        _, far = cells(test, PAD)
        assert all(pass_at(run_from(o, far), (sy, sx)) is not None for o in found)


# --- the search's own rules, on a lone plate ------------------------------------------------

LONE = (HexVector(y=0, x=0),)
CENTRE = HexVector(y=-3, x=2)
RING = tuple(CENTRE.neighbor(d) for d in range(6))
VOLCANO = TileKind.VOLCANO  # a test piece, routed by `conveyor`


def lone(*tiles: tuple[TileKind, HexVector, int]) -> Course:
    assert all(is_buildable_on_plate(LayerKind.BASE_LAYER_PIECE, c) for _, c, _ in tiles)
    return build_course(plate_world_positions=LONE, tiles=world_placements(LONE, tiles))


def conveyor(route: Mapping[HexVector, HexVector]):
    """A test piece that hands a marble entering by any side on to the next cell in `route`."""
    def rule(tile: PlacedTile, entered: int | None, board: Board) -> Through:
        if entered is None:
            return Through(accepts=False)
        side = tile.world_pos.direction_to(route[tile.world_pos])
        assert side is not None
        return Through(exits=frozenset({side}))
    return rule


def test_both_lever_positions_take_a_marble_in_by_the_same_sides() -> None:
    assert frozenset(SWITCH_LEFT_TRACKS) == frozenset(SWITCH_RIGHT_TRACKS) == SWITCH_ENTRANCES


def one_pad_two_marbles(*more: tuple[TileKind, HexVector, int]) -> Course:
    """test_track_graph's D104 course: a pad with a goal on its side 0 and a switch on its side
    2, entered by its branch 0, which passes to its side 2, world side 1."""
    pad = RING[3]
    return lone(
        (PAD, pad, 0), (G, pad.neighbor(0), goal_rotation_for(0)), (SL, pad.neighbor(2), 5), *more
    )


def test_d104s_two_marble_course_is_valid_when_they_never_share_a_switch() -> None:
    """The pad's second marble runs straight into a goal; only one marble meets the switch.
    The checker's one-marble tables and the search agree."""
    out = RING[3].neighbor(2).neighbor(1)
    course = one_pad_two_marbles((G, out, goal_rotation_for(1)))
    verdict = check_course(course)
    assert verdict.status is TrackStatus.VALID and verdict.switch_one_marble
    assert verdict_of(outcomes_of(course)).status is TrackStatus.VALID


def test_two_marbles_into_one_switch_where_one_order_finishes_disagree() -> None:
    """The near marble first: in by 0, out by 2 into the goal, lever flipped, so the far one in
    by 4 passes too. The far one first: held. UNMEASURED, and the verdict says why."""
    course = lone(
        (SL, CENTRE, 0),
        (PAD, RING[0], 1),
        (PAD, RING[4], 1),
        (G, RING[2], goal_rotation_for(2)),
    )
    verdict = verdict_of(outcomes_of(course))
    assert verdict.status is TrackStatus.UNMEASURED
    assert verdict.reason.startswith("orders disagree: 1 of 2 ways")


def test_two_marbles_in_by_side_2_finish_in_either_order() -> None:
    """LEFT_SIDE2's pair with a goal past each branch: whichever marble is first leaves by 4,
    the other by 0, and both are caught. VALID only because every order finishes."""
    pair = LEFT_SIDE2.tests["left_pair"]
    goals = ((G, -1, 1, goal_rotation_for(4)), (G, -2, 3, goal_rotation_for(0)))
    course = board_of("t", (*pair, *goals))
    assert check_course(course).status is TrackStatus.UNMEASURED
    verdict = verdict_of(outcomes_of(course))
    assert verdict.status is TrackStatus.VALID
    assert verdict.reason.endswith("(2 ways)")


# check_course's refusal where one marble comes back into a switch it passed (D104).
SECOND_VISIT = "a route reaches SWITCH_LEFT a second time"


def test_a_route_back_into_its_switch_meets_the_lever_it_left() -> None:
    """D104's own case: in by branch 0, out by 2, round three test pieces and back in by 4.
    The lever, flipped, lets it through; round again, flipped back, it is held."""
    route = {RING[2]: RING[3], RING[3]: RING[4], RING[4]: CENTRE}
    course = lone(
        (PAD, RING[0], 1), (SL, CENTRE, 0), *((VOLCANO, c, 0) for c in route),
    )
    rules = {**PIECE_RULES, VOLCANO: conveyor(route)}
    assert check_course(course, rules).reason.startswith(SECOND_VISIT)
    found = search(course, rules)
    assert isinstance(found, frozenset)
    ((run,),) = found
    c = (CENTRE.y, CENTRE.x)
    assert run.passes == (Pass(c, 0, SL, 2), Pass(c, 4, SR, 2), Pass(c, 4, SL, None))
    assert verdict_of(found).status is TrackStatus.INVALID


def stem_loop(second_branch_to_goal: bool) -> tuple[Course, dict]:
    """A pad feeds a merging test piece on the switch's side 2. Branch 4 comes back round to
    the merge; branch 0 runs into a goal, or round to the merge as well."""
    merge = RING[2]
    route = {merge: CENTRE, RING[4]: RING[3], RING[3]: merge}
    tiles = [(PAD, HexVector(y=-4, x=1), 0), (SL, CENTRE, 0)]
    if second_branch_to_goal:
        tiles.append((G, RING[0], goal_rotation_for(0)))
    else:
        route |= {RING[0]: RING[1], RING[1]: merge}
    tiles += [(VOLCANO, c, 0) for c in route]
    return lone(*tiles), {**PIECE_RULES, VOLCANO: conveyor(route)}


def test_a_route_back_in_by_the_same_side_follows_the_flipped_lever() -> None:
    """In by side 2, out by 4, round, in by 2 again: the lever has flipped, so out by 0, into
    the goal. check_course does not decide it: it calls the second entry a loop, a gap in
    D104's guard that branch s58-t56 closes by holding it as a second visit (s58-t66's
    b0db7c3 is this assert for after that merge). Either way the search follows the lever."""
    course, rules = stem_loop(second_branch_to_goal=True)
    assert check_course(course, rules).reason in (
        "loop: a route comes back to this doorway",
        f"{SECOND_VISIT}, after its lever has flipped",
    )
    verdict = verdict_of(search(course, rules))  # type: ignore[arg-type]
    assert verdict.status is TrackStatus.VALID


def test_a_marble_that_meets_every_lever_as_before_is_a_loop() -> None:
    """Both branches come back to side 2: out by 4, out by 0, then the first state again."""
    course, rules = stem_loop(second_branch_to_goal=False)
    found = search(course, rules)
    assert isinstance(found, frozenset)
    ((run,),) = found
    assert [p.left for p in run.passes] == [4, 0]
    assert run.end.status is TrackStatus.INVALID and run.end.reason.startswith("loop")


# --- the route search -----------------------------------------------------------------------

# Two of the 2,584 depth-3 candidates D104's old guard refused (s58-t48's census), which
# s59-t5's narrowed guard marks: the pad's second marble is the THREEWAY's or the CURVE's,
# and never meets the switch.
GUARDED = (
    (PAD, -6, 4, 0), (C, -6, 5, 0), (SL, -5, 4, 1), (T, -5, 3, 5), (G, -4, 2, 5),
)


@pytest.mark.parametrize(
    ("last_piece", "status"), [(T, TrackStatus.VALID), (C, TrackStatus.INVALID)]
)
def test_a_guarded_search_route_is_decided_without_the_order_mattering(
    last_piece: TileKind, status: TrackStatus
) -> None:
    """Into the THREEWAY's side 1 the second marble joins the route to the goal; the CURVE
    turned the same way takes it in and leads nowhere. One way to end, either way, and the
    checker's marked verdict is the search's."""
    tiles = list(GUARDED)
    tiles[3] = (last_piece, -5, 3, 5 if last_piece is T else 4)
    route = Route(tuple((k, HexVector(y=y, x=x), r) for k, y, x, r in tiles))
    course = course_of(route, plate_offsets=STANDARD_SQUARE)
    verdict = check_course(course)
    assert verdict.status is status and verdict.switch_one_marble
    found = outcomes_of(course)
    assert len(found) == 1
    (outcome,) = found
    assert sorted(len(r.passes) for r in outcome) == [0, 1]
    assert verdict_of(found).status is status

# Kinds swapped into a route to break it: no measured rule (VOLCANO), a THREEWAY (a rail end
# at one had no run until s58-t42), a rail into a cannon, a switch, a goal, a curve.
SWAPS = (TileKind.CURVE, SL, T, TileKind.CANNON, TileKind.GOAL_BASIN, VOLCANO)


def broken_routes() -> Iterator[Course]:
    """Route-search candidates (one middle piece, rails and levels on, a spread of starts),
    each with one tile turned to every rotation or swapped for each of SWAPS."""
    starts = _starts(PRO_VERTICAL_STARTER_SET, _plates(STANDARD_SQUARE), 1, True, 1, 0, True)
    for _, routes in starts[::13]:
        for route in islice(routes(), 0, None, 17):
            for i in range(1, len(route.tiles)):
                kind, cell, _ = route.tiles[i]
                for swap in (kind, *SWAPS):
                    for rotation in range(6):
                        tiles = (*route.tiles[:i], (swap, cell, rotation), *route.tiles[i + 1:])
                        yield course_of(
                            dataclasses.replace(route, tiles=tiles), plate_offsets=STANDARD_SQUARE
                        )


def test_with_one_pad_the_search_gives_check_courses_answer() -> None:
    """On every one-pad course, the search gives check_course's answer -- the same refusal
    before the walk, the same status after it -- except where check_course refuses a route
    back into its own switch, which the search follows. The sample covers all three answers
    and a refusal made mid-walk."""
    seen: set[str] = set()
    for course in broken_routes():
        before = check_course(course)
        found = search(course)
        if isinstance(found, TrackVerdict):
            assert found == before
            seen.add("before the walk")
            continue
        if before.reason.startswith("a route reaches SWITCH_"):
            continue
        assert verdict_of(found).status is before.status, before
        seen.add(before.status.name)  # an UNMEASURED here was found mid-walk
    assert seen == {"before the walk", "VALID", "INVALID", "UNMEASURED"}


def _rules_since_the_prototype() -> Iterator[tuple[str, Course, TrackStatus]]:
    """Courses check_course decides by rules that landed after s58-t48 branched, with the
    status it gives each: a CURVE and a DROP on a pillar's top cell (s58-t16; a CURVE there
    waits on PILLAR_TOPS_TAKE_NON_DROP_PIECES, Colby's call 6) and s58-t42's SPIRAL probes,
    each VALID. The route search builds none of them."""
    curve_on_top = TrackStatus.VALID if track_graph.PILLAR_TOPS_TAKE_NON_DROP_PIECES else (
        TrackStatus.UNMEASURED
    )
    yield "CURVE on a pillar top", _level_route_with(TileKind.CURVE), curve_on_top
    yield "DROP on a pillar top", _level_route_with(TileKind.DROP), TrackStatus.UNMEASURED
    for case in probe_spiral_height.CASES:
        yield case.name, probe_spiral_height.build_case(case)[1], TrackStatus.VALID


@pytest.mark.parametrize("pillar_tops", [False, True])
def test_the_search_reads_a_course_as_check_course_does_under_every_later_rule(
    monkeypatch: pytest.MonkeyPatch, pillar_tops: bool
) -> None:
    """s58-t48's setup was a copy of check_course's, which went stale (s58-t60's a3adc22
    caught it up with s58-t16 and s58-t42). They share `track_graph.layout_of` now, so the
    search reads every course as check_course does, with the pillar-top flag either way."""
    monkeypatch.setattr(track_graph, "PILLAR_TOPS_TAKE_NON_DROP_PIECES", pillar_tops)
    for name, course, status in _rules_since_the_prototype():
        before = check_course(course)
        assert before.status is status, (name, before)
        found = search(course)
        if isinstance(found, TrackVerdict):
            assert found == before, name
        else:
            assert verdict_of(found).status is status, name
