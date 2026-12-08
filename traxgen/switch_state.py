# Path: traxgen/switch_state.py
"""Several marbles through switches: the checker's walk, with every lever remembered (s58-t48).

A prototype of #27's state search, kept out of `track_graph` and unmerged: the track
rules are Colby's gate (D134). `check_course` holds a switch for one marble (D104)
and says UNMEASURED where a second marble could reach one. This module decides
those courses.

The state is every marble's place and every switch's lever. A marble's place is
the switch it waits to enter, or its end. Between switches its way is fixed, so
that stretch, a *leg*, is walked once, by `track_graph`'s own walk with a switch
standing in for a goal. At a switch the lever decides. Its position is named by
the switch kind whose table (D103) it follows: a SWITCH_LEFT starts at
SWITCH_LEFT. A marble the lever lets through flips it, whichever side it came
in by: a branch (s48-t4) or side 2 (#31, s58-t43). A marble the lever holds is
lost, and what that switch then does with the next marble is unmeasured.

Arrival order is not modelled. Launch pads release their marbles together
(D106), so which marble reaches a switch first is the app's physics (s48-t4).
The search tries every order: at each step any waiting marble may go next. A
course is VALID when every order ends with every marble in a goal, INVALID when
every order loses a marble, and UNMEASURED when orders disagree.

Every launch pad on the board releases its marbles (D106, `OGIVHBFRK7`), so the
measured boards, which carry several, can be read. `check_course` takes one.

Merging this means splitting `check_course` into its setup and its walk, so that
`_prepare` below stops being a copy, and giving the walk a public leg function.

    uv run python -m traxgen.switch_state [--max-pieces 3] [--rails]

counts the search's routes `check_course` refuses at a switch, and what this
module says of them.
"""

from __future__ import annotations

import argparse
from collections import Counter
from collections.abc import Iterator, Mapping
from dataclasses import dataclass, replace
from types import MappingProxyType

from traxgen.domain import Course
from traxgen.graph import PlacedTile, course_plate_positions, placed_tiles
from traxgen.heights import tile_heights
from traxgen.plates import is_on_plate
from traxgen.track_graph import (
    DROP_ENTRANCES,
    LEVEL_DROP_GAPS,
    LEVEL_KINDS,
    PIECE_RULES,
    RAIL_PIECES,
    RAIL_REFUSED,
    SWITCH_KINDS,
    SWITCH_LEFT_TRACKS,
    SWITCH_RIGHT_TRACKS,
    Board,
    Doorway,
    PieceRule,
    RailEnds,
    Through,
    TrackStatus,
    TrackVerdict,
    _height_of,
    _rails,
    _side_by_side_at_two_heights,
    _unmodelled,
    _Walk,
    check_course,
)
from traxgen.types import TileKind

Cell = tuple[int, int]

# A lever's position is the switch kind whose table it follows (D103).
LEVER_TABLES: Mapping[TileKind, Mapping[int, int | None]] = MappingProxyType({
    TileKind.SWITCH_LEFT: SWITCH_LEFT_TRACKS,
    TileKind.SWITCH_RIGHT: SWITCH_RIGHT_TRACKS,
})
FLIPPED: Mapping[TileKind, TileKind] = MappingProxyType({
    TileKind.SWITCH_LEFT: TileKind.SWITCH_RIGHT,
    TileKind.SWITCH_RIGHT: TileKind.SWITCH_LEFT,
})
# Both positions take a marble in by the same sides (sides 0, 2, 4), so where a
# marble loads does not depend on the lever.
SWITCH_ENTRANCES = frozenset(SWITCH_LEFT_TRACKS)


@dataclass(frozen=True, slots=True)
class Pass:
    """A marble at a switch: the world side it came in by, the lever it met, and the world
    side it left by (None: the lever held it)."""

    switch: Cell
    entered: int
    lever: TileKind
    left: int | None


@dataclass(frozen=True, slots=True)
class Run:
    """One marble in one order: its launch pad and the world side it left by, its passes in
    turn, and its end -- VALID in a goal, INVALID lost, UNMEASURED at a step no run measured."""

    pad: Cell
    port: int
    passes: tuple[Pass, ...]
    end: TrackVerdict


# One way a course can end: a Run per marble, marbles in (pad, port) order.
Outcome = tuple[Run, ...]


@dataclass(frozen=True, slots=True)
class _Marble:
    """A marble mid-search: waiting at the doorway into a switch, or ended."""

    pad: Cell
    port: int
    passes: tuple[Pass, ...]
    at: Doorway | TrackVerdict


def _cell(tile: PlacedTile) -> Cell:
    return (tile.world_pos.y, tile.world_pos.x)


def _stop_at_switch(tile: PlacedTile, entered: int | None, board: Board) -> Through:
    """A switch, for one leg: it takes the marble in and ends the leg there."""
    if entered is None or (entered - tile.hex_rotation) % 6 not in SWITCH_ENTRANCES:
        return Through(accepts=False)
    return Through(caught=True)


class _Board:
    """`check_course`'s view of one course, and each leg walked once."""

    def __init__(
        self,
        by_cell: dict[Cell, PlacedTile],
        below: dict[Cell, PlacedTile],
        heights: dict[Cell, int],
        below_heights: dict[Cell, int],
        rails: RailEnds,
        board: Board,
        rules: Mapping[TileKind, PieceRule],
        starters: tuple[PlacedTile, ...],
    ) -> None:
        self.by_cell = by_cell
        self.below = below
        self.heights = heights
        self.below_heights = below_heights
        self.rails = rails
        self.board = board
        self.rules = rules
        self.starters = starters
        self.switches = tuple(sorted(c for c, t in by_cell.items() if t.kind in SWITCH_KINDS))
        self._legs: dict[tuple[PlacedTile, int], Doorway | TrackVerdict] = {}

    def walk(self, rules: Mapping[TileKind, PieceRule]) -> _Walk:
        return _Walk(
            self.by_cell, rules, self.board, self.heights, self.rails, self.below,
            self.below_heights,
        )

    def leg(self, tile: PlacedTile, side: int) -> Doorway | TrackVerdict:
        """Where a marble leaving `tile` by `side` goes before any lever matters: the doorway
        into the next switch, or its end."""
        key = (tile, side)
        if key not in self._legs:
            self._legs[key] = self._walk_leg(tile, side)
        return self._legs[key]

    def _walk_leg(self, tile: PlacedTile, side: int) -> Doorway | TrackVerdict:
        caught: list[tuple[PlacedTile, int]] = []

        def noting(rule: PieceRule) -> PieceRule:
            def run(t: PlacedTile, entered: int | None, board: Board) -> Through:
                through = rule(t, entered, board)
                if through.caught and entered is not None:
                    caught.append((t, entered))
                return through
            return run

        rules = {kind: noting(rule) for kind, rule in self.rules.items()}
        rules.update({kind: noting(_stop_at_switch) for kind in SWITCH_KINDS})
        walk = self.walk(rules)
        verdict = walk._enter(tile, side)
        if verdict is not None:
            return verdict
        # Every piece but the starter has one way on, so a leg ends exactly once.
        (end, entered), = caught
        door = Doorway(cell=end.world_pos, side=entered, height=walk._height(end))
        if end.kind in SWITCH_KINDS:
            return door
        y, x = _cell(end)
        return TrackVerdict(TrackStatus.VALID, f"in the {end.kind.name} at ({y}, {x})", door)

    def step(
        self, marble: _Marble, levers: tuple[TileKind | None, ...]
    ) -> tuple[_Marble, tuple[TileKind | None, ...]]:
        """The waiting `marble` meets its switch's lever, and goes on to its next switch or end."""
        door = marble.at
        assert isinstance(door, Doorway)
        cell = (door.cell.y, door.cell.x)
        index = self.switches.index(cell)
        lever = levers[index]
        if lever is None:
            end = TrackVerdict(
                TrackStatus.UNMEASURED,
                f"reaches the switch at {cell} while its lever holds a marble: unmeasured",
                door,
            )
            return replace(marble, at=end), levers
        tile = self.by_cell[cell]
        own = (door.side - tile.hex_rotation) % 6
        out = LEVER_TABLES[lever][own]
        if out is None:
            held = Pass(cell, door.side, lever, None)
            end = TrackVerdict(
                TrackStatus.INVALID,
                f"dead end: the switch at {cell}, its lever at {lever.name}, holds a marble "
                f"entering by its side {own}",
                door,
            )
            stuck = (*levers[:index], None, *levers[index + 1:])
            return _Marble(marble.pad, marble.port, (*marble.passes, held), end), stuck
        left = (out + tile.hex_rotation) % 6
        passed = Pass(cell, door.side, lever, left)
        flipped = (*levers[:index], FLIPPED[lever], *levers[index + 1:])
        moved = _Marble(marble.pad, marble.port, (*marble.passes, passed), self.leg(tile, left))
        return moved, flipped


def _prepare(course: Course, rules: Mapping[TileKind, PieceRule]) -> _Board | TrackVerdict:
    """`check_course`'s setup, check for check and in its order, except that it takes every
    launch pad (D106) where `check_course` takes exactly one."""
    refusal = _unmodelled(course)
    if refusal is not None:
        return TrackVerdict(TrackStatus.UNMEASURED, refusal)
    tiles = list(placed_tiles(course))
    tops = {
        (p.upper_layer_id, p.upper_cell_local_position) for p in course.pillar_construction_data
    }
    on_top = [t for t in tiles if (t.layer_id, t.local_pos) in tops and t.kind in DROP_ENTRANCES]
    if on_top:
        return TrackVerdict(
            TrackStatus.UNMEASURED,
            f"a {on_top[0].kind.name} on the level cell above a pillar: the app drew such a "
            "board empty (s55-t37)",
        )
    tile_height = {(k, cell): h for k, cell, h in tile_heights(course)}
    by_cell: dict[Cell, PlacedTile] = {}
    below: dict[Cell, PlacedTile] = {}
    for tile in sorted(tiles, key=lambda t: -_height_of(t, tile_height)):
        key = _cell(tile)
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
    starters = tuple(sorted((t for t in tiles if t.kind is TileKind.STARTER), key=_cell))
    if not starters:
        return TrackVerdict(TrackStatus.UNMEASURED, "0 starters; measured with one")
    if not all(is_on_plate(s.layer_kind, s.local_pos) for s in starters):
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
    return _Board(
        by_cell, below, heights,
        {cell: _height_of(t, tile_height) for cell, t in below.items()},
        rails, Board(frozenset(course_plate_positions(course))), rules, starters,
    )


def search(
    course: Course, rules: Mapping[TileKind, PieceRule] = PIECE_RULES
) -> frozenset[Outcome] | TrackVerdict:
    """Every way the marbles can end, over every order they reach the switches in; or the
    verdict when it is decided before any marble moves."""
    board = _prepare(course, rules)
    if isinstance(board, TrackVerdict):
        return board
    loader = board.walk(rules)
    marbles = []
    for pad in board.starters:
        through = rules[pad.kind](pad, None, board.board)
        for port in sorted(through.exits):
            if loader._accepts(pad, port):
                marbles.append(_Marble(_cell(pad), port, (), board.leg(pad, port)))
    if not marbles:
        return TrackVerdict(
            TrackStatus.INVALID, "no valid connection to the starter: no marble loads"
        )
    levers = tuple(board.by_cell[c].kind for c in board.switches)
    return frozenset(_orders(board, tuple(marbles), levers, frozenset()))


# What the search remembers to see a loop: where every marble is, and every lever.
_State = tuple[tuple[Doorway | TrackVerdict, ...], tuple[TileKind | None, ...]]


def _orders(
    board: _Board,
    marbles: tuple[_Marble, ...],
    levers: tuple[TileKind | None, ...],
    seen: frozenset[_State],
) -> Iterator[Outcome]:
    """Every end reachable from here, any waiting marble going next. A state met again in one
    order is a marble going round forever: it ends there, lost."""
    waiting = [i for i, m in enumerate(marbles) if isinstance(m.at, Doorway)]
    if not waiting:
        yield tuple(
            Run(m.pad, m.port, m.passes, m.at) for m in marbles if isinstance(m.at, TrackVerdict)
        )
        return
    seen = seen | {(tuple(m.at for m in marbles), levers)}
    for i in waiting:
        moved, after = board.step(marbles[i], levers)
        nxt = (*marbles[:i], moved, *marbles[i + 1:])
        if (tuple(m.at for m in nxt), after) in seen:
            loop = TrackVerdict(
                TrackStatus.INVALID,
                "loop: a marble comes back to a switch with every marble and lever as before",
                marbles[i].at if isinstance(marbles[i].at, Doorway) else None,
            )
            nxt = (*marbles[:i], replace(moved, at=loop), *marbles[i + 1:])
        yield from _orders(board, nxt, after, seen)


def outcome_status(outcome: Outcome) -> TrackStatus:
    """INVALID when a marble is lost, whatever the others do; UNMEASURED when one reaches a step
    no run measured; VALID when every marble ends in a goal."""
    ends = {run.end.status for run in outcome}
    for status in (TrackStatus.INVALID, TrackStatus.UNMEASURED):
        if status in ends:
            return status
    return TrackStatus.VALID


def verdict_of(outcomes: frozenset[Outcome]) -> TrackVerdict:
    """One answer for a course from its outcomes, one per way the orders can end."""
    ordered = sorted(outcomes, key=repr)
    status = [outcome_status(o) for o in ordered]
    n = len(ordered)
    if set(status) == {TrackStatus.VALID}:
        return TrackVerdict(
            TrackStatus.VALID,
            f"every marble ends in a goal, in every order ({n} way{'s' if n > 1 else ''})",
        )
    if TrackStatus.VALID in status and TrackStatus.INVALID in status:
        good = status.count(TrackStatus.VALID)
        return TrackVerdict(
            TrackStatus.UNMEASURED,
            f"orders disagree: {good} of {n} ways end with every marble in a goal, and which "
            "marble reaches a switch first is the app's physics (s48-t4)",
        )
    for wanted in (TrackStatus.UNMEASURED, TrackStatus.INVALID):
        if wanted in status:
            outcome = ordered[status.index(wanted)]
            end = next(r.end for r in outcome if r.end.status is wanted)
            if wanted is TrackStatus.INVALID and n > 1:
                return replace(end, reason=f"every order loses a marble; one: {end.reason}")
            return end
    raise AssertionError("no outcomes")


# The reasons `check_course` gives where it holds a switch for one marble (D104).
TWO_MARBLES_GUARD = " marbles on a course with a switch: "
SECOND_VISIT_GUARD = "a route reaches SWITCH_"


def is_switch_guard(verdict: TrackVerdict) -> bool:
    """Whether `check_course` said UNMEASURED because a switch could see a second marble."""
    return verdict.status is TrackStatus.UNMEASURED and (
        TWO_MARBLES_GUARD in verdict.reason or verdict.reason.startswith(SECOND_VISIT_GUARD)
    )


def check_switches(
    course: Course, rules: Mapping[TileKind, PieceRule] = PIECE_RULES
) -> TrackVerdict:
    """`check_course`'s answer, with the courses it calls UNMEASURED decided by `search` where
    the search can: marbles at switches, and several launch pads."""
    verdict = check_course(course, rules)
    if verdict.status is not TrackStatus.UNMEASURED:
        return verdict
    found = search(course, rules)
    return found if isinstance(found, TrackVerdict) else verdict_of(found)


def census(max_middle: int = 3, rails: bool = False, max_rails: int = 1) -> Counter[str]:
    """Over the route search's candidates on the vertical starter set (deliver's defaults),
    the ones `check_course` refuses at a switch, by what `check_switches` says of them."""
    from traxgen.boards import STANDARD_SQUARE
    from traxgen.inventory import PRO_VERTICAL_STARTER_SET
    from traxgen.route_search import _candidates, _plates, course_of
    from traxgen.validator import Severity, validate

    tally: Counter[str] = Counter()
    for route in _candidates(
        PRO_VERTICAL_STARTER_SET, _plates(STANDARD_SQUARE), max_middle, rails, max_rails
    ):
        if not any(kind in SWITCH_KINDS for kind, _, _ in route.tiles):
            continue
        course = course_of(route, plate_offsets=STANDARD_SQUARE)
        before = check_course(course)
        tally[f"switch routes, check_course {before.status.name}"] += 1
        if not is_switch_guard(before):
            continue
        after = check_switches(course)
        label = after.status.name
        if after.status is TrackStatus.UNMEASURED:
            label += " (orders disagree)" if after.reason.startswith("orders disagree") else (
                f" ({after.reason})"
            )
        if after.status is TrackStatus.VALID and not any(
            v.severity is Severity.ERROR for v in validate(course, PRO_VERTICAL_STARTER_SET)
        ):
            tally["  of the VALID, validate passes too (the search would keep it)"] += 1
        tally[f"  guarded -> {label}"] += 1
    return tally


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--max-pieces", type=int, default=3, help="deliver's default depth")
    parser.add_argument("--rails", action="store_true")
    parser.add_argument("--max-rails", type=int, default=1)
    args = parser.parse_args(argv)
    for label, count in sorted(census(args.max_pieces, args.rails, args.max_rails).items()):
        print(f"{count:7d}  {label}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
