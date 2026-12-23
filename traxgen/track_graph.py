"""A course as a graph of doorways: valid when every route from the starter ends in a goal.

Path: traxgen/track_graph.py

The design is s44-t1's (`allostatik/knowledge/task_reports/`). A node is the
marble crossing one doorway *into* one cell: the cell entered, the side it came
in by, and a height step. Arrows run inside a piece (enter by this side, leave
by that one) and between neighbouring pieces (one's way out is the other's way
in, on the opposite side). Checking every route is LeetCode 1059, *All Paths
From Source Lead to Destination*: a reachable way out with nothing behind it is
a dead end, and reaching a doorway already on the current route is a loop -- unless
the circle passes a switch, whose lever has flipped since (D104: UNMEASURED).

**This is a model, in `graph.py`'s sense, not a claim.** It answers for courses
no render has played. What the app actually did is `graph.MEASURED_FINISHES`;
this module is checked against it, and the generator and the unattended loop
use it to propose. Its answer is three-valued for the same reason
`ConnectionStatus` is: a piece with no measured rule makes the answer
UNMEASURED, never a guess.

First build: STARTER and GOAL_RAIL, flat on baseplates, no rails; CURVE since
s46, CROSS since s47, SWITCH_LEFT and SWITCH_RIGHT since s48, for one marble
per switch; GOAL_BASIN since s52; THREEWAY since s55.

Since s55-t12, tiles may stand on stackers and STRAIGHT rails join them
(s55-t10, t11). A rail carries the marble from one piece's side to the far
piece's side when it runs down or flat within its length's limit; past the
limit the app does not draw it, so it is no connection; rising, the marble
does not finish. Pieces side by side join only at the same height; side by
side at different heights reads UNMEASURED, except a CATCH stepped into (s55-t26)
and, since s59-t38, a launch pad above the piece beside its port: no connection, for
a closed side, and for an open one in the shapes the app has played, in the pad form it
played them in (s59-t64, s59-t67, s59-t70, s59-t77; PAD_STEP_OPEN_PLAYED). Anything else
in a course --
another piece, a stacked cell, a pillar, a wall, a raised layer, another rail
kind, a rail end on a pillar or above a piece's ground port -- reads UNMEASURED.

Since s58-t16, a baseplate at layer_height -0.2, as the app saves it, is the
ground. Since a render of a CURVE on a pillar's top cell finished (Colby's call
6, s59), only a drop piece there is refused (PILLAR_TOPS_TAKE_NON_DROP_PIECES).
"""

from __future__ import annotations

from collections.abc import Callable, Mapping
from dataclasses import dataclass, replace
from enum import Enum
from types import MappingProxyType

from traxgen.domain import Course
from traxgen.graph import STARTER_INTRINSIC_PORTS, PlacedTile, course_plate_positions, placed_tiles
from traxgen.heights import tile_heights
from traxgen.hex import HexVector
from traxgen.plates import BASEPLATE_LAYER_KINDS, half_hole_cells, is_on_plate
from traxgen.types import LayerKind, RailKind, TileKind

# The plate that completes a half-hole sits at this offset from the half-hole's
# own plate (D066; `plates.is_buildable_on_plate`).
HALF_HOLE_COMPLETER_OFFSET: tuple[int, int] = (5, 0)

# A STRAIGHT rail's most drop, in small stackers, by its length (the hex distance
# between its end cells). Measured on rail boards (s55-t11): every drop from 0
# to these carried the marble, in every direction, and the two past them were
# not drawn by the app. They are docs/refs/rail-specs.md's figures.
RAIL_MAX_DROP: Mapping[int, int] = MappingProxyType({2: 5, 3: 7, 4: 8})
# Where a rail meets a ground-port piece, above the piece's base: every STARTER,
# CURVE and GOAL_BASIN rail end in the corpus, and every rail measured (s55-t10).
RAIL_PORT_Y = 0.27
RISES = "the rail rises"
# Pieces a rail has carried a marble into or out of (s55-t10, t11, t15).
RAIL_PIECES = frozenset({
    TileKind.STARTER, TileKind.CURVE, TileKind.CROSS, TileKind.SWITCH_LEFT,
    TileKind.SWITCH_RIGHT, TileKind.GOAL_BASIN,
    # Rails into them, falling onto a level (s55-t28).
    TileKind.DROP, TileKind.SPIRAL, TileKind.THREE_ENTRANCE_FUNNEL,
    # A rail out of its side 5 (s55-t26); a rail into one is UNMEASURED (`_across`).
    TileKind.CANNON,
    # Rails into its sides 1, 2, 3 and 5 and out of 5 and 2, each falling 2 over 2
    # cells, all finished (s58-t29: boards `RODC9VKI8M` and `VNDQ7FUKNG`).
    TileKind.THREEWAY,
})
# Pieces the app does not draw a rail to: no connection (s55-t15, into_goal_rail;
# and no corpus rail ends at one, 0 of 19,836).
RAIL_REFUSED = frozenset({TileKind.GOAL_RAIL})
UNDRAWN = "the app draws no rail to"

# Pieces on a transparent level that drop the marble into a CATCH below them in
# the same cell, by the piece sides they take it in by (s55-t26, t28: by burst
# and frames, the trail reader cannot follow them): DROP by 2, SPIRAL by 2 and
# 5, the funnel by 0, 2 and 4. Each was played on a level at layer_height 2.16
# over a CATCH on the baseplate, which `heights` reads as LEVEL_DROP_GAP (6 for
# the level plus its LEVEL_RAISE, s55-t61). The search builds every level there.
DROP_ENTRANCES: Mapping[TileKind, frozenset[int]] = MappingProxyType({
    TileKind.DROP: frozenset({2}),
    TileKind.SPIRAL: frozenset({2, 5}),
    TileKind.THREE_ENTRANCE_FUNNEL: frozenset({0, 2, 4}),
})
LEVEL_DROP_GAP = 7
# The gaps each drop piece has been played at above its CATCH. A SPIRAL 6 above
# also finished, by trail, at two level heights: the CATCH 1 up under a level at
# 2.16 (`8O8UQ8QA4R`) and 2 up under one at 2.52 (`984PBD5KZV`) (s58-t29).
LEVEL_DROP_GAPS: Mapping[TileKind, frozenset[int]] = MappingProxyType({
    TileKind.DROP: frozenset({LEVEL_DROP_GAP}),
    TileKind.SPIRAL: frozenset({6, LEVEL_DROP_GAP}),
    TileKind.THREE_ENTRANCE_FUNNEL: frozenset({LEVEL_DROP_GAP}),
})
# A CATCH entered by its side 5 or 3 from a piece this much higher beside it, both
# on the baseplates (s55-t26, a raised curve; s55-t57's perpetual loop).
CATCH_STEP_GAP = 6
# The old name, from when the two gaps read the same (before s55-t61):
# scripts/perpetual_probe.py uses it for the side step. Retire it when that
# script next changes.
DROP_GAP = CATCH_STEP_GAP
# A side that is not a side: the marble leaving a drop piece downward, and
# entering the CATCH below from above.
DOWN = 6
# The CATCH lets a marble out by its side 2 (corpus: 486 of 486 rail ends;
# s55-t26). It takes one in from above, or from a piece CATCH_STEP_GAP higher beside
# it by its side 5 or 3 (s55-t26, one run each).
CATCH_EXIT = 2
CATCH_SIDE_ENTRANCES = frozenset({5, 3})
# A launch pad above the piece beside one of its ports, joined by no rail, loads no marble
# there (`_Walk._pad_step`). Closed sides: 13 step boards in scripts/plan_unknowns.py
# (s59-t38, played 2026-12-18) and 24 search courses (2026-12-20); the app played all 37 by
# the pad's other route, and 35 trails were read into a goal. Open sides: 12 search courses
# played 2026-12-20 (screenshots/step_sample), 11 trails read into a goal, each last frame
# with one trail, by the pad's other route, and none into the lower piece (s59-t64); a
# CURVE below a pad 2 up is `FEUOKUC8CP`, a GOAL_BASIN `K4J6Q3VABF`. s59-t38 read an open
# side as a layout the app refuses, from 9 boards whose pad had nothing else beside it
# (`UZZS7P4JUP`, `UNFJB7TCKU`): those are pads with no connection, which load no marble at
# any height. The CATCH step above stays a join.
#
# An open side is read so only in the shapes the app has played (s59-t67, s59-t70;
# `plan_unknowns --shapes` prints every played step). A shape is the lower piece's kind,
# which of its own sides faces the pad (its rotation taken off: the same face however the
# piece is turned) and the pad's fall onto it. The piece stands on the plate and no rail
# leaves the pad. Outside the two tables below an open side below a pad is an unmeasured
# step, as before any step rule. Closed sides read as s59-t38 left them.
#
# A table answers only for the pad form its plays had (s59-t77, from the uploaded bytes).
# All 30 played courses: besides the lower piece, the pad's ports hold one piece, at the
# pad's height, that takes its marble in, and the third port is empty. In 4 of them the
# route's goal stands beside a side of the pad that is no port, so those sides are not part
# of that form. All 9 refused boards: nothing else stands beside the pad, at a port or at
# any other side. A second lower piece, a wall or a second way out at the pad's height, or a
# higher piece, is a form no play held: an unmeasured step.
PadStepShape = tuple[TileKind, int, int]
# The 30 shapes played with the pad's marble leaving into a piece at its height, each with
# the code that held it. Each course was played twice: 60 runs, each a white play button and
# one trail, 59 read into the goal. `PNDV98O5I7`'s first was read outside it; its pad hides
# part of the trail (s59-t64).
PAD_STEP_OPEN_PLAYED: Mapping[PadStepShape, str] = MappingProxyType({
    # 12 search courses (screenshots/step_sample; played 2026-12-20 and again 12-21).
    (TileKind.CURVE, 2, 2): "FEUOKUC8CP", (TileKind.CURVE, 2, 5): "PNDV98O5I7",
    (TileKind.CROSS, 4, 2): "DFSLMAX4OK", (TileKind.CROSS, 4, 5): "CAWDCMAF2D",
    (TileKind.THREEWAY, 1, 2): "BQ3UQ3ZHB8", (TileKind.THREEWAY, 3, 5): "EOBV5LC9L8",
    (TileKind.SWITCH_LEFT, 4, 2): "RHU398QGP8", (TileKind.SWITCH_LEFT, 0, 5): "MOIAY6E52D",
    (TileKind.SWITCH_RIGHT, 4, 2): "PBNA56GS3H", (TileKind.SWITCH_RIGHT, 0, 5): "E2EM8FJWG4",
    (TileKind.GOAL_BASIN, 0, 2): "K4J6Q3VABF", (TileKind.GOAL_BASIN, 4, 5): "K9ELPIWNHR",
    # 18 side boards (screenshots/step_sides, s59-t69; each played twice 2026-12-21, night
    # record screenshots/night/20261221-030840).
    (TileKind.CURVE, 0, 2): "9ELMUNEAA5", (TileKind.CURVE, 0, 5): "EUEKX5L7ON",
    (TileKind.CURVE, 3, 2): "JCD62ILTZD", (TileKind.CURVE, 3, 5): "9SZ588HU3I",
    (TileKind.CURVE, 4, 2): "S7GG3ZPQ8Q", (TileKind.CURVE, 4, 5): "AB64TRNL8O",
    (TileKind.CROSS, 1, 2): "GPLROZ27UV", (TileKind.CROSS, 1, 5): "I29OYX5RKE",
    (TileKind.CROSS, 5, 2): "S86A6Y4UXN", (TileKind.CROSS, 5, 5): "OH8GFZERAZ",
    (TileKind.THREEWAY, 1, 5): "C6ZTR4SMOP", (TileKind.THREEWAY, 3, 2): "A824MX7G6P",
    (TileKind.SWITCH_LEFT, 0, 2): "UCHWHSATEH", (TileKind.SWITCH_LEFT, 4, 5): "SOQX76OBC6",
    (TileKind.SWITCH_RIGHT, 0, 2): "DA4FAK3GCU", (TileKind.SWITCH_RIGHT, 4, 5): "W2Y7VERQP2",
    (TileKind.GOAL_BASIN, 0, 5): "N3GRHPSJPJ", (TileKind.GOAL_BASIN, 4, 2): "7RXSDHZZP3",
})
# The 9 step boards the app refused (a pale play button), each with nothing else beside the
# pad. A shape here is read only where the pad stands so. Seven are among the 30;
# the other 23 of the 30 were never played with the pad alone, and are unmeasured there.
# The other two, a GOAL_BASIN's side 2 at both falls, have no play with another way out:
# those courses draw the basin too close under the pad for the trail reader (s59-t69).
PAD_STEP_OPEN_REFUSED: Mapping[PadStepShape, str] = MappingProxyType({
    (TileKind.GOAL_BASIN, 2, 2): "UZZS7P4JUP", (TileKind.GOAL_BASIN, 2, 5): "G8N55XYU7J",
    (TileKind.CURVE, 2, 2): "UNFJB7TCKU", (TileKind.CURVE, 2, 5): "CCAUOMFJ2F",
    (TileKind.THREEWAY, 1, 2): "A4Y7IGZ9TA", (TileKind.THREEWAY, 1, 5): "PB58NQFKR8",
    (TileKind.CROSS, 1, 2): "IVT28AQ8HT", (TileKind.CROSS, 1, 5): "Z63IVUZ72I",
    (TileKind.SWITCH_RIGHT, 4, 5): "PIKFZA3HCV",
})
LEVEL_KINDS = frozenset({LayerKind.LARGE_LAYER})
# A baseplate's layer_height: traxgen writes 0.0 and the app saves -0.2, and `heights`
# reads both as the ground. s58-t10: 5,052 app-saved baseplates at -0.2, none at
# another height. A baseplate at any other height reads UNMEASURED.
BASEPLATE_HEIGHTS: tuple[float, ...] = (0.0, -0.2)
# False: every piece on a pillar's top cell reads UNMEASURED. True: only a drop piece
# does (s58-t16). Colby's call 6 (s59) held it False until one render of a CURVE on a
# pillar's top cell finished; branch s59-t4-pillar flipped it.
PILLAR_TOPS_TAKE_NON_DROP_PIECES = True

# The CANNON: in by side 2, out by side 5 (D114). The rail out of its side 5 may
# climb: a lone marble went up 6 small stackers over 3 cells, and flat over 2
# (s55-t26, trail and burst agreeing). Those (length, rise) pairs are the claim;
# any other climb out of a cannon is UNMEASURED.
CANNON_IN, CANNON_OUT = 2, 5
CANNON_CLIMBS = frozenset({(3, 6)})
UNMEASURED_STEP = "unmeasured:"

# GOAL_RAIL's way in, in its own frame. World side = (2 + hex_rotation) % 6,
# which is the goal-side rule `(d + 1) % 6` seen from the goal's cell: a goal
# one step in direction d has its way in on side (d + 3) % 6.
GOAL_RAIL_ENTRANCE: int = 2

# CURVE's two tracks, in its own frame: each side maps to the side it leaves by.
# A gentle 60-degree track joins sides 0 and 2, a sharp 120-degree one joins 3
# and 4, both ridden either way; sides 1 and 5 have no way in. Measured on
# Colby's board `7UNB5OAAOT` (s45): launch pads at rotation 0, each with a
# curve one step NW, so the marble enters by world side 5, curve side
# (5 - rotation) % 6. Rotations 5, 3, 2, 1 left by the sides below; rotation 0
# (side 5) loaded no marble, twice. Side 1 (rotation 4) is Colby's description
# of the piece plus the four-of-six count, not a run.
CURVE_TRACKS: Mapping[int, int] = MappingProxyType({0: 2, 2: 0, 3: 4, 4: 3})

# CROSS (the X-intersection), in its own frame: two straight tracks, 1-4 and
# 2-5, crossing at one level; sides 0 and 3 have no way in. Measured on the ring
# board `YFUGDSMDUH` (s47-t4, the goal-less twin of `8NN7VNHLIA`): rotations 0,
# 1, 3 and 4 entered by sides 5, 4, 2 and 1, and every marble left straight
# across, by world side 2; rotations 2 and 5 (sides 3 and 0) loaded no marble.
# Every entry is measured once, each track in both directions.
CROSS_TRACKS: Mapping[int, int] = MappingProxyType({1: 4, 4: 1, 2: 5, 5: 2})

# The switch, in its own frame, for the first marble through it: side 2 is where
# its branches 0 and 4 meet. `None` is a side that takes the marble in and stops
# it against the lever. Measured on the goal-less ring boards `Q7AE2SM7MC`
# (SWITCH_LEFT) and `54TI3KWGTH` (SWITCH_RIGHT), s48-t3: launch pads at rotation
# 0 on the piece's world side 5, so it is entered by (5 - rotation) % 6.
# Rotations 3 and 5 left by world side 1 (LEFT) or 3 (RIGHT); at rotation 1
# (LEFT) or 5 (RIGHT) the marble stopped inside; rotations 0, 2, 4 (the odd
# sides) loaded no marble. Each entry measured once.
#
# A passing marble flips the lever (s48-t4, `8WL7RXS9H4`): after one marble
# passes SWITCH_LEFT by 0 -> 2, its side 4 passes to 2, which is SWITCH_RIGHT's
# table, and the mirror. So the kind is the lever's starting position, and a
# second marble's path depends on which marble arrives first -- timing the
# checker does not model. A course where a second marble reaches a switch reads
# UNMEASURED. Where the pad releases several marbles and each switch is reached
# by one, the one-marble tables decide, and the verdict carries the *switch, one
# marble* mark (Colby's call 8, s59-t5).
SWITCH_LEFT_TRACKS: Mapping[int, int | None] = MappingProxyType({0: 2, 2: 4, 4: None})
SWITCH_RIGHT_TRACKS: Mapping[int, int | None] = MappingProxyType({4: 2, 2: 0, 0: None})
SWITCH_KINDS: frozenset[TileKind] = frozenset({TileKind.SWITCH_LEFT, TileKind.SWITCH_RIGHT})
# How the reason starts where a second marble reaches a switch (s59-t5).
SECOND_MARBLE = "a second marble reaches"


class TrackStatus(Enum):
    """The checker's answer for a whole course."""

    VALID = "valid"
    INVALID = "invalid"
    UNMEASURED = "unmeasured"


@dataclass(frozen=True, slots=True)
class Doorway:
    """The marble crossing into `cell` by its side `side`, at height step `height`."""

    cell: HexVector
    side: int
    height: int = 0


@dataclass(frozen=True, slots=True)
class TrackVerdict:
    """The answer, why, and the doorway where it was decided (None for a whole-course reason).

    `switch_one_marble` is the *switch, one marble* mark: the pad releases several
    marbles onto a course with a switch, and no switch is reached by more than one.
    D104's old guard refused every such course; the mark keeps them findable as a
    group, so they can be checked again together (Colby's call 8, s59-t5).
    """

    status: TrackStatus
    reason: str
    at: Doorway | None = None
    switch_one_marble: bool = False


@dataclass(frozen=True, slots=True)
class Through:
    """What a piece does with a marble entering by one side.

    `exits` are world sides the marble may leave by. `caught` means the piece
    is a goal that holds it. `only_where_joined` is the starter's rule: its
    sides with nothing behind them are not routes (every recorded course has
    two such sides and still finishes). `accepts` is False when the piece has
    no way in by that side at all -- a goal turned away -- as distinct from a
    piece that takes the marble in and has no way on, which is a dead end.

    Which side a starter's marble leaves by depends on where the marbles sit in
    it, and the app loads a marble only where the starter has a **valid
    connection** -- a neighbour that accepts the marble from that side -- not
    merely a piece beside it, and not only on a valid track (Colby, s44, by
    eye in the app). So the starter's routes are its accepting neighbours.
    With none, no marble loads. With several, each is a route of its own and
    each has to end in a goal (Colby, s44).
    """

    exits: frozenset[int] = frozenset()
    caught: bool = False
    only_where_joined: bool = False
    accepts: bool = True


@dataclass(frozen=True, slots=True)
class Board:
    """The course facts a piece rule may need besides its own tile."""

    plate_positions: frozenset[tuple[int, int]]


# A piece rule: the tile, the side it was entered by (None for the launch), the board.
PieceRule = Callable[[PlacedTile, int | None, Board], Through]


def starter_rule(tile: PlacedTile, entered: int | None, board: Board) -> Through:
    """STARTER: launched from START, it may leave by sides (0, 2, 4) turned by its rotation."""
    if entered is not None:
        return Through(accepts=False)
    return Through(
        exits=frozenset((p + tile.hex_rotation) % 6 for p in STARTER_INTRINSIC_PORTS),
        only_where_joined=True,
    )


def goal_rail_rule(tile: PlacedTile, entered: int | None, board: Board) -> Through:
    """GOAL_RAIL: entered by its way in, it catches the marble -- unless it stands on an
    uncompleted half-hole, where the marble arrives and is not caught (s43, MEASURED_FINISHES).

    The half-hole term is fitted to the record's 3 misses, which share one
    placement (s44-t1); it is goal-only because a *starter* on the same
    half-hole finished (r06).
    """
    if entered != (GOAL_RAIL_ENTRANCE + tile.hex_rotation) % 6:
        return Through(accepts=False)
    return Through(caught=not _on_uncompleted_half_hole(tile, board))


# GOAL_BASIN's ways in, in its own frame: a marble entering by any of these is
# caught. Proposed by the corpus before any render (s52-t13: rail ends on piece
# sides 0, 2, 4 only, 220 of them) and confirmed on `6ZX7WEFRTJ` (s52-t19): six
# launch pads at rotation 0, each with a basin on its East side at rotation 0 to
# 5, so the marble enters by piece side (3 - rotation) % 6. Rotations 1, 3, 5
# caught it and the board finished (89 sparkles); at 0, 2, 4 no marble loaded.
# Each rotation measured once.
GOAL_BASIN_ENTRANCES: frozenset[int] = frozenset({0, 2, 4})


def goal_basin_rule(tile: PlacedTile, entered: int | None, board: Board) -> Through:
    """GOAL_BASIN: entered by a way in, it catches the marble.

    On an uncompleted half-hole it is not counted as catching. That is the goal
    rail's rule (D107) carried over unmeasured, so the checker can wrongly call
    such a course INVALID but never wrongly VALID.
    """
    if entered is None or (entered - tile.hex_rotation) % 6 not in GOAL_BASIN_ENTRANCES:
        return Through(accepts=False)
    return Through(caught=not _on_uncompleted_half_hole(tile, board))


def tracks_rule(tracks: Mapping[int, int | None]) -> PieceRule:
    """A piece of fixed tracks: entered by a track's end, in the piece's own frame, it leaves
    by that track's other end; a side mapped to None takes the marble in and holds it (a dead
    end); any other side takes no marble."""

    def rule(tile: PlacedTile, entered: int | None, board: Board) -> Through:
        if entered is None:
            return Through(accepts=False)
        side = (entered - tile.hex_rotation) % 6
        if side not in tracks:
            return Through(accepts=False)
        out = tracks[side]
        if out is None:
            return Through()
        return Through(exits=frozenset({(out + tile.hex_rotation) % 6}))

    return rule


# THREEWAY's tracks, in its own frame: entered by side 1, 2 or 3 it leaves by 5;
# entered by 5 it leaves by 2; sides 0 and 4 take no marble. Measured on the
# goal-less ring board `MAUP8GIGME` (s55-t21), each side once, read by
# `scripts/read_ring_exits.py`, which reads the CURVE and CROSS boards exactly.
# The corpus agrees: rail ends on sides 1, 2, 3 and 5 only (s52-t13).
THREEWAY_TRACKS: Mapping[int, int | None] = MappingProxyType({1: 5, 2: 5, 3: 5, 5: 2})

def drop_rule(tile: PlacedTile, entered: int | None, board: Board) -> Through:
    """A DROP, SPIRAL or funnel: entered by a way in, the marble goes down."""
    if entered is None or (entered - tile.hex_rotation) % 6 not in DROP_ENTRANCES[tile.kind]:
        return Through(accepts=False)
    return Through(exits=frozenset({DOWN}))


def cannon_rule(tile: PlacedTile, entered: int | None, board: Board) -> Through:
    """CANNON: in by side 2, out by side 5."""
    if entered is None or (entered - tile.hex_rotation) % 6 != CANNON_IN:
        return Through(accepts=False)
    return Through(exits=frozenset({(CANNON_OUT + tile.hex_rotation) % 6}))


def catch_rule(tile: PlacedTile, entered: int | None, board: Board) -> Through:
    """CATCH: in from above or by side 5 or 3, out by side 2."""
    if entered is None:
        return Through(accepts=False)
    if entered != DOWN and (entered - tile.hex_rotation) % 6 not in CATCH_SIDE_ENTRANCES:
        return Through(accepts=False)
    return Through(exits=frozenset({(CATCH_EXIT + tile.hex_rotation) % 6}))


curve_rule = tracks_rule(CURVE_TRACKS)
cross_rule = tracks_rule(CROSS_TRACKS)
switch_left_rule = tracks_rule(SWITCH_LEFT_TRACKS)
switch_right_rule = tracks_rule(SWITCH_RIGHT_TRACKS)
threeway_rule = tracks_rule(THREEWAY_TRACKS)


PIECE_RULES: Mapping[TileKind, PieceRule] = MappingProxyType(
    {
        TileKind.STARTER: starter_rule,
        TileKind.GOAL_RAIL: goal_rail_rule,
        TileKind.GOAL_BASIN: goal_basin_rule,
        TileKind.CURVE: curve_rule,
        TileKind.CROSS: cross_rule,
        TileKind.SWITCH_LEFT: switch_left_rule,
        TileKind.SWITCH_RIGHT: switch_right_rule,
        TileKind.THREEWAY: threeway_rule,
        TileKind.DROP: drop_rule,
        TileKind.SPIRAL: drop_rule,
        TileKind.THREE_ENTRANCE_FUNNEL: drop_rule,
        TileKind.CATCH: catch_rule,
        TileKind.CANNON: cannon_rule,
    }
)


def check_course(course: Course, rules: Mapping[TileKind, PieceRule] = PIECE_RULES) -> TrackVerdict:
    """Walk every route from the starter; VALID only if each one ends caught by a goal.

    UNMEASURED is decided before the walk: a course holding anything without a
    rule reads UNMEASURED even if a measured route in it dead-ends. Walking the
    measured routes first, so a known dead end could fail such a course, is
    left until a course needs it. `rules` is injectable so tests can supply
    pieces the record has not measured, to exercise loops.
    """
    refusal = _unmodelled(course)
    if refusal is not None:
        return TrackVerdict(TrackStatus.UNMEASURED, refusal)

    tiles = list(placed_tiles(course))
    tops = {
        (p.upper_layer_id, p.upper_cell_local_position) for p in course.pillar_construction_data
    }
    # A drop piece always keeps the refusal: s55-t37's empty board had a DROP there.
    # Saved courses put other pieces on pillar tops all the time and drop pieces almost
    # never (s58-t10: CURVE 2,045 of 8,753 level tiles; DROP 0 of 153, funnel 0 of 63,
    # SPIRAL 10 of 362), and a CURVE there finished in its render (Colby's call 6, s59).
    on_top = [t for t in tiles if (t.layer_id, t.local_pos) in tops
              and (t.kind in DROP_ENTRANCES or not PILLAR_TOPS_TAKE_NON_DROP_PIECES)]
    if on_top:
        return TrackVerdict(
            TrackStatus.UNMEASURED,
            f"a {on_top[0].kind.name} on the level cell above a pillar: the app drew such a "
            "board empty (s55-t37)",
        )
    tile_height = {(k, cell): h for k, cell, h in tile_heights(course)}
    by_cell: dict[tuple[int, int], PlacedTile] = {}
    below: dict[tuple[int, int], PlacedTile] = {}
    for tile in sorted(tiles, key=lambda t: -_height_of(t, tile_height)):
        key = (tile.world_pos.y, tile.world_pos.x)
        if key not in by_cell:
            by_cell[key] = tile
            continue
        upper = by_cell[key]
        gap = _height_of(upper, tile_height) - _height_of(tile, tile_height)
        if key in below or upper.kind not in DROP_ENTRANCES or tile.kind is not TileKind.CATCH:
            return TrackVerdict(TrackStatus.UNMEASURED, f"cell {key} holds more than one tile")
        gaps = LEVEL_DROP_GAPS[upper.kind]
        if gap not in gaps:
            measured = " or ".join(str(g) for g in sorted(gaps))
            return TrackVerdict(
                TrackStatus.UNMEASURED,
                f"a {upper.kind.name} {gap} above its CATCH: only {measured} measured",
            )
        below[key] = tile
    for key, tile in by_cell.items():
        if tile.kind in DROP_ENTRANCES and key not in below:
            return TrackVerdict(
                TrackStatus.UNMEASURED, f"a {tile.kind.name} with no CATCH below: unmeasured"
            )
    unruled = sorted({t.kind.name for t in tiles if t.kind not in rules})
    if unruled:
        return TrackVerdict(TrackStatus.UNMEASURED, f"no measured rule for {', '.join(unruled)}")
    starters = [t for t in tiles if t.kind is TileKind.STARTER]
    if len(starters) != 1:
        return TrackVerdict(TrackStatus.UNMEASURED, f"{len(starters)} starters; measured with one")
    if not is_on_plate(starters[0].layer_kind, starters[0].local_pos):
        return TrackVerdict(TrackStatus.UNMEASURED, "starter is off its plate's footprint")

    heights = {cell: _height_of(t, tile_height) for cell, t in by_cell.items()}
    rails = _rails(course)
    if isinstance(rails, str):
        return TrackVerdict(TrackStatus.UNMEASURED, rails)
    for (cell, _side), (_far, _fs, _len, _far_up, near_up) in rails.items():
        tile = next(
            (t for t in (by_cell.get(cell), below.get(cell))
             if t is not None and (t.layer_kind in LEVEL_KINDS) == near_up),
            None,
        )
        if tile is not None and tile.kind not in RAIL_PIECES | RAIL_REFUSED:
            return TrackVerdict(
                TrackStatus.UNMEASURED, f"a rail end at {tile.kind.name}: no run has measured one"
            )
    beside = _side_by_side_at_two_heights(by_cell, heights, rails)
    if beside is not None:
        return TrackVerdict(TrackStatus.UNMEASURED, beside)
    walk = _Walk(
        by_cell, rules, Board(frozenset(course_plate_positions(course))), heights, rails,
        below, {cell: _height_of(t, tile_height) for cell, t in below.items()},
    )
    return walk.launch(starters[0])


def _height_of(tile: PlacedTile, heights: Mapping[tuple[TileKind, tuple[int, int]], int]) -> int:
    return heights.get((tile.kind, (tile.world_pos.y, tile.world_pos.x)), 0)


# A rail end, keyed by the world cell and the world side it leaves by: the far
# end's cell and side, and the rail's length.
# Each end also says whether it is on a level: a rail end names its retainer, and
# the same world cell can hold a level piece above a baseplate piece (s55-t38).
RailEnds = dict[tuple[tuple[int, int], int], tuple[HexVector, int, int, bool, bool]]


def _rails(course: Course) -> RailEnds | str:
    """Every rail end in world terms, or why the rails are outside what was measured."""
    layers = {layer.layer_id: layer.world_hex_position for layer in course.layer_construction_data}
    levels = {
        layer.layer_id for layer in course.layer_construction_data
        if layer.layer_kind in LEVEL_KINDS
    }
    ends: RailEnds = {}
    for rail in course.rail_construction_data:
        if rail.rail_kind is not RailKind.STRAIGHT:
            return f"a {rail.rail_kind.name} rail: only STRAIGHT is measured"
        world: list[tuple[HexVector, int]] = []
        up = [rail.exit_1_identifier.retainer_id in levels,
              rail.exit_2_identifier.retainer_id in levels]
        for end in (rail.exit_1_identifier, rail.exit_2_identifier):
            if end.retainer_id not in layers:
                return f"a rail end on retainer {end.retainer_id}, not a layer: unmeasured"
            if abs(end.exit_local_pos_y - RAIL_PORT_Y) > 0.01:
                return f"a rail end at y {end.exit_local_pos_y:.2f}: only ground ports measured"
            # The format's edge s faces world direction (2 - s) % 6 (s52-t9).
            world.append((layers[end.retainer_id] + end.cell_local_hex_pos,
                          (2 - end.side_hex_rot) % 6))
        (a, sa), (b, sb) = world
        length = max(abs(a.y - b.y), abs(a.x - b.x), abs(a.y - b.y + a.x - b.x))
        if length not in RAIL_MAX_DROP:
            return f"a rail {length} cells long: only 2, 3 and 4 are measured"
        for key in (((a.y, a.x), sa), ((b.y, b.x), sb)):
            if key in ends:
                return f"two rails leave cell {key[0]} by side {key[1]}"
        ends[((a.y, a.x), sa)] = (b, sb, length, up[1], up[0])
        ends[((b.y, b.x), sb)] = (a, sa, length, up[0], up[1])
    return ends


def _side_by_side_at_two_heights(
    by_cell: Mapping[tuple[int, int], PlacedTile],
    heights: Mapping[tuple[int, int], int],
    rails: RailEnds,
) -> str | None:
    """Why a rail and a piece share a cell's side, which no run has measured; or None."""
    for cell, tile in by_cell.items():
        for side in range(6):
            nxt = tile.world_pos.neighbor(side)
            if (nxt.y, nxt.x) not in by_cell:
                continue
            if (cell, side) in rails:
                return f"cell {cell} has a rail and a piece beside it on side {side}"
            # Heights are checked where a marble crosses (`_Walk._enter`): a
            # difference matters only on an edge a route uses (s55-t29).
    return None


def _unmodelled(course: Course) -> str | None:
    """Why this course is outside the first build, or None."""
    levels = {
        layer.layer_id for layer in course.layer_construction_data
        if layer.layer_height != 0.0 and layer.layer_kind in LEVEL_KINDS
    }
    for pillar in course.pillar_construction_data:
        # Only the pillars that hold a level up, standing on the baseplates (s55-t26).
        if pillar.upper_layer_id not in levels:
            return "course has pillars that hold no level"
    if any(w.balcony_construction_datas for w in course.wall_construction_data):
        return "course has balconies"
    for layer in course.layer_construction_data:
        if layer.layer_kind in BASEPLATE_LAYER_KINDS:
            if not any(abs(layer.layer_height - h) < 1e-6 for h in BASEPLATE_HEIGHTS):
                return (f"baseplate {layer.layer_id} at layer_height {layer.layer_height:.2f}: "
                        "only 0 and -0.2 are seen")
        elif layer.layer_height != 0.0 and layer.layer_id not in levels:
            return f"layer {layer.layer_id} is raised and not a level"
        for cell in layer.cell_construction_datas:
            if cell.tree_node_data.children:
                return f"layer {layer.layer_id} has a stacked cell"
    return None


def _on_uncompleted_half_hole(tile: PlacedTile, board: Board) -> bool:
    local = (tile.local_pos.y, tile.local_pos.x)
    if local not in half_hole_cells(tile.layer_kind):
        return False
    plate = tile.world_pos - tile.local_pos
    dy, dx = HALF_HOLE_COMPLETER_OFFSET
    return (plate.y + dy, plate.x + dx) not in board.plate_positions


def _second_visit(switch: PlacedTile) -> str:
    return f"a route reaches {switch.kind.name} a second time, after its lever has flipped"


class _Walk:
    """One depth-first walk; `on_route` holds the doorways of the route being followed, in order,
    and `switches_met` each switch the walk arrived at, with the doorway it first arrived by."""

    def __init__(
        self,
        by_cell: Mapping[tuple[int, int], PlacedTile],
        rules: Mapping[TileKind, PieceRule],
        board: Board,
        heights: Mapping[tuple[int, int], int] | None = None,
        rails: RailEnds | None = None,
        below: Mapping[tuple[int, int], PlacedTile] | None = None,
        below_heights: Mapping[tuple[int, int], int] | None = None,
    ) -> None:
        self.by_cell = by_cell
        self.rules = rules
        self.board = board
        self.heights = heights or {}
        self.rails = rails or {}
        self.below = below or {}
        self.below_heights = below_heights or {}
        self.on_route: dict[Doorway, None] = {}
        self.done: set[Doorway] = set()
        self.switches_met: dict[PlacedTile, Doorway] = {}

    def launch(self, starter: PlacedTile) -> TrackVerdict:
        through = self.rules[starter.kind](starter, None, self.board)
        marked = False
        if any(t.kind in SWITCH_KINDS for t in self.by_cell.values()):
            ports = [e for e in sorted(through.exits) if self._accepts(starter, e)]
            if len(ports) > 1:
                shared = self._second_marble_at_a_switch(starter, ports)
                if shared is not None:
                    return shared
                marked = True
        verdict = self._leave(starter, through, at=None) or TrackVerdict(
            TrackStatus.VALID, "every route ends in a goal"
        )
        return replace(verdict, switch_one_marble=True) if marked else verdict

    def _second_marble_at_a_switch(
        self, starter: PlacedTile, ports: list[int]
    ) -> TrackVerdict | None:
        """UNMEASURED where two of the pad's marbles reach one switch: which arrives first
        decides its lever (s48-t4). Each marble is walked alone, with every lever as it
        starts, so a marble whose route joins another's counts every switch past the join.
        Arriving counts, whether or not the switch takes the marble in or the step is measured.

        Sound because a marble's route can differ from its walk only at a switch another
        marble passed first; with no switch shared, every route is its walk, in any order.
        """
        reached: set[PlacedTile] = set()
        for port in ports:
            alone = _Walk(
                self.by_cell, self.rules, self.board, self.heights, self.rails, self.below,
                self.below_heights,
            )
            alone._enter(starter, port)
            for switch, door in alone.switches_met.items():
                if switch in reached:
                    cell = (switch.world_pos.y, switch.world_pos.x)
                    return TrackVerdict(
                        TrackStatus.UNMEASURED,
                        f"{SECOND_MARBLE} the {switch.kind.name} at {cell}: which reaches it "
                        "first decides its lever (s48-t4)",
                        door,
                    )
            reached |= alone.switches_met.keys()
        return None

    def _leave(self, tile: PlacedTile, through: Through, at: Doorway | None) -> TrackVerdict | None:
        """Follow every way out of `tile`; an INVALID verdict, or None if none was found."""
        if through.caught:
            return None
        exits = sorted(through.exits)
        if through.only_where_joined:
            exits = [e for e in exits if self._accepts(tile, e)]
            if not exits:
                return TrackVerdict(
                    TrackStatus.INVALID, "no valid connection to the starter: no marble loads", at
                )
        if not exits:
            return TrackVerdict(
                TrackStatus.INVALID, f"dead end: {tile.kind.name} has no way on", at
            )
        for side in exits:
            verdict = self._enter(tile, side)
            if verdict is not None:
                return verdict
        return None

    def _height(self, tile: PlacedTile) -> int:
        cell = (tile.world_pos.y, tile.world_pos.x)
        if self.below.get(cell) is tile:
            return self.below_heights.get(cell, 0)
        return self.heights.get(cell, 0)

    def _on_surface(self, cell: tuple[int, int], up: bool) -> PlacedTile | None:
        """The piece in `cell` on a level (`up`) or on the baseplates."""
        for other in (self.by_cell.get(cell), self.below.get(cell)):
            if other is not None and (other.layer_kind in LEVEL_KINDS) == up:
                return other
        return None

    def _beside(self, tile: PlacedTile, cell: tuple[int, int]) -> PlacedTile | None:
        """The piece in `cell` on `tile`'s own surface: a level piece touches only level
        pieces, a baseplate piece only baseplate pieces (s55-t29)."""
        on_level = tile.layer_kind in LEVEL_KINDS
        for other in (self.by_cell.get(cell), self.below.get(cell)):
            if other is not None and (other.layer_kind in LEVEL_KINDS) == on_level:
                return other
        return None

    def _across(
        self, tile: PlacedTile, side: int
    ) -> tuple[Doorway, str | None, PlacedTile | None]:
        """The doorway a marble leaving `tile` by `side` crosses into, why it cannot if it
        cannot, and the piece behind it: down into the CATCH below, by a rail when one
        leaves there, else into the neighbouring cell."""
        here = (tile.world_pos.y, tile.world_pos.x)
        if side == DOWN:
            catch = self.below.get(here)
            door = Doorway(cell=tile.world_pos, side=DOWN, height=self.below_heights.get(here, 0))
            return door, None, catch
        rail = self.rails.get((here, side))
        if rail is None:
            nxt = tile.world_pos.neighbor(side)
            behind = self._beside(tile, (nxt.y, nxt.x))
            height = self._height(behind) if behind is not None else 0
            return Doorway(cell=nxt, side=(side + 3) % 6, height=height), None, behind
        far, far_side, length, far_up, near_up = rail
        if near_up != (tile.layer_kind in LEVEL_KINDS):
            nxt = tile.world_pos.neighbor(side)
            behind = self._beside(tile, (nxt.y, nxt.x))
            height = self._height(behind) if behind is not None else 0
            return Doorway(cell=nxt, side=(side + 3) % 6, height=height), None, behind
        far_tile = self._on_surface((far.y, far.x), far_up)
        far_height = self._height(far_tile) if far_tile is not None else 0
        door = Doorway(cell=far, side=far_side, height=far_height)
        for end in (tile, far_tile):
            if end is not None and end.kind in RAIL_REFUSED:
                return door, f"{UNDRAWN} a {end.kind.name} (s55-t15)", far_tile
        drop = self._height(tile) - far_height
        if far_tile is not None and far_tile.kind is TileKind.CANNON:
            return door, f"{UNMEASURED_STEP} a rail into a CANNON", far_tile
        if tile.kind is TileKind.CANNON and drop < 0:
            if (length, -drop) in CANNON_CLIMBS:
                return door, None, far_tile
            return door, (
                f"{UNMEASURED_STEP} a cannon's rail climbing {-drop} over {length} cells"
            ), far_tile
        if drop < 0:
            # Onto a level too: s55-t28's flat rail that bounced back rises 1 (s55-t61).
            return door, f"{RISES} {-drop}: the marble does not get up it (s55-t11)", far_tile
        if drop > RAIL_MAX_DROP[length]:
            return door, (
                f"the rail drops {drop}, past {RAIL_MAX_DROP[length]} for its length "
                f"{length}: the app does not draw it (s55-t11)"
            ), far_tile
        return door, None, far_tile

    def _enter(self, tile: PlacedTile, side: int) -> TrackVerdict | None:
        """The marble leaves `tile` by `side`, by a rail or into the neighbouring cell."""
        door, blocked, behind = self._across(tile, side)
        nxt = door.cell
        if behind is not None and behind.kind in SWITCH_KINDS:
            self.switches_met.setdefault(behind, door)
        if blocked is not None and blocked.startswith(UNMEASURED_STEP):
            return TrackVerdict(TrackStatus.UNMEASURED, blocked, door)
        if blocked is not None:
            return TrackVerdict(TrackStatus.INVALID, f"dead end: {blocked}", door)
        if door in self.on_route:
            # A circle through a switch is not a loop: the marble comes back to the switch
            # with its lever flipped (D103), so it need not go round the same way. That is
            # D104's second visit (s58-t48 found this check answering first).
            route = list(self.on_route)
            for seen in route[route.index(door):]:
                switch = self.by_cell.get((seen.cell.y, seen.cell.x))
                if switch is not None and switch.kind in SWITCH_KINDS:
                    return TrackVerdict(TrackStatus.UNMEASURED, _second_visit(switch), seen)
            return TrackVerdict(
                TrackStatus.INVALID, "loop: a route comes back to this doorway", door
            )
        if door in self.done:
            return None
        if behind is None:
            return TrackVerdict(TrackStatus.INVALID, "dead end: nothing behind this doorway", door)
        unmeasured = self._unmeasured_step(tile, side, behind)
        if unmeasured is not None:
            return TrackVerdict(TrackStatus.UNMEASURED, unmeasured, door)
        if not is_on_plate(behind.layer_kind, behind.local_pos):
            return TrackVerdict(
                TrackStatus.INVALID,
                f"dead end: {behind.kind.name} is off its plate's footprint",
                door,
            )
        if behind.kind in SWITCH_KINDS and any(d.cell == nxt for d in self.on_route):
            return TrackVerdict(TrackStatus.UNMEASURED, _second_visit(behind), door)
        self.on_route[door] = None
        through = self.rules[behind.kind](behind, door.side, self.board)
        if not through.accepts:
            del self.on_route[door]
            return TrackVerdict(
                TrackStatus.INVALID, f"dead end: {behind.kind.name} has no way in here", door
            )
        verdict = self._leave(behind, through, at=door)
        del self.on_route[door]
        self.done.add(door)
        return verdict

    def _unmeasured_step(self, tile: PlacedTile, side: int, behind: PlacedTile) -> str | None:
        """Why stepping from `tile` by `side` into the piece beside it is outside what was
        measured: pieces side by side at different heights, except into a CATCH
        CATCH_STEP_GAP lower by its side 5 or 3 (s55-t26), and from a launch pad down to
        the piece beside it, which `_accepts` reads as no connection (s59-t38, s59-t64).
        Rails and drops are not steps."""
        here = (tile.world_pos.y, tile.world_pos.x)
        if side == DOWN or (here, side) in self.rails:
            return None
        high, low = self._height(tile), self._height(behind)
        if high == low or self._catch_step(tile, side, behind):
            return None
        if self._pad_step(tile, side, behind) is not None:
            return None
        return f"pieces side by side at heights {high} and {low}: unmeasured"

    def _catch_step(self, tile: PlacedTile, side: int, behind: PlacedTile) -> bool:
        """A CATCH CATCH_STEP_GAP below `tile`, entered by its side 5 or 3 (s55-t26)."""
        entered = ((side + 3) % 6 - behind.hex_rotation) % 6
        return (behind.kind is TileKind.CATCH
                and self._height(tile) - self._height(behind) == CATCH_STEP_GAP
                and entered in CATCH_SIDE_ENTRANCES)

    def _pad_above(self, tile: PlacedTile, side: int, behind: PlacedTile | None) -> bool:
        """A launch pad above the piece beside it, joined by no rail, and not the CATCH step."""
        here = (tile.world_pos.y, tile.world_pos.x)
        return (tile.kind is TileKind.STARTER and behind is not None
                and (here, side) not in self.rails
                and self._height(tile) > self._height(behind)
                and not self._catch_step(tile, side, behind))

    def _pad_step(self, tile: PlacedTile, side: int, behind: PlacedTile | None) -> bool | None:
        """For a launch pad above the piece beside it (`_pad_above`): whether that piece's
        side to the pad takes a marble in (s59-t38). None for any other pair, and for an open
        side outside the shapes the app has played (s59-t67, s59-t70) or the pad form it
        played them in (s59-t77), which stays an unmeasured step. The walk reads either answer
        as no connection (s59-t64); the answer itself is for the reports that group steps by
        it (`scripts.plan_unknowns`)."""
        if behind is None or not self._pad_above(tile, side, behind):
            return None
        opens = self.rules[behind.kind](behind, (side + 3) % 6, self.board).accepts
        if opens and not self._played_open_step(tile, side, behind):
            return None
        return opens

    def _played_open_step(self, pad: PlacedTile, side: int, low: PlacedTile) -> bool:
        """Whether the open side of `low` below `pad`'s port `side` is a shape the app has
        played, in the pad form it was played in: `low` on the plate, no rail leaving the pad,
        and its kind, its own side to the pad and the fall in PAD_STEP_OPEN_PLAYED where the
        pad's other ports hold one piece, at the pad's height and taking its marble in
        (s59-t77), or in PAD_STEP_OPEN_REFUSED where nothing else stands beside the pad at
        any of its six sides."""
        here = (pad.world_pos.y, pad.world_pos.x)
        if self._height(low) != 0 or any((here, port) in self.rails for port in range(6)):
            return False
        # `low`'s own side: the same arithmetic as `scripts.plan_unknowns.step_shapes`.
        own_side = ((side + 3) % 6 - low.hex_rotation) % 6
        shape = (low.kind, own_side, self._height(pad) - self._height(low))
        beside = {other: piece for other in range(6)
                  if other != side and (piece := self._across(pad, other)[2]) is not None}
        if not beside:
            return shape in PAD_STEP_OPEN_REFUSED
        ports = self.rules[pad.kind](pad, None, self.board).exits
        others = [(port, piece) for port, piece in beside.items() if port in ports]
        if shape not in PAD_STEP_OPEN_PLAYED or len(others) != 1:
            return False
        ((port, level),) = others
        # By the piece's own rule, not `_accepts`, which would ask about this step again.
        return (self._height(level) == self._height(pad)
                and is_on_plate(level.layer_kind, level.local_pos)
                and self.rules[level.kind](level, (port + 3) % 6, self.board).accepts)

    def _accepts(self, tile: PlacedTile, side: int) -> bool:
        """Whether the piece across `side` (beside it, or at a rail's far end) is on its
        plate and takes the marble in there; a rail the marble cannot cross is no connection."""
        door, blocked, behind = self._across(tile, side)
        # A rising rail is drawn and a marble loads onto it (s55-t11, L2d-2; s55-t28's
        # rail onto a level, rising 1), then fails in `_enter`. A rail past its limit is
        # not drawn at all.
        if behind is None or (
            blocked is not None and not blocked.startswith((RISES, UNMEASURED_STEP))
        ):
            return False
        if not is_on_plate(behind.layer_kind, behind.local_pos):
            return False
        if self._unmeasured_step(tile, side, behind) is not None:
            return True  # the walk then reports it UNMEASURED rather than guessing
        if self._pad_step(tile, side, behind) is not None:
            return False  # a pad loads no marble down a step, open side or closed (s59-t64)
        return self.rules[behind.kind](behind, door.side, self.board).accepts
