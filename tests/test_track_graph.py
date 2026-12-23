"""The graph checker against the record, and on hand-made courses it must fail (s44-t2).

Path: traxgen/tests/test_track_graph.py
"""

from __future__ import annotations

import hashlib

import pytest

from traxgen.domain import Course
from traxgen.graph import (
    MEASURED_FINISHES,
    MEASURED_RUNS,
    MeasuredRun,
    PlacedTile,
    goal_rotation_for,
)
from traxgen.hex import HEX_DIRECTIONS, HexVector
from traxgen.layout import TilePlacement, build_course
from traxgen.plates import is_buildable_on_plate
from traxgen.serializer import serialize_course
from traxgen.track_graph import (
    PIECE_RULES,
    THREEWAY_TRACKS,
    Board,
    Doorway,
    Through,
    TrackStatus,
    check_course,
)
from traxgen.types import LayerKind, TileKind

ORIGIN_PLATE = (HexVector(y=0, x=0),)


def cell_course(run: MeasuredRun, direction: int, goal_rotation: int) -> Course:
    """A recorded row's starter, a GOAL_RAIL one step in `direction`; `finish_record`'s course.

    Rebuilt here rather than imported, so the test does not depend on `scripts/` (plan item 16).
    """
    plates = [HexVector(y=y, x=x) for y, x in run.plate_offsets]
    sy, sx = run.starter_local_pos
    dy, dx = HEX_DIRECTIONS[direction]
    goal_world = plates[0] + HexVector(y=sy + dy, x=sx + dx)
    offset = run.goal_plate_offset
    goal_plate = 0 if offset is None else run.plate_offsets.index(offset)
    return build_course(
        plate_world_positions=plates,
        tiles=(
            TilePlacement(run.starter_kind, 0, HexVector(y=sy, x=sx), run.starter_rot),
            TilePlacement(
                run.goal_kind, goal_plate, goal_world - plates[goal_plate], goal_rotation
            ),
        ),
        title=f"traxgen-finish r{MEASURED_RUNS.index(run):02d}-d{direction}",
    )


def test_every_measured_finish_is_reproduced() -> None:
    """17 VALID and 3 INVALID, each on the exact course that was played (its sha256 first)."""
    verdicts = {}
    for entry in MEASURED_FINISHES:
        course = cell_course(entry.run, entry.direction, goal_rotation_for(entry.direction))
        assert hashlib.sha256(serialize_course(course)).hexdigest() == entry.course_sha256
        verdicts[entry] = check_course(course).status
    for entry, status in verdicts.items():
        expected = TrackStatus.VALID if entry.finished else TrackStatus.INVALID
        assert status is expected, (entry.share_code, status)
    statuses = list(verdicts.values())
    assert statuses.count(TrackStatus.VALID) == 17
    assert statuses.count(TrackStatus.INVALID) == 3


def test_no_placement_dark_cell_reads_valid() -> None:
    """Every probed cell the record calls dark, at every goal rotation it rendered, is not VALID."""
    checked = 0
    for run in MEASURED_RUNS:
        for direction in sorted(run.directions_probed):
            rotations = range(6) if run.goal_rotations_swept else (goal_rotation_for(direction),)
            for rotation in rotations:
                if direction in run.live_directions and rotation == goal_rotation_for(direction):
                    continue
                verdict = check_course(cell_course(run, direction, rotation))
                assert verdict.status is not TrackStatus.VALID, (
                    run.provenance,
                    direction,
                    rotation,
                )
                checked += 1
    assert checked > 100  # the corner sweeps alone are 36-cell grids


def course_of(*tiles: tuple[TileKind, tuple[int, int], int]) -> Course:
    """One lone plate holding `tiles`, each (kind, local (y, x), rotation)."""
    return build_course(
        plate_world_positions=ORIGIN_PLATE,
        tiles=tuple(TilePlacement(k, 0, HexVector(y=y, x=x), r) for k, (y, x), r in tiles),
    )


def test_a_starter_alone_loads_no_marble() -> None:
    verdict = check_course(course_of((TileKind.STARTER, (-3, 2), 0)))
    assert verdict.status is TrackStatus.INVALID
    assert "no marble loads" in verdict.reason


def test_a_goal_turned_away_is_no_connection() -> None:
    """Phase 1's geometry with the goal one rotation off: the marble reaches it, is not caught."""
    verdict = check_course(
        course_of((TileKind.STARTER, (0, 0), 0), (TileKind.GOAL_RAIL, (-1, 0), 4))
    )
    assert verdict.status is TrackStatus.INVALID
    assert verdict.reason == "no valid connection to the starter: no marble loads"


def test_the_phase_1_course_is_valid() -> None:
    verdict = check_course(
        course_of((TileKind.STARTER, (0, 0), 0), (TileKind.GOAL_RAIL, (-1, 0), 3))
    )
    assert verdict.status is TrackStatus.VALID


# `6ZX7WEFRTJ` (s52-t19): pad at rotation 0, basin on its East side, standard square.
BASIN_BOARD = {
    0: ((-6, 4), (-6, 5)),
    1: ((-4, 0), (-4, 1)),
    2: ((-3, 3), (-3, 4)),
    3: ((-2, -4), (-2, -3)),
    4: ((-1, -1), (-1, 0)),
    5: ((0, 2), (0, 3)),
}
BASIN_CAUGHT = {0: False, 1: True, 2: False, 3: True, 4: False, 5: True}


@pytest.mark.parametrize("rotation", range(6))
def test_goal_basin_rotations_read_as_measured(rotation: int) -> None:
    from traxgen.boards import STANDARD_SQUARE
    from traxgen.layout import owning_plate

    plates = tuple(HexVector(y=y, x=x) for y, x in STANDARD_SQUARE)
    pad, basin = BASIN_BOARD[rotation]
    tiles = []
    for kind, (y, x), r in ((TileKind.STARTER, pad, 0), (TileKind.GOAL_BASIN, basin, rotation)):
        owner = owning_plate(plates, HexVector(y=y, x=x))
        assert owner is not None
        tiles.append(TilePlacement(kind, owner[0], owner[1], r))
    course = build_course(plate_world_positions=plates, tiles=tiles)
    verdict = check_course(course)
    if BASIN_CAUGHT[rotation]:
        assert verdict.status is TrackStatus.VALID
    else:
        assert verdict.status is TrackStatus.INVALID
        assert "no marble loads" in verdict.reason


def test_a_piece_with_no_rule_makes_the_course_unmeasured() -> None:
    course = course_of(
        (TileKind.STARTER, (0, 0), 0),
        (TileKind.GOAL_RAIL, (-1, 0), 3),
        (TileKind.VOLCANO, (-4, 3), 0),
    )
    verdict = check_course(course)
    assert verdict.status is TrackStatus.UNMEASURED
    assert "VOLCANO" in verdict.reason


def test_two_valid_connections_are_two_routes_both_caught() -> None:
    """Each valid connection on the starter is a route of its own (Colby, s44)."""
    course = course_of(
        (TileKind.STARTER, (-3, 2), 0),
        (TileKind.GOAL_RAIL, (-3, 3), goal_rotation_for(0)),
        (TileKind.GOAL_RAIL, (-4, 2), goal_rotation_for(2)),
    )
    assert check_course(course).status is TrackStatus.VALID


def test_a_second_route_that_dead_ends_fails_the_course() -> None:
    """Side 0 reaches a goal and is walked first; side 2 runs off the plate and fails it."""
    course = course_of(
        (TileKind.STARTER, (-3, 2), 0),
        (TileKind.GOAL_RAIL, (-3, 3), goal_rotation_for(0)),
        (TileKind.CURVE, (-4, 2), 0),
    )
    rules = {
        **PIECE_RULES,
        TileKind.CURVE: lambda tile, entered, board: Through(exits=frozenset({2})),
    }
    verdict = check_course(course, rules=rules)
    assert verdict.status is TrackStatus.INVALID
    assert verdict.at == Doorway(cell=HexVector(y=-5, x=2), side=5)


def test_a_goal_on_a_completed_half_hole_is_caught() -> None:
    """The half-hole term reads the layout: with the completing plate present, (0,1) catches."""
    course = build_course(
        plate_world_positions=(HexVector(y=0, x=0), HexVector(y=5, x=0)),
        tiles=(
            TilePlacement(TileKind.STARTER, 0, HexVector(y=0, x=0), 0),
            TilePlacement(TileKind.GOAL_RAIL, 0, HexVector(y=0, x=1), goal_rotation_for(0)),
        ),
    )
    assert check_course(course).status is TrackStatus.VALID


# --- A loop, with a test piece the record has not measured ---------------------

CENTRE = HexVector(y=-3, x=2)
RING = tuple(CENTRE.neighbor(d) for d in range(6))


def ring_rule(tile: PlacedTile, entered: int | None, board: Board) -> Through:
    """Test piece: leaves toward the next cell of the ring around CENTRE, whatever it entered by."""
    i = RING.index(tile.world_pos)
    side = tile.world_pos.direction_to(RING[(i + 1) % 6])
    assert side is not None
    return Through(exits=frozenset({side}))


def test_a_ring_of_pieces_is_a_loop_named_at_its_doorway() -> None:
    """The starter feeds RING[0] from outside; the ring hands the marble round and back to RING[0].

    The walk has to *detect* the loop: stopping early would read VALID or a dead end instead.
    """
    starter = CENTRE + HexVector(y=2 * HEX_DIRECTIONS[0][0], x=2 * HEX_DIRECTIONS[0][1])
    into_ring = starter.direction_to(RING[0])
    assert into_ring is not None and into_ring % 2 == 1  # an odd starter rotation faces it
    others = [starter.neighbor(d) for d in ((into_ring + 2) % 6, (into_ring + 4) % 6)]
    assert not set(others) & set(RING)  # only one piece attached to the starter
    course = course_of(
        (TileKind.STARTER, (starter.y, starter.x), 1),
        *((TileKind.VOLCANO, (c.y, c.x), 0) for c in RING),
    )
    verdict = check_course(course, rules={**PIECE_RULES, TileKind.VOLCANO: ring_rule})
    assert verdict.status is TrackStatus.INVALID
    assert verdict.reason.startswith("loop")
    # RING[0] is entered twice by *different* sides (from the starter, then from
    # RING[5]), so that is not yet a repeat. The first doorway crossed twice the
    # same way is RING[0] -> RING[1].
    first_step = RING[0].direction_to(RING[1])
    assert first_step is not None
    assert verdict.at == Doorway(cell=RING[1], side=(first_step + 3) % 6)


def test_without_the_ring_rule_the_same_course_is_unmeasured() -> None:
    """Control for the loop test: the loop comes from the injected rule, not from the course."""
    starter = CENTRE + HexVector(y=2 * HEX_DIRECTIONS[0][0], x=2 * HEX_DIRECTIONS[0][1])
    course = course_of(
        (TileKind.STARTER, (starter.y, starter.x), 1),
        *((TileKind.VOLCANO, (c.y, c.x), 0) for c in RING),
    )
    assert check_course(course).status is TrackStatus.UNMEASURED


@pytest.mark.parametrize("rotation", range(6))
def test_a_starter_with_nothing_attached_is_invalid_at_every_rotation(rotation: int) -> None:
    assert (
        check_course(course_of((TileKind.STARTER, (-3, 2), rotation))).status is TrackStatus.INVALID
    )


def test_a_valid_connection_beside_a_wrong_way_goal_is_valid() -> None:
    """The marble loads on the valid connection only (Colby, s44): the wrong-way goal is not one."""
    course = course_of(
        (TileKind.STARTER, (-3, 2), 0),
        (TileKind.GOAL_RAIL, (-3, 3), goal_rotation_for(0)),
        (TileKind.GOAL_RAIL, (-4, 2), (goal_rotation_for(2) + 1) % 6),
    )
    assert check_course(course).status is TrackStatus.VALID


def test_the_half_hole_misses_are_dead_ends_at_the_goal_not_no_connection() -> None:
    """A goal on an uncompleted half-hole is a connection: the marble rolls in and is not caught."""
    misses = [e for e in MEASURED_FINISHES if not e.finished]
    assert len(misses) == 3
    for entry in misses:
        verdict = check_course(
            cell_course(entry.run, entry.direction, goal_rotation_for(entry.direction))
        )
        assert verdict.reason.startswith("dead end"), verdict.reason
        assert verdict.at == Doorway(cell=HexVector(y=0, x=1), side=3)


def straight_east_rule(tile: PlacedTile, entered: int | None, board: Board) -> Through:
    """Test piece: whatever it was entered by, it leaves by side 0 (E)."""
    return Through(exits=frozenset({0}))


def test_a_route_into_a_wrong_way_goal_names_the_goal() -> None:
    """Mid-route, a goal turned away is a dead end at its own doorway, said as 'no way in'."""
    course = course_of(
        (TileKind.STARTER, (-3, 2), 0),
        (TileKind.CURVE, (-3, 3), 0),
        (TileKind.GOAL_RAIL, (-3, 4), (goal_rotation_for(0) + 1) % 6),
    )
    verdict = check_course(course, rules={**PIECE_RULES, TileKind.CURVE: straight_east_rule})
    assert verdict.status is TrackStatus.INVALID
    assert verdict.reason == "dead end: GOAL_RAIL has no way in here"
    assert verdict.at == Doorway(cell=HexVector(y=-3, x=4), side=3)


# --- CURVE, measured on Colby's board 7UNB5OAAOT (s45) -------------------------

CURVE_CELL = HexVector(y=-3, x=2)  # every neighbour is on a lone plate, none a half-hole
CURVE_STARTER = CURVE_CELL.neighbor(5)  # the curve one step NW of the pad, as on the board
# The board's rows: curve rotation -> the world side the marble left by (None: no marble).
CURVE_BOARD_ROWS: dict[int, int | None] = {0: None, 5: 1, 3: 3, 2: 0, 1: 4, 4: None}


def test_the_curve_cell_and_its_ring_are_buildable() -> None:
    cells = [CURVE_CELL, *(CURVE_CELL.neighbor(d) for d in range(6))]
    assert all(is_buildable_on_plate(LayerKind.BASE_LAYER_PIECE, c) for c in cells)


def curve_ring(rotation: int) -> Course:
    """The launch pad feeding a curve, and a goal facing it on each of its other five sides."""
    goals = [
        (TileKind.GOAL_RAIL, (c.y, c.x), goal_rotation_for(d))
        for d in range(5)
        for c in (CURVE_CELL.neighbor(d),)
    ]
    return course_of(
        (TileKind.STARTER, (CURVE_STARTER.y, CURVE_STARTER.x), 0),
        (TileKind.CURVE, (CURVE_CELL.y, CURVE_CELL.x), rotation),
        *goals,
    )


def curve_with_one_goal(rotation: int, side: int) -> Course:
    """The launch pad, the curve, and a single goal facing the curve on `side`."""
    goal = CURVE_CELL.neighbor(side)
    return course_of(
        (TileKind.STARTER, (CURVE_STARTER.y, CURVE_STARTER.x), 0),
        (TileKind.CURVE, (CURVE_CELL.y, CURVE_CELL.x), rotation),
        (TileKind.GOAL_RAIL, (goal.y, goal.x), goal_rotation_for(side)),
    )


@pytest.mark.parametrize("rotation", sorted(CURVE_BOARD_ROWS))
def test_each_board_row_leaves_by_its_measured_side_and_no_other(rotation: int) -> None:
    """One goal at a time on each of the five free sides: only the measured side is VALID.

    A single goal, not the ring, so a wrong exit cannot hide behind another goal catching it.
    """
    exit_side = CURVE_BOARD_ROWS[rotation]
    for side in range(5):
        verdict = check_course(curve_with_one_goal(rotation, side))
        if side == exit_side:
            assert verdict.status is TrackStatus.VALID, (rotation, side, verdict)
        else:
            assert verdict.status is TrackStatus.INVALID, (rotation, side, verdict)


@pytest.mark.parametrize("rotation", sorted(CURVE_BOARD_ROWS))
def test_the_ring_is_valid_exactly_where_a_marble_loads(rotation: int) -> None:
    """QTOVZBN3AV's shape at every rotation: a closed side facing the pad loads no marble."""
    verdict = check_course(curve_ring(rotation))
    if CURVE_BOARD_ROWS[rotation] is None:
        assert verdict.status is TrackStatus.INVALID
        assert verdict.reason == "no valid connection to the starter: no marble loads"
    else:
        assert verdict.status is TrackStatus.VALID, verdict


def test_a_curve_ridden_into_from_a_goal_side_reads_the_track_both_ways() -> None:
    """Gentle track entered by side 2 leaves by 0, and the sharp one entered by 3 leaves by 4."""
    tile = PlacedTile(
        kind=TileKind.CURVE,
        world_pos=CURVE_CELL,
        local_pos=CURVE_CELL,
        hex_rotation=1,
        layer_kind=LayerKind.BASE_LAYER_PIECE,
        layer_id=1,
    )
    board = Board(plate_positions=frozenset({(0, 0)}))
    rule = PIECE_RULES[TileKind.CURVE]
    assert rule(tile, (2 + 1) % 6, board).exits == frozenset({(0 + 1) % 6})
    assert rule(tile, (3 + 1) % 6, board).exits == frozenset({(4 + 1) % 6})
    assert not rule(tile, (1 + 1) % 6, board).accepts
    assert not rule(tile, (5 + 1) % 6, board).accepts
    assert not rule(tile, None, board).accepts


# --- CROSS, measured on the ring board YFUGDSMDUH (s47-t4) ---------------------

# The board's rows: cross rotation -> the world side the marble left by (None: no marble).
# The launch pad sits on the piece's world side 5, so it enters by its own side (5 - r) % 6.
CROSS_BOARD_ROWS: dict[int, int | None] = {0: 2, 1: 2, 2: None, 3: 2, 4: 2, 5: None}


def piece_with_one_goal(kind: TileKind, rotation: int, side: int) -> Course:
    """The launch pad, the piece at CURVE_CELL, and a single goal facing it on `side`."""
    goal = CURVE_CELL.neighbor(side)
    return course_of(
        (TileKind.STARTER, (CURVE_STARTER.y, CURVE_STARTER.x), 0),
        (kind, (CURVE_CELL.y, CURVE_CELL.x), rotation),
        (TileKind.GOAL_RAIL, (goal.y, goal.x), goal_rotation_for(side)),
    )


@pytest.mark.parametrize("rotation", sorted(CROSS_BOARD_ROWS))
def test_each_cross_row_leaves_by_its_measured_side_and_no_other(rotation: int) -> None:
    exit_side = CROSS_BOARD_ROWS[rotation]
    for side in range(5):
        verdict = check_course(piece_with_one_goal(TileKind.CROSS, rotation, side))
        if side == exit_side:
            assert verdict.status is TrackStatus.VALID, (rotation, side, verdict)
        else:
            assert verdict.status is TrackStatus.INVALID, (rotation, side, verdict)


@pytest.mark.parametrize("rotation", [r for r, s in CROSS_BOARD_ROWS.items() if s is None])
def test_a_closed_cross_side_facing_the_pad_loads_no_marble(rotation: int) -> None:
    verdict = check_course(piece_with_one_goal(TileKind.CROSS, rotation, 2))
    assert verdict.reason == "no valid connection to the starter: no marble loads"


def test_both_cross_tracks_run_both_ways_and_two_sides_stay_shut() -> None:
    """Read in the piece's own frame at rotation 1, so a world-frame table would fail."""
    tile = PlacedTile(
        kind=TileKind.CROSS,
        world_pos=CURVE_CELL,
        local_pos=CURVE_CELL,
        hex_rotation=1,
        layer_kind=LayerKind.BASE_LAYER_PIECE,
        layer_id=1,
    )
    board = Board(plate_positions=frozenset({(0, 0)}))
    rule = PIECE_RULES[TileKind.CROSS]
    for a, b in ((1, 4), (4, 1), (2, 5), (5, 2)):
        assert rule(tile, (a + 1) % 6, board).exits == frozenset({(b + 1) % 6}), (a, b)
    for shut in (0, 3):
        assert not rule(tile, (shut + 1) % 6, board).accepts
    assert not rule(tile, None, board).accepts


# --- The switch, measured on the goal-less ring boards (s48-t3, t4) ------------

# The boards' rows: rotation -> the world side the marble left by, "stops" for a
# marble that went in and stopped against the lever, None for no marble. The
# launch pad sits on the piece's world side 5, as on the CROSS board.
SWITCH_BOARD_ROWS: dict[TileKind, dict[int, int | str | None]] = {
    TileKind.SWITCH_LEFT: {0: None, 1: "stops", 2: None, 3: 1, 4: None, 5: 1},
    TileKind.SWITCH_RIGHT: {0: None, 1: 3, 2: None, 3: 3, 4: None, 5: "stops"},
}
SWITCH_ROWS = [(k, r) for k, rows in SWITCH_BOARD_ROWS.items() for r in sorted(rows)]


@pytest.mark.parametrize(("kind", "rotation"), SWITCH_ROWS)
def test_each_switch_row_leaves_by_its_measured_side_and_no_other(
    kind: TileKind, rotation: int
) -> None:
    """One goal at a time on each free side; a stopping row is a dead end on every side."""
    row = SWITCH_BOARD_ROWS[kind][rotation]
    for side in range(5):
        verdict = check_course(piece_with_one_goal(kind, rotation, side))
        if row is None:
            assert verdict.reason == "no valid connection to the starter: no marble loads"
        elif row == "stops":
            assert verdict.status is TrackStatus.INVALID, (kind, rotation, side, verdict)
            assert verdict.reason == f"dead end: {kind.name} has no way on", verdict
        elif side == row:
            assert verdict.status is TrackStatus.VALID, (kind, rotation, side, verdict)
        else:
            assert verdict.status is TrackStatus.INVALID, (kind, rotation, side, verdict)


@pytest.mark.parametrize("kind", sorted(SWITCH_BOARD_ROWS, key=lambda k: k.name))
def test_the_switch_tables_are_in_the_pieces_own_frame(kind: TileKind) -> None:
    """Read at rotation 1, so a world-frame table fails; the two kinds are mirror images."""
    tile = PlacedTile(
        kind=kind,
        world_pos=CURVE_CELL,
        local_pos=CURVE_CELL,
        hex_rotation=1,
        layer_kind=LayerKind.BASE_LAYER_PIECE,
        layer_id=1,
    )
    board = Board(plate_positions=frozenset({(0, 0)}))
    rule = PIECE_RULES[kind]
    passes = {0: 2, 2: 4} if kind is TileKind.SWITCH_LEFT else {4: 2, 2: 0}
    stops = 4 if kind is TileKind.SWITCH_LEFT else 0
    for a, b in passes.items():
        assert rule(tile, (a + 1) % 6, board).exits == frozenset({(b + 1) % 6}), (a, b)
    held = rule(tile, (stops + 1) % 6, board)
    assert held.accepts and not held.exits
    for shut in (1, 3, 5):
        assert not rule(tile, (shut + 1) % 6, board).accepts


def two_marbles(second: TileKind) -> Course:
    """A starter with two valid connections: a goal on side 0, and `second` on side 2.

    With a SWITCH_LEFT on side 2, entered by its branch 0, its marble passes out
    its side 2 into a goal -- so the course is VALID except for the guard.
    """
    pad = HexVector(y=-3, x=2)
    piece = pad.neighbor(2)
    tiles = [
        (TileKind.STARTER, (pad.y, pad.x), 0),
        (TileKind.GOAL_RAIL, (pad.neighbor(0).y, pad.neighbor(0).x), goal_rotation_for(0)),
    ]
    if second is TileKind.GOAL_RAIL:
        tiles.append((TileKind.GOAL_RAIL, (piece.y, piece.x), goal_rotation_for(2)))
    else:
        # Rotation 5: the pad is on the switch's world side 5, its own side 0, which passes
        # to its side 2, world side 1 -- where a goal waits.
        out = piece.neighbor(1)
        tiles += [
            (second, (piece.y, piece.x), 5),
            (TileKind.GOAL_RAIL, (out.y, out.x), goal_rotation_for(1)),
        ]
    return course_of(*tiles)


def test_two_marbles_where_only_one_reaches_the_switch_are_checked_and_marked() -> None:
    """D104 refused this until s59-t5: the goal's marble never reaches the switch, so the
    one-marble tables decide, and the verdict carries the *switch, one marble* mark. Two
    marbles at one switch are still refused (`tests/test_switch_guard.py`)."""
    verdict = check_course(two_marbles(TileKind.SWITCH_LEFT))
    assert verdict.status is TrackStatus.VALID, verdict
    assert verdict.switch_one_marble


def test_the_two_marble_course_controls_are_valid() -> None:
    """Controls: the same layout with a goal in the switch's place is VALID, and the switch's
    route alone (its own pad, no second marble) is VALID."""
    assert check_course(two_marbles(TileKind.GOAL_RAIL)).status is TrackStatus.VALID
    pad = CURVE_CELL.neighbor(5)
    out = CURVE_CELL.neighbor(1)
    alone = course_of(
        (TileKind.STARTER, (pad.y, pad.x), 0),
        (TileKind.SWITCH_LEFT, (CURVE_CELL.y, CURVE_CELL.x), 5),
        (TileKind.GOAL_RAIL, (out.y, out.x), goal_rotation_for(1)),
    )
    assert check_course(alone).status is TrackStatus.VALID


def back_round(tile: PlacedTile, entered: int | None, board: Board) -> Through:
    """Test piece: hands the marble round the ring around CENTRE, and from RING[4] into CENTRE."""
    i = RING.index(tile.world_pos)
    to = CENTRE if i == 4 else RING[(i + 1) % 6]
    side = tile.world_pos.direction_to(to)
    assert side is not None
    return Through(exits=frozenset({side}))


def test_a_route_back_into_its_own_switch_is_unmeasured() -> None:
    """SWITCH_LEFT at CENTRE, fed by its branch 0 from RING[0]; out by 2 into RING[2], round
    to RING[4], and back in by its side 4. Without the guard that is a dead end (4 stops)."""
    course = course_of(
        (TileKind.STARTER, (RING[0].y, RING[0].x), 1),
        (TileKind.SWITCH_LEFT, (CENTRE.y, CENTRE.x), 0),
        *((TileKind.VOLCANO, (c.y, c.x), 0) for c in RING[2:5]),
    )
    verdict = check_course(course, rules={**PIECE_RULES, TileKind.VOLCANO: back_round})
    assert verdict.status is TrackStatus.UNMEASURED, verdict
    assert verdict.at == Doorway(cell=CENTRE, side=4)


def conveyor(route: dict[HexVector, HexVector]):
    """Test piece: hands the marble on to the next cell in `route`, whatever side it came in by."""
    def rule(tile: PlacedTile, entered: int | None, board: Board) -> Through:
        side = tile.world_pos.direction_to(route[tile.world_pos])
        assert side is not None
        return Through(exits=frozenset({side}))
    return rule


SECOND_VISIT = "a route reaches SWITCH_LEFT a second time"


def test_a_route_back_in_by_the_side_it_first_took_is_unmeasured_not_a_loop() -> None:
    """s58-t48's case. The pad feeds a merging piece on the switch's side 2; out by 4, round
    to the merge, and in by side 2 again. The lever has flipped, so the marble would leave
    by 0 into the goal: not a loop. D104 reads a second visit UNMEASURED."""
    merge = RING[2]
    route = {merge: CENTRE, RING[4]: RING[3], RING[3]: merge}
    course = course_of(
        (TileKind.STARTER, (-4, 1), 0),
        (TileKind.SWITCH_LEFT, (CENTRE.y, CENTRE.x), 0),
        (TileKind.GOAL_RAIL, (RING[0].y, RING[0].x), goal_rotation_for(0)),
        *((TileKind.VOLCANO, (c.y, c.x), 0) for c in route),
    )
    verdict = check_course(course, rules={**PIECE_RULES, TileKind.VOLCANO: conveyor(route)})
    assert verdict.status is TrackStatus.UNMEASURED, verdict
    assert verdict.reason.startswith(SECOND_VISIT)
    assert verdict.at == Doorway(cell=CENTRE, side=2)


def test_a_loop_through_a_switch_seen_before_the_switch_is_unmeasured() -> None:
    """The merge sits two pieces before the switch, so the first doorway the route crosses
    twice is the one into RING[2], not the switch's. The route still comes back to the switch
    with its lever flipped, so the verdict names the switch's doorway."""
    route = {
        RING[1]: RING[2], RING[2]: CENTRE,
        RING[4]: RING[5], RING[5]: RING[0], RING[0]: RING[1],
    }
    course = course_of(
        (TileKind.STARTER, (-5, 3), 1),
        (TileKind.SWITCH_LEFT, (CENTRE.y, CENTRE.x), 0),
        *((TileKind.VOLCANO, (c.y, c.x), 0) for c in route),
    )
    verdict = check_course(course, rules={**PIECE_RULES, TileKind.VOLCANO: conveyor(route)})
    assert verdict.status is TrackStatus.UNMEASURED, verdict
    assert verdict.reason.startswith(SECOND_VISIT)
    assert verdict.at == Doorway(cell=CENTRE, side=2)


def test_a_loop_after_a_switch_is_still_a_loop() -> None:
    """Control: the marble passes the switch once, then circles a ring that never comes back
    to it. Nothing on the circle changes, so it is a loop, INVALID."""
    switch = HexVector(y=-3, x=4)
    assert switch.direction_to(RING[0]) == 3  # SWITCH_LEFT rotation 1, in by 0, out by 2
    course = course_of(
        (TileKind.STARTER, (-4, 5), 0),
        (TileKind.SWITCH_LEFT, (switch.y, switch.x), 1),
        *((TileKind.VOLCANO, (c.y, c.x), 0) for c in RING),
    )
    verdict = check_course(course, rules={**PIECE_RULES, TileKind.VOLCANO: ring_rule})
    assert verdict.status is TrackStatus.INVALID, verdict
    assert verdict.reason.startswith("loop")
    assert verdict.at == Doorway(cell=RING[1], side=(RING[0].direction_to(RING[1]) + 3) % 6)


# --- straight rails and heights (s55-t12, from s55-t10 and t11's live runs) ------

import dataclasses  # noqa: E402

import scripts.probe_rails as probe_rails  # noqa: E402
import scripts.rail_board as rail_board  # noqa: E402
from traxgen.types import RailKind  # noqa: E402

# Each rail_board test as the app played it (s55-t11): finished, or why not.
RAIL_BOARD_LIVE = {
    **{(length, drop, 0): "finished"
       for length, drops in ((2, (0, 3, 5)), (3, (0, 4, 7)), (4, (0, 5, 8))) for drop in drops},
    **{(2, 2, d): "finished" for d in (1, 2, 3, 4, 5)},
    (2, 7, 0): "no marble",
    (3, 9, 0): "no marble",
    (2, -2, 0): "not finished",
}


def _alone(test: rail_board.Test, pad: HexVector) -> Course:
    return rail_board.build_board("alone", [(test, pad)])


@pytest.mark.parametrize("key", sorted(RAIL_BOARD_LIVE))
def test_every_rail_board_test_reads_as_the_app_played_it(key: tuple[int, int, int]) -> None:
    placed = {
        (t.length, t.drop, t.direction): (t, p)
        for _, tests, _ in rail_board.build_boards() for t, p in tests
    }
    verdict = check_course(_alone(*placed[key]))
    live = RAIL_BOARD_LIVE[key]
    if live == "finished":
        assert verdict.status is TrackStatus.VALID, verdict
    elif live == "no marble":
        assert verdict.status is TrackStatus.INVALID and "no marble loads" in verdict.reason
    else:
        assert verdict.status is TrackStatus.INVALID and "rail rises" in verdict.reason


def test_the_rail_boards_play_as_whole_boards_too() -> None:
    """Several launch pads on one board are refused as UNMEASURED: one starter is measured."""
    for _, _tests, course in rail_board.build_boards():
        assert check_course(course).status is TrackStatus.UNMEASURED


@pytest.mark.parametrize("case", probe_rails.build_cases(), ids=lambda c: c.name)
def test_the_first_rail_courses_are_valid(case: probe_rails.Case) -> None:
    """s55-t10: all four finished by trail."""
    assert check_course(case.course).status is TrackStatus.VALID


def _first_rail_course() -> Course:
    return probe_rails.build_cases()[0].course


def test_a_rail_of_another_kind_is_unmeasured() -> None:
    course = _first_rail_course()
    [rail] = course.rail_construction_data
    other = dataclasses.replace(rail, rail_kind=RailKind.BERNOULLI_SMALL_LEFT)
    verdict = check_course(dataclasses.replace(course, rail_construction_data=(other,)))
    assert verdict.status is TrackStatus.UNMEASURED and "BERNOULLI" in verdict.reason


def test_a_rail_end_off_a_layer_or_above_the_ground_port_is_unmeasured() -> None:
    course = _first_rail_course()
    [rail] = course.rail_construction_data
    off = dataclasses.replace(
        rail, exit_1_identifier=dataclasses.replace(rail.exit_1_identifier, retainer_id=1000)
    )
    high = dataclasses.replace(
        rail, exit_2_identifier=dataclasses.replace(rail.exit_2_identifier, exit_local_pos_y=2.79)
    )
    for bad in (off, high):
        verdict = check_course(dataclasses.replace(course, rail_construction_data=(bad,)))
        assert verdict.status is TrackStatus.UNMEASURED


def test_pieces_side_by_side_at_two_heights_are_unmeasured() -> None:
    """The flat route from the record, with its goal lifted: no run has measured that."""
    course = course_of((TileKind.STARTER, (0, 0), 0), (TileKind.GOAL_RAIL, (-1, 0), 3))
    lifted = probe_rails.raised(course, {HexVector(y=-1, x=0): 2})
    verdict = check_course(lifted)
    assert verdict.status is TrackStatus.UNMEASURED and "heights" in verdict.reason


def test_without_its_rail_a_raised_pad_loads_no_marble() -> None:
    course = _first_rail_course()
    verdict = check_course(dataclasses.replace(course, rail_construction_data=()))
    assert verdict.status is TrackStatus.INVALID and "no marble loads" in verdict.reason


# --- rail ends by piece kind (s55-t16, from s55-t15's live board) -----------------

import scripts.rail_landings as rail_landings  # noqa: E402

RAIL_LANDINGS_LIVE = {
    "into_goal_rail": "no marble",
    "into_cross": "finished",
    "into_switch_left": "finished",
    "into_switch_right": "finished",
    "out_of_curve": "finished",
    "flat_between": "finished",
}


@pytest.mark.parametrize("name", sorted(RAIL_LANDINGS_LIVE))
def test_every_rail_landing_reads_as_the_app_played_it(name: str) -> None:
    placed = {s.name: (s, p) for _, tests, _ in rail_landings.build_boards() for s, p in tests}
    verdict = check_course(rail_landings.build([placed[name]], "alone"))
    if RAIL_LANDINGS_LIVE[name] == "finished":
        assert verdict.status is TrackStatus.VALID, verdict
    else:
        assert verdict.status is TrackStatus.INVALID and "no marble loads" in verdict.reason


def test_a_rail_end_at_an_unmeasured_piece_is_unmeasured() -> None:
    """Swap the CROSS in into_cross for a piece with a rule but no rail run: none exist yet,
    so inject a rule for VOLCANO and check the rail end is still refused."""
    placed = {s.name: (s, p) for _, tests, _ in rail_landings.build_boards() for s, p in tests}
    spec, pad = placed["into_cross"]
    swapped = dataclasses.replace(spec, tiles=tuple(
        (TileKind.VOLCANO if k is TileKind.CROSS else k, off, r, h) for k, off, r, h in spec.tiles
    ))
    rules = {**PIECE_RULES, TileKind.VOLCANO: PIECE_RULES[TileKind.CROSS]}
    verdict = check_course(rail_landings.build([(swapped, pad)], "alone"), rules)
    assert verdict.status is TrackStatus.UNMEASURED and "VOLCANO" in verdict.reason



# --- THREEWAY (s55-t22, from s55-t21's ring board) -----------------------------

from traxgen.ring_board import ring_board  # noqa: E402

# By entry piece side, as the app played it: the exit piece side, or None.
THREEWAY_LIVE = {5: 2, 4: None, 3: 5, 2: 5, 1: 5, 0: None}


def test_the_threeway_rule_is_the_measured_table() -> None:
    for side, out in THREEWAY_LIVE.items():
        assert THREEWAY_TRACKS.get(side) == out


@pytest.mark.parametrize("rotation", range(6))
def test_each_threeway_ring_reads_as_the_app_played_it(rotation: int) -> None:
    """One ring alone, with its goals: VALID when the marble left by a side that has
    a goal facing it (every side but the pad's), INVALID with no marble loaded otherwise."""
    from traxgen.boards import STANDARD_SQUARE
    from traxgen.layout import world_placements

    plates = tuple(HexVector(y=y, x=x) for y, x in STANDARD_SQUARE)
    ring = next(r for r in ring_board(TileKind.THREEWAY, goals=True).rings
                if r.rotation == rotation)
    tiles = [(TileKind.STARTER, ring.starter, 0), (TileKind.THREEWAY, ring.centre, rotation)]
    tiles += [(TileKind.GOAL_RAIL, c, goal_rotation_for(side)) for side, c in ring.goals.items()]
    course = build_course(plate_world_positions=plates, tiles=world_placements(plates, tiles))
    verdict = check_course(course)
    entered = (5 - ring.rotation) % 6
    if THREEWAY_LIVE[entered] is None:
        assert verdict.status is TrackStatus.INVALID and "no marble" in verdict.reason
    else:
        assert verdict.status is TrackStatus.VALID, verdict


# --- a STRAIGHT rail into or out of a THREEWAY (s58-t42, from s58-t29's live run) -----

import scripts.probe_threeway_rail as probe_threeway_rail  # noqa: E402

# s58-t17's two boards, by the sha256 of the bytes uploaded, and the code each played as
# (s58-t29, 2026-12-07): every test's trail ended in its GOAL_BASIN.
THREEWAY_RAIL_BOARDS = {
    "dd9bf706f5674dc1b84935379cd1b7a0761a1ec7461ae3dcc284ab88edd83522": "RODC9VKI8M",
    "486f881ed06757eabfa2b92d72779b8adf17334dab466fc60a6036e02a7dae90": "VNDQ7FUKNG",
}
THREEWAY_RAIL_LIVE = {
    "control_beside": "RODC9VKI8M",
    "into_side1": "RODC9VKI8M",
    "into_side2": "RODC9VKI8M",
    "into_side3": "RODC9VKI8M",
    "into_side5": "RODC9VKI8M",
    "out_of_side5": "RODC9VKI8M",
    "out_of_side2": "VNDQ7FUKNG",
}


def _threeway_rail_tests() -> dict[str, tuple[str, rail_landings.Spec, HexVector]]:
    """Each test by name: the code of the board it played on, its spec and its pad."""
    return {
        spec.name: (THREEWAY_RAIL_BOARDS[hashlib.sha256(serialize_course(board)).hexdigest()],
                    spec, pad)
        for _, tests, board in probe_threeway_rail.build_boards() for spec, pad in tests
    }


def test_every_threeway_rail_test_is_on_the_board_it_played_on() -> None:
    assert {name: code for name, (code, _, _) in _threeway_rail_tests().items()} == (
        THREEWAY_RAIL_LIVE
    )


@pytest.mark.parametrize("name", sorted(THREEWAY_RAIL_LIVE))
def test_every_threeway_rail_test_reads_as_the_app_played_it(name: str) -> None:
    """Rails into its sides 1, 2, 3 and 5 and out of 5 and 2, each falling 2 over 2 cells."""
    _, spec, pad = _threeway_rail_tests()[name]
    verdict = check_course(rail_landings.build([(spec, pad)], "alone"))
    assert verdict.status is TrackStatus.VALID, verdict


@pytest.mark.parametrize("side", [0, 4])
def test_a_rail_into_a_side_the_threeway_shuts_loads_no_marble(side: int) -> None:
    """into_side1 with the THREEWAY turned so the rail meets `side`, which takes no marble
    (D124): the rail joins it, and the THREEWAY's own table still refuses the marble."""
    _, spec, pad = _threeway_rail_tests()["into_side1"]
    turned = dataclasses.replace(spec, tiles=tuple(
        (k, off, (3 - side) % 6 if k is TileKind.THREEWAY else r, h)
        for k, off, r, h in spec.tiles
    ))
    verdict = check_course(rail_landings.build([(turned, pad)], "alone"))
    assert verdict.status is TrackStatus.INVALID and "no marble loads" in verdict.reason


# --- drops, spirals, funnels and catches (s55-t29, from s55-t26 and t28) ---------

import scripts.height_pieces as height_pieces  # noqa: E402

# Each height-piece course as the app played it, read by burst and frames.
HEIGHT_LIVE = {
    "drop_side2_adjacent": "finished",
    "drop_side2_rail": "bounced",
    "spiral_side2_adjacent": "finished",
    "spiral_side5_rail": "bounced",
    "three_entrance_funnel_side2_adjacent": "finished",
    "three_entrance_funnel_side4_adjacent": "finished",
    "three_entrance_funnel_side0_rail": "bounced",
    "catch_side5_from_raised_curve": "finished",
    "catch_side3_from_raised_curve": "finished",
    "cannon_rail_up6_len3": "finished",
    "cannon_rail_up0_len2": "finished",
    **{f"{name}_fall{fall}": "finished"
       for fall in (1, 2)
       for name in ("drop_side2_rail", "spiral_side5_rail", "three_entrance_funnel_side0_rail")},
}


def test_every_height_piece_course_has_a_live_reading() -> None:
    assert {t.name for t in height_pieces.TESTS} == set(HEIGHT_LIVE)


@pytest.mark.parametrize("name", sorted(HEIGHT_LIVE))
def test_every_height_piece_course_reads_as_the_app_played_it(name: str) -> None:
    [test] = [t for t in height_pieces.TESTS if t.name == name]
    _, course = height_pieces.build(test)
    verdict = check_course(course)
    live = HEIGHT_LIVE[name]
    if live == "finished":
        assert verdict.status is TrackStatus.VALID, verdict
    elif live == "bounced":
        # A level tile stands 1 above its layer_height (s55-t61): the "flat" rail rises 1,
        # and the ordinary rising rule says why it bounced.
        assert verdict.status is TrackStatus.INVALID and "rail rises 1:" in verdict.reason, verdict
    else:
        assert verdict.status is TrackStatus.UNMEASURED and "CANNON" in verdict.reason


def _with_gap(name: str, gap: int) -> Course:
    """The named level course with its level's layer_height moved to `gap` small stackers, so
    the drop piece stands `gap` + 1 up (s55-t61)."""
    [test] = [t for t in height_pieces.TESTS if t.name == name]
    _, course = height_pieces.build(test)
    layers = tuple(
        dataclasses.replace(layer, layer_height=gap * 0.36)
        if layer.layer_id == height_pieces.LEVEL_ID else layer
        for layer in course.layer_construction_data
    )
    return dataclasses.replace(course, layer_construction_data=layers)


@pytest.mark.parametrize("gap", [5, 7])
def test_a_drop_at_an_unmeasured_gap_is_unmeasured(gap: int) -> None:
    verdict = check_course(_with_gap("drop_side2_adjacent", gap))
    assert verdict.status is TrackStatus.UNMEASURED and "only 7 measured" in verdict.reason
    assert f"DROP {gap + 1} above" in verdict.reason


def test_the_played_level_reads_as_the_drop_gap() -> None:
    """The level the drops were played on (layer_height 2.16) puts the drop piece
    LEVEL_DROP_GAP = 7 above its CATCH: 6 for the level, 1 for LEVEL_RAISE (s55-t61)."""
    from traxgen.track_graph import LEVEL_DROP_GAP

    assert LEVEL_DROP_GAP == 7
    assert check_course(_with_gap("drop_side2_adjacent", 6)).status is TrackStatus.VALID


def test_the_catch_side_step_keeps_its_baseplate_gap() -> None:
    """A CATCH's side step was played between baseplate pieces 6 apart (s55-t26, t57): the
    level raise does not touch it, and the old name still reads it for perpetual_probe."""
    from traxgen.track_graph import CATCH_STEP_GAP, DROP_GAP

    assert CATCH_STEP_GAP == DROP_GAP == 6


def test_a_drop_with_no_catch_below_is_unmeasured() -> None:
    [test] = [t for t in height_pieces.TESTS if t.name == "drop_side2_adjacent"]
    bare = dataclasses.replace(test, base=tuple(b for b in test.base if b[0] is not TileKind.CATCH))
    _, course = height_pieces.build(bare)
    verdict = check_course(course)
    assert verdict.status is TrackStatus.UNMEASURED and "no CATCH below" in verdict.reason


def test_pillars_without_a_level_are_unmeasured() -> None:
    _, course = height_pieces.build(height_pieces.TESTS[0])
    flat = dataclasses.replace(course, layer_construction_data=tuple(
        layer for layer in course.layer_construction_data
        if layer.layer_id != height_pieces.LEVEL_ID
    ))
    assert check_course(flat).status is TrackStatus.UNMEASURED


# --- a SPIRAL 6 above its CATCH (s58-t42, from s58-t29's live run) -------------------

import scripts.probe_spiral_height as probe_spiral_height  # noqa: E402

# s58-t17's four courses, by the sha256 of the bytes uploaded, and the code each played as
# (s58-t29, 2026-12-07): each trail ended in its GOAL_BASIN. The gap-6 two are the new rule;
# the gap-7 two are their controls.
SPIRAL_GAP_LIVE = {
    "0818f8191b2b3a1e30dd6767ba79f76192563196c61752c29cd1bd9a9b70add3": "WDME4JSK3N",
    "fe2d4b68c1269258e749bd945d176915f294fe63cb414e52cc4f763eecff0de5": "8O8UQ8QA4R",
    "2126be0d5c3a6e837f1705e5be45b09c5a4d2c883cb4b8ac528e58056f4ee8ad": "XM4SVIB2YN",
    "5d2e8de58abc6d595d2d8ff9d19d428c41d5d46484ffaa48b6181033c6aa446c": "984PBD5KZV",
}


@pytest.mark.parametrize("case", probe_spiral_height.CASES, ids=lambda c: c.name)
def test_every_spiral_gap_course_reads_as_the_app_played_it(
    case: probe_spiral_height.Case,
) -> None:
    _, course = probe_spiral_height.build_case(case)
    assert hashlib.sha256(serialize_course(course)).hexdigest() in SPIRAL_GAP_LIVE
    verdict = check_course(course)
    assert verdict.status is TrackStatus.VALID, verdict


def test_only_the_spiral_widens_to_6() -> None:
    """The DROP and the funnel were never played 6 above a CATCH."""
    from traxgen.track_graph import LEVEL_DROP_GAPS

    assert {
        TileKind.DROP: {7}, TileKind.SPIRAL: {6, 7}, TileKind.THREE_ENTRANCE_FUNNEL: {7},
    } == LEVEL_DROP_GAPS
    verdict = check_course(_with_gap("three_entrance_funnel_side2_adjacent", 5))
    assert verdict.status is TrackStatus.UNMEASURED, verdict
    assert verdict.reason.startswith("a THREE_ENTRANCE_FUNNEL 6 above its CATCH: only 7 measured")


@pytest.mark.parametrize("level", [4, 7])
def test_a_spiral_at_another_gap_is_unmeasured(level: int) -> None:
    verdict = check_course(_with_gap("spiral_side2_adjacent", level))
    assert verdict.status is TrackStatus.UNMEASURED, verdict
    assert verdict.reason == f"a SPIRAL {level + 1} above its CATCH: only 6 or 7 measured"



# --- the CANNON (s55-t30, from s55-t26) --------------------------------------------


@pytest.mark.parametrize(("rise", "length"), [(7, 3), (6, 2), (4, 4)])
def test_a_cannon_rail_climbing_other_than_measured_is_unmeasured(rise: int, length: int) -> None:
    course = height_pieces.build(height_pieces.cannon_up(rise, length))[1]
    verdict = check_course(course)
    assert verdict.status is TrackStatus.UNMEASURED and "climbing" in verdict.reason


def test_the_climb_belongs_to_the_cannon_alone() -> None:
    """A rail climbing 6 over 3 cells out of a launch pad still rises: no finish (s55-t11)."""
    placed = {
        (t.length, t.drop, t.direction): (t, p)
        for _, tests, _ in rail_board.build_boards() for t, p in tests
    }
    test, pad = placed[(3, 0, 0)]
    climbing = dataclasses.replace(test, drop=-6)
    verdict = check_course(rail_board.build_board("t", [(climbing, pad)]))
    assert verdict.status is TrackStatus.INVALID and "rail rises" in verdict.reason


def test_a_cannon_entered_by_another_side_takes_no_marble() -> None:
    from traxgen.track_graph import cannon_rule

    class _Tile:
        hex_rotation = 0

    assert cannon_rule(_Tile(), 2, None).accepts  # type: ignore[arg-type]
    for side in (0, 1, 3, 4, 5):
        assert not cannon_rule(_Tile(), side, None).accepts  # type: ignore[arg-type]



# --- what the app draws as an empty board (s55-t38, #43, from s55-t37) -----------


def _rail_fed_level_route():
    from itertools import islice

    from traxgen.boards import STANDARD_SQUARE
    from traxgen.inventory import PRO_VERTICAL_STARTER_SET
    from traxgen.route_search import _candidates, _plates

    found = _candidates(PRO_VERTICAL_STARTER_SET, _plates(STANDARD_SQUARE), 1, True, 1, 0, True)
    return next(islice((r for r in found if r.level is not None and r.level_tiles == (1,)), 1))


def test_a_tile_on_the_level_cell_above_a_pillar_is_unmeasured() -> None:
    from traxgen.boards import STANDARD_SQUARE
    from traxgen.route_search import LEVEL_PILLARS, course_of

    route = _rail_fed_level_route()
    corner = route.level + HexVector(*LEVEL_PILLARS[0])
    moved = dataclasses.replace(route, tiles=(
        route.tiles[0], (route.tiles[1][0], corner, route.tiles[1][2]), *route.tiles[2:]
    ))
    verdict = check_course(course_of(moved, plate_offsets=STANDARD_SQUARE))
    assert verdict.status is TrackStatus.UNMEASURED and "above a pillar" in verdict.reason


def test_a_rail_end_resolves_to_the_tile_on_the_layer_it_names() -> None:
    """s55-t37's first run: the rail's level end named the baseplate, so it runs to the
    CATCH there, not the DROP above it on the level -- and no run has measured a rail
    into a CATCH. Before s55-t38 the walk followed it into the DROP and said VALID."""
    from traxgen.boards import STANDARD_SQUARE
    from traxgen.route_search import course_of

    route = _rail_fed_level_route()
    course = course_of(route, plate_offsets=STANDARD_SQUARE)
    assert check_course(course).status is TrackStatus.VALID
    [rail] = course.rail_construction_data
    base = next(layer for layer in course.layer_construction_data
                if (layer.world_hex_position + rail.exit_1_identifier.cell_local_hex_pos)
                == route.tiles[0][1])
    level_end = rail.exit_2_identifier
    level = next(layer for layer in course.layer_construction_data
                 if layer.layer_id == level_end.retainer_id)
    world = level.world_hex_position + level_end.cell_local_hex_pos
    owner = next(layer for layer in course.layer_construction_data
                 if layer.layer_id != level.layer_id
                 and any(layer.world_hex_position + c.local_hex_position == world
                         for c in layer.cell_construction_datas))
    wrong = dataclasses.replace(rail, exit_2_identifier=dataclasses.replace(
        level_end, retainer_id=owner.layer_id,
        cell_local_hex_pos=world - owner.world_hex_position,
    ))
    assert base is not None
    verdict = check_course(dataclasses.replace(course, rail_construction_data=(wrong,)))
    assert verdict.status is TrackStatus.UNMEASURED and "CATCH" in verdict.reason


# --- courses as the app saves them (s58-t16, from s58-t10) --------------------------

from traxgen.parser import parse_course  # noqa: E402
from traxgen.plates import BASEPLATE_LAYER_KINDS  # noqa: E402


def _baseplates_at(course: Course, height: float) -> Course:
    """`course` with every baseplate at `height`, through the file's float32 and back."""
    layers = tuple(
        dataclasses.replace(layer, layer_height=height)
        if layer.layer_kind in BASEPLATE_LAYER_KINDS else layer
        for layer in course.layer_construction_data
    )
    moved = dataclasses.replace(course, layer_construction_data=layers)
    return parse_course(serialize_course(moved))


def _app_shaped_courses() -> dict[str, Course]:
    [level] = [t for t in height_pieces.TESTS if t.name == "drop_side2_adjacent"]
    [rail] = [t for t in height_pieces.TESTS if t.name == "drop_side2_rail"]
    return {
        "phase 1": course_of((TileKind.STARTER, (0, 0), 0), (TileKind.GOAL_RAIL, (-1, 0), 3)),
        "dead end": course_of((TileKind.STARTER, (0, 0), 0), (TileKind.CURVE, (-1, 0), 5)),
        "level": height_pieces.build(level)[1],
        "rail rises": height_pieces.build(rail)[1],
    }


@pytest.mark.parametrize("name", ["phase 1", "dead end", "level", "rail rises"])
def test_a_baseplate_the_app_saved_at_minus_0_2_is_the_ground(name: str) -> None:
    """The app saves every baseplate at layer_height -0.2 (s58-t10: 5,052 of them); the
    checker reads it as traxgen's 0.0, VALID, INVALID and all, as `heights` already did."""
    course = _app_shaped_courses()[name]
    saved = _baseplates_at(course, -0.2)
    heights = {la.layer_height for la in saved.layer_construction_data
               if la.layer_kind in BASEPLATE_LAYER_KINDS}
    assert heights and all(h != -0.2 and abs(h + 0.2) < 1e-6 for h in heights)  # float32
    assert check_course(saved) == check_course(course)
    assert check_course(course).status is not TrackStatus.UNMEASURED


def test_a_baseplate_at_any_other_height_is_unmeasured() -> None:
    course = _app_shaped_courses()["phase 1"]
    verdict = check_course(_baseplates_at(course, 0.36))
    assert verdict.status is TrackStatus.UNMEASURED
    assert verdict.reason.endswith("at layer_height 0.36: only 0 and -0.2 are seen")


def _level_route_with(kind: TileKind | None) -> Course:
    """The first level route (a launch pad and a drop piece on the level, its CATCH below,
    a goal on the ground), plus a lone `kind` on a pillar's top cell of the level. Pillar
    tops are two cells from the level's centre, as are the pad's neighbours, so the extra
    tile touches no route piece."""
    from itertools import islice

    from traxgen.boards import STANDARD_SQUARE
    from traxgen.domain import (
        CellConstructionData,
        TileTowerConstructionData,
        TileTowerTreeNodeData,
    )
    from traxgen.inventory import PRO_VERTICAL_STARTER_SET
    from traxgen.route_search import LEVEL_ID, LEVEL_PILLARS, _candidates, _plates
    from traxgen.route_search import course_of as route_course

    found = _candidates(PRO_VERTICAL_STARTER_SET, _plates(STANDARD_SQUARE), 1, False, 1, 0, True)
    [route] = islice((r for r in found if r.level is not None and r.level_tiles == (0, 1)), 1)
    course = route_course(route, plate_offsets=STANDARD_SQUARE)
    if kind is None:
        return course
    extra = CellConstructionData(HexVector(*LEVEL_PILLARS[0]), TileTowerTreeNodeData(
        0, TileTowerConstructionData(kind=kind, height_in_small_stacker=0, hex_rotation=0)))
    layers = tuple(
        dataclasses.replace(la, cell_construction_datas=(*la.cell_construction_datas, extra))
        if la.layer_id == LEVEL_ID else la
        for la in course.layer_construction_data
    )
    return dataclasses.replace(course, layer_construction_data=layers)


def test_a_piece_on_a_pillar_top_other_than_a_drop_piece_is_walked() -> None:
    """Saved courses put CURVEs on pillar tops in 23% of level tiles (s58-t10), and a CURVE
    there finished in its render (Colby's call 6, s59); only a drop piece, which drops into
    the pillar's own cell, keeps the s55-t38 refusal."""
    assert check_course(_level_route_with(None)).status is TrackStatus.VALID
    assert check_course(_level_route_with(TileKind.CURVE)).status is TrackStatus.VALID


@pytest.mark.parametrize(
    "kind", [TileKind.DROP, TileKind.SPIRAL, TileKind.THREE_ENTRANCE_FUNNEL])
def test_a_drop_piece_on_a_pillar_top_is_still_unmeasured(kind: TileKind) -> None:
    verdict = check_course(_level_route_with(kind))
    assert verdict.status is TrackStatus.UNMEASURED
    assert verdict.reason.startswith(f"a {kind.name} on the level cell above a pillar")


# --- a launch pad above the piece beside it (s59-t38, the step boards of 2026-12-18;
# s59-t64, the search courses played 2026-12-20) -------------------------------------------

import json  # noqa: E402
from pathlib import Path  # noqa: E402
from typing import Any  # noqa: E402

import scripts.plan_unknowns as plan_unknowns  # noqa: E402
from traxgen.track_graph import PAD_STEP_OPEN_PLAYED, PAD_STEP_OPEN_REFUSED  # noqa: E402

NO_CONNECTION = "no valid connection to the starter: no marble loads"

# Each step board course as the app played it (screenshots/night/20261218-120339/round_04,
# 20261218-131709/round_01 and round_02): a white button and a trail into its goal, or a
# pale button, the app refusing the layout.
STEP_BOARDS_LIVE = {
    # step-down: a GOAL_BASIN at 0 east of the pad, its open side to it.
    "UZZS7P4JUP": "refused",  # pad 2 up
    "G8N55XYU7J": "refused",  # pad 5 up
    "PKASEE5GTD": "finished",  # control: pad at 0
    # step-closed: a piece at 0 at the pad's NW port, its closed side to it.
    "FAMAHTUWHZ": "finished",  # GOAL_BASIN, pad 2 up
    "JEQ3HSZ7WB": "finished",  # CURVE, pad 5 up
    "MEQGF78C5P": "finished",  # GOAL_RAIL, pad 2 up
    "NDE5HB6N9V": "finished",  # the three controls: the piece raised to the pad
    "DYF6XKBKGB": "finished",
    "U5VXOOQ72S": "finished",
    # step-open: a CURVE at 0 east of the pad, its open side 2 to it.
    "UNFJB7TCKU": "refused",  # pad 2 up
    "8SQ8YRC5V6": "finished",  # control: pad at 0
}
STEP_CASES = {
    c.code: c for name in ("step-down", "step-closed", "step-open")
    for c in plan_unknowns.board(name).cases
}


def test_every_step_board_course_has_a_live_reading() -> None:
    assert set(STEP_CASES) == set(STEP_BOARDS_LIVE)


@pytest.mark.parametrize("code", sorted(STEP_BOARDS_LIVE))
def test_every_step_board_course_reads_as_the_app_played_it(code: str) -> None:
    case = STEP_CASES[code]
    course = case.make()
    assert plan_unknowns.sha256_of(course) == case.sha256  # the bytes that were played
    verdict = check_course(course)
    if STEP_BOARDS_LIVE[code] == "finished":
        assert verdict.status is TrackStatus.VALID, verdict
    else:
        assert verdict.status is TrackStatus.INVALID, verdict
        assert verdict.reason == NO_CONNECTION, verdict


STEP_BOARD_NAMES = ("step-down", "step-closed", "step-open", "generalize-closed",
                    "generalize-open", "remaining-closed", "remaining-open")
ALL_STEP_CASES = [c for name in STEP_BOARD_NAMES for c in plan_unknowns.board(name).cases]


def test_the_step_boards_are_22_tests_9_refused_and_13_finished() -> None:
    reads = [c.reads for c in ALL_STEP_CASES if c.refusal is not None]
    assert len(ALL_STEP_CASES) - len(reads) == 21  # the controls
    assert (len(reads), reads.count(TrackStatus.INVALID), reads.count(TrackStatus.VALID)) == (
        22, 9, 13)


@pytest.mark.parametrize("case", ALL_STEP_CASES, ids=lambda c: c.code)
def test_every_step_test_and_control_reads_as_its_play(case: plan_unknowns.Case) -> None:
    """All seven step boards, 43 courses, on the bytes that were played. A refused test is
    a pad with nothing joined: its one neighbour stands below it (s59-t64)."""
    course = case.make()
    assert plan_unknowns.sha256_of(course) == case.sha256
    verdict = check_course(course)
    if case.refusal is None or case.reads is TrackStatus.VALID:
        assert verdict.status is TrackStatus.VALID, verdict
    else:
        assert case.reads is TrackStatus.INVALID
        assert (verdict.status, verdict.reason) == (TrackStatus.INVALID, NO_CONNECTION), verdict


STEP_SAMPLE = Path(__file__).resolve().parents[1] / "screenshots" / "step_sample"
# The 36 search courses of s59-t60's sample, played 2026-12-20
# (screenshots/night/20261220-023305): the app played every one, and its finish burst
# fired on every one but CAWDCMAF2D, whose trail was read into its goal. s59-t38's rule
# read the first 24 VALID (a closed side below the pad) and the last 12 INVALID (an open
# one). The trail reader saw 33 trails end in a goal. On PJ3DLR5LS2 and 7JYKF7CBWR the goal
# is drawn behind the pad, 7 up; on PNDV98O5I7 the pad, 5 up, hides part of the trail,
# which is seen to end in the basin (s59-t64's report).
STEP_SAMPLE_CLOSED = [
    "NNYED8RR7Q", "YQSFNJONIJ", "JB56G4JXR6", "3HZ5PGALGN", "BVCNXFLSAQ", "4C2H72EQLR",
    "PJ3DLR5LS2", "5YNXU4UOI9", "F3HUL76UCF", "5FV7CU9M4Y", "KKHZHGEI2X", "OF9MY2H3M3",
    "5M7LVZZPOO", "DPS8SBMYN5", "5KG2XJ7WX9", "E5WXEP666D", "4L43ODVJB8", "V8O5A4X7EV",
    "C7EJZMZQVO", "7JYKF7CBWR", "V6BRLQQYYJ", "HECG9JNTUL", "T935CBKSNV", "88OEVMBZ97",
]
STEP_SAMPLE_OPEN = [
    "PNDV98O5I7", "FEUOKUC8CP", "EOBV5LC9L8", "DFSLMAX4OK", "CAWDCMAF2D", "BQ3UQ3ZHB8",
    "K9ELPIWNHR", "RHU398QGP8", "MOIAY6E52D", "K4J6Q3VABF", "PBNA56GS3H", "E2EM8FJWG4",
]


STEP_SIDES = STEP_SAMPLE.parent / "step_sides"
# s59-t69's 18 side boards: one search course for each open side below a raised pad that
# the sample did not hold. Each was played twice on 2026-12-21
# (screenshots/night/20261221-030840): 36 runs, each a white button and one trail read into
# the goal.
STEP_SIDE_BOARDS = [
    "GPLROZ27UV", "I29OYX5RKE", "S86A6Y4UXN", "OH8GFZERAZ", "9ELMUNEAA5", "EUEKX5L7ON",
    "JCD62ILTZD", "9SZ588HU3I", "S7GG3ZPQ8Q", "AB64TRNL8O", "N3GRHPSJPJ", "7RXSDHZZP3",
    "UCHWHSATEH", "SOQX76OBC6", "DA4FAK3GCU", "W2Y7VERQP2", "C6ZTR4SMOP", "A824MX7G6P",
]
SAMPLE_HERE = pytest.mark.skipif(
    not (STEP_SAMPLE / "manifest.json").exists(),
    reason="the step sample's uploaded courses are not on this machine")
SIDES_HERE = pytest.mark.skipif(
    not (STEP_SIDES / "manifest.json").exists(),
    reason="the side boards' uploaded courses are not on this machine")


def uploaded(folder: Path) -> list[tuple[dict[str, Any], Course]]:
    """Each row of a probe's manifest with its course, parsed from the bytes uploaded."""
    held = []
    for row in json.loads((folder / "manifest.json").read_text())["courses"]:
        data = (folder / row["file"]).read_bytes()
        assert hashlib.sha256(data).hexdigest() == row["sha256"], row["code"]
        held.append((row, parse_course(data)))
    return held


def step_key(shape: plan_unknowns.PlayedShape) -> tuple[TileKind, int, int]:
    """A pad step as the rule keys an open one: the lower piece, its own side, the fall."""
    return shape.low, shape.side, shape.fall


@SAMPLE_HERE
def test_every_played_sample_course_reads_valid_from_its_uploaded_bytes() -> None:
    held = uploaded(STEP_SAMPLE)
    assert [r["code"] for r, _ in held if r["declared"] == "valid"] == STEP_SAMPLE_CLOSED
    assert [r["code"] for r, _ in held if r["declared"] == "invalid"] == STEP_SAMPLE_OPEN
    for row, course in held:
        opens = {step.opens for step in plan_unknowns.pad_steps(course)}
        assert opens == {row["declared"] == "invalid"}, row["code"]
        verdict = check_course(course)
        assert verdict.status is TrackStatus.VALID, (row["code"], verdict)


@SIDES_HERE
def test_every_played_side_board_reads_valid_from_its_uploaded_bytes() -> None:
    """Each holds one pad step, the open side its row names, and reads as it played."""
    held = uploaded(STEP_SIDES)
    assert [row["code"] for row, _ in held] == STEP_SIDE_BOARDS
    for row, course in held:
        (step,) = plan_unknowns.step_shapes(course)
        kind, side, fall = row["shape"]
        assert step.opens and step_key(step) == (TileKind[kind], side, fall), row["code"]
        verdict = check_course(course)
        assert verdict.status is TrackStatus.VALID, (row["code"], verdict)


@SAMPLE_HERE
@SIDES_HERE
def test_a_played_open_side_course_turned_on_the_board_still_reads_valid() -> None:
    """The 12 sample courses and the 18 side boards, at every angle each can stand at: the
    step's shape is the same, since the side is the lower piece's own, and so is the verdict."""
    from scripts.probe_twins import moves, turn_course

    turned = 0
    for row, course in [*uploaded(STEP_SAMPLE), *uploaded(STEP_SIDES)]:
        steps = [s for s in plan_unknowns.step_shapes(course) if s.opens]
        if not steps:
            continue
        angles = {turn.steps: turn for turn in moves(course)}
        assert len(angles) >= 3, row["code"]
        for turn in angles.values():
            twin = turn_course(course, turn)
            assert [s for s in plan_unknowns.step_shapes(twin) if s.opens] == steps, row["code"]
            assert check_course(twin).status is TrackStatus.VALID, (row["code"], turn)
            turned += 1
    assert turned >= 30 * 3


def pad_above(
    low: TileKind, side: int, up: int, *, way_out: str, low_up: int = 0,
    third: tuple[TileKind, int, int] | None = None,
    bystander: tuple[TileKind, int] | None = None,
) -> Course:
    """A launch pad `up` small stackers up with a `low` piece `low_up` up at its NW port,
    turned so its side `side` faces the pad. `way_out` is how the pad's marble leaves.
    "piece": into a CURVE at the pad's height to its E, then down a rail into a GOAL_BASIN,
    as in the 30 played open-side courses. "rail": by a rail from the pad itself, E into a
    GOAL_BASIN, as on the closed step boards. "none": nothing else stands beside the pad, as
    on the 9 refused boards. "closed": a CURVE at the pad's height to its E, its closed side
    to the pad, so the pad has a piece at another port and still no way out. `third` puts a
    piece at the pad's last port, SW: its kind, its own side to the pad, its height. No
    played open-side course has one there (s59-t77). `bystander` puts a piece, by kind and
    height, beside the pad's W side, which is no port: 4 played courses have their goal
    beside such a side, and no refused board has anything there."""
    from scripts.height_pieces import NE, NW, SE, SW, E, W, build, off, rot_for, starter_rot
    from scripts.height_pieces import Test as Layout
    from traxgen.route_search import basin_rotation
    from traxgen.track_graph import RAIL_MAX_DROP

    length = min(n for n, drop in RAIL_MAX_DROP.items() if drop >= up)
    tiles = [(TileKind.STARTER, (0, 0), starter_rot(E), up),
             (low, off(NW), rot_for(side, SE), low_up)]
    if third is not None:
        kind, third_side, third_up = third
        tiles.append((kind, off(SW), rot_for(third_side, NE), third_up))
    if bystander is not None:
        tiles.append((bystander[0], off(W), 0, bystander[1]))
    rails: tuple[tuple[object, ...], ...] = ()
    if way_out == "piece":
        goal = off(E, *(SE,) * length)
        tiles += [(TileKind.CURVE, off(E), rot_for(0, W), up),
                  (TileKind.GOAL_BASIN, goal, basin_rotation(SE), 0)]
        rails = ((off(E), False, goal, False, SE),)
    elif way_out == "rail":
        goal = off(*(E,) * length)
        tiles.append((TileKind.GOAL_BASIN, goal, basin_rotation(E), 0))
        rails = (((0, 0), False, goal, False, E),)
    elif way_out == "closed":
        tiles.append((TileKind.CURVE, off(E), rot_for(1, W), up))
    else:
        assert way_out == "none"
    return build(Layout("pad-above", tuple(tiles), rails=rails))[1]


# Each lower piece's sides that take a marble in, in its own frame.
OPEN_SIDES = {
    TileKind.CURVE: [0, 2, 3, 4],
    TileKind.CROSS: [1, 2, 4, 5],
    TileKind.THREEWAY: [1, 2, 3, 5],
    TileKind.SWITCH_LEFT: [0, 2, 4],
    TileKind.SWITCH_RIGHT: [0, 2, 4],
    TileKind.GOAL_BASIN: [0, 2, 4],
    TileKind.GOAL_RAIL: [2],
    TileKind.CANNON: [2],
}
# The six the app has played with an open side below a pad.
PLAYED_OPEN = [k for k in OPEN_SIDES if k not in (TileKind.GOAL_RAIL, TileKind.CANNON)]
# The 30 shapes played with the pad's marble leaving another way: the lower piece, its own
# side to the pad, the fall. Two tests below hold the table to the uploaded files.
PLAYED_SHAPES = sorted(PAD_STEP_OPEN_PLAYED, key=lambda s: (s[0].name, s[1], s[2]))
# The open sides no play has turned to a pad that has another way out. The one-rail search
# builds only the last, in 280 courses (s59-t70's pass).
UNPLAYED_SIDES = [
    (TileKind.CROSS, 2), (TileKind.THREEWAY, 2), (TileKind.THREEWAY, 5),
    (TileKind.SWITCH_LEFT, 2), (TileKind.SWITCH_RIGHT, 2), (TileKind.GOAL_BASIN, 2),
]


def shape_id(value: object) -> str:
    return value.name if isinstance(value, TileKind) else str(value)


def step_unmeasured(high: int, low: int) -> tuple[TrackStatus, str]:
    return (TrackStatus.UNMEASURED,
            f"pieces side by side at heights {high} and {low}: unmeasured")


@pytest.mark.parametrize("low", OPEN_SIDES, ids=lambda k: k.name)
def test_at_one_height_a_piece_beside_the_pad_joins_by_its_open_sides(low: TileKind) -> None:
    """The control for the step tests below: the step is what breaks the connection."""
    joined = [side for side in range(6)
              if check_course(pad_above(low, side, 0, way_out="none")).reason != NO_CONNECTION]
    assert joined == OPEN_SIDES[low]


def test_the_played_and_unplayed_open_sides_are_every_open_side_of_the_six_kinds() -> None:
    """Every played side was played at both falls, and the six unplayed are the rest."""
    played = {(low, side) for low, side, _ in PLAYED_SHAPES}
    assert set(PLAYED_SHAPES) == {(low, side, up) for low, side in played for up in (2, 5)}
    assert len(played) == 15 and not played & set(UNPLAYED_SIDES)
    assert played | set(UNPLAYED_SIDES) == {
        (low, side) for low in PLAYED_OPEN for side in OPEN_SIDES[low]}


@pytest.mark.parametrize(("low", "side", "up"), PLAYED_SHAPES, ids=shape_id)
def test_inside_the_played_shapes_an_open_side_below_the_pad_is_no_connection(
    low: TileKind, side: int, up: int
) -> None:
    """A made-up course in each of the 30 played shapes (s59-t64, s59-t69), in the pad form
    every one of those plays had: the lower piece on the plate, one of its played sides to
    the pad, the pad 2 or 5 above it, one piece at the pad's height taking its marble, the
    pad's last port empty. No marble steps down. The pad standing alone above the piece is
    `test_alone_below_the_pad_only_a_refused_board_s_shape_loads_no_marble` (s59-t77)."""
    course = pad_above(low, side, up, way_out="piece")
    (step,) = plan_unknowns.step_shapes(course)
    assert step.opens and step_key(step) == (low, side, up)
    assert pad_ports(course) == PLAYED_PAD_FORM
    played = check_course(course)
    assert played.status is TrackStatus.VALID, played


# What stands at a launch pad's three ports, sorted: the pad form (s59-t77).
PadForm = tuple[str, ...]
EMPTY, RAIL = "empty", "a rail"
# The one form all 30 plays of an open side below a pad had, from their uploaded bytes
# (`test_the_played_pad_form_is_the_30_uploaded_courses_own`).
PLAYED_PAD_FORM: PadForm = ("at its height, takes the marble", "empty", "lower, takes the marble")
ALONE_PAD_FORM: PadForm = ("empty", "empty", "lower, takes the marble")


def pad_ports(course: Course) -> PadForm:
    """The pad form of `course`, read from the course and each piece's own rule, not from
    the step rule: per port a rail, nothing, or the piece beside it by its height against
    the pad's and whether its side to the pad takes a marble in (and it is on its plate)."""
    from traxgen.plates import is_on_plate

    ((walk, pad),) = plan_unknowns.launched(course)
    here = (pad.world_pos.y, pad.world_pos.x)
    form = []
    for port in sorted(walk.rules[pad.kind](pad, None, walk.board).exits):
        cell = pad.world_pos.neighbor(port)
        piece = walk._beside(pad, (cell.y, cell.x))
        if (here, port) in walk.rails:
            form.append(RAIL)
        elif piece is None:
            form.append(EMPTY)
        else:
            rise = walk._height(piece) - walk._height(pad)
            takes = (is_on_plate(piece.layer_kind, piece.local_pos)
                     and walk.rules[piece.kind](piece, (port + 3) % 6, walk.board).accepts)
            form.append(("at its height" if rise == 0 else "higher" if rise > 0 else "lower")
                        + (", takes the marble" if takes else ", takes none"))
    return tuple(sorted(form))


def pad_bystanders(course: Course) -> list[tuple[TileKind, int]]:
    """Each piece beside a side of the launch pad that is no port: its kind, and its height
    against the pad's. Read from the course, as `pad_ports` is."""
    ((walk, pad),) = plan_unknowns.launched(course)
    ports = walk.rules[pad.kind](pad, None, walk.board).exits
    found = []
    for at in range(6):
        cell = pad.world_pos.neighbor(at)
        piece = walk._beside(pad, (cell.y, cell.x))
        if at not in ports and piece is not None:
            found.append((piece.kind, walk._height(piece) - walk._height(pad)))
    return found


# A piece at the pad's last port, by what it makes of the pad form: its kind, its own side
# to the pad, and its height as "low" (on the plate), "level" (the pad's) or "high".
CROWDS: dict[str, tuple[TileKind, int, str]] = {
    "a second lower piece, its side closed": (TileKind.GOAL_BASIN, 1, "low"),
    "a second lower piece, its open side a played one": (TileKind.CROSS, 4, "low"),
    "a second lower piece, its open side an unplayed one": (TileKind.CROSS, 2, "low"),
    "a wall at the pad's height": (TileKind.CURVE, 1, "level"),
    "a second way out at the pad's height": (TileKind.GOAL_BASIN, 0, "level"),
    "a higher piece, its side closed": (TileKind.CURVE, 1, "high"),
    "a higher piece, its side open": (TileKind.GOAL_BASIN, 0, "high"),
}


def crowd(name: str, up: int) -> tuple[TileKind, int, int]:
    kind, side, where = CROWDS[name]
    return kind, side, {"low": 0, "level": up, "high": up + 2}[where]


@SAMPLE_HERE
@SIDES_HERE
def test_the_played_pad_form_is_the_30_uploaded_courses_own() -> None:
    """PLAYED_PAD_FORM, from the bytes that were played (s59-t77): each of the 30 courses
    PAD_STEP_OPEN_PLAYED cites has the lower piece at one port of the pad, one piece at the
    pad's height taking the marble at another, the third port empty, and no rail at the pad.
    The piece at the pad's height was a CURVE, a THREEWAY or a SWITCH_LEFT; the rule does not
    ask its kind."""
    cited = set(PAD_STEP_OPEN_PLAYED.values())
    forms = {row["code"]: pad_ports(course)
             for row, course in [*uploaded(STEP_SAMPLE), *uploaded(STEP_SIDES)]
             if row["code"] in cited}
    assert set(forms) == cited and len(forms) == 30
    assert set(forms.values()) == {PLAYED_PAD_FORM}, {
        code: form for code, form in forms.items() if form != PLAYED_PAD_FORM}


@SAMPLE_HERE
@SIDES_HERE
def test_in_4_of_the_30_played_courses_the_goal_stands_beside_a_side_that_is_no_port() -> None:
    """The pad's three sides that are no port, from the bytes that were played (s59-t77):
    nothing in 26 courses, the route's goal on the plate in 4. So a piece there is inside
    the played form, and the rule does not look at those sides for a played shape."""
    cited = set(PAD_STEP_OPEN_PLAYED.values())
    beside = {row["code"]: pad_bystanders(course)
              for row, course in [*uploaded(STEP_SAMPLE), *uploaded(STEP_SIDES)]
              if row["code"] in cited}
    assert len(beside) == 30
    assert {code: found for code, found in beside.items() if found} == {
        "S86A6Y4UXN": [(TileKind.GOAL_RAIL, -2)], "OH8GFZERAZ": [(TileKind.GOAL_RAIL, -5)],
        "C6ZTR4SMOP": [(TileKind.GOAL_RAIL, -5)], "A824MX7G6P": [(TileKind.GOAL_BASIN, -2)],
    }


@pytest.mark.parametrize("goal", [TileKind.GOAL_RAIL, TileKind.GOAL_BASIN], ids=lambda k: k.name)
@pytest.mark.parametrize(("low", "side", "up"), PLAYED_SHAPES, ids=shape_id)
def test_a_goal_on_the_plate_beside_a_side_that_is_no_port_leaves_the_played_form(
    low: TileKind, side: int, up: int, goal: TileKind
) -> None:
    """As in the 4 played courses with their goal there: the step still reads no connection."""
    course = pad_above(low, side, up, way_out="piece", bystander=(goal, 0))
    assert pad_ports(course) == PLAYED_PAD_FORM and pad_bystanders(course) == [(goal, -up)]
    verdict = check_course(course)
    assert verdict.status is TrackStatus.VALID, verdict


@pytest.mark.parametrize(("low", "side", "up"), PLAYED_SHAPES, ids=shape_id)
def test_a_played_shape_is_no_connection_exactly_in_the_played_pad_form(
    low: TileKind, side: int, up: int
) -> None:
    """The guard held to the evidence (s59-t77): over every piece this file can put at the
    pad's other two ports, the step is read as no connection where the pad form is the one
    the 30 plays had, and nowhere else. Alone, it is read so only for a refused board's
    shape. Any other form is an unmeasured step: no play held it."""
    for way_out in ("piece", "closed", "none"):
        for name in (None, *CROWDS):
            third = None if name is None else crowd(name, up)
            course = pad_above(low, side, up, way_out=way_out, third=third)
            form, verdict = pad_ports(course), check_course(course)
            got = (verdict.status, verdict.reason)
            if form == PLAYED_PAD_FORM:
                assert verdict.status is TrackStatus.VALID, (way_out, name, verdict)
            elif form == ALONE_PAD_FORM and (low, side, up) in PAD_STEP_OPEN_REFUSED:
                assert got == (TrackStatus.INVALID, NO_CONNECTION), (way_out, name, verdict)
            else:
                assert got == step_unmeasured(up, 0), (way_out, name, form, verdict)


@pytest.mark.parametrize("name", CROWDS)
@pytest.mark.parametrize(("low", "side", "up"), PLAYED_SHAPES, ids=shape_id)
def test_a_played_shape_with_a_third_piece_at_the_pad_is_an_unmeasured_step(
    low: TileKind, side: int, up: int, name: str
) -> None:
    """The edges by the pad form (s59-t77), one a test: with the pad's marble leaving into a
    piece at its height as played, a piece at the pad's last port makes a form no play held.
    A second lower piece, closed or open; a wall at the pad's height; a second way out; a
    higher piece. A rule that reads the played table whatever else stands at the pad reads
    these VALID, and fails here."""
    course = pad_above(low, side, up, way_out="piece", third=crowd(name, up))
    assert pad_ports(course) != PLAYED_PAD_FORM
    verdict = check_course(course)
    assert (verdict.status, verdict.reason) == step_unmeasured(up, 0), verdict


def addressed_from_another_plate(course: Course, kind: TileKind) -> Course:
    """`course` with its one `kind` tile addressed from another baseplate: the same world
    cell, at a local cell off that plate's footprint, where the checker joins nothing."""
    from traxgen.plates import is_on_plate

    layers = list(course.layer_construction_data)
    ((home, cell),) = [(i, c) for i, layer in enumerate(layers)
                       for c in layer.cell_construction_datas
                       if c.tree_node_data.construction_data.kind is kind]
    world = layers[home].world_hex_position + cell.local_hex_position
    away = next(i for i, layer in enumerate(layers)
                if i != home and layer.layer_kind in BASEPLATE_LAYER_KINDS
                and not is_on_plate(layer.layer_kind, world - layer.world_hex_position))
    layers[home] = dataclasses.replace(layers[home], cell_construction_datas=tuple(
        c for c in layers[home].cell_construction_datas if c is not cell))
    layers[away] = dataclasses.replace(layers[away], cell_construction_datas=(
        *layers[away].cell_construction_datas,
        dataclasses.replace(cell, local_hex_position=world - layers[away].world_hex_position)))
    return dataclasses.replace(course, layer_construction_data=tuple(layers))


@pytest.mark.parametrize("up", [2, 5])
def test_a_piece_at_the_pad_s_height_off_its_plate_does_not_make_the_played_form(
    up: int,
) -> None:
    """In all 30 plays the piece at the pad's height took the pad's marble (s59-t77). One off
    its plate's footprint takes none, so the pad stands in a form no play held: unmeasured.
    A rule that asks only for a piece at the pad's height whose side is open reads the step
    as played, and then no marble loads."""
    way = crowd("a second way out at the pad's height", up)
    course = pad_above(TileKind.CURVE, 2, up, way_out="none", third=way)
    assert pad_ports(course) == PLAYED_PAD_FORM
    assert check_course(course).status is TrackStatus.VALID
    moved = addressed_from_another_plate(course, TileKind.GOAL_BASIN)
    assert pad_ports(moved) == ("at its height, takes none", "empty", "lower, takes the marble")
    verdict = check_course(moved)
    assert (verdict.status, verdict.reason) == step_unmeasured(up, 0), verdict


@pytest.mark.parametrize(("low", "side", "up"), PLAYED_SHAPES, ids=shape_id)
def test_alone_below_the_pad_only_a_refused_board_s_shape_loads_no_marble(
    low: TileKind, side: int, up: int
) -> None:
    """The lower piece the pad's only neighbour (s59-t77). The app refused 9 such boards,
    which hold 7 of the 30 played shapes: there no marble loads. The other 23 were never
    played so, and read unmeasured."""
    alone = check_course(pad_above(low, side, up, way_out="none"))
    if (low, side, up) in PAD_STEP_OPEN_REFUSED:
        assert (alone.status, alone.reason) == (TrackStatus.INVALID, NO_CONNECTION), alone
    else:
        assert (alone.status, alone.reason) == step_unmeasured(up, 0), alone


def test_seven_of_the_played_shapes_are_also_a_refused_board_s() -> None:
    assert len(set(PAD_STEP_OPEN_PLAYED) & set(PAD_STEP_OPEN_REFUSED)) == 7
    assert len(set(PAD_STEP_OPEN_PLAYED) - set(PAD_STEP_OPEN_REFUSED)) == 23


@pytest.mark.parametrize("name", [n for n in CROWDS if "way out" not in n])
@pytest.mark.parametrize(
    ("low", "side", "up"), sorted(PAD_STEP_OPEN_REFUSED, key=lambda s: (s[0].name, s[1], s[2])),
    ids=shape_id)
def test_a_refused_board_s_shape_is_read_only_where_the_pad_stands_alone(
    low: TileKind, side: int, up: int, name: str
) -> None:
    """The refused table's edge (s59-t77): on the 9 refused boards nothing else stood at the
    pad's ports. With any piece at another port and still no way out for the marble (a lower
    piece, a higher one, a wall at the pad's height) the step is unmeasured. A rule that
    asks only whether a piece stands at the pad's height reads a lower or a higher neighbour
    as the refused board, and fails here."""
    verdict = check_course(pad_above(low, side, up, way_out="none", third=crowd(name, up)))
    assert (verdict.status, verdict.reason) == step_unmeasured(up, 0), verdict


REFUSED_SHAPES = sorted(PAD_STEP_OPEN_REFUSED, key=lambda s: (s[0].name, s[1], s[2]))


@pytest.mark.parametrize(("low", "side", "up"), REFUSED_SHAPES, ids=shape_id)
def test_a_refused_board_s_shape_with_a_piece_beside_a_side_that_is_no_port_is_unmeasured(
    low: TileKind, side: int, up: int
) -> None:
    """All 9 refused boards had nothing else beside the pad, at any of its six sides (their
    bytes, `test_the_refused_open_shapes_are_the_9_refused_boards_own`). With a piece beside
    a side that is no port, and nothing at the pad's other ports, no play says whether the
    app refuses the layout: unmeasured, not "no marble loads" (s59-t77). A rule that looks
    only at the pad's three ports reads the refused board here."""
    for bystander in ((TileKind.CURVE, up), (TileKind.CURVE, 0), (TileKind.GOAL_RAIL, 0)):
        course = pad_above(low, side, up, way_out="none", bystander=bystander)
        assert pad_ports(course) == ALONE_PAD_FORM and len(pad_bystanders(course)) == 1
        verdict = check_course(course)
        assert (verdict.status, verdict.reason) == step_unmeasured(up, 0), (bystander, verdict)


FRAMES = STEP_SAMPLE.parent / "finish_frames"
FRAMES_HERE = pytest.mark.skipif(
    not FRAMES.exists(), reason="the saved runs are not on this machine")


@FRAMES_HERE
def test_the_saved_runs_show_a_white_button_for_the_30_played_and_a_pale_one_for_the_9() -> None:
    """What the app did, from each saved run's own record (s59-t77): every run of a course
    in PAD_STEP_OPEN_PLAYED has a white play button, two runs or more a course, and every
    run of a board in PAD_STEP_OPEN_REFUSED a pale one. The trails of those runs are read by
    `plan_unknowns --played` and `probe_step_sides --judge`, not here: too slow for a test."""
    from traxgen.android import placement_of

    def buttons(code: str) -> list[str | None]:
        return [placement_of(json.loads((run / "frames.json").read_text()))
                for run in plan_unknowns.runs_of(FRAMES / code)]

    played = {code: buttons(code) for code in PAD_STEP_OPEN_PLAYED.values()}
    assert all(len(runs) >= 2 and set(runs) == {"active"} for runs in played.values()), played
    assert sum(len(runs) for runs in played.values()) >= 60
    refused = {code: buttons(code) for code in PAD_STEP_OPEN_REFUSED.values()}
    assert all(runs and set(runs) == {plan_unknowns.PALE} for runs in refused.values()), refused


@pytest.mark.parametrize(("up", "low_up"), [(0, 2), (2, 4), (2, 5), (5, 7)])
@pytest.mark.parametrize("low", OPEN_SIDES, ids=lambda k: k.name)
def test_a_pad_below_its_neighbour_is_an_unmeasured_step_closed_side_or_open(
    low: TileKind, up: int, low_up: int
) -> None:
    """The step rule is for a pad above its neighbour only (s59-t77): every played step had
    the pad the higher. A piece standing above the pad's port is unmeasured, whichever side
    it turns to the pad, with another way out for the pad's marble or none. A rule that reads
    a pad below its neighbour like a pad above it reads a closed side here as no connection."""
    for side in range(6):
        for way_out in ("piece", "none"):
            verdict = check_course(pad_above(low, side, up, way_out=way_out, low_up=low_up))
            assert (verdict.status, verdict.reason) == step_unmeasured(up, low_up), (
                side, way_out, verdict)


@pytest.mark.parametrize("up", [2, 5])
@pytest.mark.parametrize(("low", "side"), UNPLAYED_SIDES, ids=shape_id)
def test_an_open_side_no_play_turned_to_the_pad_is_an_unmeasured_step(
    low: TileKind, side: int, up: int
) -> None:
    """The edge by the lower piece's side (s59-t70): the kind and the fall are played ones,
    the side facing the pad is not. A rule that counts the kind and the fall and not the
    side reads these VALID, and fails here."""
    course = pad_above(low, side, up, way_out="piece")
    (step,) = plan_unknowns.step_shapes(course)
    assert step.opens and step_key(step) == (low, side, up)
    verdict = check_course(course)
    assert (verdict.status, verdict.reason) == step_unmeasured(up, 0), verdict


@pytest.mark.parametrize("up", [2, 5])
def test_a_goal_basin_s_side_2_below_the_pad_reads_as_its_two_boards_and_no_wider(
    up: int,
) -> None:
    """A GOAL_BASIN's side 2 was played only with nothing else at the pad's ports, and the
    app refused both boards (`UZZS7P4JUP`, `G8N55XYU7J`): no marble loads. With a piece at
    another port it is an unmeasured step, whether that piece takes the pad's marble or not.
    The other unplayed sides were on no refused board, so alone they are unmeasured too."""
    alone = check_course(pad_above(TileKind.GOAL_BASIN, 2, up, way_out="none"))
    assert (alone.status, alone.reason) == (TrackStatus.INVALID, NO_CONNECTION), alone
    for way_out in ("piece", "closed"):
        verdict = check_course(pad_above(TileKind.GOAL_BASIN, 2, up, way_out=way_out))
        assert (verdict.status, verdict.reason) == step_unmeasured(up, 0), (way_out, verdict)
    for low, side in UNPLAYED_SIDES:
        if low is not TileKind.GOAL_BASIN:
            verdict = check_course(pad_above(low, side, up, way_out="none"))
            assert (verdict.status, verdict.reason) == step_unmeasured(up, 0), (low, side)


@pytest.mark.parametrize(
    ("low", "side", "up"),
    [*PLAYED_SHAPES, *((low, side, up) for low, side in UNPLAYED_SIDES for up in (2, 5))],
    ids=shape_id)
def test_turning_the_course_on_the_board_keeps_its_shape_and_its_verdict(
    low: TileKind, side: int, up: int
) -> None:
    """The side is the lower piece's own face, its rotation taken off. A side counted in
    board directions changes as the course turns, and a played shape would read unplayed
    at another angle. The rule's arithmetic and `plan_unknowns.step_shapes`' agree at all six."""
    from scripts.probe_twins import moves, turn_course

    course = pad_above(low, side, up, way_out="piece")
    built = check_course(course)
    expected = TrackStatus.VALID if (low, side, up) in PAD_STEP_OPEN_PLAYED else (
        TrackStatus.UNMEASURED)
    assert built.status is expected
    angles = {turn.steps: turn for turn in moves(course)}
    assert sorted(angles) == [0, 1, 2, 3, 4, 5]
    for turn in angles.values():
        twin = turn_course(course, turn)
        (step,) = plan_unknowns.step_shapes(twin)
        assert step.opens and step_key(step) == (low, side, up), turn
        verdict = check_course(twin)
        assert (verdict.status, verdict.reason) == (built.status, built.reason), turn


@pytest.mark.parametrize("up", [1, 3, 4, 6, 7, 8])
@pytest.mark.parametrize("low", PLAYED_OPEN, ids=lambda k: k.name)
def test_an_open_side_at_a_fall_no_play_held_is_an_unmeasured_step(
    low: TileKind, up: int
) -> None:
    """The edge by the fall (s59-t67): open sides were played 2 and 5 below the pad only.
    A step read as a join at the other falls would give VALID into a basin's open side."""
    for side in OPEN_SIDES[low]:
        for way_out in ("piece", "none"):
            verdict = check_course(pad_above(low, side, up, way_out=way_out))
            assert (verdict.status, verdict.reason) == step_unmeasured(up, 0), (
                side, way_out, verdict)


@pytest.mark.parametrize(
    ("up", "low_up"), [(4, 2), (7, 2), (7, 5), (5, 3), (5, 2), (2, 1), (3, 1), (6, 1)])
@pytest.mark.parametrize("low", PLAYED_OPEN, ids=lambda k: k.name)
def test_an_open_side_of_a_piece_on_stackers_is_an_unmeasured_step(
    low: TileKind, up: int, low_up: int
) -> None:
    """The edge by the lower piece's height: every played lower piece stood on the plate.
    Six of these falls are played ones, 2 and 5, and three of the pads stand 2 or 5 up, so
    neither the fall nor the pad's height alone decides. The last two are the edge's own
    step: a piece 1 up at a played fall, which a guard that lets 1 up through reads valid."""
    for side in OPEN_SIDES[low]:
        verdict = check_course(pad_above(low, side, up, way_out="piece", low_up=low_up))
        assert (verdict.status, verdict.reason) == step_unmeasured(up, low_up), (side, verdict)


@pytest.mark.parametrize("up", [2, 5])
@pytest.mark.parametrize("low", PLAYED_OPEN, ids=lambda k: k.name)
def test_an_open_side_below_a_pad_whose_marble_leaves_by_a_rail_is_an_unmeasured_step(
    low: TileKind, up: int
) -> None:
    """The edge by the pad's way out: in all 12 played open-side courses the pad's marble
    left into a piece at its height, never by a rail from the pad."""
    for side in OPEN_SIDES[low]:
        verdict = check_course(pad_above(low, side, up, way_out="rail"))
        assert (verdict.status, verdict.reason) == step_unmeasured(up, 0), (side, verdict)


@pytest.mark.parametrize("up", [2, 5])
@pytest.mark.parametrize("low", [TileKind.GOAL_RAIL, TileKind.CANNON], ids=lambda k: k.name)
def test_an_open_side_of_a_piece_no_play_put_below_a_pad_is_an_unmeasured_step(
    low: TileKind, up: int
) -> None:
    """The edge by the lower piece's kind: six kinds were played with an open side below a
    pad. A GOAL_RAIL's way in and a CANNON's were not."""
    (side,) = OPEN_SIDES[low]
    for way_out in ("piece", "none"):
        verdict = check_course(pad_above(low, side, up, way_out=way_out))
        assert (verdict.status, verdict.reason) == step_unmeasured(up, 0), (way_out, verdict)


@pytest.mark.parametrize("way_out", ["piece", "rail"])
@pytest.mark.parametrize("low", OPEN_SIDES, ids=lambda k: k.name)
def test_a_closed_side_below_the_pad_is_no_connection_at_every_fall_and_height(
    low: TileKind, way_out: str
) -> None:
    """Closed sides read as s59-t38's rule left them on main, played or not: the falls 1
    to 8, and a lower piece on stackers. A rule that answers only for a piece on the plate,
    or only at the falls 2, 4, 5 and 7, fails here."""
    closed = [side for side in range(6) if side not in OPEN_SIDES[low]]
    for up, low_up in [(1, 0), (2, 0), (3, 0), (4, 0), (5, 0), (6, 0), (7, 0), (8, 0),
                       (4, 2), (7, 5)]:
        for side in closed:
            verdict = check_course(pad_above(low, side, up, way_out=way_out, low_up=low_up))
            assert verdict.status is TrackStatus.VALID, (up, low_up, side, verdict)


def test_the_refused_open_shapes_are_the_9_refused_boards_own() -> None:
    """PAD_STEP_OPEN_REFUSED, from the boards' own bytes: each refused board holds one open
    side on the plate, below a pad with no other piece beside it, at a port or at any other
    of its six sides, and the table names its code. Two of the nine shapes are outside the
    30 played with another way out."""
    held = {}
    for case in ALL_STEP_CASES:
        if case.reads is not TrackStatus.INVALID:
            continue
        course = case.make()
        (step,) = plan_unknowns.step_shapes(course)
        assert step.opens and (step.low_up, step.way_out) == (0, plan_unknowns.NO_WAY_OUT)
        ((walk, pad),) = plan_unknowns.launched(course)
        assert sum(walk._across(pad, at)[2] is not None for at in range(6)) == 1, case.code
        assert pad_bystanders(course) == [], case.code
        held[step_key(step)] = case.code
    assert held == dict(PAD_STEP_OPEN_REFUSED) and len(held) == 9
    assert set(held) - set(PAD_STEP_OPEN_PLAYED) == {
        (TileKind.GOAL_BASIN, 2, 2), (TileKind.GOAL_BASIN, 2, 5)}


@SAMPLE_HERE
@SIDES_HERE
def test_the_played_open_shapes_are_the_uploaded_courses_own() -> None:
    """PAD_STEP_OPEN_PLAYED, from the played records: every open side below a pad in the
    step sample's 36 uploaded courses and the 18 side boards, by the lower piece, its own
    side and the fall, with the code that held it. One course a shape; each lower piece on
    the plate; each pad's marble leaving into a piece at its height, no rail at the pad."""
    held: dict[tuple[TileKind, int, int], str] = {}
    for row, course in [*uploaded(STEP_SAMPLE), *uploaded(STEP_SIDES)]:
        for step in plan_unknowns.step_shapes(course):
            if step.opens:
                assert (step.low_up, step.way_out) == (0, "a piece at its height"), row["code"]
                assert step_key(step) not in held, row["code"]
                held[step_key(step)] = row["code"]
    assert held == dict(PAD_STEP_OPEN_PLAYED) and len(held) == 30


@SAMPLE_HERE
@SIDES_HERE
def test_the_open_shapes_the_rule_reads_are_exactly_the_played_ones() -> None:
    """The envelope comes from the played records: the 76 pad steps, the sample's and the
    side boards' from their uploaded files. Every (kind, side, fall) the rule reads for an
    open side below a pad with another way out was played so; the 9 without one are the
    refused boards."""
    shapes = [shape for _, _, course in plan_unknowns.played_step_courses()
              for shape in plan_unknowns.step_shapes(course)]
    assert len(shapes) == 76
    routed = [s for s in shapes if s.opens and s.way_out != plan_unknowns.NO_WAY_OUT]
    assert len(routed) == 30
    assert {step_key(s) for s in routed} == set(PAD_STEP_OPEN_PLAYED)
    assert {(s.low_up, s.way_out) for s in routed} == {(0, "a piece at its height")}
    alone = [s for s in shapes if s.opens and s.way_out == plan_unknowns.NO_WAY_OUT]
    assert {step_key(s) for s in alone} == set(PAD_STEP_OPEN_REFUSED) and len(alone) == 9
    spans = plan_unknowns.played_envelope(shapes)
    assert {name: spans["closed side"][name] for name in ("kinds", "heights", "falls",
                                                           "ways out")} == {
        "kinds": ["CANNON", "CROSS", "CURVE", "GOAL_BASIN", "GOAL_RAIL", "SWITCH_LEFT",
                  "SWITCH_RIGHT", "THREEWAY"],
        "heights": [0], "falls": [2, 4, 5, 7],
        "ways out": ["a piece at its height", "a rail"],
    }
    assert spans["open side, the pad has another way out"]["sides"] == [
        f"{low.name} {side} at 2/5" for low, side in sorted(
            {(low, side) for low, side, _ in PAD_STEP_OPEN_PLAYED},
            key=lambda pair: (pair[0].name, pair[1]))]


def test_a_closed_side_below_the_pad_is_no_connection_as_at_one_height() -> None:
    """With nothing else beside the pad, no marble loads, as at one height."""
    from scripts.height_pieces import E, build, off, starter_rot
    from scripts.height_pieces import Test as Layout

    for up in (0, 2, 5):
        away = build(Layout("away", ((TileKind.STARTER, (0, 0), starter_rot(E), up),
                                     (TileKind.GOAL_BASIN, off(E), 0, 0))))[1]
        verdict = check_course(away)
        assert verdict.status is TrackStatus.INVALID, (up, verdict)
        assert "no marble loads" in verdict.reason, (up, verdict)


def test_any_other_step_between_heights_is_still_unmeasured() -> None:
    """Only a launch pad above its neighbour is measured: a pad below one, and any other
    piece above one, read UNMEASURED where a route crosses there."""
    from scripts.height_pieces import NE, NW, E, W, build, off, rot_for, starter_rot
    from scripts.height_pieces import Test as Layout
    from traxgen.route_search import basin_rotation

    below = build(Layout("pad-below", (
        (TileKind.STARTER, (0, 0), starter_rot(E), 0),
        (TileKind.GOAL_BASIN, off(E), basin_rotation(E), 2),
    )))[1]
    verdict = check_course(below)
    assert verdict.status is TrackStatus.UNMEASURED, verdict
    assert verdict.reason == "pieces side by side at heights 0 and 2: unmeasured"

    # Port E: a CURVE at the pad's height, then a step down from the CURVE into a basin.
    # Port NW: a basin below the pad, its open side to it, which no longer decides the
    # course (s59-t38 refused it there, before any route).
    curve_above = build(Layout("curve-above", (
        (TileKind.STARTER, (0, 0), starter_rot(E), 2),
        (TileKind.CURVE, off(E), rot_for(2, W), 2),
        (TileKind.GOAL_BASIN, off(E, NE), basin_rotation(NE), 0),
        (TileKind.GOAL_BASIN, off(NW), basin_rotation(NW), 0),
    )))[1]
    verdict = check_course(curve_above)
    assert verdict.status is TrackStatus.UNMEASURED, verdict
    assert verdict.reason == "pieces side by side at heights 2 and 0: unmeasured"


@pytest.mark.parametrize("side", [5, 3])
def test_a_pad_6_above_a_catch_still_steps_into_it(side: int) -> None:
    """The CATCH step (s55-t26, any piece CATCH_STEP_GAP above) is not the pad rule: a
    CATCH's sides 5 and 3 take a marble in, and here they join, as before s59-t38."""
    from scripts.height_pieces import E, W, build, off, rot_for, starter_rot
    from scripts.height_pieces import Test as Layout
    from traxgen.route_search import basin_rotation

    crot = rot_for(side, W)
    out = (2 + crot) % 6
    goal = HexVector(*off(E)).neighbor(out)
    course = build(Layout("pad-catch", (
        (TileKind.STARTER, (0, 0), starter_rot(E), 6),
        (TileKind.CATCH, off(E), crot, 0),
        (TileKind.GOAL_BASIN, (goal.y, goal.x), basin_rotation(out), 0),
    )))[1]
    assert check_course(course).status is TrackStatus.VALID
