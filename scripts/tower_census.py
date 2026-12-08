# Path: traxgen/scripts/tower_census.py
"""What stacker towers block in the track checker, and what modelling them would take (s58-t61).

    uv run python -m scripts.tower_census               # every count in the proposal
    uv run python -m scripts.tower_census --root DIR    # another corpus folder

Zero renders. Reads the app-saved courses `scripts.audit_checker_corpus` reads
(each GUID once, traxgen's own upload left out) and prints:

1. How towers are used: how many, how they stack, what stands on top, and how a
   marble reaches the tile on top (a rail end at the tower, or a tile beside it at
   the same height).
2. Every reason the checker would refuse each course, not only the first, on
   s58-t16's reading (baseplates at -0.2 read as 0, only drop pieces refused on
   pillar tops) with towers modelled: a tile on a run of towers stands on them as
   it would on stackers, each tower 14 small stackers tall (`heights.TOWER_SMALL`),
   and a rail end that names the top tower meets that tile. `collapse_towers` is
   that model, written as a change to the course, so the real `check_course` can
   walk it.
3. How many tracks reach the walk as rules are added in order: s58-t42's two
   measured rules and then towers first, then the rule that lets the most in; the
   same by courses alone; and the same for tracks built only from kinds in Colby's
   set. Courses with no STARTER and no goal (towers and walls only) are not tracks.
4. What the walk says about tower tracks under what-ifs (`what_if_walk`).
5. The corpus's own reading of a tower's height: STRAIGHT rails past their limit,
   and rails exactly at it, if a tower were 10 to 18 small stackers tall (D128's
   method).

A course "reaches the walk" when no whole-course refusal stops it. That is the
most any rule about towers can do; the walk may still stop on a step nothing has
measured. `check_agreement` holds the census to the checker: on every course, the
census finds no reason exactly when `check_course` gets into the walk.
"""

from __future__ import annotations

import argparse
import dataclasses
import re
from collections import Counter
from collections.abc import Iterable, Iterator, Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from unittest.mock import patch

from scripts.audit_checker_corpus import (
    CORPUS,
    GOALS,
    STOP_RULES,
    Audited,
    grounded,
    pillar_tops_allowed,
    read_corpus,
    small_as_large,
)
from traxgen import track_graph
from traxgen.domain import (
    CellConstructionData,
    Course,
    LayerConstructionData,
    RailConstructionExitIdentifier,
    TileTowerTreeNodeData,
)
from traxgen.graph import PlacedTile, placed_tiles
from traxgen.heights import SMALL_HEIGHT, TOWER_SMALL, TOWERS, tile_base, tile_heights
from traxgen.hex import HexVector
from traxgen.inventory import PRO_VERTICAL_STARTER_SET
from traxgen.plates import is_on_plate
from traxgen.track_graph import (
    DROP_ENTRANCES,
    LEVEL_DROP_GAP,
    LEVEL_KINDS,
    PIECE_RULES,
    RAIL_MAX_DROP,
    RAIL_PIECES,
    RAIL_PORT_Y,
    RAIL_REFUSED,
    TrackStatus,
    TrackVerdict,
    check_course,
)
from traxgen.types import LayerKind, RailKind, TileKind

# Tree nodes that hold other tiles up and carry no marble themselves.
SUPPORTS = TOWERS | {TileKind.DOUBLE_BALCONY, TileKind.LIGHT_BASE}
TOWERS_LABEL = "towers"
SUPPORT_LABELS: Mapping[TileKind, str] = {
    TileKind.STACKER_TOWER_CLOSED: TOWERS_LABEL,
    TileKind.STACKER_TOWER_OPENED: TOWERS_LABEL,
    TileKind.DOUBLE_BALCONY: "double balconies",
    TileKind.LIGHT_BASE: "light bases",
}
NOT_A_TRACK = "no STARTER and no goal: not a track"
# Measured tonight and waiting on branch s58-t42 (s58-t29): rules the order starts from.
S58_T42 = ("rails at THREEWAY", "a SPIRAL 6 above its CATCH")
COLBYS_KINDS = frozenset(PRO_VERTICAL_STARTER_SET.tiles)
# His set's towers and double balconies are structural pieces, counted outside `tiles`.
COLBYS_NODES = COLBYS_KINDS | TOWERS | {TileKind.DOUBLE_BALCONY}
COLBYS_RAILS = frozenset(PRO_VERTICAL_STARTER_SET.rails)


def colbys_kinds_only(course: Course) -> bool:
    """Every piece, rail and level a kind the PRO Vertical Starter-Set holds (counts ignored)."""
    return (all(t.kind in COLBYS_NODES for t in placed_tiles(course))
            and all(r.rail_kind in COLBYS_RAILS for r in course.rail_construction_data)
            and all(la.layer_kind is not LayerKind.SMALL_LAYER
                    for la in course.layer_construction_data))


# --- towers in a course ----------------------------------------------------------------

@dataclass(frozen=True)
class Stack:
    """A run of stacker towers, one on another, and the first node above them that is not one."""

    layer: LayerConstructionData
    cell: CellConstructionData
    under: str  # what the lowest tower stands on: a layer kind, or the supporting node's kind
    towers: tuple[TileTowerTreeNodeData, ...]  # lowest first
    top: TileTowerTreeNodeData | None

    @property
    def top_kind(self) -> TileKind | None:
        return None if self.top is None else self.top.construction_data.kind

    @property
    def carries_a_tile(self) -> bool:
        """A track piece stands on the towers (not nothing, and not a balcony or light base)."""
        return self.top is not None and self.top_kind not in SUPPORTS

    @property
    def raise_small(self) -> int:
        """Small stackers from the stack's surface to the top tile's base, towers 14 tall."""
        return sum(t.construction_data.height_in_small_stacker + TOWER_SMALL for t in self.towers)


def _chain(node: TileTowerTreeNodeData) -> tuple[tuple[TileTowerTreeNodeData, ...],
                                                 TileTowerTreeNodeData | None]:
    """The towers from `node` up, each on the one below, and what stands on the last."""
    towers = []
    while node.construction_data.kind in TOWERS:
        towers.append(node)
        if len(node.children) != 1:
            # No corpus tower has more than one child; with none, nothing stands on it.
            return tuple(towers), None
        node = node.children[0]
    return tuple(towers), node


def stacks(course: Course) -> Iterator[Stack]:
    """Every run of towers whose lowest tower stands on a layer cell or on another kind of node."""
    for layer in course.layer_construction_data:
        for cell in layer.cell_construction_datas:
            todo: list[tuple[TileTowerTreeNodeData, TileTowerTreeNodeData | None]] = [
                (cell.tree_node_data, None)
            ]
            while todo:
                node, parent = todo.pop()
                if node.construction_data.kind in TOWERS and (
                    parent is None or parent.construction_data.kind not in TOWERS
                ):
                    towers, top = _chain(node)
                    under = (layer.layer_kind.name if parent is None
                             else parent.construction_data.kind.name)
                    yield Stack(layer, cell, under, towers, top)
                todo.extend((child, node) for child in node.children)


def collapse_towers(course: Course) -> Course:
    """The tower model, as a course the checker can walk.

    A run of towers rooted in a layer cell becomes the tile on top of it, standing on
    the towers' height in stackers (each tower 14 plus the stackers under it); a run
    with nothing on top leaves the cell empty, since it carries no marble. A rail end
    that names the top tower now names that cell. Runs topped by a balcony or light
    base, and runs standing on one, are left alone: those pieces have refusals of their own.
    """
    renamed: dict[int, tuple[int, HexVector]] = {}
    layers = []
    for layer in course.layer_construction_data:
        cells = []
        for cell in layer.cell_construction_datas:
            root = cell.tree_node_data
            if root.construction_data.kind not in TOWERS:
                cells.append(cell)
                continue
            towers, top = _chain(root)
            if top is None:
                continue
            if top.construction_data.kind in SUPPORTS:
                cells.append(cell)
                continue
            raised = sum(t.construction_data.height_in_small_stacker + TOWER_SMALL for t in towers)
            data = dataclasses.replace(
                top.construction_data,
                height_in_small_stacker=raised + top.construction_data.height_in_small_stacker,
            )
            cells.append(dataclasses.replace(
                cell, tree_node_data=dataclasses.replace(top, construction_data=data)
            ))
            retainer = towers[-1].construction_data.retainer_id
            if retainer is not None:
                renamed[retainer] = (layer.layer_id, cell.local_hex_position)
        layers.append(dataclasses.replace(layer, cell_construction_datas=tuple(cells)))

    def end(e: RailConstructionExitIdentifier) -> RailConstructionExitIdentifier:
        if e.retainer_id not in renamed:
            return e
        layer_id, local = renamed[e.retainer_id]
        return dataclasses.replace(e, retainer_id=layer_id, cell_local_hex_pos=local)

    rails = tuple(
        dataclasses.replace(r, exit_1_identifier=end(r.exit_1_identifier),
                            exit_2_identifier=end(r.exit_2_identifier))
        for r in course.rail_construction_data
    )
    return dataclasses.replace(course, layer_construction_data=tuple(layers),
                               rail_construction_data=rails)


def has_towers(course: Course) -> bool:
    return any(True for _ in stacks(course))


def tower_retainers(course: Course) -> frozenset[int]:
    return frozenset(
        t.construction_data.retainer_id for s in stacks(course) for t in s.towers
        if t.construction_data.retainer_id is not None
    )


# --- the readings ----------------------------------------------------------------------

def s58_t16(course: Course) -> Course:
    """s58-t16's checker fixes, as changes to the course: baseplates at 0, and pillars
    under anything but a drop piece removed."""
    return pillar_tops_allowed(grounded(course))


def modelled(course: Course) -> Course:
    """s58-t16's reading, with towers modelled."""
    return s58_t16(collapse_towers(course))


# --- every reason the checker would refuse a course ------------------------------------

def blockers(course: Course) -> frozenset[str]:
    """Every whole-course reason the checker, with towers modelled, would refuse `course`;
    plus "towers" if it holds any. Empty means `check_course` gets into the walk."""
    labels = set(_whole_course(modelled(course), tower_retainers(course)))
    if has_towers(course):
        labels.add(TOWERS_LABEL)
    return frozenset(labels)


def _whole_course(course: Course, towers: frozenset[int] = frozenset()) -> Iterator[str]:
    """Each reason `check_course` refuses a course before the walk, in its own words' order,
    collected instead of stopping at the first. `towers`: retainers that were towers."""
    kinds = {la.layer_id: la.layer_kind for la in course.layer_construction_data}
    levels = {la.layer_id for la in course.layer_construction_data
              if la.layer_height != 0.0 and la.layer_kind in LEVEL_KINDS}
    for pillar in course.pillar_construction_data:
        if pillar.upper_layer_id not in levels:
            yield ("small levels" if kinds.get(pillar.upper_layer_id) is LayerKind.SMALL_LAYER
                   else "pillars holding no level")
    if any(w.balcony_construction_datas for w in course.wall_construction_data):
        yield "balconies"
    stacked: set[tuple[int, HexVector]] = set()
    for layer in course.layer_construction_data:
        if layer.layer_height != 0.0 and layer.layer_id not in levels:
            yield ("small levels" if layer.layer_kind is LayerKind.SMALL_LAYER
                   else f"raised {layer.layer_kind.name}")
        for cell in layer.cell_construction_datas:
            todo = [cell.tree_node_data]
            while todo:
                node = todo.pop()
                if node.children:
                    stacked.add((layer.layer_id, cell.local_hex_position))
                    kind = node.construction_data.kind
                    yield SUPPORT_LABELS.get(kind, f"{kind.name} with a tile on it")
                todo.extend(node.children)

    tiles = list(placed_tiles(course))
    tops = {(p.upper_layer_id, p.upper_cell_local_position)
            for p in course.pillar_construction_data}
    for t in tiles:
        if (t.layer_id, t.local_pos) in tops:
            yield "drop pieces on pillar tops"
    cells = _cells(course, tiles, stacked)
    yield from cells.reasons
    by_cell, below = cells.by_cell, cells.below
    for key, t in by_cell.items():
        if t.kind in DROP_ENTRANCES and key not in below:
            yield f"a {t.kind.name} with no CATCH below"
    for kind in sorted({t.kind for t in tiles} - PIECE_RULES.keys(), key=lambda k: k.name):
        yield SUPPORT_LABELS.get(kind, f"a rule for {kind.name}")
    starters = [t for t in tiles if t.kind is TileKind.STARTER]
    if not starters and not any(t.kind in GOALS for t in tiles):
        yield NOT_A_TRACK
    elif not starters:
        yield "no STARTER (another launcher)"
    elif len(starters) > 1:
        yield "several STARTERs"
    elif not is_on_plate(starters[0].layer_kind, starters[0].local_pos):
        yield "a starter off its plate"
    yield from _rail_reasons(course, by_cell, below, towers)


@dataclass(frozen=True)
class Cells:
    """World cells as the checker reads them: the top tile, a CATCH under a drop piece, heights."""

    by_cell: dict[tuple[int, int], PlacedTile]
    below: dict[tuple[int, int], PlacedTile]
    height: dict[tuple[TileKind, tuple[int, int]], int]
    reasons: tuple[str, ...]

    def of(self, tile: PlacedTile) -> int:
        return self.height.get((tile.kind, (tile.world_pos.y, tile.world_pos.x)), 0)


def _cells(course: Course, tiles: Sequence[PlacedTile],
           stacked: set[tuple[int, HexVector]]) -> Cells:
    """`check_course`'s cell pass; cells already refused as stacked are left out."""
    height = {(k, cell): h for k, cell, h in tile_heights(course)}

    def h(t: PlacedTile) -> int:
        return height.get((t.kind, (t.world_pos.y, t.world_pos.x)), 0)

    by_cell: dict[tuple[int, int], PlacedTile] = {}
    below: dict[tuple[int, int], PlacedTile] = {}
    reasons = []
    for t in sorted(tiles, key=lambda t: -h(t)):
        if (t.layer_id, t.local_pos) in stacked:
            continue
        key = (t.world_pos.y, t.world_pos.x)
        if key not in by_cell:
            by_cell[key] = t
            continue
        upper = by_cell[key]
        if key in below or upper.kind not in DROP_ENTRANCES or t.kind is not TileKind.CATCH:
            reasons.append("two tiles in one cell")
            continue
        gap = h(upper) - h(t)
        if gap != LEVEL_DROP_GAP:
            reasons.append(f"a {upper.kind.name} {gap} above its CATCH")
        below[key] = t
    return Cells(by_cell, below, height, tuple(reasons))


def rail_beside_heights(course: Course) -> Counter:
    """Where a STRAIGHT rail leaves a cell by a side with a piece beside it there (the
    checker's "a rail and a piece beside it"), the rail end's height against that piece's:
    `same`, `rail higher` or `rail lower`, in small stackers, on the modelled course."""
    flat = modelled(course)
    cells = _cells(flat, list(placed_tiles(flat)), set())
    layers = {la.layer_id: la.world_hex_position for la in flat.layer_construction_data}
    levels = {la.layer_id for la in flat.layer_construction_data if la.layer_kind in LEVEL_KINDS}
    out: Counter = Counter()
    for rail in flat.rail_construction_data:
        if rail.rail_kind is not RailKind.STRAIGHT:
            continue
        for end in (rail.exit_1_identifier, rail.exit_2_identifier):
            if end.retainer_id not in layers:
                continue
            at = layers[end.retainer_id] + end.cell_local_hex_pos
            nxt = at.neighbor((2 - end.side_hex_rot) % 6)
            beside = cells.by_cell.get((nxt.y, nxt.x))
            near = next((t for t in (cells.by_cell.get((at.y, at.x)), cells.below.get((at.y, at.x)))
                         if t is not None and (t.layer_kind in LEVEL_KINDS)
                         == (end.retainer_id in levels)), None)
            if beside is None or near is None:
                continue
            rail_h = cells.of(near) + (end.exit_local_pos_y - RAIL_PORT_Y) / SMALL_HEIGHT
            diff = rail_h - cells.of(beside)
            out["same" if abs(diff) < 0.5 else "rail higher" if diff > 0 else "rail lower"] += 1
    return out


def _rail_reasons(
    course: Course,
    by_cell: Mapping[tuple[int, int], PlacedTile],
    below: Mapping[tuple[int, int], PlacedTile],
    towers: frozenset[int],
) -> Iterator[str]:
    """`track_graph._rails` and the checks after it, every rail rather than the first."""
    layers = {la.layer_id: la.world_hex_position for la in course.layer_construction_data}
    levels = {la.layer_id for la in course.layer_construction_data if la.layer_kind in LEVEL_KINDS}
    seen: set[tuple[tuple[int, int], int]] = set()
    ends: list[tuple[tuple[int, int], bool]] = []
    for rail in course.rail_construction_data:
        if rail.rail_kind is not RailKind.STRAIGHT:
            yield f"{rail.rail_kind.name} rails"
            continue
        world = []
        for end in (rail.exit_1_identifier, rail.exit_2_identifier):
            if end.retainer_id not in layers:
                yield ("rail ends on a tower with no tile on it" if end.retainer_id in towers
                       else "rail ends on a balcony or light base")
                continue
            if abs(end.exit_local_pos_y - RAIL_PORT_Y) > 0.01:
                yield "rail ends above a ground port"
            at = layers[end.retainer_id] + end.cell_local_hex_pos
            world.append((at, (2 - end.side_hex_rot) % 6, end.retainer_id in levels))
        if len(world) != 2:
            continue
        (a, _, _), (b, _, _) = world
        if a.distance_to(b) not in RAIL_MAX_DROP:
            yield "rails not 2 to 4 cells long"
        for at, side, up in world:
            key = ((at.y, at.x), side)
            if key in seen:
                yield "two rails at one side"
            seen.add(key)
            ends.append((key[0], up))
    for cell, up in ends:
        tile = next((t for t in (by_cell.get(cell), below.get(cell))
                     if t is not None and (t.layer_kind in LEVEL_KINDS) == up), None)
        if (tile is not None and tile.kind in PIECE_RULES
                and tile.kind not in RAIL_PIECES | RAIL_REFUSED):
            yield f"rails at {tile.kind.name}"
    for cell, tile in by_cell.items():
        for side in range(6):
            nxt = tile.world_pos.neighbor(side)
            if (nxt.y, nxt.x) in by_cell and (cell, side) in seen:
                yield "a rail and a piece on one side"


# --- holding the census to the checker -------------------------------------------------

# Refused at the launch, once the walk has its starter: the switch's two-marble guard.
AT_LAUNCH = "marbles on a course with a switch"


def refused_before_walk(verdict: TrackVerdict) -> bool:
    """UNMEASURED for a whole-course reason, before the walk launches."""
    return (verdict.status is TrackStatus.UNMEASURED and verdict.at is None
            and AT_LAUNCH not in verdict.reason)


def check_agreement(courses: Iterable[Audited]) -> list[str]:
    """Courses where the census and `check_course` disagree on whether the walk is reached."""
    out = []
    for a in courses:
        census_says = not (blockers(a.course) - {TOWERS_LABEL})
        checker_says = not refused_before_walk(check_course(modelled(a.course)))
        if census_says != checker_says:
            out.append(a.code)
    return out


# --- rules in order --------------------------------------------------------------------

@dataclass(frozen=True)
class Step:
    """One rule added: how many more courses reach the walk, and how many in all."""

    label: str
    courses_holding: int
    new: int
    total: int


def rules_in_order(
    blocked: Mapping[str, frozenset[str]], first: Sequence[str] = (), steps: int = 12
) -> list[Step]:
    """Add `first`, then each time the rule that lets the most courses reach the walk (ties,
    and steps that let none, go to the rule the most still-refused courses need)."""
    added: set[str] = set()
    reached = {c for c, b in blocked.items() if not b}
    out: list[Step] = []
    for i in range(steps):
        waiting = {c: b - added for c, b in blocked.items() if c not in reached}
        need = Counter(label for b in waiting.values() for label in b)
        if not need:
            break
        if i < len(first):
            label = first[i]
        else:
            frees = Counter(next(iter(b)) for b in waiting.values() if len(b) == 1)
            label = max(need, key=lambda k: (frees[k], need[k], k))
        added.add(label)
        new = {c for c, b in waiting.items() if b <= {label}}
        reached |= new
        out.append(Step(label, need[label], len(new), len(reached)))
    return out


# --- what the corpus says about a tower's height ----------------------------------------

@dataclass(frozen=True)
class RailEndHeight:
    """A rail end's height as `fixed + towers * T`, T a tower's height in small stackers."""

    fixed: float
    towers: int


def rail_heights(course: Course) -> list[tuple[int, RailEndHeight, RailEndHeight]]:
    """Every STRAIGHT rail whose two ends meet a tile, as (length, end, end).

    The validator's reading (`validator._rail_end_heights`): an end naming a layer cell
    meets the cell's one tile; an end naming a tower meets the tower's one child. Its
    port's height on that tile is added."""
    layers = {la.layer_id: la.world_hex_position for la in course.layer_construction_data}
    retainers: dict[int, HexVector] = dict(layers)
    at: dict[tuple[int, int, int], RailEndHeight] = {}
    for layer in course.layer_construction_data:
        base = tile_base(layer)
        for cell in layer.cell_construction_datas:
            local = cell.local_hex_position
            nodes: list[tuple[TileTowerTreeNodeData, float, int]] = []
            todo = [(cell.tree_node_data, float(base), 0)]
            while todo:
                node, below, k = todo.pop()
                data = node.construction_data
                fixed = below + data.height_in_small_stacker
                nodes.append((node, fixed, k))
                if data.kind in TOWERS and data.retainer_id is not None:
                    retainers[data.retainer_id] = layer.world_hex_position + local
                    if len(node.children) == 1:
                        child = node.children[0].construction_data
                        at[(data.retainer_id, 0, 0)] = RailEndHeight(
                            fixed + child.height_in_small_stacker, k + 1)
                top_k = k + (1 if data.kind in TOWERS else 0)
                todo.extend((child, fixed, top_k) for child in node.children)
            if len(nodes) == 1:
                _, fixed, k = nodes[0]
                at[(layer.layer_id, local.y, local.x)] = RailEndHeight(fixed, k)
    out = []
    for rail in course.rail_construction_data:
        if rail.rail_kind is not RailKind.STRAIGHT:
            continue
        a, b = rail.exit_1_identifier, rail.exit_2_identifier
        if a.retainer_id not in retainers or b.retainer_id not in retainers:
            continue
        length = (retainers[a.retainer_id] + a.cell_local_hex_pos).distance_to(
            retainers[b.retainer_id] + b.cell_local_hex_pos)
        ha = at.get((a.retainer_id, a.cell_local_hex_pos.y, a.cell_local_hex_pos.x))
        hb = at.get((b.retainer_id, b.cell_local_hex_pos.y, b.cell_local_hex_pos.x))
        if length not in RAIL_MAX_DROP or ha is None or hb is None:
            continue
        port = [(e.exit_local_pos_y - RAIL_PORT_Y) / SMALL_HEIGHT for e in (a, b)]
        out.append((length,
                    RailEndHeight(ha.fixed + port[0], ha.towers),
                    RailEndHeight(hb.fixed + port[1], hb.towers)))
    return out


@dataclass(frozen=True)
class Window:
    """For one tower height T: rails past their limit, and rails exactly at it, among rails
    whose two ends stand on different numbers of towers (the only ones T moves)."""

    tower: int
    past: int
    at_limit_tower_end_higher: int
    at_limit_tower_end_lower: int


def tower_window(rails: Sequence[tuple[int, RailEndHeight, RailEndHeight]],
                 towers: Iterable[int] = range(10, 19)) -> list[Window]:
    """D128's method for the tower: a height that puts rails past the limit is ruled out."""
    moved = [r for r in rails if r[1].towers != r[2].towers]
    out = []
    for t in towers:
        past = higher = lower = 0
        for length, a, b in moved:
            ha, hb = a.fixed + a.towers * t, b.fixed + b.towers * t
            drop, limit = abs(ha - hb), RAIL_MAX_DROP[length]
            if drop > limit + 0.01:
                past += 1
            elif drop > limit - 0.01:
                more_towers_higher = (a.towers > b.towers) == (ha > hb)
                higher += more_towers_higher
                lower += not more_towers_higher
        out.append(Window(t, past, higher, lower))
    return out


# --- output ----------------------------------------------------------------------------

def _pct(n: int, total: int) -> str:
    return f"{n} ({100 * n / total:.0f}%)" if total else str(n)


def usage_report(app: Sequence[Audited]) -> list[str]:
    """How towers are used in app-saved courses."""
    holding = [a for a in app if has_towers(a.course)]
    all_stacks = [(a, s) for a in holding for s in stacks(a.course)]
    towers = Counter(t.construction_data.kind.name for _, s in all_stacks for t in s.towers)
    lines = [
        f"app-saved courses: {len(app)}; holding a stacker tower: {len(holding)}",
        f"towers: {sum(towers.values())} ({', '.join(f'{k} {n}' for k, n in towers.most_common())})"
        f", in {len(all_stacks)} runs (towers standing one on another count as one run)",
        "towers per run: " + ", ".join(
            f"{k}: {n}" for k, n in sorted(Counter(len(s.towers) for _, s in all_stacks).items())),
        "a run stands on: " + ", ".join(
            f"{k} {n}" for k, n in Counter(s.under for _, s in all_stacks).most_common()),
    ]
    tops = Counter("nothing" if s.top is None else s.top_kind.name for _, s in all_stacks)
    lines.append("on top of a run: " + ", ".join(f"{k} {n}" for k, n in tops.most_common(16)))
    carrying = [(a, s) for a, s in all_stacks if s.carries_a_tile]
    in_set = sum(s.top_kind in COLBYS_KINDS for _, s in carrying)
    lines.append(f"runs with a track piece on top: {len(carrying)}, of them a kind in Colby's set "
                 f"(PRO Vertical Starter-Set): {_pct(in_set, len(carrying))}")
    lines.append("height of that piece above its run's surface, small stackers: " + ", ".join(
        f"{k} {n}" for k, n in sorted(Counter(
            s.raise_small + s.top.construction_data.height_in_small_stacker
            for _, s in carrying).items())[:14]) + ", ...")
    # How a marble reaches the piece on top: a rail end at the top tower, or a piece beside
    # it at the same height on the same surface.
    rail, beside, both, neither = 0, 0, 0, 0
    rail_courses: set[str] = set()
    for a in holding:
        ends = Counter(e.retainer_id for r in a.course.rail_construction_data
                       for e in (r.exit_1_identifier, r.exit_2_identifier))
        flat = collapse_towers(a.course)
        heights = {(cell, k): h for k, cell, h in tile_heights(flat)}
        cells: dict[tuple[int, int], set[int]] = {}
        for (cell, _k), h in heights.items():
            cells.setdefault(cell, set()).add(h)
        for s in stacks(a.course):
            if not s.carries_a_tile or s.under not in {k.name for k in LayerKind}:
                continue
            top_ret = s.towers[-1].construction_data.retainer_id
            world = s.layer.world_hex_position + s.cell.local_hex_position
            h = tile_base(s.layer) + s.raise_small + s.top.construction_data.height_in_small_stacker
            by_rail = ends[top_ret] > 0
            by_side = any(h in cells.get((n.y, n.x), ()) for n in world.neighbors())
            rail += by_rail and not by_side
            beside += by_side and not by_rail
            both += by_rail and by_side
            neither += not (by_rail or by_side)
            if by_rail:
                rail_courses.add(a.code)
    lines.append(
        f"pieces on top of a run rooted in a layer cell: {rail + beside + both + neither}; "
        f"a rail end at its tower: {rail + both} (and a piece beside it at its height too: "
        f"{both}); only a piece beside it at its height: {beside}; neither: {neither}")
    lines.append(f"courses with a rail end at a piece on a tower: {len(rail_courses)}")
    kinds = Counter()
    tops_by_ret = {}
    for a in holding:
        for s in stacks(a.course):
            if s.carries_a_tile and s.towers[-1].construction_data.retainer_id is not None:
                tops_by_ret[(a.code, s.towers[-1].construction_data.retainer_id)] = s.top_kind
    for a in holding:
        for r in a.course.rail_construction_data:
            for e in (r.exit_1_identifier, r.exit_2_identifier):
                kind = tops_by_ret.get((a.code, e.retainer_id))
                if kind is not None:
                    kinds[(kind.name, r.rail_kind is RailKind.STRAIGHT,
                           abs(e.exit_local_pos_y - RAIL_PORT_Y) <= 0.01)] += 1
    straight_ground = Counter({k: n for (k, s, g), n in kinds.items() if s and g})
    lines.append(f"rail ends at a piece on a tower: {sum(kinds.values())}; STRAIGHT at a ground "
                 f"port: {sum(straight_ground.values())}, by piece: " + ", ".join(
                     f"{k} {n}" for k, n in straight_ground.most_common(10)))
    return lines


def blocker_report(app: Sequence[Audited]) -> list[str]:
    every = {a.code: blockers(a.course) for a in app}
    not_tracks = sorted(c for c, b in every.items() if NOT_A_TRACK in b)
    blocked = {c: b for c, b in every.items() if NOT_A_TRACK not in b}
    tower_courses = {c: b for c, b in blocked.items() if TOWERS_LABEL in b}
    others = {c: b - {TOWERS_LABEL} for c, b in tower_courses.items()}
    lines = [
        f"{len(not_tracks)} app-saved courses have no STARTER and no goal (towers and walls "
        f"only, and the like); left out below as not tracks, "
        f"{sum(TOWERS_LABEL in every[c] for c in not_tracks)} of them holding towers",
        f"tracks: {len(blocked)}; holding towers: {len(tower_courses)}",
        f"  towers are the only reason: {sum(1 for b in others.values() if not b)}",
        f"  towers and one other reason: {sum(1 for b in others.values() if len(b) == 1)}, "
        "the other: " + ", ".join(f"{k} {n}" for k, n in Counter(
            next(iter(b)) for b in others.values() if len(b) == 1).most_common(10)),
        "  towers and more: " + ", ".join(f"{k} others {n}" for k, n in sorted(Counter(
            min(len(b), 6) for b in others.values() if len(b) > 1).items())) + " (6 = 6 or more)",
        "  what else holds tower courses back, by courses: " + ", ".join(
            f"{k} {n}" for k, n in Counter(x for b in others.values() for x in b).most_common(12)),
        "",
        "every reason, by tracks it holds back (towers modelled):",
    ]
    need = Counter(x for b in blocked.values() for x in b)
    lines += [f"  {n:4}  {k}" for k, n in need.most_common(20)]
    colbys = {a.code for a in app if colbys_kinds_only(a.course)} & blocked.keys()
    for title, first, among in (
        ("s58-t42's two first (measured, waiting on its branch), then towers",
         (*S58_T42, TOWERS_LABEL), blocked),
        ("most tracks first", (), blocked),
        ("s58-t42's two, then towers, tracks built only from kinds in Colby's set",
         (*S58_T42, TOWERS_LABEL), {c: b for c, b in blocked.items() if c in colbys}),
    ):
        steps = rules_in_order(among, first)
        reached = sum(1 for b in among.values() if not b)
        lines += ["", f"rules in order, {title}: courses reaching the walk "
                  f"(before any: {reached} of {len(among)})",
                  f"  {'rule added':44} {'needed by':>9} {'new':>5} {'total':>6}"]
        lines += [f"  {s.label:44} {s.courses_holding:9} {s.new:5} {s.total:6}" for s in steps]
    in_set = {c: blocked[c] for c in colbys}
    lines += ["", f"tracks built only from kinds in Colby's set: {len(colbys)}, holding towers: "
              f"{sum(TOWERS_LABEL in b for b in in_set.values())}; their reasons: " + ", ".join(
                  f"{k} {n}" for k, n in Counter(x for b in in_set.values() for x in b)
                  .most_common(12))]
    beside = sum((rail_beside_heights(a.course) for a in app), Counter())
    lines += ["", "rail ends with a piece beside them on the rail's side (\"a rail and a piece on "
              "one side\"), the rail end's height against the piece's: " + ", ".join(
                  f"{k} {n}" for k, n in beside.most_common())]
    return lines


def what_if_walk(course: Course) -> TrackVerdict:
    """The tower model, walked as far as what-ifs reach; never a claim about the course.

    On top of s58-t16's reading and towers modelled: small levels read as large (#46),
    a piece with no rule stops the marble (`STOP_RULES`), a STRAIGHT rail may join a
    THREEWAY (s58-t42's measured rule), and where a rail and a piece share a side the
    marble takes the rail (the walk already does; the what-if lifts the refusal before it).
    A saved course works, so an INVALID here is the model and a saved course disagreeing.
    """
    with (patch.object(track_graph, "_side_by_side_at_two_heights", lambda *_: None),
          patch.object(track_graph, "RAIL_PIECES",
                       track_graph.RAIL_PIECES | {TileKind.THREEWAY})):
        return check_course(small_as_large(modelled(course)), STOP_RULES)


def walk_report(app: Sequence[Audited]) -> list[str]:
    """What the walk says about tower courses once the what-ifs let them in."""
    towers = [a for a in app if has_towers(a.course) and NOT_A_TRACK not in blockers(a.course)]
    verdicts = [(a, what_if_walk(a.course)) for a in towers]
    walked = [(a, v) for a, v in verdicts if not refused_before_walk(v)]
    lines = [f"tower tracks: {len(towers)}; reaching the walk under the what-ifs: {len(walked)}: "
             + ", ".join(f"{k} {n}" for k, n in Counter(v.status.name for _, v in walked)
                         .most_common())]
    for a, v in walked:
        on_tower = _on_a_tower(a.course, v)
        lines.append(f"  {a.code} {v.status.name}: {_brief(v.reason)}"
                     + (" (at a piece on a tower)" if on_tower else ""))
    still = Counter(_brief(re.sub(r"layer \d+", "layer N", v.reason))
                    for _, v in verdicts if refused_before_walk(v))
    lines.append("  still refused, first reasons: " + ", ".join(
        f"{k} {n}" for k, n in still.most_common(6)))
    return lines


def _on_a_tower(course: Course, verdict: TrackVerdict) -> bool:
    """Whether the walk decided at a cell where a piece stands on towers."""
    if verdict.at is None:
        return False
    cells = {(s.layer.world_hex_position + s.cell.local_hex_position) for s in stacks(course)
             if s.carries_a_tile}
    return verdict.at.cell in cells


def _brief(reason: str) -> str:
    return re.sub(r"\(-?\d+, -?\d+\)", "(y, x)", reason)


def window_report(app: Sequence[Audited]) -> list[str]:
    rails = [r for a in app for r in rail_heights(a.course)]
    moved = sum(1 for r in rails if r[1].towers != r[2].towers)
    lines = [f"STRAIGHT rails read at both ends: {len(rails)}; with their ends on different "
             f"numbers of towers: {moved}",
             f"  {'tower':>5} {'past limit':>10} {'at limit, more towers higher':>29} "
             f"{'at limit, more towers lower':>28}"]
    lines += [f"  {w.tower:5} {w.past:10} {w.at_limit_tower_end_higher:29} "
              f"{w.at_limit_tower_end_lower:28}" for w in tower_window(rails)]
    return lines


def report(root: Path = CORPUS) -> str:
    corpus = read_corpus(root, ladder=())
    app = [a for a in corpus.courses if a.code not in corpus.generated]
    disagree = check_agreement(app)
    lines = ["== how towers are used =="]
    lines += usage_report(app)
    lines += ["", "== what holds courses back, with towers modelled =="]
    lines += [f"census and check_course disagree on reaching the walk: {len(disagree)} "
              f"of {len(app)} {disagree[:5]}"]
    lines += blocker_report(app)
    lines += ["", "== the walk under what-ifs, tower tracks only =="]
    lines += walk_report(app)
    lines += ["", "== a tower's height, read from rails (D128's method) =="]
    lines += window_report(app)
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--root", type=Path, default=CORPUS)
    args = parser.parse_args(argv)
    print(report(args.root))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
