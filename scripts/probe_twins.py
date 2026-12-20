# scripts/probe_twins.py
"""Can a course whose goal the camera cannot see be checked through a turned twin? (s59-t55)

    uv run python -m scripts.probe_twins                 # the pieces, and the courses on disk
    uv run python -m scripts.probe_twins --search 7      # every 7th level route of the search
    uv run python -m scripts.probe_twins --boards        # each pair, built and checked
    uv run python -m scripts.probe_twins --upload        # upload each twin with no code yet
    uv run python -m scripts.probe_twins --judge BOARD   # read a board's played runs

Colby's idea for the goal-hidden bucket (s59, call 5): "verify those courses by moving
the course where we can see it". A *twin* is the same course moved on the board: every
piece, rail, level and pillar turned by one multiple of 60 degrees and slid, with each
piece and rail side turned the same way. The plates stay. The camera is fixed, so it sees
the twin from another side.

Which moves a course has is measured per course, not assumed (`moves`): every angle and
every slide that lands each of its cells on a cell the search itself builds on, which is
buildable (D066: not a half-hole no plate completes) and clear of the toolbar. A mirror
is no move: the set holds no mirror image of a CURVE or a CATCH (`chiral_kinds`), and the
format stores a tile as a kind and a rotation, nothing else.

A twin is *the same course* to the checker when `check_course` gives the same status and
asks its piece rules the same questions, turned (`same_course`).

Whether the app *plays* a twin as it plays the original is not argued here. `BOARDS`
measures it: each pair is an original and its twin, played in one round. Two things a
twin changes that no course built here has had: a level turned an odd number of steps
stands on its other three corners, and the launch pad is at another rotation.
"""

from __future__ import annotations

import argparse
import base64
import hashlib
import json
import zlib
from collections import Counter
from collections.abc import Iterable, Iterator, Mapping, Sequence
from dataclasses import dataclass, field, replace
from pathlib import Path

from traxgen.android import DEFAULT_SCREENSHOT_DIR, placement_of
from traxgen.boards import STANDARD_SQUARE
from traxgen.domain import (
    CellConstructionData,
    Course,
    PillarConstructionData,
    RailConstructionExitIdentifier,
    TileTowerTreeNodeData,
)
from traxgen.graph import PlacedTile, placed_tiles
from traxgen.heights import tile_heights
from traxgen.hex import HexVector
from traxgen.inventory import PRO_VERTICAL_STARTER_SET
from traxgen.layout import owning_plate
from traxgen.parser import parse_course
from traxgen.plates import BASEPLATE_LAYER_KINDS, is_on_plate, plate_footprint
from traxgen.ring_board import is_buildable, under_toolbar
from traxgen.route_search import usable_cell
from traxgen.serializer import serialize_course
from traxgen.track_graph import (
    CATCH_EXIT,
    CATCH_SIDE_ENTRANCES,
    CROSS_TRACKS,
    CURVE_TRACKS,
    DOWN,
    DROP_ENTRANCES,
    GOAL_BASIN_ENTRANCES,
    GOAL_RAIL_ENTRANCE,
    PIECE_RULES,
    SWITCH_LEFT_TRACKS,
    SWITCH_RIGHT_TRACKS,
    THREEWAY_TRACKS,
    Board,
    PieceRule,
    Through,
    TrackStatus,
    TrackVerdict,
    check_course,
)
from traxgen.trail import (
    LEVEL_RADIUS,
    TrailUnreadableError,
    goals_under_level,
    layout_and_hidden,
)
from traxgen.types import LayerKind, TileKind
from traxgen.validator import Severity, validate

Cell = tuple[int, int]


# --- The turn ----------------------------------------------------------------------


@dataclass(frozen=True)
class Turn:
    """A rigid move of the hex grid: `steps` x 60 degrees counter-clockwise about world
    (0, 0), then `shift`."""

    steps: int
    shift: HexVector

    def cell(self, cell: HexVector) -> HexVector:
        return cell.rotate(self.steps) + self.shift

    def local(self, cell: HexVector) -> HexVector:
        """A cell counted from a level's own centre: the level turns about it."""
        return cell.rotate(self.steps)

    def side(self, side: int) -> int:
        """A world side or travel direction; DOWN, a drop piece's way out, stays."""
        return side if side == DOWN else (side + self.steps) % 6

    def __str__(self) -> str:
        return f"{60 * self.steps} degrees, (0, 0) to ({self.shift.y}, {self.shift.x})"


class TurnError(ValueError):
    """The course cannot be turned; the message says why."""


def board_cells(plates: Sequence[tuple[int, int]] = STANDARD_SQUARE) -> frozenset[HexVector]:
    """Every cell of the board's plates, each a BASE_LAYER_PIECE."""
    footprint = plate_footprint(LayerKind.BASE_LAYER_PIECE)
    return frozenset(
        HexVector(y=py + y, x=px + x) for py, px in plates for y, x in footprint
    )


# Each piece's ways through in its own frame, as `track_graph` holds them, for
# `chiral_kinds`: (side in, side out), None where it holds the marble or catches it.
_WAYS: Mapping[TileKind, frozenset[tuple[int, int | None]]] = {
    TileKind.STARTER: frozenset((s, None) for s in (0, 2, 4)),
    TileKind.GOAL_RAIL: frozenset({(GOAL_RAIL_ENTRANCE, None)}),
    TileKind.GOAL_BASIN: frozenset((s, None) for s in GOAL_BASIN_ENTRANCES),
    TileKind.CURVE: frozenset(CURVE_TRACKS.items()),
    TileKind.CROSS: frozenset(CROSS_TRACKS.items()),
    TileKind.SWITCH_LEFT: frozenset(SWITCH_LEFT_TRACKS.items()),
    TileKind.SWITCH_RIGHT: frozenset(SWITCH_RIGHT_TRACKS.items()),
    TileKind.THREEWAY: frozenset(THREEWAY_TRACKS.items()),
    TileKind.CANNON: frozenset({(2, 5)}),
    TileKind.CATCH: frozenset((s, 2) for s in CATCH_SIDE_ENTRANCES),
    **{k: frozenset((s, None) for s in sides) for k, sides in DROP_ENTRANCES.items()},
}


def chiral_kinds() -> dict[TileKind, TileKind | None]:
    """The pieces whose mirror image is no rotation of themselves, each with the kind
    that is its mirror image, or None when the set holds none.

    By the checker's track tables only, so it undercounts: a SPIRAL winds one way, which
    no table says. A course holding a piece that maps to None has no mirror image a
    (kind, rotation) pair can write, and the format stores nothing else for a tile.
    """
    def turned(ways: frozenset[tuple[int, int | None]], by: int) -> frozenset:
        return frozenset(((a + by) % 6, None if b is None else (b + by) % 6) for a, b in ways)

    out: dict[TileKind, TileKind | None] = {}
    for kind, ways in _WAYS.items():
        image = frozenset((-a % 6, None if b is None else -b % 6) for a, b in ways)
        if any(turned(image, by) == ways for by in range(6)):
            continue
        out[kind] = next(
            (k for k, w in _WAYS.items() if any(turned(image, by) == w for by in range(6))),
            None,
        )
    return out


def _turned_node(node: TileTowerTreeNodeData, turn: Turn) -> TileTowerTreeNodeData:
    data = replace(node.construction_data,
                   hex_rotation=turn.side(node.construction_data.hex_rotation))
    return replace(node, construction_data=data,
                   children=tuple(_turned_node(c, turn) for c in node.children))


def turn_course(course: Course, turn: Turn, *, title: str | None = None) -> Course:
    """`course` moved by `turn`: the same pieces, rails, level and pillars, each on the
    cell the turn sends it to, each rotation and rail side turned with it. Heights stay.

    The baseplates stay where they are. A tile on a baseplate is addressed again on the
    plate that owns its new cell, since which plate a tile is addressed on decides whether
    it connects (`plates.is_addressable_on_plate`). A level moves as one piece: its centre
    to the centre's new cell, its own cells and its pillars' tops turned about that centre.

    TurnError where a tile or pillar leaves the board, and for what no twin has been built from:
    a wall, a tile addressed off its plate's footprint, a baseplate that is no
    BASE_LAYER_PIECE, a rail end or pillar on a retainer that is no layer.
    """
    if course.wall_construction_data:
        raise TurnError("the course has walls")
    layers = {layer.layer_id: layer for layer in course.layer_construction_data}
    plates = [la for la in course.layer_construction_data
              if la.layer_kind in BASEPLATE_LAYER_KINDS]
    positions = tuple(la.world_hex_position for la in plates)

    def moved(retainer: int, local: HexVector) -> tuple[int, HexVector]:
        """Where a cell addressed as (`retainer`, `local`) is addressed after the turn."""
        layer = layers.get(retainer)
        if layer is None:
            raise TurnError(f"retainer {retainer} is not a layer")
        if layer.layer_kind not in BASEPLATE_LAYER_KINDS:
            return retainer, turn.local(local)
        if layer.layer_kind is not LayerKind.BASE_LAYER_PIECE:
            raise TurnError(f"baseplate {retainer} is a {layer.layer_kind.name}")
        if not is_on_plate(layer.layer_kind, local):
            raise TurnError(f"cell ({local.y}, {local.x}) is off plate {retainer}'s footprint")
        world = turn.cell(layer.world_hex_position + local)
        owner = owning_plate(positions, world)
        if owner is None:
            raise TurnError(f"cell ({world.y}, {world.x}) is on no plate after the turn")
        return plates[owner[0]].layer_id, owner[1]

    cells: dict[int, list[CellConstructionData]] = {i: [] for i in layers}
    for layer in course.layer_construction_data:
        for cell in layer.cell_construction_datas:
            retainer, local = moved(layer.layer_id, cell.local_hex_position)
            cells[retainer].append(
                CellConstructionData(local, _turned_node(cell.tree_node_data, turn))
            )

    def end(e: RailConstructionExitIdentifier) -> RailConstructionExitIdentifier:
        retainer, local = moved(e.retainer_id, e.cell_local_hex_pos)
        # The format's edge s faces world direction (2 - s) % 6 (s52-t9).
        edge = (2 - turn.side((2 - e.side_hex_rot) % 6)) % 6
        return replace(e, retainer_id=retainer, cell_local_hex_pos=local, side_hex_rot=edge)

    def pillar(p: PillarConstructionData) -> PillarConstructionData:
        lower = moved(p.lower_layer_id, p.lower_cell_local_position)
        upper = moved(p.upper_layer_id, p.upper_cell_local_position)
        return PillarConstructionData(*lower, *upper)

    return replace(
        course,
        meta_data=replace(course.meta_data, title=title or course.meta_data.title),
        layer_construction_data=tuple(
            replace(
                layer,
                world_hex_position=(
                    layer.world_hex_position if layer.layer_kind in BASEPLATE_LAYER_KINDS
                    else turn.cell(layer.world_hex_position)
                ),
                cell_construction_datas=tuple(cells[layer.layer_id]),
            )
            for layer in course.layer_construction_data
        ),
        rail_construction_data=tuple(
            replace(r, exit_1_identifier=end(r.exit_1_identifier),
                    exit_2_identifier=end(r.exit_2_identifier))
            for r in course.rail_construction_data
        ),
        pillar_construction_data=tuple(pillar(p) for p in course.pillar_construction_data),
    )


# --- The same course, to the checker ------------------------------------------------


@dataclass(frozen=True)
class Asked:
    """One question `check_course` put to a piece rule, and the answer: the piece, the
    side the marble came in by (None for the launch), and what the piece does with it."""

    kind: TileKind
    cell: Cell
    entered: int | None
    accepts: bool
    exits: tuple[int, ...]
    caught: bool

    def turned(self, turn: Turn) -> Asked:
        cell = turn.cell(HexVector(*self.cell))
        return Asked(
            self.kind, (cell.y, cell.x),
            None if self.entered is None else turn.side(self.entered),
            self.accepts, tuple(sorted(turn.side(e) for e in self.exits)), self.caught,
        )


def walk_of(course: Course) -> tuple[TrackVerdict, frozenset[Asked]]:
    """The checker's verdict on `course`, and everything it asked its piece rules on the
    way: the route it walked, the sides it tried and what each piece answered."""
    asked: set[Asked] = set()

    def spy(rule: PieceRule) -> PieceRule:
        def spied(tile: PlacedTile, entered: int | None, board: Board) -> Through:
            through = rule(tile, entered, board)
            asked.add(Asked(tile.kind, (tile.world_pos.y, tile.world_pos.x), entered,
                            through.accepts, tuple(sorted(through.exits)), through.caught))
            return through
        return spied

    verdict = check_course(course, {kind: spy(rule) for kind, rule in PIECE_RULES.items()})
    return verdict, frozenset(asked)


def same_course(original: Course, twin: Course, turn: Turn) -> list[str]:
    """Why `twin` is not `original` moved by `turn`, to the checker; empty when it is.

    The same status, decided at the same doorway; the same questions asked of the piece
    rules with the same answers, each turned; and every tile at its height on its cell.
    """
    out = []
    (was, asked), (now, asked_twin) = walk_of(original), walk_of(twin)
    if was.status is not now.status:
        out.append(f"the checker reads {now.status.name} ({now.reason}), "
                   f"the original {was.status.name} ({was.reason})")
    at = None if was.at is None else replace(
        was.at, cell=turn.cell(was.at.cell), side=turn.side(was.at.side))
    if at != now.at:
        out.append(f"decided at {now.at}, the original's doorway turned is {at}")
    expected = frozenset(a.turned(turn) for a in asked)
    if expected != asked_twin:
        odd = sorted(expected ^ asked_twin, key=lambda a: (a.cell, a.kind, a.entered or -1))
        out.append(f"{len(odd)} piece answers differ, first {odd[0]}")
    tiles = sorted(
        (k, (c.y, c.x), h)
        for k, c, h in ((k, turn.cell(HexVector(*cell)), h)
                        for k, cell, h in tile_heights(original))
    )
    if tiles != sorted(tile_heights(twin)):
        out.append("the tiles are not the original's, each on its turned cell at its height")
    return out


# --- What the reader can see ---------------------------------------------------------


def hidden_goals(course: Course) -> tuple[str, tuple[Cell, ...]] | None:
    """Why the trail reader cannot see the course's goal, and which goals, or None when it
    can: `trail.read_run`'s two tests, in its order. TrailUnreadableError where the reader
    reads no layout at all (`tests/test_probe_twins.py` holds this to `read_run`)."""
    _layout, raised = layout_and_hidden(course)
    if raised:
        return "under the raised route", raised
    under = goals_under_level(course)
    if under:
        return "under a level's plate", under
    return None


def course_cells(course: Course) -> frozenset[HexVector]:
    """Every cell the course touches: under a tile, a pillar, a level's plate or a rail."""
    world = {la.layer_id: la.world_hex_position for la in course.layer_construction_data}
    cells = {t.world_pos for t in placed_tiles(course)}
    cells |= {world[p.lower_layer_id] + p.lower_cell_local_position
              for p in course.pillar_construction_data}
    for layer in course.layer_construction_data:
        r = LEVEL_RADIUS.get(layer.layer_kind, -1)
        cells |= {layer.world_hex_position + HexVector(y=dy, x=dx)
                  for dy in range(-r, r + 1) for dx in range(-r, r + 1) if abs(dy + dx) <= r}
    for rail in course.rail_construction_data:
        a, b = (world[e.retainer_id] + e.cell_local_hex_pos
                for e in (rail.exit_1_identifier, rail.exit_2_identifier))
        step = (2 - rail.exit_1_identifier.side_hex_rot) % 6
        for _ in range(a.distance_to(b) - 1):
            a = a.neighbor(step)
            cells.add(a)
    return frozenset(cells)


def moves(course: Course) -> Iterator[Turn]:
    """Every turn and slide, but standing still, that lands each cell the course touches
    on a cell the search itself builds on (`route_search.usable_cell`: buildable, D066, and
    clear of the toolbar). By angle, the shortest slide first."""
    plates = tuple(HexVector(y=y, x=x) for y, x in STANDARD_SQUARE)
    usable = {c for c in board_cells() if usable_cell(plates, c)}
    cells = course_cells(course)
    anchor = min(cells, key=lambda c: (c.y, c.x))
    for steps in range(6):
        turned = [c.rotate(steps) for c in cells]
        for target in sorted(usable, key=lambda c: (c.distance_to(anchor), c.y, c.x)):
            turn = Turn(steps, target - anchor.rotate(steps))
            if (steps or turn.shift != HexVector(0, 0)) and all(
                    c + turn.shift in usable for c in turned):
                yield turn


@dataclass(frozen=True)
class Twin:
    """One course moved, and what stands between it and a reading: `illegal` is why it
    is not the same legal course, `unseen` why the reader could not see it finish. Both
    empty: a twin whose finish the camera can see."""

    turn: Turn
    course: Course | None
    illegal: tuple[str, ...] = ()
    unseen: tuple[str, ...] = ()

    @property
    def visible(self) -> bool:
        return self.course is not None and not self.illegal and not self.unseen


def twin_of(course: Course, turn: Turn, *, title: str | None = None) -> Twin:
    """`course` moved by `turn`, checked: legal (every cell it touches buildable, D066; no
    validator ERROR; the same course to the checker) and in view (no cell it touches drawn
    under the toolbar, the search's own rule; the reader sees the goal)."""
    try:
        twin = turn_course(course, turn, title=title)
    except TurnError as exc:
        return Twin(turn, None, (f"cannot turn: {exc}",))
    plates = tuple(HexVector(y=y, x=x) for y, x in STANDARD_SQUARE)
    cells = sorted(course_cells(twin), key=lambda c: (c.y, c.x))
    illegal = [f"not buildable: ({c.y}, {c.x}) is off the board or a half-hole no plate "
               "completes" for c in cells if not is_buildable(plates, c)]
    illegal += [f"validator: {v.rule.name}, {v.message}"
                for v in validate(twin, PRO_VERTICAL_STARTER_SET) if v.severity is Severity.ERROR]
    illegal += [f"checker: {why}" for why in same_course(course, twin, turn)]
    covered = [(c.y, c.x) for c in cells if under_toolbar(c)]
    unseen = []
    if covered:
        unseen.append(f"toolbar: {len(covered)} cells drawn under it, first {covered[0]}")
    try:
        hidden = hidden_goals(twin)
    except TrailUnreadableError as exc:
        unseen.append(f"no layout: {exc}")
    else:
        if hidden is not None:
            unseen.append(f"goal hidden: {hidden[1][0]} {hidden[0]}")
    return Twin(turn, twin, tuple(illegal), tuple(unseen))


def visible_twins(course: Course) -> dict[int, Twin]:
    """Per angle, in steps of 60 degrees (0 is a slide alone), the first of the course's
    `moves` whose twin is legal and in view. An angle with none is left out."""
    out: dict[int, Twin] = {}
    for turn in moves(course):
        if turn.steps in out:
            continue
        try:
            if hidden_goals(turn_course(course, turn)) is not None:
                continue
        except (TurnError, TrailUnreadableError):
            continue
        twin = twin_of(course, turn)
        if twin.visible:
            out[turn.steps] = twin
    return out


def lower_course(course: Course) -> Course | None:
    """"Layered runs", the lower layer alone: the course with its level, its pillars, its
    rails and every launch pad gone, and a launch pad where the CATCH stood, one port
    facing the CATCH's way out. None unless the course is one level over one CATCH."""
    if sum(1 for la in course.layer_construction_data
           if la.layer_kind not in BASEPLATE_LAYER_KINDS) != 1:
        return None
    layers, catches = [], 0
    for layer in course.layer_construction_data:
        if layer.layer_kind not in BASEPLATE_LAYER_KINDS:
            continue
        cells = []
        for cell in layer.cell_construction_datas:
            data = cell.tree_node_data.construction_data
            if data.kind is TileKind.STARTER:
                continue
            if data.kind is TileKind.CATCH:
                catches += 1
                pad = replace(data, kind=TileKind.STARTER, height_in_small_stacker=0,
                              hex_rotation=(CATCH_EXIT + data.hex_rotation) % 6)
                cell = replace(cell, tree_node_data=replace(cell.tree_node_data,
                                                            construction_data=pad))
            cells.append(cell)
        layers.append(replace(layer, cell_construction_datas=tuple(cells)))
    if catches != 1:
        return None
    return replace(course, layer_construction_data=tuple(layers), rail_construction_data=(),
                   pillar_construction_data=())


def lower_in_view(course: Course) -> bool:
    """Whether the lower layer alone (`lower_course`) is a course the checker calls VALID,
    the validator passes and the reader can see finish."""
    lower = lower_course(course)
    if lower is None or check_course(lower).status is not TrackStatus.VALID:
        return False
    if any(v.severity is Severity.ERROR for v in validate(lower, PRO_VERTICAL_STARTER_SET)):
        return False
    try:
        return hidden_goals(lower) is None
    except TrailUnreadableError:
        return False


# --- Counting ------------------------------------------------------------------------


@dataclass
class Tally:
    """Over some courses: how many the reader reads, how many have a hidden goal, and how
    many of those some move brings into view."""

    read: int = 0
    unread: int = 0
    hidden: Counter[str] = field(default_factory=Counter)  # by why the goal is hidden
    hidden_valid: int = 0  # hidden, and VALID by the track rules: the bucket's kind
    with_twin: int = 0  # hidden, with a visible twin at some angle
    by_angle: Counter[tuple[int, str]] = field(default_factory=Counter)  # (degrees, why)
    blocked: Counter[str] = field(default_factory=Counter)  # no visible twin: why
    lower: int = 0  # hidden, and the lower layer alone (`lower_course`) is in view
    lines: list[str] = field(default_factory=list)  # one per hidden course


def tally(courses: Iterable[tuple[str, Course]]) -> Tally:
    out = Tally()
    for name, course in courses:
        try:
            hidden = hidden_goals(course)
        except TrailUnreadableError:
            out.unread += 1
            continue
        out.read += 1
        if hidden is None:
            continue
        why, goals = hidden
        rules = check_course(course).status
        out.hidden[why] += 1
        out.hidden_valid += rules is TrackStatus.VALID
        twins = visible_twins(course)
        for steps in twins:
            out.by_angle[(60 * steps, why)] += 1
        out.with_twin += bool(twins)
        shown = "a visible twin at " + ", ".join(str(60 * k) for k in sorted(twins)) + " degrees"
        if not twins:
            fits = any(turn.steps for turn in moves(course))
            shown = ("no visible twin: the goal stays hidden wherever the course fits" if fits
                     else "no visible twin: turned, the course fits nowhere on the board")
            out.blocked[shown.split(": ")[1]] += 1
        lower = lower_in_view(course)
        out.lower += lower
        out.lines.append(f"{name}: goal {goals[0]} {why}, rules {rules.name}; {shown}"
                         + ("; the lower layer alone is in view" if lower else ""))
    return out


def tally_report(head: str, t: Tally, *, lines: bool = True) -> list[str]:
    hidden = sum(t.hidden.values())
    out = [
        f"{head}: the reader reads {t.read} (reads no layout for {t.unread}); goal hidden on "
        f"{hidden} (" + ", ".join(f"{n} {why}" for why, n in sorted(t.hidden.items()))
        + f"); {t.hidden_valid} of them VALID by the rules",
        f"  a visible twin at some angle: {t.with_twin} of {hidden}",
    ]
    for degrees in range(0, 360, 60):
        got = {why: n for (d, why), n in t.by_angle.items() if d == degrees}
        out.append(f"  at {degrees} degrees: {sum(got.values())} of {hidden} ("
                   + ", ".join(f"{got.get(why, 0)} of {n} {why}"
                               for why, n in sorted(t.hidden.items())) + ")")
    out += [f"  {why}: {n}" for why, n in sorted(t.blocked.items())]
    out.append(f"  the lower layer alone is a VALID course in view: {t.lower} of {hidden}")
    return out + ([f"  {line}" for line in t.lines] if lines else [])


def disk_courses() -> list[tuple[str, Course]]:
    """Every course with a judged run on disk, once each by its bytes, named by its runs."""
    from scripts.occlusion_census import disk_runs

    names: dict[str, list[str]] = {}
    files: dict[str, bytes] = {}
    for run in disk_runs():
        data = run.course.read_bytes()
        sha = hashlib.sha256(data).hexdigest()
        files[sha] = data
        names.setdefault(sha, []).append(f"{run.code} ({run.source})")
    return [(", ".join(names[sha]), parse_course(data)) for sha, data in files.items()]


def search_courses(
    stride: int, *, max_middle: int = 3, max_rails: int = 1
) -> tuple[list[tuple[str, Course]], int, int]:
    """Every `stride`-th level route the search walks at deliver's depth (`--max-pieces 3
    --max-rails 1 --rails --levels`) that the checker and validator pass, as courses; and
    how many level routes it walked and checked. Level routes only: a route with no level
    has no drop piece and no plate, so the reader's two tests never call its goal hidden.
    """
    from traxgen.route_search import _is_valid, _plates, _starts, course_of

    starts = _starts(PRO_VERTICAL_STARTER_SET, _plates(STANDARD_SQUARE), max_middle, True,
                     max_rails, 0, True)
    out: list[tuple[str, Course]] = []
    walked = checked = 0
    for (kind, _where), routes in starts:
        if kind != "level":
            continue
        for route in routes():
            walked += 1
            if (walked - 1) % stride:
                continue
            checked += 1
            if _is_valid(route, PRO_VERTICAL_STARTER_SET, STANDARD_SQUARE):
                out.append((f"route {walked}", course_of(route, plate_offsets=STANDARD_SQUARE)))
    return out, walked, checked


def pieces_report() -> list[str]:
    plates = tuple(HexVector(y=y, x=x) for y, x in STANDARD_SQUARE)
    build = [c for c in board_cells() if is_buildable(plates, c)]
    chiral = chiral_kinds()
    return [
        f"the standard square: {len(board_cells())} cells, {len(build)} buildable, "
        f"{sum(1 for c in build if not under_toolbar(c))} of those clear of the toolbar",
        "pieces whose mirror image is no rotation of themselves, by the checker's tables: "
        + ", ".join(f"{k.name} ({'its image is ' + v.name if v else 'no image in the set'})"
                    for k, v in chiral.items()),
    ]


# --- The boards: originals beside their twins ------------------------------------------


@dataclass(frozen=True)
class Pair:
    """One course on disk and one twin of it. `known` is what the original is known to do
    (True finished, False missed, None not known) and `how` says who says so. The
    original's bytes travel with the script (`ORIGINALS`), so the twin builds, and the
    judge reads, from any checkout."""

    name: str
    code: str  # the original's share code
    known: bool | None
    how: str
    steps: int  # the twin's turn, x 60 degrees
    shift: tuple[int, int]  # and its slide, (y, x)
    twin_sha256: str
    twin_code: str | None

    def original(self) -> Course:
        return parse_course(zlib.decompress(base64.b85decode(ORIGINALS[self.code])))

    @property
    def turn(self) -> Turn:
        return Turn(self.steps, HexVector(*self.shift))

    def twin(self) -> Twin:
        course = self.original()
        title = f"{course.meta_data.title}-turn{60 * self.steps}"
        return twin_of(course, self.turn, title=title)


@dataclass(frozen=True)
class TwinBoard:
    """Pairs played in one night round. With `replay` the round plays each original
    again just before its twins; without, the twins alone (the original's goal is
    hidden, so a replay would read nothing new)."""

    name: str
    replay: bool
    pairs: tuple[Pair, ...]
    declared: str

    def codes(self) -> list[str]:
        """The round's share codes in play order, each once; a twin not yet uploaded is
        left out."""
        out: list[str] = []
        for pair in self.pairs:
            for code in ((pair.code,) if self.replay else ()) + (pair.twin_code,):
                if code is not None and code not in out:
                    out.append(code)
        return out


# Each original's bytes by its share code: zlib, then base85.
ORIGINALS: Mapping[str, str] = {
    "JLD9WUDPN6": (
        "c-muNKm{yFY{8PE#ESIPJl&MkoXoP+B3+CBK){HuJcR)humbTPpkgK@F-BB&1CVL}sbNME=Ri`6tcHaMHLS="
        "^$D-yhni^p&?ny-w1G(!LP!EWmhUPaINJn!QOg*|=0npwpTm"
    ),
    "PEM5A8ZWZU": (
        "c-muNKm{yFY@w2(#ESIPJl&MkoXoP+B3(m+|3JWqu0DkU6M)430TnYLi7}$G8-P^9Uo<sLNNQnf{-IflOAWI"
        "9d`RwqsYykWX9nV5P;-9+X;vgTVJv#nkmQlorX#UApk^|liGctBB$O?B"
    ),
    "F5BOBXXB8A": (
        "c-muNKm{yFY{8PE#ESIPJl&MkoXoP+B3<MEK){HuJcR)}NJU~Z1Mx4YW{@GwIIIN9Hvp-IG$b)rBz8Iyn*(Y"
        "lNdI3nGa0d%`3Fsn5RzJCHB87sfW@5OXlgj2G!v2<WH*8U0B+1JPX"
    ),
    "8PJZPHM8HP": (
        "c-muNKm{yFY{8PE#ESIPJl&MkoXoP+B3;A(K){HuJcR)huwW5mg3^o-+yJB+&<*56QVUb_52%I-New3!HGhF"
        ">m~q$-Q<I7$22%SAYB#!GkQh6f-ZUh6RwQ;h5}N~RCd`afB(p(oEwt^jOF=USB!;XX1OOd*F$4"
    ),
    "MUP3VGIHY4": (
        "c-muNKm{yFY{8PE#ESIPJl&MkoXoP+B3<+UK){HuJcR)hfE4`&Dn=G#0%CTAd;^ebNJWxo2I5~pJxoxV70o<"
        "!y?=meSg@GSilinDNgmm}bR;$hn!V^|GN9Ru?lxg0H^S5~LBj<W1|TyFZM*D1{)M@l5h@0fM;2#>il?Kw2c{"
        "P0W)J`X;TJ@="
    ),
    "PVCBBSSJ47": (
        "c-muNKm{yFY{8PE#ESIPJl&MkoXoP+B3<MEK){HsoE3;u7%%}75dQ@#MmCNai3S?d0HhlJp{e0OV#Cy=qM7j"
        "vs0YMOLvsgI4_F@AOkpf$rlZ*jGxG&A#O;N)Tn-@jGeP|VGn)ZB8*C;6l3H{(A**4AhS_hZJ3)5-gW8n>4L6"
        "uuKma5M68{fX19KyCcmV)~-$M}"
    ),
    "JQAOFUC5K8": (
        "c-muNKm{yFY{8PE#ESIPJl&MkoXoP+B3;A(K){HsoE3;u7_fs>BsMb;{{m_TvD47>!$3L`n**vIr0)-qW<fI"
        "xMgtww0HhlJqN!m*Vk4_z#o|>)BsDLXA$kjKxg1!ab~7QVW5CV^>qWPh8;kiccc(-B2eJcX=Rc@D=}<cvpyD"
        "6^l1pbmsDZf=7ET}l08T$c3I"
    ),
    "3QVD26IUAY": (
        "c-muNKm{yFY{8PE#ESIPJl&MkoXoP+B3<+UK){HsoE3;u7_fs>BsMb;{{m_T(SLz73z{4VFaa^p@CG2&@DHj"
        "M?i47^h^B@Khtpwd($L%r1L;U?4yfBe>=(=scNE%kIsAi)LEXjhAIgWh1Klo=x_?M&EU>s4=3h{l{eik4WGB"
        "oopfLLl4WAd#007A$hcV2JFt>vM04IP)Jp"
    ),
    "WRHWR4OWJN": (
        "c-muNKm{yFY{8PE#ESIPJl&MkoXoP+B3+~ZK){HsoE3;u7%%}75Q7vmBZ)C1=>Zzj0HhlJ0o5Q|DU75arY05"
        "5j9)-KAa)v>J76FkiOqqe{sl9{+(KI}2bf2gpz4r4g~kTEfdNS^2yi2*MOMQM4UfN2zk}=q`4OZS<c~i<HY-"
        "#d1VD0WP;o{iH^STw0sv1NJ{t"
    ),
    "5G54M37F4X": (
        "c-muNKm{yFY{8PE#ESIPJl&MkoXoP+B3+aJK){HsoE3;u7_fs>BsMb;{{m_TvD47>g8&l{{{_mkpy`3B0b1G"
        "sq#FJJ)vzL|5k}GvQ<IJ)&w*s`3ucJALR&5eCa4}Js5)d%p|QbcG9al10d6F<$ZD9O{`(E}3&_rYKsFOp{4b"
        "JQKma5M68{fX19KzH?H~XE9jH1a"
    ),
    "AE9JFGXT6M": (
        "c-muNKm{yFY{8PE#ESIPJl&MkoXoP+B3;A(K){HsoE3;u7%%}75dQ@#MmCNai3S?d0HhlJp{Wr@V#Cy=qM7j"
        "vs0YMOLvsfVq$9C8kkr3mhPbQHmdgR;HYTV$p>`qLi{S<aB()&GjieS?4Kp-6enb5QvhyF*t`umPz}x}?AUT"
        "luf2bOm8)0q-0RToBJ`e"
    ),
    "FJ3Q3YSONC": (
        "c-muNKm{yFY{8PE#ESIPJl&MkoXoP+B3<MEK){HsoE3;u7%%}75dQ-zW<nBUMxud+GytiF|7dE2k=QUbsc2^"
        "W0_p*=)6m=j1L;U?4kYz2m?7>ewB>U62Nh#N*oAB_h8vL8f&e#?T4XiM(D3*J^%uxaSU7<E@f*lyfr>Lg!w5"
        "P2U~YuD9RvW}d^!^"
    ),
    "E6YBPSFZ9B": (
        "c-muNKm{yFY{8PE#ESIPJl&MkoXoP+B3<MEK){HsoE3;u7%%}d5dQ-zW<nE#(Lh5QfK<bOG&O=qY?vA-8xDk"
        "#?1rgHMYHD@&|DBZ4b81EkdDOWKvMq#s2Sv*LR&6}e^4<dgnN+PhSi-+SnOj&Q^O1mvp-P3gY1Nb704gIfov"
        "A2I0G~sk;53~Mwr_{008X7J0<"
    ),
    "MZUAK96LU6": (
        "c-muNKm{yFY{8PE#ESIPJl&MkoXoP+B3;A(K){HsoE3;u7%%}75dQ@#MmCNa$qJw$4M3^^q=pqqjWCpEL{gK"
        "AX2vg|9uPYX%^fh1j>P6bQvZS(;;uqlE(egkOi*{i>|?;r2D^a)Ni7IiU~wnReW3984fQ+7&VNw5QlMc1a|;"
        "N7<Ur#8p=w}mgt;9A09#EyKL"
    ),
    "XTXHVSYP2F": (
        "c-muNKm{yFY{8PE#ESIPJl&MkoXoP+B3+aJK){HsoE3;u7%%}75dQ@#MmCNaNe|GF1|Ze&2dIV>NsTa)ewdn"
        "6G&6ny^?=xEXzpNu=mE<k+Y1t7N3g+WrX$I7Aes4s8De*#Etdnx{ZMzn-Gpu*Gm@E%P&XmlUufH9_ktOrpBX"
        "9!(+di_-%#}+b^oAtra;3F<|YsT$$`ZGL)F0C3iAU9001j-N>K"
    ),
    "VJ4CM76ARU": (
        "c-muNKm{yFY@w2(#ESIPJl&MkoXoP+B3(n{|3JWqtezE!Qy4G-6A=FeDn>Ss8OaWyAq_yP0i=c%NsTa+W<*k"
        "xie|<ypdJuA4b2@eeZSD`1&OgE*kCi$k>oj$%zVKNaeJXHmjlRcOi=wWKfwSus`+3u8KG`Mw!hG}%kBj;LO("
        "N94CWV5*!_m82dVo9wKD}8elRzI07wob{vWCa=2n;=KmY)Orb>h"
    ),
    "GMLEHTJNTT": (
        "c-muNKm{yFY@w2(#ESIPJl&MkoXoP+B3(n1|3JWqtezE!Qy4G-6A=FeDn>Ss8OaWyAq_yP0i=c%NsTa+W<*k"
        "xie|<ypdJuA4b2@eeZSD`1&OgE*kCi$k>oj$%zVKNaeJXHmjlRcOi=wWKf!<n7I!j2-Gpp^p>3Dl3uc6VW~d"
        "m<FQBmd4OI_P_YZ1k3N-v+ZUO<297y~>R1M6nFh76*0H2Ubvj"
    ),
    "TV7WBR7QUI": (
        "c-muNKm{yFY{8PE#ESIPJl&MkoXoP+B3;w}K){HsoE3;u7%%}75dQ@#MmCNa$qJw$4M3^^q=pqqjWCpEL{gK"
        "AX2vg|9uPYX%^fg(ztHRjiLoQtU^CN^<T;Sce8CKHd!a3t1ITSmQ2j7J!2ma^`Cu~{p>9I9ztFbJ?gcYKKQm"
        "Me<`+=d{f4Rssrv`DGX)xcFgJk!NDd_aAF2lCR+t|^001qoN>l"
    ),
    "XM353ZDJNJ": (
        "c-muNKm{yFY{8PE#ESIPJl&MkoXoP+B3-lpK){HsoE3;u7%%}75dQ@#MmCNa$qJw$4M3^^q=pqqjWCpEL{gK"
        "AX2vg|9uPYX%^fg(ztHRjiLoQtU^CN^<T;Sce8CKHd!a3t1ITSmQ2j7J!GHx8cQQiVglvDIZI|5(W`urbs2I"
        "#Ips@Q5RS#144{B!$H2h$00s)X5Nc=xk4a}`DKY#!LN|{Q7"
    ),
    "ASIDD278PF": (
        "c-m!<%?iRm41~9TAib&2(W^JXR}pqCf(RB7k9}O9!PeFZBsiu6%MQC=k|81dt0cd^cgJU&u1!pr^CNZ5ZiX_"
        "(E1VdXDsVo4OZR3qXwu{AM=%vJ8}h~sj@eQ_W0ITmMveHB%W7)LuZVx4ILCe4*9XZjKL6$6Y>S+MSe}<TrqG"
        "=Yx*wT2>8z-Gvn(R{llNH}%V^m}U*v&9Bm"
    ),
    "NNWMTSWNJV": (
        "c-muNKm{yFZ0VAs#ESIPJl&L{{DS!6%#>84_{5Z~#N^bxlK()!h^&znh*KCa0TU4a1u8~1m>J13pdk%FssW^"
        "i6^la{k<_H3nehv#2gFW8a|aBhBe6M<)W2YcxU0~X%K>CB6V#nB`xvmZ!ERtcQj2UKBbpj!Xn6dF`W<BFKd4"
        "<P&@h3y1q48HAo2fDH83~A+ztW&$(TYy"
    ),
    "ZIA4EWLDNG": (
        "c-muNKm{yFZ1Iw!#ESIPJl&L{{DS!6%#>84_@czjoc}<;h^&bfh*KCa0W%Q)11e@h6N6a<G^7DYHGtGGV{rr"
        "{lA1q2HOP(w$+02WU^S^|_WT0s0kPB2+zJEfNNf%y^)G;$L2fRz<#PB36@z)035!{*NN!++h6T*MEMRlG>|Q"
        "V<^fN-mVD5yeXM)-d3p0>^enZWH=?BRnhc(QtFh76*0DqxK^8"
    ),
    "E8ZP22PJBI": (
        "c-muNKm{yFY}t~c#ESIPJl*1g%%a4c_~OizRHOLBl&r+$)Vz}aK){Hsl@*9n7%%}75dQ@#MmCxm$vU7R4M3^"
        "^q=prXQy7udq@tPe3#bRgPD67C45TBmIgr%9V1~G>(3Z;qWG@rcoiO_tu(QE#U_ep}0^C^K33DGPJbpv{4zl"
        "wf)UFh0n84fu0w6h%_<yJxm>Xek2LS*d9z!4"
    ),
    "EPDEPL3OVW": (
        "c-muNKm{yFY{`<M#ESIPJl*1g%%a4c_~OizRMYsP#LS%kK){HsjTMMf7%%}d5dQ-zW<nE#Sp_tt0Z27~)G%X"
        "l1|yQ1KR`9e&I8G@A=qFwsc8260_p*=)6m=s1L;U?4kYz2fSN&WF0|!x_y-k(c^KI*+(=?DH!woO0_I*8usL"
        "0JFPKr(g2iC&gsEqO+6@ackbizd&4K9$$sva|%&jm#fB*pd9ZAs"
    ),
    "HXWKNEYZMK": (
        "c-n1{(F(#a3`Mief%q-@;*&3ee^SbtO+^CE347e<`VETCL>q{+7fRFiHutmuznYnP*|olJkXGHkMRZ8KrV3q"
        "sCBl=t90IPL4@Y0|(a6edr;<m2f8{)$Y_>^-N#`a5PlI^M1X*T0IO%ccJ5tvZ4pn37x$)nMFV}gy*hy|4IW-"
        "T`^@jnBSF}lRDxdtvBfecSUok7hKT#HuoXP$eJ<6!;qBkG}Nq+"
    ),
    "7JOAGFVDRQ": (
        "c-n1H(F(#a4D411;<xCV555TgNhxbK6$v;e>~Wv#Hz+z2O(4!4gkIZg?i%NQF*AJGHnFP#SM9z52!OQ55<+!"
        "Fgj2X260Ac^$5_(UK*(&Tf-1Rx<Wx@*TPJVasYy>u&zfQ)S!Oga>T#zx%&SojMQ!-p=x_d;>%3j;*f*D)>gT"
        "5UCxbIu#>V(sjhA^m<nQeH60amP(JTzU<MTl@no+Ye-XxMqg#"
    ),
    "OCZBOT8AJ9": (
        "c-n1H!3x4K3~kpb;+J?4JbF?5lQLX32cux!z~jz->Apc_nv90Ux(A_Y@{+tnsb8eR-!wkEm*BR|#RFJy_;+W"
        "pMe7{Y_EzPvvp%cp4?@c>3$$GQ!=MdFPNEo3#wHy;9dXQzDlIr~<VdxYTTcGSfoRSXYsfDmt&CFmE5Yxvm^5"
        "Dx>(dZoys+G5KciEJTd>}A?DIJGW~$dA#yXjwgxP#E+UFJea6RSZtywGYK==akk5DQ"
    ),
    "M3Y4W7F5R4": (
        "c-muNKm{yFY}t~c#ESIPJl&L{{DS!6%#>84_@czjocOfFoE*ddK){Hsl@*9n7%%}d5dQ-zW<nE#SqC(v0Z27"
        "~)G%Xl3L}!5KR`9eP6WxZBiLXysc8260_p*=)6m=s1L;U?4kYz2fSN&WF0|!x_y-k(d6)@{S*%EIV1$MR%)K"
        "mNbGqzaFeCIcLd9V2gsEqO+6@ackbizd&4K9$$sva|%&jm#fB*nlKT9b"
    ),
    "KYDMT9PMV7": (
        "c-muNKm{yFZ26L+#ESIPJl*1g%%a4c_~OizRMYsP#LS%dw8Weo!~a0Qh^(0vh*KCa0W%Q)11e@h6N6a@G^7D"
        "YHGtGGV{r^4lA1q2HOP(x$+08YU^S^|_WT0s0kPB2+zJEfNNf%y^)G;$L2fRz<#PB36@z&g*)QBkVlX!_Lc;"
        ">)UKX%9U3M>+QPhIPVD5yeXM)-d3p0>^enZWH=?BRnhc(QtFh76*0NLqG2L"
    ),
    "9BSC9K42AV": (
        "c-n1HQ3}E^3|-fW;$0N|^GER}rMPqsO2Ik7&wYE+ok3-qjE2Rz2cc>5lDs5Ievt`(U03#AKv>o13cx_Xe>j1"
        "0w-CUaYnj8wRJQcSS?{+Wgp$2xXnFDvjn*MK9mRM)Hfiu_h@&U8DZzOoM{1_reDHe?jOIMChI}{D$|!`t5d0"
        "R4N%LjDJa#e03(H-06FODA1?$cFK957Ihk6xbtdsd^oXt0*eO|E-*Hcd3nzix{gfI5PQeX"
    ),
    "UMD6UMFA78": (
        "c-muNKm{yFY}t~c#ESIPJl&L{{DS!6%#>84_@czjocOfFoE)S7K){Hsl@*9n7%%}d5dQ-zW<nE#SqC(v0Z27"
        "~)G%Xl3L}!5KR`9eP6WwuAlP6vsc8260_p*=)6m=s1L;U?4kYz2fSN&WF0|!x_y-k(d6)@{S*%EIV1$MR%)K"
        "mNbGqzaFeCIcLd9V2gsEqO+6@ackbizd&4K9$$sva|%&iPa;Q;_!`AaJ"
    ),
    "8SFIY9OLFT": (
        "c-muNKm{yFZ26L+#ESIPJl*1g%%a4c_~OizRMYsP#LS%dw8WeoqyIp_h^(0vh*KCa0W%Q)11e@h6N6a@G^7D"
        "YHGtGGV{r^4lA1q2HOP(x$#EdqU^S^|_WT0s0kPB2+zJEfNNf%y^)G;$L2fRz<#PB36@z&g*)QBkVlX!_Lc;"
        ">)UKX%9U3M>+QPhIPVD5yeXM)-d3p0>^enZWH=?BRnhc(Qt3`pSt0NkTY2>"
    ),
    "E9DENXBUH4": (
        "c-n1HQ3}E^3~jdw!@DTrmp_U(DaEC8Pzu%we(u|o?hGo^bTlm11wzy0z2qfA{93`{b?f!L2DfU@9zcP^zdM0"
        "4H|M~rYg55SdEHoLw6)t0n&iC}=#}`l9DP7=mgHzYHtF!`0w$l)CK=|97_K?g$|)W(kj!}^C&VVvN>;PDWcV"
        "J*LGxw5JPt8O3-eueGdg9w1?eruK9576Pkb43q?7PjoJ}_i`@CWw;)fc)HE9*>9$)!=Qep"
    ),
    "9SJW2ZA42P": (
        "c-muNKm{yFY?+dx#ESIPJl&jJ-ISvIg81ablH`o|lG38Q)Rg}~z=*7q6^K(9FabyrNHMY)GZGDyZvavasc7="
        "QpcecA(yT~w!bmQK=}kj(2MnYmu{oe-g4i#B7BB(nLR&6}zd$h%n+c0s8BzTKwhN^0ACekYBpRj$<_A!C{06"
        "FJf!g^GY8OcSFOpjrpk}5(?Po%ABh2j}000r3O4a"
    ),
}
_FLAT: tuple[Pair, ...] = (
    Pair("flat_cross_switch", "JLD9WUDPN6", True,
         "verified by trail, deliver 20261207-231939",
         1, (-1, 3),
         "f79b5e54b77cf463f5667dc67ae543928c444510939430c69870360a168eb190", "RXIZOC6HAT"),
    Pair("flat_cannon_curves", "PEM5A8ZWZU", True,
         "verified by trail, deliver 20261207-231939",
         2, (-4, 5),
         "5e604925a81deb6f38a5f078876a915bb05055ce3c3be349e3e0604939f71de0", "ACDUHMUZKL"),
    Pair("flat_switches_threeway", "F5BOBXXB8A", True,
         "verified by trail, deliver 20261218-153247",
         3, (4, -6),
         "183ef0b87de7063f2fbe0d3eaf90ae5f2b7ed65e5bd217afb02d6a9bd87bdf85", "4N7PWOMKL7"),
    Pair("rails_cannon_threeway", "8PJZPHM8HP", True,
         "verified by trail, deliver 20261218-124530",
         4, (-3, 1),
         "563a7a47c1bc3820b2d4e9b2aeaae625ae8ca59e29893f661118ee9dd441e031", "X5KOC7DOAW"),
    Pair("rails_two_curves", "MUP3VGIHY4", True,
         "verified by trail, deliver 20261218-124530",
         5, (1, -2),
         "34fa7cb0bfa5b0ff652b1ccefc65e55c59b6de47c4401aff7fe74d2a81fee873", "7MDU2A6WI5"),
)
_LEVEL: tuple[Pair, ...] = (
    Pair("level_drop_cross@120", "PVCBBSSJ47", True,
         "verified by trail, deliver 20261218-125727",
         2, (-3, 5),
         "256928649d1edbf70cdcc5d8ace2e8c5d971ffe03123a47554bae2e29efed97f", "EATCBT7X7G"),
    Pair("level_drop_cross@180", "PVCBBSSJ47", True,
         "verified by trail, deliver 20261218-125727",
         3, (-5, 4),
         "582caec60322256a9cb2ada94b6b90ac4685c816aee5ca3800709341be50c291", "XLR2PX72ZA"),
    Pair("level_spiral_curve@120", "JQAOFUC5K8", True,
         "verified by trail, deliver 20261218-142035",
         2, (0, -5),
         "d676c3e1f88665beab98085f6ba482ae2df6a6ee81f9652c6e30373412ed0e5f", "NYY6VPYUWM"),
    Pair("level_spiral_curve@180", "JQAOFUC5K8", True,
         "verified by trail, deliver 20261218-142035",
         3, (3, -5),
         "b1cb2a11afbb17ee3c2a1c15014ac14d8a131cdd066ba18767cb54a7013835bd", "Q2Z9GQ6QBW"),
    Pair("level_funnel_switch@120", "3QVD26IUAY", True,
         "verified by trail, deliver 20261218-142035",
         2, (-5, 4),
         "731df3aa5ac411dd020cecb52d778a1a4a7a508e7156448c5368ff9333d7c88c", "WWJ8OBU9EK"),
    Pair("level_funnel_switch@180", "3QVD26IUAY", True,
         "verified by trail, deliver 20261218-142035",
         3, (-4, 0),
         "bf1218edf307258aa60220e0b6f8bd3e89b605d9ab89cd602dac8659a889fcf8", "AMZOSGFDGO"),
    Pair("level_planted_miss@240", "9SJW2ZA42P", False,
         "deliver's planted level miss: its CATCH lets the marble out away from the goal",
         4, (-4, 0),
         "a571371a11bc7f3b6cd49587286a21d1d4cea9b42239e8aade84671c22f736e8", "3H7NIDBHPC"),
)
_BUCKET: tuple[Pair, ...] = (
    Pair("bucket_WRHWR4OWJN", "WRHWR4OWJN", None,
         "the rules call it VALID, the camera did not see its goal; deliver 20261201-055747",
         2, (-3, 4),
         "4bd51ffaafb9f30a869184e1683284160a496a62e749cc2f9eef22012b101018", "SI7CVUGE7F"),
    Pair("bucket_5G54M37F4X", "5G54M37F4X", None,
         "the rules call it VALID, the camera did not see its goal; deliver 20261201-055747",
         2, (2, 1),
         "fced45b0047168a054d4a923410a65c1ea8fc4f4ee71d700aa617afb3371a91f", "KEFKLJ7PWO"),
    Pair("bucket_AE9JFGXT6M", "AE9JFGXT6M", None,
         "the rules call it VALID, the camera did not see its goal; deliver 20261201-062425",
         2, (-4, 6),
         "a620f48b296dda8829e55e179017af48948e4bf50949c643e4d447f8e63a9f23", "HVJME5FVCV"),
    Pair("bucket_FJ3Q3YSONC", "FJ3Q3YSONC", None,
         "the rules call it VALID, the camera did not see its goal; deliver 20261201-062425",
         2, (-5, 5),
         "1dfda131a167085ff2be582576197641e5e0a477007e47e884d07a9fbb14a326", "EBR8M8C8LL"),
    Pair("bucket_E6YBPSFZ9B", "E6YBPSFZ9B", None,
         "the rules call it VALID, the camera did not see its goal; deliver 20261201-065004",
         2, (-5, 5),
         "4824cfd8eaa5189ce8f3ba4d7c309039a1c96d1960a53e994e398a44b9e1cd7e", "AQNBHFD6BM"),
    Pair("bucket_MZUAK96LU6", "MZUAK96LU6", None,
         "the rules call it VALID, the camera did not see its goal; deliver 20261207-224309",
         2, (-3, 5),
         "fbab8ac9c2fc5ed3c5558d5bae35acb6b4e1c76a5c9fa627c2dd3b913a67bc1e", "YISEUA96ZJ"),
    Pair("bucket_XTXHVSYP2F", "XTXHVSYP2F", None,
         "the rules call it VALID, the camera did not see its goal; deliver 20261207-224309",
         2, (-3, 5),
         "07cc8240374f4b88f5c82f686c43294ef06ec915932172e38a6f87daed7bd321", "BWZO2ENQ9T"),
    Pair("bucket_VJ4CM76ARU", "VJ4CM76ARU", None,
         "the rules call it VALID, the camera did not see its goal; deliver 20261207-224309",
         2, (-3, 5),
         "a6724df092d7156a9a52fbd2d2cf3445d6248e72f917c0d1bece7b2a1002b3ca", "YT4A9TV4UK"),
    Pair("bucket_GMLEHTJNTT", "GMLEHTJNTT", None,
         "the rules call it VALID, the camera did not see its goal; deliver 20261207-224309",
         2, (-3, 5),
         "cf585cf9e31232bffd414abf8b3b9f3112276f7c40270d9ec4dfdad524a43576", "TN8JZOT7SO"),
    Pair("bucket_TV7WBR7QUI", "TV7WBR7QUI", None,
         "the rules call it VALID, the camera did not see its goal; deliver 20261207-231939",
         2, (-3, 5),
         "407d85bbe38b1fc12bd2774aa5e6d5fe44057d8053162e46280ff2da0e1b2acd", "NXES54XAFM"),
    Pair("bucket_XM353ZDJNJ", "XM353ZDJNJ", None,
         "the rules call it VALID, the camera did not see its goal; deliver 20261207-231939",
         2, (-3, 5),
         "7a5d48659fa6ceb28f6674a210f30d09934ee4295bfc541efe38e7be8da11311", "RIC8GKOU9D"),
    Pair("bucket_ASIDD278PF", "ASIDD278PF", None,
         "the rules call it VALID, the camera did not see its goal; deliver 20261218-142035",
         2, (-4, 6),
         "a6db12173bc60773e68b7f8733ce6b486e3ec115d0763d87b23031ef868ad1c6", "48OQNACVA2"),
)
_HEIGHT: tuple[Pair, ...] = (
    Pair("drop_side2_adjacent", "NNWMTSWNJV", True,
         "the suite's label, by burst and frames (s55-t26, t28)",
         2, (-3, 5),
         "7d50aac33016c50c3a4d1ac40f9310c4c68268654f6f284a8e6016e73e0c94a1", "V5DZNDXLPC"),
    Pair("drop_side2_rail", "ZIA4EWLDNG", False,
         "the suite's label, by burst and frames (s55-t26, t28)",
         2, (-4, 4),
         "76b07787b7b9ea599877d0d979f777097d6a94b0f8dbfa89204b1e494c983ef3", "OCAU7YPZEU"),
    Pair("spiral_side2_adjacent", "E8ZP22PJBI", True,
         "the suite's label, by burst and frames (s55-t26, t28)",
         2, (-3, 5),
         "4c8faec771c8777a8e06a214a2de78a89a3db95e865e8390369a55541c4fa8eb", "L8QWW8JVYF"),
    Pair("spiral_side5_rail", "EPDEPL3OVW", False,
         "the suite's label, by burst and frames (s55-t26, t28)",
         2, (-4, 4),
         "dde03fc4e5a3ff378827c56cb1b04384d250fca2777bd152c6e40a571263c927", "YAKZK3KVA9"),
    Pair("three_entrance_funnel_side2_adjacent", "HXWKNEYZMK", True,
         "the suite's label, by burst and frames (s55-t26, t28)",
         2, (-3, 5),
         "7eb58d217723e3bd9c7e3eaa0973e22bb211e8cd31891878c17cea98b0b6dcc7", "E3VPDI9NDI"),
    Pair("three_entrance_funnel_side4_adjacent", "7JOAGFVDRQ", True,
         "the suite's label, by burst and frames (s55-t26, t28)",
         2, (-3, 5),
         "520c4eb1754978431c66ff564c9f24b05307506a71ecf8033ecb7401e84a1fae", "MMHCZVEDN6"),
    Pair("three_entrance_funnel_side0_rail", "OCZBOT8AJ9", False,
         "the suite's label, by burst and frames (s55-t26, t28)",
         2, (-4, 4),
         "df360ab5397cd322ce9aef1039d90fd93b1244b1f7961aa2a98aeb02ee206b8b", "F5WFRCWE6I"),
    Pair("drop_side2_rail_fall1", "M3Y4W7F5R4", True,
         "the suite's label, by burst and frames (s55-t26, t28)",
         2, (-4, 4),
         "95f5dad19599462500cbdd0d2d6c62ca5c42c65673291985b5e5d54a3fd5c24e", "T2N64WYQPI"),
    Pair("spiral_side5_rail_fall1", "KYDMT9PMV7", True,
         "the suite's label, by burst and frames (s55-t26, t28)",
         2, (-4, 4),
         "ac1568ee6f9fbbe72e69c577bfb2fa914af9409d9425a2333b775eeb2b3a7ec7", "285M2DOGQR"),
    Pair("three_entrance_funnel_side0_rail_fall1", "9BSC9K42AV", True,
         "the suite's label, by burst and frames (s55-t26, t28)",
         2, (-4, 4),
         "e2e70a10dc7893c7cea4e7f9f127ea302fad1542b3d26b0b956caf90f7952dc2", "P2SRG34ZUM"),
    Pair("drop_side2_rail_fall2", "UMD6UMFA78", True,
         "the suite's label, by burst and frames (s55-t26, t28)",
         2, (-4, 4),
         "ecbfeca9d8e8fad6254485599fc06efce6320449ee6b70f90ebe439dd8b45b3a", "LMI73AMW2Z"),
    Pair("spiral_side5_rail_fall2", "8SFIY9OLFT", True,
         "the suite's label, by burst and frames (s55-t26, t28)",
         2, (-4, 4),
         "44f0ddbc7e372543cfbafba7675c08c371c4be184cd99367cae5a349e41e27cb", "B5F4WDFCRL"),
    Pair("three_entrance_funnel_side0_rail_fall2", "E9DENXBUH4", True,
         "the suite's label, by burst and frames (s55-t26, t28)",
         2, (-4, 4),
         "6d12117804983267050b304d212c9ba03cdb0cbb952a653bae490bf3720f97fa", "NWE6JK2ZGV"),
)
_PAIR_RULE = (
    "An original that does not read as it is known to voids its pairs: it says nothing "
    "about a twin. A twin the reader cannot tell, or that never played, is no pass: only "
    "a twin read finished can stand in for its original."
)
# scripts/night_plans/s59-twins.json plays each board in one round (`night_plan`).
BOARDS: tuple[TwinBoard, ...] = (
    TwinBoard(
        "controls-flat", True, _FLAT,
        "Each pair is a course handed out verified, flat or with rails, and a twin: the "
        "same course turned on the board (60, 120, 180, 240 and 300 degrees, one angle per "
        "course), the original played just before its twin. Declared for every pair: both "
        "finish, one trail ending in the goal. A twin that reads missed, or whose play "
        "button is pale, beside an original that finished says a turn changes what the app "
        "plays or what the reader reads: twins verify nothing. " + _PAIR_RULE,
    ),
    TwinBoard(
        "controls-level", True, _LEVEL,
        "Three originals are level courses handed out verified (a DROP, a SPIRAL, the "
        "funnel, each over a CATCH), each played just before its two twins: one turned 120 "
        "degrees, one 180. Declared for each of those pairs: both finish, the trail out of "
        "the CATCH ending in the goal. The fourth original is deliver's planted level miss "
        "(9SJW2ZA42P, its goal in view), played before its twin at 240 degrees. Declared: "
        "both read missed, a trail ending outside the goal; a twin that reads finished there "
        "says a turn can make a finish, and twins verify nothing. At 120 and 240 degrees the "
        "level keeps its three corners (NE, W, SE). At 180 it stands on the other three (SW, "
        "E, NW), where no course built here has stood. A pale play button on the 180 twins "
        "alone says the app refuses a level on those corners: then only twins at 120 and "
        "240 degrees can "
        "verify. A twin that reads missed beside an original that finished says the turn "
        "changes the play: no level twin verifies anything, and every course in the "
        "goal-hidden bucket is a level course. " + _PAIR_RULE,
    ),
    TwinBoard(
        "bucket", False, _BUCKET,
        "Each code is a twin of a deliver course in the goal-hidden bucket: the rules "
        "call the original VALID and the camera could not see its goal. In the twin the "
        "reader sees the goal. Declared for every twin: finished, a trail ending in the "
        "goal. This round counts only if every pair of controls-level at the twin's angle "
        "passed. With the controls passed, a twin that reads finished is the first sight "
        "of its original's ending, and a twin that reads missed says the original misses "
        "too: the rules pass a course that does not finish. A pale button, no run or a "
        "twin the reader cannot tell verifies nothing.",
    ),
    TwinBoard(
        "height", False, _HEIGHT,
        "Each code is a twin of a height board whose goal is hidden and whose ending is "
        "known from the burst and the frames (s55-t26, t28). Declared: the twins of the 10 "
        "known finishes read finished. The twins of the 3 known misses (drop_side2_rail, "
        "spiral_side5_rail, three_entrance_funnel_side0_rail: a rail rising 1, the marble "
        "bounces back) read missed or cannot tell, never finished. A known miss whose twin "
        "reads finished says a twin can finish where its original does not: twins verify "
        "nothing. A known finish whose twin reads missed says a turn changes the play, or "
        "the old label was wrong. A pale button or no run says nothing.",
    ),
)


def board(name: str) -> TwinBoard:
    return next(b for b in BOARDS if b.name == name)


def night_plan() -> list[dict[str, object]]:
    """The night's probe rounds, one per board, controls first."""
    return [
        {"name": f"twins-{b.name}", "probe": b.codes(), "runs": 1,
         "judge": f"scripts.probe_twins --judge {b.name}", "declared": b.declared}
        for b in BOARDS
    ]


def boards_report(upload: bool = False) -> list[str]:
    """One line per pair: the twin built from the pinned original, held to its pinned
    sha256, and whether it is legal and in view. With `upload`, a twin with no code yet
    that passes all of that is uploaded, and its line carries the new code to pin."""
    out = []
    for b in BOARDS:
        for pair in b.pairs:
            twin = pair.twin()
            data = serialize_course(twin.course) if twin.course is not None else b""
            sha = hashlib.sha256(data).hexdigest()
            try:
                hidden = hidden_goals(pair.original())
            except TrailUnreadableError as exc:
                sight = f"not read ({exc})"
            else:
                sight = "goal in view" if hidden is None else f"goal {hidden[0]}"
            code = pair.twin_code
            ready = twin.visible and sha == pair.twin_sha256
            if upload and code is None and ready:
                from traxgen.uploader import upload_course_with_retry

                code, _attempts = upload_course_with_retry(data)
            state = "in view" if twin.visible else "; ".join((*twin.illegal, *twin.unseen))
            out.append(f"{b.name}/{pair.name}: original {pair.code} ({sight}); twin at "
                       f"{pair.turn}, {len(data)} B sha256 {sha} (pinned: "
                       f"{sha == pair.twin_sha256}); {state}; code {code}")
    return out


# --- The judge ---------------------------------------------------------------------------

FRAMES_ROOT = Path(DEFAULT_SCREENSHOT_DIR) / "finish_frames"
PALE = "inactive"  # the play button's reading when the app refuses the layout (#57)
WORDS = {True: "finished", False: "missed", None: "cannot tell"}


def reading_of(course: Course, run: Path | None) -> tuple[str, str]:
    """One played run by the trail reader: finished, missed or cannot tell, and why; or
    refused (a pale play button) or no run."""
    from traxgen.trail import read_run

    if run is None:
        return "no run", "no frames on disk"
    meta = json.loads((run / "frames.json").read_text())
    frames = int(meta.get("frames") or 0)
    if placement_of(meta) == PALE:
        return "refused", "a pale play button"
    if "error" in meta or not frames:
        return "no run", str(meta.get("error", "no frames"))
    after = [(run / f"after_{i:02d}.png").read_bytes() for i in range(frames)]
    trail = read_run((run / "before.png").read_bytes(), after, course)
    return WORDS[trail.finished], (f"{trail.reason}; burst {meta.get('finish')}, "
                                   f"{meta.get('finish_sparkles')} sparkles [{run.name}]")


def pair_verdict(known: bool | None, original: str | None, twin: str) -> str:
    """What one pair's readings say. `original` is the replayed original's reading, None
    where the round does not replay it."""
    if original is not None and original != WORDS[known]:
        return "VOID: the original did not read as it is known to"
    if twin not in ("finished", "missed"):
        return "NO READING of the twin"
    if known is None:
        return {"finished": "the twin FINISHED: the first sight of this course's ending",
                "missed": "the twin MISSED: the rules pass a course whose twin misses"}[twin]
    return "SAME as the original" if twin == WORDS[known] else "DIFFERENT from the original"


def judge(name: str, frames_root: Path = FRAMES_ROOT) -> list[str]:
    """One line per pair of board `name`: the original (replayed, or as it is known)
    against its twin's newest run, by the trail reader; and what was declared."""
    from scripts.probe_trail_cases import newest_run

    b = board(name)
    out = [f"{b.name}: {b.declared}"]
    for pair in b.pairs:
        twin = pair.twin()
        if twin.course is None or \
                hashlib.sha256(serialize_course(twin.course)).hexdigest() != pair.twin_sha256:
            out.append(f"{pair.name}: the twin no longer builds to its pinned sha256")
            continue
        was = f"known {WORDS[pair.known]} ({pair.how})"
        replayed = None
        if b.replay:
            replayed, why = reading_of(pair.original(), newest_run(frames_root / pair.code))
            was += f", replayed: {replayed} ({why})"
        now, why = ("no run", "not uploaded") if pair.twin_code is None else reading_of(
            twin.course, newest_run(frames_root / pair.twin_code))
        out.append(f"{pair.name}: original {pair.code} {was}; twin {pair.twin_code}: {now} "
                   f"({why}) -> {pair_verdict(pair.known, replayed, now)}")
    return out


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--search", type=int, metavar="STRIDE",
                        help="count over every STRIDE-th level route of the search")
    parser.add_argument("--boards", action="store_true", help="the pairs only, no counts")
    parser.add_argument("--upload", action="store_true", help="upload twins with no code yet")
    parser.add_argument("--judge", metavar="BOARD", choices=[b.name for b in BOARDS])
    args = parser.parse_args(argv)
    if args.judge:
        print("\n".join(judge(args.judge)))
        return 0
    if args.boards or args.upload:
        print("\n".join(boards_report(args.upload)))
        return 0
    print("\n".join(pieces_report()))
    if args.search:
        courses, walked, checked = search_courses(args.search)
        head = (f"THE SEARCH (level routes, max-pieces 3, max-rails 1; every {args.search} of "
                f"{walked} walked, {checked} checked, {len(courses)} VALID)")
        print("\n".join(tally_report(head, tally(courses), lines=False)))
        return 0
    courses = disk_courses()
    print("\n".join(tally_report(f"ON DISK ({len(courses)} courses with a judged run)",
                                 tally(courses))))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
