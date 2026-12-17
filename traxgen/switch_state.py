# Path: traxgen/switch_state.py
"""Several marbles through switches: the checker's walk, with every lever remembered (s58-t48).

#27's state search. `check_course` holds a switch for one marble (D104). Where two
of the launch pad's marbles reach one switch, it asks `decide` here (s59-t17), which
answers over every order the marbles can arrive in.

The state is every marble's place and every switch's lever. A marble's place is
the switch it waits to enter, or its end. Between switches its way is fixed, so
that stretch, a *leg*, is walked once, by `track_graph.leg`, with a switch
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

`search` takes every launch pad on the board (D106, `OGIVHBFRK7`), so the
measured boards, which carry several, can be read. `check_course` takes one.
"""

from __future__ import annotations

from collections.abc import Iterator, Mapping
from dataclasses import dataclass, replace
from types import MappingProxyType

from traxgen.domain import Course
from traxgen.graph import PlacedTile
from traxgen.track_graph import (
    PIECE_RULES,
    SECOND_MARBLE,
    SWITCH_KINDS,
    SWITCH_LEFT_TRACKS,
    SWITCH_RIGHT_TRACKS,
    Doorway,
    Layout,
    PieceRule,
    TrackStatus,
    TrackVerdict,
    layout_of,
    leg,
    released,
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
# How the reason starts where some orders end with every marble in a goal and some do not.
ORDERS_DISAGREE = "orders disagree"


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


class _Search:
    """One course's switches, and each leg walked once."""

    def __init__(self, layout: Layout, rules: Mapping[TileKind, PieceRule]) -> None:
        self.layout = layout
        self.rules = rules
        self.switches = tuple(
            sorted(c for c, t in layout.by_cell.items() if t.kind in SWITCH_KINDS)
        )
        self._legs: dict[tuple[PlacedTile, int], Doorway | TrackVerdict] = {}

    def leg(self, tile: PlacedTile, side: int) -> Doorway | TrackVerdict:
        key = (tile, side)
        if key not in self._legs:
            self._legs[key] = leg(self.layout, self.rules, tile, side)
        return self._legs[key]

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
        tile = self.layout.by_cell[cell]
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


def search(
    course: Course, rules: Mapping[TileKind, PieceRule] = PIECE_RULES
) -> frozenset[Outcome] | TrackVerdict:
    """Every way the marbles of every launch pad can end, over every order they reach the
    switches in; or the verdict when it is decided before any marble moves."""
    found = layout_of(course, rules, every_pad=True)
    if isinstance(found, TrackVerdict):
        return found
    return _outcomes(found, rules)


def decide(
    layout: Layout, rules: Mapping[TileKind, PieceRule], switch: PlacedTile, door: Doorway
) -> TrackVerdict:
    """`check_course`'s answer where two of the pad's marbles reach `switch`, the second by
    `door` (D104): the search's, over every order, its reason opening with that switch.

    Orders that disagree read UNMEASURED at `door`, so the answer never reads as a
    whole-course refusal. Where a marble meets a step no run has measured, that step is
    the course's unknown, as anywhere else in the checker, so its verdict is returned
    as the walk gives it."""
    found = _outcomes(layout, rules)
    verdict = found if isinstance(found, TrackVerdict) else verdict_of(found)
    disagree = verdict.reason.startswith(ORDERS_DISAGREE)
    if verdict.status is TrackStatus.UNMEASURED and not disagree:
        return verdict
    reason = f"{SECOND_MARBLE} the {switch.kind.name} at {_cell(switch)}: {verdict.reason}"
    return TrackVerdict(verdict.status, reason, door if disagree else verdict.at)


def _outcomes(
    layout: Layout, rules: Mapping[TileKind, PieceRule]
) -> frozenset[Outcome] | TrackVerdict:
    board = _Search(layout, rules)
    marbles = tuple(
        _Marble(_cell(pad), port, (), board.leg(pad, port))
        for pad in layout.starters
        for port in released(layout, rules, pad)
    )
    if not marbles:
        return TrackVerdict(
            TrackStatus.INVALID, "no valid connection to the starter: no marble loads"
        )
    levers = tuple(layout.by_cell[c].kind for c in board.switches)
    return frozenset(_orders(board, marbles, levers, frozenset()))


# What the search remembers to see a loop: where every marble is, and every lever.
_State = tuple[tuple[Doorway | TrackVerdict, ...], tuple[TileKind | None, ...]]


def _orders(
    board: _Search,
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
            f"{ORDERS_DISAGREE}: {good} of {n} ways end with every marble in a goal, and which "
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
